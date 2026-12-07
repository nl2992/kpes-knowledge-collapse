"""Retention-aware aggregator (protocol: reports/retention_aggregator_protocol.md, frozen 2026-12-05). CPU only.
Labels: data/raw/blend/agg_cal/<model>/presentations.json (600 calibration items x 12 presentations).
Features/evaluation: cached e12 P0 logits (calibration_primary.json, test_primary.json). Writes experiments/e19_agg_analysis.json.
"""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(Path(__file__).parent))
from e14_presentations import load_rows, render  # noqa: E402
from e12_blend_analysis import load_bench, Boot, B_REPS  # noqa: E402
from kpes.aggregate import Aggregator, Plurality, GroupCompetence, DawidSkene, weighted_vote, correct_of  # noqa: E402

POOL = ["Qwen2.5-1.5B-Instruct", "Qwen2.5-3B-Instruct", "Qwen3-1.7B", "Phi-4-mini-instruct", "SmolLM3-3B"]
ENS = {"topk": ["Qwen2.5-3B-Instruct", "Qwen3-1.7B", "SmolLM3-3B"], "greedy": ["Phi-4-mini-instruct", "Qwen2.5-3B-Instruct", "SmolLM3-3B"]}
SEED, TAU = 20261209, 20.0
LO, HI = 1.25, 98.75

cal_b, cal_man = load_bench("calibration", "primary", POOL)
te_b, te_man = load_bench("test", "primary", POOL)
cal_L = {m: json.load(open(ROOT / "data/raw/blend/responses" / m / "calibration_primary.json")) for m in POOL}
te_L = {m: json.load(open(ROOT / "data/raw/blend/responses" / m / "test_primary.json")) for m in POOL}


def margins(L, man):
    out = np.zeros((len(man), len(POOL)))
    for j, m in enumerate(POOL):
        a = np.sort(np.array([L[m][q] for q in man.mcqid]), 1)
        p = np.exp(a - a[:, -1:]); p /= p.sum(1, keepdims=True)
        out[:, j] = p[:, -1] - p[:, -2]
    return out


def features(b, man, mrg, S, acc, ctab):
    rows = []
    for jj, j in enumerate(S):
        others = [k for k in S if k != j]
        agree = np.array([(b.codes[:, k] == b.codes[:, j]).astype(float) for k in others]).sum(0)
        cacc = np.array([ctab[c][j] for c in np.array(b.group_names)[b.g]])
        rows.append(np.stack([mrg[:, j], np.full(b.n, acc[j]), cacc, agree], 1))
    return rows       # list over members of (n, 4)


def labels(S, sample):
    rows = load_rows(sample.mcqid)
    gold = np.array(["ABCD".index(a) for a in sample.answer_idx]); lab = np.zeros((len(sample), len(S)))
    for jj, j in enumerate(S):
        L = json.load(open(ROOT / "data/raw/blend/agg_cal" / POOL[j] / "presentations.json"))
        for qi, q in enumerate(sample.mcqid):
            c = sum(render(rows.loc[q], r, f)[2][int(np.argmax(L[f"{q}|{r}|{f}"]))] == gold[qi] for r in range(4) for f in range(3))
            lab[qi, jj] = c / 12
    return lab


class Reliability(Aggregator):
    name = "reliability"
    def __init__(self, S_, clf, feats_fn): self.clf, self.feats_fn = clf, feats_fn
    def fit(self, cal, S): super().fit(cal, S); return self
    def weights(self, b):
        F = self.feats_fn(b)
        return np.stack([self.clf.predict_proba(F[jj])[:, 1] for jj in range(len(self.S))], 1)


