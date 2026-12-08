"""E29 analysis (reports/e29_protocol.md). Ensemble chosen and aggregators fitted on dev only; evaluated on test."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(Path(__file__).parent))
from e23_reanalysis import AGG, POOL, make, macro  # noqa: E402
from kpes.aggregate import check_candidates, correct_of  # noqa: E402
from kpes.select import baselines as bl  # noqa: E402

s = pd.read_parquet(ROOT / "experiments/blend/e29_sample.parquet"); s["gold"] = s.answer.astype(int); B = {}
for sp in ("dev", "test"):
    d = s[s.split == sp].reset_index(drop=True); R = {m: json.load(open(ROOT / "data/raw/include_e29" / m / f"{sp}.json")) for m in POOL}
    B[sp] = make(d, np.stack([np.array([R[m][i] for i in d.item_id]) for m in POOL], 1), "language", "gold", "cluster")
cal, te = B["dev"], B["test"]; c = bl.Cal(cal); acc = 1 - cal.E.mean(0)
q = max([0, 1, 2], key=lambda i: acc[i]); mixed = sorted([q, 3, 4]); topk = bl.topk_accuracy(c, 3)
ut, ti = np.unique(te.cluster, return_inverse=True); rng = np.random.default_rng(20261211)
W = np.vstack([np.ones(len(ut)), rng.poisson(1.0, (2000, len(ut)))])[:, ti]
ci = lambda d, lo=2.5, hi=97.5: [round(float(d[0]), 4), round(float(np.percentile(d[1:], lo)), 4), round(float(np.percentile(d[1:], hi)), 4)]
best = bl.best_single(c)[0]; xb = (1 - te.E[:, best]).astype(float); Mb = macro(xb, W, te.g, te.G)
def lq(x): r = np.sort([x[te.g == i].mean() for i in range(te.G)]); return round(float(r[:max(1, te.G // 4)].mean()), 4)
out = {"dev_acc": dict(zip(POOL, acc.round(4).tolist())), "n_test": int(te.n), "n_clusters": int(len(ut)), "best_single": POOL[best], "best_single_acc": round(float(Mb[0]), 4)}
for name, S in (("mixed", mixed), ("topk_control", topk)):
    xs = {}
    for an in ("plurality", "r3p_specialist", "r4p_gate"):
        p = AGG[an]().fit(cal, S).predict(te); xs[an] = correct_of(te, p, S, c.acc).astype(float)
    M = {k: macro(v, W, te.g, te.G) for k, v in xs.items()}; cov = (te.E[:, S] == 0).any(1); sp = lambda x: int((cov & (x == 0)).sum())
    r = {"members": [POOL[i] for i in S], "plurality_acc": round(float(M["plurality"][0]), 4), "plurality_vs_best_single": ci(M["plurality"] - Mb)}
    for m in ("r3p_specialist", "r4p_gate"):
        r[m] = {"acc": round(float(M[m][0]), 4), "vs_plurality": ci(M[m] - M["plurality"]), "vs_best_single": ci(M[m] - Mb),
                "recovered": int(((xs["plurality"] == 0) & (xs[m] == 1)).sum()), "destroyed": int(((xs["plurality"] == 1) & (xs[m] == 0)).sum()),
                "suppression_reduction": round(1 - sp(xs[m]) / max(sp(xs["plurality"]), 1), 4), "lq_diff": round(lq(xs[m]) - lq(xs["plurality"]), 4)}
    out[name] = r
d = out["mixed"]["r3p_specialist"]["vs_plurality"]
out["primary_supported"] = bool(d[1] > 0 and d[0] >= 0.01)
(ROOT / "experiments/e29_analysis.json").write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))
