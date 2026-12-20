"""E72 (cached version): incremental information sets for the recovery-versus-destruction gate (reports/upgrade_v4/e72_protocol.md, frozen before running)."""
import json
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

HERE = Path(__file__).resolve().parent
z = np.load(HERE / "e31_pairs.npz", allow_pickle=True)
N = [str(n) for n in z["names"]]; P = z["pairs"]
col = lambda n: P[:, N.index(n)]
g = col("ok1") - col("ok0"); dp = col("dp"); item = col("i").astype(int); fold = col("fold").astype(int)
NITEMS = 8900
SETS = {"I0": ["p0", "p1"], "I1": ["p0", "p1", "sup0", "sup1"],
        "I2": ["p0", "p1", "sup0", "sup1", "pm0_0", "pm0_1", "pm0_2", "pm1_0", "pm1_1", "pm1_2"]}
SETS["I3"] = SETS["I2"] + ["ent0", "ent1", "ent2", "marg0", "marg1", "marg2"]
SETS["I4"] = SETS["I3"] + ["gacc0", "gacc1", "gacc2"]
X = {k: np.column_stack([col(c) for c in v]) for k, v in SETS.items()}
single = g != 0
rate = float((dp > 0).sum()) / len(dp)
rng = np.random.default_rng(72)

score = {}
for k in SETS:
    s = np.zeros(len(g))
    for f in np.unique(fold):
        tr, te = single & (fold != f), fold == f
        m = make_pipeline(StandardScaler(), LogisticRegression(C=0.5, max_iter=3000)).fit(X[k][tr], (g[tr] > 0).astype(int))
        s[te] = m.decision_function(X[k][te])
    score[k] = s
score["stacker"] = dp

def net(s, idx):   # override the top 'rate' share of all pairs by score, return net gain as percent of items
    n = len(idx); top = idx[np.argsort(-s[idx])[: int(round(rate * n))]]
    return g[top].sum()

items = np.unique(item); where = {i: np.flatnonzero(item == i) for i in items}
res = {"override_rate": rate, "n_pairs": int(len(g)), "oracle_gain_pct_of_items": 100 * float((g > 0).sum()) / NITEMS}
B = 1000
boots = {k: [] for k in score}; diffs = {k: [] for k in score}; aucs = {k: [] for k in score}; aucs_ov = {k: [] for k in score}
for _ in range(B):
    idx = np.concatenate([where[i] for i in rng.choice(items, len(items))])
    for k, s in score.items():
        boots[k].append(100 * net(s, idx) / NITEMS)
        for store, mask in ((aucs, single), (aucs_ov, single & (dp > 0))):
            mm = idx[mask[idx]]; y = (g[mm] > 0).astype(int)
            if len(set(y)) == 2: store[k].append(roc_auc_score(y, s[mm]))
    for k in score:
        diffs[k].append(boots[k][-1] - boots["stacker"][-1])
ci = lambda v: [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]
allidx = np.arange(len(g))
for k, s in score.items():
    gain = 100 * net(s, allidx) / NITEMS
    res[k] = {"auroc_single_correct": float(roc_auc_score((g[single] > 0).astype(int), s[single])), "auroc_ci": ci(aucs[k]),
              "auroc_overridden": float(roc_auc_score((g[single & (dp > 0)] > 0).astype(int), s[single & (dp > 0)])), "auroc_overridden_ci": ci(aucs_ov[k]),
              "net_gain_pct_items": float(gain), "net_gain_ci": ci(boots[k]), "gain_minus_stacker": float(gain - 100 * net(dp, allidx) / NITEMS),
              "gain_minus_stacker_ci": ci(diffs[k]), "headroom_captured": float(gain / res["oracle_gain_pct_of_items"])}
json.dump(res, open(HERE / "e72_information_sets.json", "w"), indent=1)
for k in score:
    r = res[k]; print(k, {a: (round(b, 3) if isinstance(b, float) else [round(x, 3) for x in b]) for a, b in r.items()})
print(res["oracle_gain_pct_of_items"], rate)
