"""E28 simple extra aggregation baselines (CPU, cached logits, frozen k=3 ensemble per bench, fitted on cal/dev only, no tuning).
NOT faithful reimplementations of DFPE/LENS/CAAF (their specs were not verified); generic stand-ins of the same families:
 conf_max: answer of the member with the highest softmax confidence; conf_weighted: sum of softmax probs (uncalibrated);
 acc_weighted: plurality weighted by member group-free calibration accuracy log-odds; agree_gate: plurality if >=2 members agree else best single."""
import json, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(Path(__file__).parent))
from e23_reanalysis import AGG, POOL, load, macro  # noqa: E402
from kpes.aggregate import correct_of  # noqa: E402
from kpes.select import baselines as bl  # noqa: E402

def sm(L): e = np.exp(L - L.max(-1, keepdims=True)); return e / e.sum(-1, keepdims=True)
out = {}
for bench in ("include", "blend"):
    cal, te = load(bench); c = bl.Cal(cal); S = bl.topk_accuracy(c, 3)
    ut, ti = np.unique(te.cluster, return_inverse=True); rng = np.random.default_rng(20261211)
    W = np.vstack([np.ones(len(ut)), rng.poisson(1.0, (2000, len(ut)))])[:, ti]
    P = sm(te.L[:, S]); codes = te.codes[:, S]; n = te.n; acc = np.array([1 - cal.E[:, i].mean() for i in S]); lo = np.log(3 * acc / (1 - acc))
    gold = te.gold; best = bl.best_single(c)[0]; xs = {}
    xs["best_single"] = (1 - te.E[:, best]).astype(float)
    xs["conf_max"] = (codes[np.arange(n), P.max(2).argmax(1)] == gold).astype(float)
    xs["conf_weighted"] = (P.sum(1).argmax(1) == gold).astype(float)
    V = np.zeros((n, 4))
    for j in range(3): V[np.arange(n), codes[:, j]] += lo[j]
    xs["acc_weighted"] = (V.argmax(1) == gold).astype(float)
    pl = AGG["plurality"]().fit(cal, S).predict(te); xs["plurality"] = correct_of(te, pl, S, c.acc).astype(float)
    cnt = np.stack([(codes == o).sum(1) for o in range(4)], 1); agree = cnt.max(1) >= 2
    xs["agree_gate"] = np.where(agree, xs["plurality"], xs["best_single"])
    p3 = AGG["r3p_specialist"]().fit(cal, S).predict(te); xs["r3p_specialist"] = correct_of(te, p3, S, c.acc).astype(float)
    M = {k: macro(v, W, te.g, te.G) for k, v in xs.items()}
    ci = lambda d: [round(float(d[0]), 4), round(float(np.percentile(d[1:], 2.5)), 4), round(float(np.percentile(d[1:], 97.5)), 4)]
    out[bench] = {"S": [POOL[i] for i in S], "acc_macro": {k: round(float(M[k][0]), 4) for k in M}, "vs_plurality": {k: ci(M[k] - M["plurality"]) for k in M if k != "plurality"}}
    print(bench, out[bench]["acc_macro"]); print(out[bench]["vs_plurality"])
(ROOT / "experiments/e28_baselines.json").write_text(json.dumps(out, indent=1))
