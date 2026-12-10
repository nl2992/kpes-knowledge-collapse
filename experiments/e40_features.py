"""E40: does specialist competence / minority confidence add to dp for recovery-vs-destruction? CPU, development data, leave-language-out.
Writes experiments/e40_features.json."""
import json, sys
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GroupKFold
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(Path(__file__).parent))
import e31_diagnose as e31
df, _ = e31.load_all(); z = np.load(ROOT / "experiments/e31_pairs.npz", allow_pickle=True); c = {str(n): z["pairs"][:, k] for k, n in enumerate(z["names"])}
d = df.iloc[c["i"].astype(int)]; grp = d.language.values; cl = d.cluster.values
rec = c["ok1"] > c["ok0"]; sc = rec | (c["ok0"] > c["ok1"]); ov = c["dp"] > 0
g = np.stack([c[f"gacc{j}"] for j in range(3)], 1)
pm0 = np.stack([c[f"pm0_{j}"] for j in range(3)], 1); pm1 = np.stack([c[f"pm1_{j}"] for j in range(3)], 1)
ent = np.stack([c[f"ent{j}"] for j in range(3)], 1); mar = np.stack([c[f"marg{j}"] for j in range(3)], 1)
F = {"dp": c["dp"], "p0": c["p0"], "p1": c["p1"], "support": c["sup1"] - c["sup0"],
     "challenger_member_competence": (pm1 * g).sum(1) / np.clip(pm1.sum(1), 1e-9, None), "plurality_member_competence": (pm0 * g).sum(1) / np.clip(pm0.sum(1), 1e-9, None),
     "minority_conf_max": pm1.max(1), "plurality_conf_max": pm0.max(1), "mean_entropy": ent.mean(1), "mean_margin": mar.mean(1), "known0": c["gacc0"] * 0 + 0}
F["competence_gap"] = F["challenger_member_competence"] - F["plurality_member_competence"]; F["conf_gap"] = F["minority_conf_max"] - F["plurality_conf_max"]; del F["known0"]
def oof(X):
    p = np.full(len(rec), np.nan)
    for tr, te in GroupKFold(5).split(X, rec, grp):
        tr = tr[sc[tr]]; p[te] = LogisticRegression(max_iter=2000).fit(X[tr], rec[tr]).predict_proba(X[te])[:, 1]
    return p
rng = np.random.default_rng(2); si = np.where(sc)[0]; u = np.unique(cl[si]); ix = {k: si[cl[si] == k] for k in u}
base = oof(F["dp"][:, None]); out = {"auc_dp": float(roc_auc_score(rec[sc], base[sc]))}
sets = {"single:" + k: ["dp", k] for k in F if k != "dp"}; sets["dp+competence_gap+conf_gap"] = ["dp", "competence_gap", "conf_gap"]; sets["all"] = list(F)
for nm, cols in sets.items():
    p = oof(np.column_stack([F[k] for k in cols])); b = []
    for _ in range(500):
        s = np.concatenate([ix[k] for k in rng.choice(u, len(u))]); b.append(roc_auc_score(rec[s], p[s]) - roc_auc_score(rec[s], base[s]))
    out[nm] = {"auc": float(roc_auc_score(rec[sc], p[sc])), "delta": float(roc_auc_score(rec[sc], p[sc]) - out["auc_dp"]), "ci95": [float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))]}
# alone: competence gap and minority confidence AUROC
out["alone"] = {k: float(roc_auc_score(rec[sc], F[k][sc])) for k in F}
out["alone_overridden"] = {k: float(roc_auc_score(rec[sc & ov], F[k][sc & ov])) for k in F}
(ROOT / "experiments/e40_features.json").write_text(json.dumps(out, indent=1))
for k, v in out.items(): print(k, v if not isinstance(v, dict) else {a: (round(b, 3) if isinstance(b, float) else b) for a, b in v.items()})
