"""E78 (ARIS round 5, item 2): incremental value of the stage shares with the protocol capability set only (no base_cal_acc), question-disjoint LRB training for the LRB holdouts,
and shuffled shares generated inside each partition. Reads experiments/e74_action_table.json. Writes experiments/e78_disjoint_policy_eval.json."""
import json
from pathlib import Path
import numpy as np
from sklearn.ensemble import GradientBoostingRegressor

HERE = Path(__file__).resolve().parent
rows = json.load(open(HERE / "e74_action_table.json"))["rows"]; A = ["expand", "cov", "agg", "joint"]; BN = ["helm_mmlu", "lrb_small", "lrb_flagship", "culturalbench"]
n = len(rows); rng = np.random.default_rng(78)
T = np.array([[r["test"][a] for a in A] for r in rows]); base = np.array([r["test"]["base"] for r in rows]); G = T - base[:, None]; oracle = T.max(1)
SH = np.array([r["shares"] for r in rows]); bench = np.array([r["bench"] for r in rows]); seed = np.array([r["seed"] for r in rows])
FC = ["mean_pool_acc", "max_pool_acc", "mean_sel_acc", "spread_sel_acc", "dep", "k", "n_init", "n_pool"]
XC = np.array([[r["feats"][f] for f in FC] for r in rows]); cl = np.array([f"{r['bench']}|{r['k']}|{r['seed']}" for r in rows])
gb = lambda: GradientBoostingRegressor(n_estimators=150, max_depth=2, learning_rate=0.05, subsample=0.8, random_state=0)


def fit_pred(Ftr, Fte, tr, te):
    P = np.column_stack([gb().fit(Ftr, G[tr, j]).predict(Fte) for j in range(4)]); return T[te, P.argmax(1)]


def local_shuffle(idx, r2):
    Sh = SH[idx].copy(); b = bench[idx]
    for x in BN:
        ii = np.flatnonzero(b == x); Sh[ii] = Sh[r2.permutation(ii)]
    return Sh


settings = {}
for b in BN:
    drop = {"lrb_small": "lrb_flagship", "lrb_flagship": "lrb_small"}.get(b)
    settings[f"hold_out_{b}" + ("_without_other_lrb_pool" if drop else "")] = (np.flatnonzero((bench != b) & (bench != drop)), np.flatnonzero(bench == b))
settings["seeds_0_14_to_20_24"] = (np.flatnonzero(seed < 20), np.flatnonzero(seed >= 20))
out = {}
for nm, (tr, te) in settings.items():
    u = {"C": fit_pred(XC[tr], XC[te], tr, te), "C+D": fit_pred(np.column_stack([XC[tr], SH[tr]]), np.column_stack([XC[te], SH[te]]), tr, te)}
    sh = []
    for s in range(5):
        r2 = np.random.default_rng(200 + s); sh.append(fit_pred(np.column_stack([XC[tr], local_shuffle(tr, r2)]), np.column_stack([XC[te], local_shuffle(te, r2)]), tr, te))
    u["C+D shuffled inside partitions"] = np.mean(sh, 0)
    r = {k: oracle[te] - v for k, v in u.items()}; cll = cl[te]; uc = np.unique(cll); pos = {x: np.flatnonzero(cll == x) for x in uc}
    def bf(fn, B=1000):
        v = []
        for _ in range(B):
            s_ = np.concatenate([pos[x] for x in rng.choice(uc, len(uc))]); v.append(fn(s_))
        return [float(fn(np.arange(len(te)))), [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]]
    out[nm] = {"n_train": int(len(tr)), "n_test": int(len(te)), "mean_regret": {k: float(v.mean()) for k, v in r.items()},
               "regret_reduction_CD_vs_C": bf(lambda s_: 1 - r["C+D"][s_].mean() / r["C"][s_].mean()),
               "regret_reduction_CD_vs_shuffled": bf(lambda s_: 1 - r["C+D"][s_].mean() / r["C+D shuffled inside partitions"][s_].mean())}
json.dump(out, open(HERE / "e78_disjoint_policy_eval.json", "w"), indent=1)
for k, v in out.items(): print(k, v["n_train"], v["n_test"], {a: round(b, 4) for a, b in v["mean_regret"].items()}, [round(x, 3) if not isinstance(x, list) else [round(y, 3) for y in x] for x in v["regret_reduction_CD_vs_C"]])
