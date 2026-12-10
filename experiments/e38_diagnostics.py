"""E38: identification diagnostics from the E31 pair table (CPU, development data). Writes experiments/e38_diagnostics.json."""
import json, sys
from pathlib import Path
import numpy as np
from sklearn.metrics import roc_auc_score
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(Path(__file__).parent))
import e31_diagnose as e31
df, _ = e31.load_all(); N = len(df)
z = np.load(ROOT / "experiments/e31_pairs.npz", allow_pickle=True); c = {str(n): z["pairs"][:, k] for k, n in enumerate(z["names"])}
i = c["i"].astype(int); ok0, ok1, dp = c["ok0"], c["ok1"], c["dp"]; ov = dp > 0
rec, des = ok1 > ok0, ok0 > ok1; both = (ok0 == 1) & (ok1 == 1); nei = (ok0 == 0) & (ok1 == 0)
out = {"N_items": N, "items_with_challenger": len(i), "items_no_challenger": N - len(i),
       "partition_pairs": {"only_plurality": int(des.sum()), "only_challenger": int(rec.sum()), "both": int(both.sum()), "neither": int(nei.sum())}}
# candidate-selection failure: neither=plurality and best challenger both wrong (challenger selection can't be judged here)
out["deployed"] = {"overrides": int(ov.sum()), "R": int((ov & rec).sum()), "D": int((ov & des).sum()), "override_when_both_right": int((ov & both).sum()), "override_when_neither": int((ov & nei).sum())}
out["non_override_missed_recoveries"] = int((~ov & rec).sum()); out["non_override_protected_correct"] = int((~ov & des).sum())
# frontier: threshold sweep on dp
fr = []
for q in np.linspace(0, 1, 21):
    t = np.quantile(dp, 1 - q) if q > 0 else np.inf; m = dp > t
    fr.append({"override_frac_of_pairs": float(m.mean()), "R": int((m & rec).sum()), "D": int((m & des).sum()), "net_pp_of_items": float(100 * ((m & rec).sum() - (m & des).sum()) / N)})
out["frontier"] = fr; best = max(fr, key=lambda r: r["net_pp_of_items"]); out["frontier_best_net_pp(retrospective)"] = best
# headroom captured: net R-D at deployed vs oracle headroom
out["headroom_captured_fraction"] = float(((ov & rec).sum() - (ov & des).sum()) / rec.sum())
# subgroup
d = df.iloc[i].reset_index(drop=True); sub = []
for lang, g in d.groupby("language"):
    ix = g.index.values; m = ov[ix]; n_items = int((df.language == lang).sum())
    r_, d_ = int((m & rec[ix]).sum()), int((m & des[ix]).sum()); sc = (rec | des)[ix]
    sub.append({"language": lang, "items": n_items, "R": r_, "D": d_, "net_pp": 100 * (r_ - d_) / n_items, "headroom_pp": 100 * rec[ix].sum() / n_items,
                "auc": float(roc_auc_score(rec[ix][sc], dp[ix][sc])) if sc.sum() > 30 and len(set(rec[ix][sc])) == 2 else None})
out["by_language"] = sorted(sub, key=lambda r: r["net_pp"])
nl = np.array([r["net_pp"] for r in sub]); out["language_net_pp"] = {"min": float(nl.min()), "q25": float(np.percentile(nl, 25)), "median": float(np.median(nl)), "max": float(nl.max()), "n_negative": int((nl < 0).sum()), "n": len(nl)}
# was the strongest member's answer destroyed? (a0 is plurality; compare to best-by-accuracy member via gacc)
gm = np.stack([c["gacc0"], c["gacc1"], c["gacc2"]], 1).mean(0); out["mean_member_group_acc"] = gm.tolist()
# support structure of destructions vs recoveries among overrides
for nm, m in (("recovered", ov & rec), ("destroyed", ov & des)):
    out[f"sup_{nm}"] = {"mean_sup0": float(c["sup0"][m].mean()), "mean_sup1": float(c["sup1"][m].mean()), "mean_dp": float(dp[m].mean())}
(ROOT / "experiments/e38_diagnostics.json").write_text(json.dumps(out, indent=1)); print(json.dumps({k: v for k, v in out.items() if k not in ("by_language", "frontier")}, indent=1))
