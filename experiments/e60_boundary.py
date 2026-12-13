"""E60 anchor boundary table (descriptive, 0 forward passes; reports/upgrade_v3/e60_boundary.md). Uses cached E48/E49 outputs and the three frozen configs. Run once."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pyarrow.parquet  # noqa: F401
import e48_score as S48, e49_score as S49
ROOT = S48.ROOT; SM = ["Qwen2.5-3B-Instruct", "Phi-4-mini-instruct", "SmolLM3-3B"]
def lsm(z): z = z - z.max(-1, keepdims=True); return z - np.log(np.exp(z).sum(-1, keepdims=True))
def anchor_logits(an, split, df):
    if an == "Llama-3.1-8B": res = {"e48": "e48", "e49": "e49"}[split]; A = json.load(open(ROOT / f"experiments/results/{res}/Llama-3.1-8B-Instruct-bnb-4bit.json"))
    elif an == "Qwen2.5-7B": A = json.load(open(ROOT / f"experiments/results/e53/{split}.json"))
    else: A = json.load(open(ROOT / f"experiments/results/e57/{split}.json"))
    return np.array([A[i] for i in df.item_id])
out = {}
for an, cfgf, par in [("Llama-3.1-8B", "e47", 8.0), ("Qwen2.5-7B", "e53", 7.6), ("Gemma-2-9B", "e57", 9.2)]:
    cfg = json.load(open(ROOT / f"experiments/{cfgf}_frozen_config.json")); T = np.array(cfg["temperatures_dev_fit"]); tau = cfg["tau_conf_quantile_0.5_of_dev"]
    for split, S, res in [("e48", S48, "e48"), ("e49", S49, "e49")]:
        df = S.build_df(); D = {m: json.load(open(ROOT / f"experiments/results/{res}/{m}.json")) for m in SM}
        L = np.stack([np.array([D[m][i] for i in df.item_id]) for m in SM] + [anchor_logits(an, split, df)], 1)
        y = np.array([int(a) if not isinstance(a, str) else "ABCD".index(a) for a in df.answer]); n = len(y)
        lp = np.stack([lsm(L[:, m] / T[m]) for m in range(4)], 1); q = np.exp(lp[:, 3]).max(1) < tau
        anchor = L[:, 3].argmax(1); full = lp.sum(1).argmax(1); casc = np.where(q, full, anchor); pa3 = lp[:, :3].sum(1).argmax(1)
        sm_ok = np.stack([L[:, m].argmax(1) == y for m in range(3)], 1); a_ok = anchor == y; c_ok = casc == y; f_ok = full == y
        qq = q; res_ = (~a_ok & c_ok); des = (a_ok & ~c_ok)
        out[f"{an}|{split}"] = {"n": n, "query_rate": float(q.mean()), "acc": {"anchor": float(a_ok.mean()), "full_pool": float(f_ok.mean()), "cascade": float(c_ok.mean()), "probavg3": float((pa3 == y).mean()), "best_small_member": float(sm_ok.mean(0).max())},
            "anchor_minus_full_pool_pp": float(100 * (a_ok.mean() - f_ok.mean())), "cascade_minus_anchor_pp": float(100 * (c_ok.mean() - a_ok.mean())),
            "rescued_pp": float(100 * res_.mean()), "destroyed_pp": float(100 * des.mean()), "rescued_over_destroyed": float(res_.sum() / max(des.sum(), 1)),
            "anchor_wrong_any_small_right_pp": float(100 * (~a_ok & sm_ok.any(1)).mean()), "anchor_wrong_none_right_pp": float(100 * (~a_ok & ~sm_ok.any(1)).mean()),
            "within_queried": {"anchor_acc": float(a_ok[q].mean()), "cascade_acc": float(c_ok[q].mean()), "rescued_pp_of_queried": float(100 * res_[q].mean()), "destroyed_pp_of_queried": float(100 * des[q].mean())},
            "within_not_queried_anchor_acc": float(a_ok[~q].mean()), "params_B_per_item": float(par + q.mean() * 9.8)}
json.dump(out, open(ROOT / "experiments/e60_boundary.json", "w"), indent=1)
print(f"{'cell':22} n  q%  anchor full casc  c-a  a-full resc destr  qd_anchor qd_casc")
for k, v in out.items(): print(f"{k:22} {v['n']:5d} {100*v['query_rate']:4.1f} {100*v['acc']['anchor']:5.1f} {100*v['acc']['full_pool']:5.1f} {100*v['acc']['cascade']:5.1f} {v['cascade_minus_anchor_pp']:+5.2f} {v['anchor_minus_full_pool_pp']:+5.2f} {v['rescued_pp']:4.2f} {v['destroyed_pp']:4.2f}  {100*v['within_queried']['anchor_acc']:5.1f} {100*v['within_queried']['cascade_acc']:5.1f}")
