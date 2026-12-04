"""E8 aggregators (KPES-4 candidates). Each is fit on calibration only and predicts an
answer code per test question for a fixed ensemble S.

All rules are label-agnostic (they work when answer codes are per-question indices,
as on LLMRouterBench), except Dawid-Skene with a full confusion matrix, which is used
only when answer codes share a label space across questions (MMLU letters A-D).
Unparseable / negative codes never vote. Ties go to the answer of the member with
the best calibration accuracy (same rule as `protocol.vote_correct`).
Fixed hyperparameters (chosen before any run, never tuned on test): gamma = 5,
tau = 20 (competence shrinkage), stacking L2 = 1.0.
"""
from __future__ import annotations

import numpy as np
from scipy.optimize import minimize

from kpes.protocol import Bench, answer_correct

MMLU_DISCIPLINE = {
    **{s: "stem" for s in ["abstract_algebra", "astronomy", "college_biology", "college_chemistry",
                           "college_computer_science", "college_mathematics", "college_physics", "computer_security",
                           "conceptual_physics", "electrical_engineering", "elementary_mathematics",
                           "high_school_biology", "high_school_chemistry", "high_school_computer_science",
                           "high_school_mathematics", "high_school_physics", "high_school_statistics",
                           "machine_learning"]},
    **{s: "humanities" for s in ["formal_logic", "high_school_european_history", "high_school_us_history",
                                 "high_school_world_history", "international_law", "jurisprudence",
                                 "logical_fallacies", "moral_disputes", "moral_scenarios", "philosophy",
                                 "prehistory", "professional_law", "world_religions"]},
    **{s: "social_sciences" for s in ["econometrics", "high_school_geography", "high_school_government_and_politics",
                                      "high_school_macroeconomics", "high_school_microeconomics",
                                      "high_school_psychology", "human_sexuality", "professional_psychology",
                                      "public_relations", "security_studies", "sociology", "us_foreign_policy"]},
    **{s: "other" for s in ["anatomy", "business_ethics", "clinical_knowledge", "college_medicine", "global_facts",
                            "human_aging", "management", "marketing", "medical_genetics", "miscellaneous",
                            "nutrition", "professional_accounting", "professional_medicine", "virology"]},
}
LRB_DISCIPLINE = {
    **{s: "math" for s in ["aime", "math500", "mathbench", "livemathbench"]},
    **{s: "code" for s in ["humaneval", "mbpp", "livecodebench"]},
    **{s: "reasoning_knowledge" for s in ["arcc", "mmlupro", "gpqa", "bbh", "korbench", "kandk", "winogrande",
                                          "hle", "simpleqa", "arc-agi"]},
    **{s: "domain" for s in ["medqa", "finqa"]},
    **{s: "dialogue_emotion" for s in ["emorynlp", "meld"]},
}


def _cultural_discipline() -> dict:
    """CulturalBench: a country pools into its region, a region into its continent."""
    import importlib.util

    from kpes.data import ROOT
    spec = importlib.util.spec_from_file_location("cb", ROOT / "scripts" / "build_culturalbench_bench.py")
    cb = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cb)
    continent = {"East Asia": "asia", "Southeast Asia": "asia", "South Asia": "asia",
                 "Middle East & N. Africa": "mena_africa", "Sub-Saharan Africa": "mena_africa",
                 "Western Europe": "europe", "Eastern Europe": "europe",
                 "Latin America": "americas_oceania", "N. America & Oceania": "americas_oceania"}
    return {**cb.COUNTRY2REGION, **continent}


CULTURAL_DISCIPLINE = _cultural_discipline()


def discipline_of(group_names) -> np.ndarray:
    m = {**MMLU_DISCIPLINE, **LRB_DISCIPLINE, **CULTURAL_DISCIPLINE}
    return np.array([m.get(str(g), "other") for g in group_names])


def _valid(b: Bench, m):
    c = b.codes[:, m]
    ok = c >= 0
    if b.invalid >= 0:
        ok &= c != b.invalid
    return ok


def check_candidates(b: Bench, S, pred) -> None:
    """The error decomposition (unavailable + suppressed) assumes an aggregator that returns an answer
    some selected member actually gave. Raise if a prediction is not among the valid member answers
    of a question that has at least one valid member answer."""
    S = list(S)
    pred = np.asarray(pred)
    valid = np.stack([_valid(b, m) for m in S], 1)
    member = valid & (b.codes[:, S] == pred[:, None])
    bad = valid.any(1) & ~member.any(1)
    if bad.any():
        raise AssertionError(f"{int(bad.sum())} of {b.n} predictions are not answers given by a selected member")


