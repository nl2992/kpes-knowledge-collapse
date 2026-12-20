"""E31b: AUROC on the decision-relevant population of the E31 identification analysis (post hoc, cached pairs, no model calls).

Broad population: pairs where exactly one of plurality and the challenger is right (recovery vs destruction).
Decision-relevant population: the same pairs restricted to those the deployed stacker actually overrides (dp > 0).
Intervals: percentile bootstrap over items (2000 draws, seed 20261221). Writes experiments/e31b_decision_auroc.json."""
import json
from pathlib import Path

import numpy as np
from sklearn.metrics import roc_auc_score

HERE = Path(__file__).resolve().parent
z = np.load(HERE / "e31_pairs.npz", allow_pickle=True)
N = [str(n) for n in z["names"]]
P = z["pairs"]
col = lambda n: P[:, N.index(n)]
ok0, ok1, dp, item = col("ok0"), col("ok1"), col("dp"), col("i").astype(int)
g = ok1 - ok0                                   # +1 recovery, -1 destruction, 0 otherwise
rng = np.random.default_rng(20261221)


def auc(mask, score):
    y = (g[mask] > 0).astype(int)
    return float(roc_auc_score(y, score[mask])) if len(set(y)) == 2 else float("nan")


def boot(mask, score, B=2000):
    items = np.unique(item[mask]); idx = {i: np.flatnonzero((item == i) & mask) for i in items}
    out = []
    for _ in range(B):
        pick = rng.choice(items, len(items))
        ii = np.concatenate([idx[i] for i in pick])
        y = (g[ii] > 0).astype(int)
        if len(set(y)) == 2:
            out.append(roc_auc_score(y, score[ii]))
    return [float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))]


res = {}
for pop, mask in {"single_correct_pairs": g != 0, "overridden_pairs": (g != 0) & (dp > 0)}.items():
    res[pop] = {"n": int(mask.sum()), "recoveries": int((g[mask] > 0).sum()), "destructions": int((g[mask] < 0).sum())}
    for name, s in {"stacker_dp": dp, "gate_logistic": col("sc_lr"), "gate_boosted": col("sc_gb")}.items():
        res[pop][name] = {"auroc": auc(mask, s), "ci95": boot(mask, s)}
json.dump(res, open(HERE / "e31b_decision_auroc.json", "w"), indent=1)
print(json.dumps(res, indent=1))
