"""KPES-R retention-aware aggregators (overnight sprint, reports/overnight_protocol.md). Inputs are member answer codes only.

R1 FamilyBalanced: each family has total vote weight 1, split equally over its selected members.
R3 SpecialistStacker: candidate-level logistic regression; features per candidate answer a on question i:
   member indicators, vote share, supporters, supporting families, max/sum group competence of supporters,
   strongest-member-supports, is-plurality, group competence of the strongest supporter relative to the best member.
R4 GatedOverride: baseline a0 = plurality (calibration-rank tie-break); alternative a1 = best non-baseline candidate under R3.
   Override iff V_hat = p(a1) - p(a0) > tau, tau chosen on cross-fitted calibration predictions to maximise (recovered - destroyed).
"""
from __future__ import annotations

import numpy as np
from scipy.optimize import minimize

from .aggregate import Aggregator, _logit, _valid, weighted_vote

FAMS = ["claude", "deepseek", "gemini", "gpt", "glm", "intern", "kimi", "qwen", "llama", "mistral", "phi", "smol", "olmo", "granite", "falcon", "gemma"]


def family_of(name: str) -> str:
    n = name.lower()
    for f in FAMS:
        if f in n:
            return f
    return n.split("-")[0]


class FamilyBalanced(Aggregator):
    name = "family_balanced"

    def fit(self, cal, S):
        super().fit(cal, S)
        fam = [family_of(cal.models[m]) for m in self.S]
        cnt = {f: fam.count(f) for f in set(fam)}
        self.w = np.array([1.0 / cnt[f] for f in fam])
        return self

    def weights(self, b):
        return np.tile(self.w, (b.n, 1))


def _group_acc(cal, S, tau=20.0):
    acc = 1 - cal.E.mean(0)
    tab = np.zeros((cal.G, len(S)))
    for gi in range(cal.G):
        idx = cal.g == gi
        tab[gi] = ((1 - cal.E[idx][:, S]).sum(0) + tau * acc[S]) / (idx.sum() + tau)
    return tab


class SpecialistStacker(Aggregator):
    name = "r3_specialist"

    def __init__(self, l2=1.0):
        self.l2 = l2

    def _cands(self, b):
        S = self.S
        codes = b.codes[:, S]
        valid = np.stack([_valid(b, m) for m in S], 1)
        gacc = self.tab[b.g]                                    # (n, |S|) group competence of each member
        lg = _logit(gacc)
        fam = np.array([self.fam_ix[j] for j in range(len(S))])
        best_j = int(np.argmax(self.acc[S]))
        X, qid, cand = [], [], []
        for i in range(b.n):
            ok = valid[i]
            if not ok.any():
                continue
            cs = np.unique(codes[i][ok]); votes = {a: ((codes[i] == a) & ok) for a in cs}
            top = max(v.sum() for v in votes.values())
            for a in cs:
                ind = votes[a].astype(float); n_sup = ind.sum()
                best_g = lg[i][votes[a]].max()
                rel = best_g - lg[i].max()
                X.append(np.concatenate([ind, [n_sup / ok.sum(), len(set(fam[votes[a]])), best_g, lg[i][votes[a]].sum(), float(votes[a][best_j]), float(n_sup == top), rel]]))
                qid.append(i); cand.append(a)
        return np.array(X), np.array(qid), np.array(cand)

    def _target(self, b, qid, cand):
        return ((b.codes[qid][:, self.S] == cand[:, None]) & (b.E[qid][:, self.S] == 0)).any(1).astype(float)

    def _fit_w(self, X, y):
        Xb = np.hstack([X, np.ones((len(X), 1))])
        mu, sd = Xb[:, :-1].mean(0), Xb[:, :-1].std(0) + 1e-9
        Xs = np.hstack([(Xb[:, :-1] - mu) / sd, np.ones((len(X), 1))])

        def f(w):
            z = Xs @ w
            return (np.logaddexp(0, z) - y * z).sum() + 0.5 * self.l2 * (w[:-1] ** 2).sum(), Xs.T @ (1 / (1 + np.exp(-z)) - y) + self.l2 * np.r_[w[:-1], 0]
        w = minimize(f, np.zeros(Xs.shape[1]), jac=True, method="L-BFGS-B").x
        return w, mu, sd

    def _score(self, X, wmusd):
        w, mu, sd = wmusd
        return np.hstack([(X - mu) / sd, np.ones((len(X), 1))]) @ w

    def fit(self, cal, S):
        super().fit(cal, S)
        self.tab = _group_acc(cal, self.S)
        fams = [family_of(cal.models[m]) for m in self.S]
        self.fam_ix = [sorted(set(fams)).index(f) for f in fams]
        X, qid, cand = self._cands(cal)
        self.model = self._fit_w(X, self._target(cal, qid, cand))
        return self

    def predict_scores(self, b):
        X, qid, cand = self._cands(b)
        return qid, cand, 1 / (1 + np.exp(-self._score(X, self.model)))

    def predict(self, b):
        qid, cand, p = self.predict_scores(b)
        pred = np.full(b.n, -1); best = np.full(b.n, -np.inf)
        for i, s, a in zip(qid, p, cand):
            if s > best[i] + 1e-12:
                best[i], pred[i] = s, a
        return pred