def weighted_vote(b: Bench, S, W: np.ndarray, rank_acc) -> np.ndarray:
    """W: (n, |S|) per-question vote weights (same order as S). Returns predicted codes."""
    S = list(S)
    order = np.argsort(-rank_acc[S], kind="stable")
    C = max(int(b.codes[:, S].max()) + 1, 5)
    score = np.zeros((b.n, C + 1))
    rows = np.arange(b.n)
    for r, j in enumerate(order):
        m = S[j]
        col = np.where(_valid(b, m), b.codes[:, m], C)
        score[rows, col] += W[:, j] + 1e-9 * 0.5 ** r  # tiny rank term breaks exact ties
    score[:, C] = -np.inf
    pred = score.argmax(1)
    pred[~np.stack([_valid(b, m) for m in S], 1).any(1)] = -1   # explicit abstention: no member gave a valid answer
    return pred


def correct_of(b: Bench, pred, S=None, rank_acc=None) -> np.ndarray:
    return answer_correct(b, np.asarray(pred), S, rank_acc)


def _logit(p):
    p = np.clip(p, 1e-3, 1 - 1e-3)
    return np.log(p / (1 - p))


class Aggregator:
    name = "base"

    def fit(self, cal: Bench, S):
        self.S = list(S)
        self.acc = 1.0 - cal.E.mean(0)
        return self

    def weights(self, b: Bench):
        return np.ones((b.n, len(self.S)))

    def predict(self, b: Bench):
        return weighted_vote(b, self.S, self.weights(b), self.acc)


class Plurality(Aggregator):
    name = "plurality"


class AccuracyWeighted(Aggregator):
    """DFPE-style exp(gamma * acc) weights."""
    name = "acc_weighted"

    def __init__(self, gamma=5.0):
        self.gamma = gamma

    def weights(self, b):
        return np.tile(np.exp(self.gamma * self.acc[self.S]), (b.n, 1))


class GroupCompetence(Aggregator):
    """Log-odds weights from calibration accuracy in the question's group (subject or
    discipline), shrunk toward the model's overall accuracy with tau pseudo-items."""
    name = "group_competence"

    def __init__(self, level="group", tau=20.0):
        self.level, self.tau = level, tau
        self.name = "subject_competence" if level == "group" else "discipline_competence"

    def _keys(self, b):
        return np.array(b.group_names)[b.g] if self.level == "group" else discipline_of(np.array(b.group_names)[b.g])

    def fit(self, cal, S):
        super().fit(cal, S)
        keys = self._keys(cal)
        self.table = {}
        for key in np.unique(keys):
            idx = keys == key
            n = idx.sum()
            corr = (1 - cal.E[idx][:, self.S]).sum(0)
            self.table[key] = (corr + self.tau * self.acc[self.S]) / (n + self.tau)
        return self

    def weights(self, b):
        keys = self._keys(b)
        base = self.acc[self.S]
        P = np.array([self.table.get(k, base) for k in keys])
        return np.maximum(_logit(P), 0.0)


class DawidSkene(Aggregator):
    """Supervised Dawid-Skene. With shared labels (MMLU A-D): full per-model confusion
    matrices + class prior from calibration (Laplace 1). Otherwise one-coin: weights
    log(p (K-1) / (1-p)) with K = number of distinct answers on the question + 1."""
    name = "dawid_skene"

    def fit(self, cal, S):
        super().fit(cal, S)
        self.shared = cal.invalid == 4  # MMLU-style aligned letters
        if self.shared:
            L = 4
            self.prior = np.bincount(cal.gold[cal.gold >= 0], minlength=L)[:L] + 1.0
            self.prior /= self.prior.sum()
            self.conf = []
            for m in self.S:
                Cm = np.ones((L, L + 1))  # gold x answer (last col = invalid)
                ok = cal.gold >= 0
                ans = np.where(cal.codes[ok, m] < L, cal.codes[ok, m], L)
                np.add.at(Cm, (cal.gold[ok], ans), 1)
                self.conf.append(np.log(Cm / Cm.sum(1, keepdims=True)))
        return self

    def predict(self, b):
        if not self.shared:
            K = np.array([len(set(r[r >= 0])) for r in b.codes[:, self.S]]) + 1.0
            p = np.clip(self.acc[self.S], 1e-3, 1 - 1e-3)
            W = np.log(p[None] * np.maximum(K[:, None] - 1, 1) / (1 - p[None]))
            return weighted_vote(b, self.S, np.maximum(W, 0), self.acc)
        L = 4
        logpost = np.tile(np.log(self.prior), (b.n, 1))
        for j, m in enumerate(self.S):
            ans = np.where(b.codes[:, m] < L, b.codes[:, m], L)
            logpost += self.conf[j][:, ans].T
        # restrict to letters that some selected member gave (the decomposition assumes member answers)
        given = np.zeros((b.n, L), dtype=bool)
        for m in self.S:
            c = b.codes[:, m]
            ok = (c >= 0) & (c < L)
            given[np.flatnonzero(ok), c[ok]] = True
        logpost = np.where(given | ~given.any(1, keepdims=True), logpost, -np.inf)
        return logpost.argmax(1)


