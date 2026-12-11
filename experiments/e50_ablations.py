"""E50 ablations (EXPLORATORY, post-confirmation, no new model runs; uses the cached E48/E49 scores and the frozen T/tau).
Nothing here is tuned or selected on these data; results are descriptive and must not replace the frozen E48/E49 primaries.
Cluster-bootstrap CIs (95%, 2,000 draws) via cluster-count weights."""
import json, sys, itertools
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import e48_score as S48, e49_score as S49
ROOT = S48.ROOT; cfg = json.load(open(ROOT / "experiments/e47_frozen_config.json"))
order = ["Qwen2.5-3B-Instruct", "Phi-4-mini-instruct", "SmolLM3-3B", "Llama-3.1-8B-Instruct-bnb-4bit"]; SM = ["Qwen2.5-3B", "Phi-4-mini", "SmolLM3-3B"]; PAR = [3.0, 3.8, 3.0]
T = np.array(cfg["temperatures_dev_fit"]); tau = cfg["tau_conf_quantile_0.5_of_dev"]
def lsm(z): z = z - z.max(-1, keepdims=True); return z - np.log(np.exp(z).sum(-1, keepdims=True))
def run(tag, S, res):
    df = S.build_df(); D = {m: json.load(open(ROOT / f"experiments/results/{res}/{m}.json")) for m in order}; L = np.stack([np.array([D[m][i] for i in df.item_id]) for m in order], 1)
    y = np.array([int(a) if not isinstance(a, str) else "ABCD".index(a) for a in df.answer]); n = len(y)
    lp = np.stack([lsm(L[:, m] / T[m]) for m in range(4)], 1); pr = np.exp(lp); a = pr[:, 3]; conf = a.max(1); s = np.sort(a, 1); margin = s[:, -1] - s[:, -2]; ent = -(a * np.log(a + 1e-12)).sum(1)
    anchor = L[:, 3].argmax(1); full = lp.sum(1).argmax(1)
    cl = df.cluster.values; u, inv = np.unique(cl, return_inverse=True); k = len(u); rng = np.random.default_rng(5); W = rng.multinomial(k, np.ones(k) / k, size=2000).astype(float)
    cnt = np.bincount(inv, minlength=k).astype(float)
    def cl_stat(v): s_ = np.bincount(inv, weights=v, minlength=k); return (W @ s_) / (W @ cnt)  # weighted mean per draw
    def diffci(v):  # v = per-item paired difference
        r = cl_stat(v); return dict(mean_pp=100 * float(v.mean()), ci=[100 * float(np.percentile(r, 2.5)), 100 * float(np.percentile(r, 97.5))])
    okf = lambda p: (p == y).astype(float); oa = okf(anchor)
    out = {"n": n, "clusters": int(k), "anchor_acc": 100 * float(oa.mean()), "full_acc": 100 * float(okf(full).mean())}
    # 1. gating signal x query rate
    sig = {"maxprob(frozen)": -conf, "margin": -margin, "entropy": ent}; g = {}
    for rate in (0.25, 0.43, 0.54, 0.75):
        row = {}
        for nm, sc in sig.items():
            qm = sc >= np.quantile(sc, 1 - rate); pc = np.where(qm, full, anchor); row[nm] = dict(acc=100 * float(okf(pc).mean()), vs_anchor=diffci(okf(pc) - oa))
        rnd = np.mean([okf(np.where(np.random.default_rng(100 + r).random(n) < rate, full, anchor)) for r in range(20)], 0); row["random(20 seeds avg)"] = dict(acc=100 * float(rnd.mean()), vs_anchor=diffci(rnd - oa))
        orc = np.where(oa == 0, full, anchor); qm = oa == 0; row["oracle(query iff anchor wrong; ignores rate)"] = dict(acc=100 * float(okf(orc).mean()), query_rate=float(qm.mean()))
        for nm in sig: row[nm]["vs_random"] = diffci(okf(np.where(sig[nm] >= np.quantile(sig[nm], 1 - rate), full, anchor)) - rnd)
        g[f"rate={rate}"] = row
    out["gate_signal_x_rate"] = g
    # 2. member ablation at frozen tau
    q = conf < tau; mem = {}
    for r in (1, 2, 3):
        for sub in itertools.combinations(range(3), r):
            sc = lp[:, list(sub) + [3]].sum(1); pc = np.where(q, sc.argmax(1), anchor); cost = (8.0 + q.mean() * sum(PAR[i] for i in sub)) / 17.8 if False else 8.0 + q.mean() * sum(PAR[i] for i in sub)
            mem["+".join(SM[i] for i in sub)] = dict(acc=100 * float(okf(pc).mean()), vs_anchor=diffci(okf(pc) - oa), params_B_per_item=float(cost))
    out["member_subsets_at_frozen_tau"] = mem
    # 3. combiner at frozen tau
    pa = pr.mean(1).argmax(1); w2 = (lp[:, :3].sum(1) + 2 * lp[:, 3]).argmax(1); maxsm = pr[:, :3].mean(1).argmax(1)
    comb = {"logprob_sum(frozen)": full, "prob_average_4": pa, "anchor_weight_2": w2}
    out["combiner_at_frozen_tau"] = {nm: dict(acc=100 * float(okf(np.where(q, c, anchor)).mean()), vs_anchor=diffci(okf(np.where(q, c, anchor)) - oa)) for nm, c in comb.items()}
    # 4. anchor-confidence decile accuracy (why gating can work)
    qs = np.quantile(conf, np.linspace(0, 1, 6)); b = np.clip(np.digitize(conf, qs[1:-1]), 0, 4)
    out["anchor_conf_quintile"] = [dict(q=int(i), anchor_acc=100 * float(oa[b == i].mean()), full_acc=100 * float(okf(full)[b == i].mean()), gain_pp=100 * float((okf(full) - oa)[b == i].mean())) for i in range(5)]
    return out
res = {"E48": run("E48", S48, "e48"), "E49": run("E49", S49, "e49")}
(ROOT / "experiments/e50_ablations.json").write_text(json.dumps(res, indent=1)); print("ok")