class GatedOverride(SpecialistStacker):
    name = "r4_gate"

    def __init__(self, l2=1.0, folds=5, seed=0):
        super().__init__(l2); self.folds, self.seed = folds, seed

    def _pairs(self, b, qid, cand, p, base):
        """per question: (p0, a1, p1) with a1 the best candidate other than the baseline answer."""
        out = {}
        for i, a, s in zip(qid, cand, p):
            d = out.setdefault(i, {"p0": 0.0, "a1": -1, "p1": -1.0})
            if a == base[i]:
                d["p0"] = s
            elif s > d["p1"]:
                d["a1"], d["p1"] = a, s
        return out

    def fit(self, cal, S):
        super().fit(cal, S)
        self.base_w = Aggregator.fit(self, cal, S)
        base = weighted_vote(cal, self.S, np.ones((cal.n, len(self.S))), self.acc)
        rng = np.random.default_rng(self.seed); fold = rng.permutation(cal.n) % self.folds
        X, qid, cand = self._cands(cal); y = self._target(cal, qid, cand)
        oof = np.zeros(len(y))
        for k in range(self.folds):
            tr = fold[qid] != k
            m = self._fit_w(X[tr], y[tr]); oof[~tr] = 1 / (1 + np.exp(-self._score(X[~tr], m)))
        pr = self._pairs(cal, qid, cand, oof, base)
        gold_ok = lambda i, a: a >= 0 and bool(((cal.codes[i, self.S] == a) & (cal.E[i, self.S] == 0)).any())
        rows = [(d["p1"] - d["p0"], gold_ok(i, d["a1"]) - gold_ok(i, base[i])) for i, d in pr.items() if d["a1"] >= 0]
        v = np.array([r[0] for r in rows]); gain = np.array([r[1] for r in rows])
        grid = np.unique(np.r_[np.quantile(v, np.linspace(0, 1, 101)), 0.0]) if len(v) else np.array([0.0])
        net = [(gain[v > t].sum(), t) for t in grid]
        self.tau = float(max(net, key=lambda x: (x[0], x[1]))[1]) if len(v) else 0.0
        self.tau = max(self.tau, 0.0)                        # never override when predicted value is negative
        self.cal_net = float(gain[v > self.tau].sum()) if len(v) else 0.0
        return self

    def predict(self, b):
        base = weighted_vote(b, self.S, np.ones((b.n, len(self.S))), self.acc)
        qid, cand, p = self.predict_scores(b)
        pr = self._pairs(b, qid, cand, p, base)
        pred = base.copy()
        for i, d in pr.items():
            if d["a1"] >= 0 and d["p1"] - d["p0"] > self.tau:
                pred[i] = d["a1"]
        return pred


# ---------------------------------------------------------------- probability-aware variants (benchmarks with member logits)
def _softmax(L):
    e = np.exp(L - L.max(-1, keepdims=True)); return e / e.sum(-1, keepdims=True)


def fit_temperatures(L, gold, grid=(0.25, 0.35, 0.5, 0.7, 1.0, 1.4, 2.0, 3.0, 5.0)):
    """Per-member temperature on calibration logits L (n, M, 4) by NLL; gold in 0..3."""
    T = []
    for m in range(L.shape[1]):
        nll = [-np.log(np.clip(_softmax(L[:, m] / t)[np.arange(len(gold)), gold], 1e-9, 1)).mean() for t in grid]
        T.append(grid[int(np.argmin(nll))])
    return np.array(T)


class ProbMixin:
    """Needs bench attribute .L (n, M_all, 4) of raw member logits aligned with codes columns (letters A-D = codes 0-3)."""

    def fit(self, cal, S):
        self.T = fit_temperatures(cal.L, cal.gold.astype(int))
        return super().fit(cal, S)

    def _cands(self, b):
        X, qid, cand = super()._cands(b)
        P = _softmax(b.L / self.T[None, :, None])[:, self.S, :]           # (n, |S|, 4) calibrated
        ps = P[qid, :, cand]                                               # (rows, |S|) prob each member gives the candidate
        extra = np.stack([ps.sum(1), ps.max(1), ps.mean(1)], 1)
        return np.hstack([X, extra]), qid, cand


class ProbAverage(Aggregator):
    """R2: argmax of the summed temperature-calibrated member probabilities (candidate answers only come from members' top choices)."""
    name = "r2_prob_average"

    def fit(self, cal, S):
        super().fit(cal, S); self.T = fit_temperatures(cal.L, cal.gold.astype(int)); return self

    def predict(self, b):
        P = _softmax(b.L / self.T[None, :, None])[:, self.S, :].sum(1)
        return P.argmax(1)


class ProbStacker(ProbMixin, SpecialistStacker):
    name = "r3p_specialist"


class ProbGate(ProbMixin, GatedOverride):
    name = "r4p_gate"
