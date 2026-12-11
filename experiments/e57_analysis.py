"""E57 analysis (Gemma-2-9B anchor), exactly as reports/upgrade_v3/confirmation_protocol_e57.md. Run ONCE after e48 and e49 are scored by Mistral-7B. Writes experiments/e57_analysis.json."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import e48_score as S48, e49_score as S49
ROOT = S48.ROOT; cfg = json.load(open(ROOT / "experiments/e57_frozen_config.json")); T = np.array(cfg["temperatures_dev_fit"]); tau = cfg["tau_conf_quantile_0.5_of_dev"]
def lsm(z): z = z - z.max(-1, keepdims=True); return z - np.log(np.exp(z).sum(-1, keepdims=True))
SM = ["Qwen2.5-3B-Instruct", "Phi-4-mini-instruct", "SmolLM3-3B"]
def run(S, res, split, primary_rule):
    df = S.build_df(); D = {m: json.load(open(ROOT / f"experiments/results/{res}/{m}.json")) for m in SM}; A = json.load(open(ROOT / f"experiments/results/e57/{split}.json"))
    L = np.stack([np.array([D[m][i] for i in df.item_id]) for m in SM] + [np.array([A[i] for i in df.item_id])], 1)
    y = np.array([int(a) if not isinstance(a, str) else "ABCD".index(a) for a in df.answer]); n = len(y)
    lp = np.stack([lsm(L[:, m] / T[m]) for m in range(4)], 1); conf = np.exp(lp[:, 3]).max(1); q = conf < tau
    anchor = L[:, 3].argmax(1); full = lp.sum(1).argmax(1); casc = np.where(q, full, anchor); pa3 = lp[:, :3].sum(1).argmax(1)
    rnd = np.where(np.random.default_rng(47).random(n) < q.mean(), full, anchor)
    ok = {k: (v == y).astype(float) for k, v in dict(anchor=anchor, full=full, cascade=casc, probavg3=pa3, random_cascade=rnd).items()}
    cl = df.cluster.values; u, inv = np.unique(cl, return_inverse=True); k = len(u); W = np.random.default_rng(5).multinomial(k, np.ones(k) / k, size=2000).astype(float); cnt = np.bincount(inv, minlength=k).astype(float)
    def con(a, b):
        v = ok[a] - ok[b]; r = (W @ np.bincount(inv, weights=v, minlength=k)) / (W @ cnt); return {"mean_pp": 100 * float(v.mean()), "ci": [100 * float(np.percentile(r, 2.5)), 100 * float(np.percentile(r, 97.5))]}
    out = {"n": n, "clusters": int(k), "query_rate": float(q.mean()), "params_B_per_item": float(9.2 + q.mean() * 9.8), "acc_pct": {a: 100 * float(v.mean()) for a, v in ok.items()},
           "P_cascade_minus_anchor": con("cascade", "anchor"), "cascade_minus_random_cascade": con("cascade", "random_cascade"), "cascade_minus_full_pool": con("cascade", "full"), "cascade_minus_probavg3": con("cascade", "probavg3")}
    p = out["P_cascade_minus_anchor"]
    out["label"] = ("success" if (p["ci"][0] > 0 and p["mean_pp"] >= 1.0) else "not_met") if primary_rule == "e48" else ("success" if (p["ci"][0] > 0 and p["mean_pp"] >= 1.0) else ("directionally_consistent" if p["mean_pp"] > 0 else "inconclusive_or_negative"))
    return out
res = {"P1_e48_items": run(S48, "e48", "e48", "e48"), "P2_e49_items": run(S49, "e49", "e49", "e49")}
(ROOT / "experiments/e57_analysis.json").write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))