def main():
    acc = 1 - cal_b.E.mean(0)
    ctab = {}
    for gi, c in enumerate(cal_b.group_names):
        idx = cal_b.g == gi
        ctab[c] = ((1 - cal_b.E[idx]).sum(0) + TAU * acc) / (idx.sum() + TAU)
    sample = pd.read_csv(ROOT / "experiments/blend/agg_cal_sample.csv")
    cmrg, tmrg = margins(cal_L, cal_man), margins(te_L, te_man)
    out = {}
    pos = {q: i for i, q in enumerate(cal_man.mcqid)}
    sidx = np.array([pos[q] for q in sample.mcqid])
    tmpl_s = sample.template.to_numpy()
    for name, mem in ENS.items():
        S = [POOL.index(m) for m in mem]
        Fc = features(cal_b, cal_man, cmrg, S, acc, ctab)
        lab = labels(S, sample)
        X = np.concatenate([Fc[jj][sidx] for jj in range(len(S))]); y = np.concatenate([(lab[:, jj] >= 10 / 12) for jj in range(len(S))]).astype(int)
        tg = np.concatenate([tmpl_s] * len(S))
        ut = np.unique(tg); rng = np.random.default_rng(7); fold_of = dict(zip(ut, rng.permutation(len(ut)) % 5)); fo = np.array([fold_of[t] for t in tg])
        best = None
        for C in (0.01, 0.1, 1.0, 10.0):                                       # template-grouped calibration folds, log loss
            ll = 0
            for k in range(5):
                m_ = LogisticRegression(C=C, max_iter=1000).fit(X[fo != k], y[fo != k]); p = np.clip(m_.predict_proba(X[fo == k])[:, 1], 1e-6, 1 - 1e-6)
                ll += -(y[fo == k] * np.log(p) + (1 - y[fo == k]) * np.log(1 - p)).sum()
            if best is None or ll < best[0]: best = (ll, C)
        clf = LogisticRegression(C=best[1], max_iter=1000).fit(X, y)
        ev_feats = lambda b, S=S: features(b, te_man, tmrg, S, acc, ctab)
        aggs = {"plurality": Plurality().fit(cal_b, S), "competence": GroupCompetence("group").fit(cal_b, S), "dawid_skene": DawidSkene().fit(cal_b, S),
                "reliability": Reliability(S, clf, ev_feats).fit(cal_b, S)}
        pred = {k: a.predict(te_b) for k, a in aggs.items()}
        ok = {k: correct_of(te_b, pred[k], S, aggs[k].acc).astype(float) for k in aggs}
        best_s = int(np.argmax(acc[S])); ok["best_single"] = (1 - te_b.E[:, S[best_s]]).astype(float)
        cov = (te_b.E[:, S] == 0).any(1); supp = cov & (ok["plurality"] == 0)
        boot = Boot(te_b.g, te_b.G, te_man.template.to_numpy(), reps=B_REPS, seed=SEED)
        def macro_rate(v, mask):                                                    # per-country rate over mask items, macro over supported countries
            Wm = boot.W * mask; num = Wm * v @ boot.H; den = Wm @ boot.H
            sup_c = (mask @ boot.H) > 0
            r = np.where(den > 0, num / np.where(den > 0, den, 1), np.nan)
            return np.nanmean(r[:, sup_c], 1), int(sup_c.sum()), int(np.isnan(r[1:][:, sup_c]).sum())
        def ci(x, prim=True):
            return {"est": float(x[0]), "lo": float(np.percentile(x[1:], LO if prim else 2.5)), "hi": float(np.percentile(x[1:], HI if prim else 97.5))}
        W1 = np.vstack([np.ones((1, len(te_man))), boot.W])[:0]                    # unused guard
        # point estimate row: prepend unweighted row
        pt = Boot.__new__(Boot); pt.__dict__.update(boot.__dict__)
        boot.W = np.vstack([np.ones((1, len(te_man)), dtype=np.float32), boot.W])
        rec = {k: macro_rate(ok[k], supp.astype(float)) for k in ("competence", "reliability", "plurality", "dawid_skene")}
        acc_b = {k: macro_rate(ok[k], np.ones(len(te_man), dtype=float)) for k in ok}
        res = {"n_test": int(len(te_man)), "n_suppressed": int(supp.sum()), "C": best[1], "coefs": clf.coef_.tolist(),
               "recovery_competence": ci(rec["competence"][0], False), "recovery_reliability": ci(rec["reliability"][0], False), "recovery_dawid_skene": ci(rec["dawid_skene"][0], False),
               "PRIMARY_recovery_reliability_minus_competence": ci(rec["reliability"][0] - rec["competence"][0]),
               "SAFETY_acc_reliability_minus_plurality": ci(acc_b["reliability"][0] - acc_b["plurality"][0]),
               "acc_macro": {k: ci(v[0], False) for k, v in acc_b.items()}, "n_countries_suppressed": rec["competence"][1], "n_zero_denominator_drops": rec["competence"][2]}
        res["primary_supported"] = bool(res["PRIMARY_recovery_reliability_minus_competence"]["lo"] > 0 and res["SAFETY_acc_reliability_minus_plurality"]["lo"] > -0.01)
        out[name] = res
    (ROOT / "experiments/e19_agg_analysis.json").write_text(json.dumps(out, indent=1))
    for k, v in out.items():
        print(k, "supp", v["n_suppressed"], "PRIMARY", v["PRIMARY_recovery_reliability_minus_competence"], "SAFETY", v["SAFETY_acc_reliability_minus_plurality"], "supported", v["primary_supported"])


if __name__ == "__main__":
    main()
