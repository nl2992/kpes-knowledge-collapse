"""E46 (dev, CPU): availability/suppression decomposition for the 3-small-member pool vs the pool with Llama-8B added (capability regime).
Coverage = some member's argmax is correct; suppression = coverage - accuracy of the aggregator (accuracies from e45_analysis.json, same folds). Writes experiments/e46_regime.json."""
import json, sys
from pathlib import Path
import numpy as np
import pyarrow.parquet  # noqa: F401
sys.path.insert(0, str(Path(__file__).parent))
import e31_diagnose as E31
ROOT = E31.ROOT; df, L3 = E31.load_all(); R = json.load(open(ROOT / "experiments/results/e45/llama.json"))
L4 = np.concatenate([L3, np.array([R[i] for i in df.item_id])[:, None, :]], 1); y = df.gold.to_numpy().astype(int)
A = json.load(open(ROOT / "experiments/e45_analysis.json"))["acc_pct"]; ok = (L4.argmax(2) == y[:, None])
out = {"n": len(y), "member_acc_pct": (100 * ok.mean(0)).round(2).tolist()}
for name, S, plu, avg, r3 in (("3_small", [0, 1, 2], "plurality3", "prob_avg3", "R3p_3"), ("3_small+llama", [0, 1, 2, 3], "plurality4", "prob_avg4", "R3p_4")):
    cov = 100 * ok[:, S].any(1).mean(); out[name] = {"coverage_pct": float(cov), **{k: {"acc_pct": A[k], "suppression_pp": float(cov - A[k]), "suppression_share_of_error_pct": float(100 * (cov - A[k]) / (100 - A[k]))} for k in (plu, avg, r3)}}
out["llama_alone"] = {"acc_pct": A["llama_alone"]}
out["unavailable_pct_of_items"] = {"3_small": float(100 - out["3_small"]["coverage_pct"]), "3_small+llama": float(100 - out["3_small+llama"]["coverage_pct"])}
(ROOT / "experiments/e46_regime.json").write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))
