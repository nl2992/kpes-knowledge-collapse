"""E95 pilot gate: order-crossed calibrated fusion against the strongest model asked over the same number of option orders (matched passes),
on INCLUDE development items with whole languages held out (5 folds) for temperatures and weights. Writes experiments/e95_pilot_analysis.json.
GO only if the gain is at least +0.6 points and the one-sided 90% lower bound is above 0 (K = 2 or 3)."""
import itertools, json, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(Path(__file__).parent))
import e31_diagnose as e31
from e94_fusion_scout import fit, lsm, temp

ORDER0 = {"gemma": "experiments/results/e57/dev.json", "qwen": "experiments/results/e53/dev.json", "llama": "experiments/results/e45/llama.json"}


def main():
    df, _ = e31.load_all(); ids = [str(i) for i in df.item_id]; y = df.gold.values; lang = df.language.values; ul = np.unique(lang)
    Z = {}
    for m, p in ORDER0.items():
        base = json.load(open(ROOT / p)); extra = json.load(open(ROOT / f"experiments/results/e95/{m}.json"))
        Z[m] = np.stack([np.array([base[i] for i in ids]), np.array([extra[i][0] for i in ids]), np.array([extra[i][1] for i in ids])], 1)   # (n, 3 orders, 4)
    fold = {l: i % 5 for i, l in enumerate(np.random.default_rng(95).permutation(ul))}; of = np.array([fold[l] for l in lang])
    trios = {2: ["gemma", "qwen"], 3: ["gemma", "qwen", "llama"]}
    ok = {f"{n}_k{K}": np.zeros(len(y)) for K in (2, 3) for n in ("crossed", "same_order", "self")}; single = np.zeros(len(y))
    for k in range(5):
        tr, te = of != k, of == k
        T = {m: temp(Z[m][tr].reshape(-1, 4), np.repeat(y[tr], 3)) for m in Z}; P = {m: lsm(Z[m] / T[m]) for m in Z}
        single[te] = np.mean([P["gemma"][te, o].argmax(1) == y[te] for o in range(3)], 0)
        for K, ms in trios.items():
            w = fit(np.concatenate([np.stack([P[m][tr, o] for m in ms], 1) for o in range(3)]), np.tile(y[tr], 3))
            hit = lambda orders: (sum(w[j] * P[m][te, orders[j]] for j, m in enumerate(ms))).argmax(1) == y[te]
            ok[f"crossed_k{K}"][te] = np.mean([hit(o) for o in itertools.permutations(range(3), K)], 0)
            ok[f"same_order_k{K}"][te] = np.mean([hit((o,) * K) for o in range(3)], 0)
            ok[f"self_k{K}"][te] = np.mean([sum(P["gemma"][te, o] for o in c).argmax(1) == y[te] for c in itertools.combinations(range(3), K)], 0)
    cl = (df.language.astype(str) + "|" + df.subject.astype(str)).values; u, inv = np.unique(cl, return_inverse=True)
    by_lang = {l: np.unique(inv[lang == l]) for l in ul}; idx = [np.flatnonzero(inv == i) for i in range(len(u))]; rng = np.random.default_rng(95)
    boot = [np.concatenate([idx[c] for l in ul for c in rng.choice(by_lang[l], len(by_lang[l]))]) for _ in range(10000)]
    out = {"n": len(y), "accuracy_pct": {**{k: float(100 * v.mean()) for k, v in ok.items()}, "gemma_single": float(100 * single.mean())}}
    for K in (2, 3):
        for other in (f"self_k{K}", f"same_order_k{K}"):
            d = 100 * (ok[f"crossed_k{K}"] - ok[other]); v = [d[b].mean() for b in boot]
            out[f"crossed_k{K}_minus_{other}"] = {"pp": float(d.mean()), "lower90_one_sided": float(np.percentile(v, 10)), "ci95": [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]}
        g = out[f"crossed_k{K}_minus_self_k{K}"]; out[f"go_k{K}"] = bool(g["pp"] >= 0.6 and g["lower90_one_sided"] > 0)
    json.dump(out, open(ROOT / "experiments/e95_pilot_analysis.json", "w"), indent=1); print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