class DependenceAdjusted(Aggregator):
    """Correlated-voter weights: w = max(0, Sigma^-1 logit(acc)), Sigma = calibration
    error-correlation matrix of S (ridge 0.1). Down-weights models whose errors are
    shared with others (a linear-discriminant analogue of the Nitzan-Paroush rule)."""
    name = "dependence_adjusted"

    def fit(self, cal, S):
        super().fit(cal, S)
        E = cal.E[:, self.S].astype(float)
        C = np.corrcoef(E.T) if len(self.S) > 1 else np.ones((1, 1))
        C = np.nan_to_num(C, nan=0.0) + 0.1 * np.eye(len(self.S))
        w = np.linalg.solve(C, _logit(self.acc[self.S]))
        self.w = np.maximum(w, 0.0)
        if self.w.sum() == 0:
            self.w = np.maximum(_logit(self.acc[self.S]), 0)
        return self

    def weights(self, b):
        return np.tile(self.w, (b.n, 1))


class Stacked(Aggregator):
    """Candidate-level logistic stacker. For each distinct answer a on a question, the
    features are [1{model m answered a} for m in S] + [vote share of a]; the target is
    "a is gold". Fit on calibration with L2 = 1; predict the highest-scoring candidate."""
    name = "stacked_logistic"

    def __init__(self, l2=1.0, by_discipline=False):
        self.l2, self.by_discipline = l2, by_discipline
        if by_discipline:
            self.name = "stacked_discipline"

    def _cands(self, b):
        X, qid, cand = [], [], []
        codes = b.codes[:, self.S]
        if self.by_discipline:
            disc = discipline_of(np.array(b.group_names)[b.g])
            if not hasattr(self, "levels"):
                self.levels = sorted(set(disc))
            slot = np.array([self.levels.index(d) if d in self.levels else -1 for d in disc])
        for i in range(b.n):
            row = codes[i]
            ok = row >= 0
            if b.invalid >= 0:
                ok &= row != b.invalid
            for a in np.unique(row[ok]):
                ind = (row == a).astype(float)
                feat = [ind, [ind.mean()]]
                if self.by_discipline:  # extra per-discipline copy of the indicators
                    extra = np.zeros(len(self.levels) * len(ind))
                    if slot[i] >= 0:
                        extra[slot[i] * len(ind):(slot[i] + 1) * len(ind)] = ind
                    feat.append(extra)
                X.append(np.concatenate(feat))
                qid.append(i)
                cand.append(a)
        return np.array(X), np.array(qid), np.array(cand)

    def fit(self, cal, S):
        super().fit(cal, S)
        X, qid, cand = self._cands(cal)
        y = ((cal.codes[qid] == cand[:, None]) & (cal.E[qid] == 0)).any(1).astype(float)
        Xb = np.hstack([X, np.ones((len(X), 1))])

        def f(w):
            z = Xb @ w
            ll = np.logaddexp(0, z) - y * z
            g = Xb.T @ (1 / (1 + np.exp(-z)) - y)
            return ll.sum() + 0.5 * self.l2 * (w[:-1] ** 2).sum(), g + self.l2 * np.r_[w[:-1], 0]

        self.w = minimize(f, np.zeros(Xb.shape[1]), jac=True, method="L-BFGS-B").x
        return self

    def predict(self, b):
        X, qid, cand = self._cands(b)
        s = np.hstack([X, np.ones((len(X), 1))]) @ self.w
        pred = np.full(b.n, -1)
        best = np.full(b.n, -np.inf)
        for i, sc, a in zip(qid, s, cand):  # first max wins; candidates come in code order
            if sc > best[i] + 1e-12:
                best[i], pred[i] = sc, a
        # questions with no valid answer: fall back to plurality (always wrong anyway)
        return pred


class GroupExpWeighted(GroupCompetence):
    """DFPE-style subject-specific weights exp(gamma * acc_{m,g}), with the same
    shrinkage of per-group accuracy toward overall accuracy (tau pseudo-items)."""

    def __init__(self, gamma=5.0, tau=20.0):
        super().__init__("group", tau)
        self.gamma = gamma
        self.name = "subject_exp_weighted"

    def weights(self, b):
        keys = self._keys(b)
        base = self.acc[self.S]
        P = np.array([self.table.get(k, base) for k in keys])
        return np.exp(self.gamma * P)


class GroupRouting(GroupCompetence):
    """Route each question to the single member of S with the highest (shrunk)
    calibration accuracy in the question's group; answer with that model only."""

    def __init__(self, tau=20.0):
        super().__init__("group", tau)
        self.name = "group_routing"

    def weights(self, b):
        keys = self._keys(b)
        base = self.acc[self.S]
        P = np.array([self.table.get(k, base) for k in keys])
        W = np.zeros_like(P)
        W[np.arange(len(P)), P.argmax(1)] = 1.0
        return W


def all_aggregators():
    return [Plurality(), AccuracyWeighted(), GroupCompetence("group"), GroupCompetence("discipline"),
            DawidSkene(), DependenceAdjusted(), Stacked(), Stacked(by_discipline=True), GroupExpWeighted(),
            GroupRouting()]
