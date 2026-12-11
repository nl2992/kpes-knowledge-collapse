"""E51 small-first cascade baseline (EXPLORATORY; cached E48/E49 scores, frozen T). Escalate to the full pool when the small side is unsure.
Variants: SF-Qwen (Qwen2.5-3B alone first, 3B params) and SF-3small (3-small prob-avg first, 9.8B). Escalation rate r is a grid, not tuned on accuracy.
Cost = params/item: SF-Qwen 3+14.8r (escalation queries the other 3 models); SF-3small 9.8+8r; anchor-first cascade (frozen) 8+9.8q."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import e48_score as S48, e49_score as S49
ROOT = S48.ROOT; cfg = json.load(open(ROOT / "experiments/e47_frozen_config.json")); T = np.array(cfg["temperatures_dev_fit"]); tau = cfg["tau_conf_quantile_0.5_of_dev"]
order = ["Qwen2.5-3B-Instruct", "Phi-4-mini-instruct", "SmolLM3-3B", "Llama-3.1-8B-Instruct-bnb-4bit"]
def lsm(z): z = z - z.max(-1, keepdims=True); return z - np.log(np.exp(z).sum(-1, keepdims=True))
def run(S, res):
    df = S.build_df(); D = {m: json.load(open(ROOT / f"experiments/results/{res}/{m}.json")) for m in order}; L = np.stack([np.array([D[m][i] for i in df.item_id]) for m in order], 1)
    y = np.array([int(a) if not isinstance(a, str) else "ABCD".index(a) for a in df.answer]); n = len(y); lp = np.stack([lsm(L[:, m] / T[m]) for m in range(4)], 1); pr = np.exp(lp)
    full = lp.sum(1).argmax(1); anchor = L[:, 3].argmax(1); q = pr[:, 3].max(1) < tau; ok = lambda p: (p == y).astype(float); oa = ok(anchor)
    cl = df.cluster.values; u, inv = np.unique(cl, return_inverse=True); k = len(u); W = np.random.default_rng(5).multinomial(k, np.ones(k) / k, size=2000).astype(float); cnt = np.bincount(inv, minlength=k).astype(float)
    def ci(v): r = (W @ np.bincount(inv, weights=v, minlength=k)) / (W @ cnt); return [100 * float(np.percentile(r, 2.5)), 100 * float(np.percentile(r, 97.5))]
    ref = ok(np.where(q, full, anchor)); out = {"anchor_acc": 100 * oa.mean(), "full_acc": 100 * ok(full).mean(), "anchor_first_cascade": dict(acc=100 * ref.mean(), cost=8 + 9.8 * q.mean(), query_rate=float(q.mean()))}
    sm = {"SF-Qwen": (pr[:, 0].max(1), 3.0, pr[:, 0].argmax(1)), "SF-3small": (pr[:, :3].mean(1).max(1), 9.8, pr[:, :3].mean(1).argmax(1))}
    for nm, (conf, c0, first) in sm.items():
        for r in (0.25, 0.5, 0.75, 1.0):
            esc = conf <= np.quantile(conf, r) if r < 1 else np.ones(n, bool); p = np.where(esc, full, first); v = ok(p)
            out[f"{nm}@r={r}"] = dict(acc=100 * float(v.mean()), cost=c0 + (17.8 - c0) * r, vs_anchor_first_cascade_pp=100 * float((v - ref).mean()), ci=ci(v - ref))
    return out
res = {"E48": run(S48, "e48"), "E49": run(S49, "e49")}; (ROOT / "experiments/e51_small_first.json").write_text(json.dumps(res, indent=1))
for ds, r in res.items():
    print(ds, "anchor %.2f full %.2f anchor-first %s" % (r["anchor_acc"], r["full_acc"], {k: round(v, 2) for k, v in r["anchor_first_cascade"].items()}))
    for k, v in r.items():
        if k.startswith("SF"): print(" ", k, round(v["acc"], 2), "cost", round(v["cost"], 1), "vs AFC %+.2f" % v["vs_anchor_first_cascade_pp"], [round(x, 2) for x in v["ci"]])
