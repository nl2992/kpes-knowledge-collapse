"""E43 (cheap, cached logits): ensemble composition selection on the 5-model INCLUDE pool (E24 + E29 samples). Selectors fit on dev only; evaluated on test.
Aggregators: plurality (prob-sum tie-break) and calibrated probability average. Writes experiments/e43_composition.json."""
import itertools, json, sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]
M = ["Qwen2.5-1.5B-Instruct", "Qwen2.5-3B-Instruct", "Qwen3-1.7B", "Phi-4-mini-instruct", "SmolLM3-3B"]
FAM = {"Qwen2.5-1.5B-Instruct": "qwen", "Qwen2.5-3B-Instruct": "qwen", "Qwen3-1.7B": "qwen", "Phi-4-mini-instruct": "phi", "SmolLM3-3B": "smol"}
def load(sample, d, split):
    s = pd.read_parquet(ROOT / ("experiments/blend/include_sample.parquet" if sample == "e24" else "experiments/blend/e29_sample.parquet")); x = s[s.split == split].reset_index(drop=True)
    L = np.stack([np.array([json.load(open(ROOT / d / m / f"{split}.json"))[i] for i in x.item_id]) for m in M], 1)   # (n, models, 4)
    return x, L
def cat(split):
    parts = [load("e24", "data/raw/include", split), load("e29", "data/raw/include_e29", split)]
    x = pd.concat([p[0] for p in parts], ignore_index=True); L = np.concatenate([p[1] for p in parts]); y = np.array([int(a) if not isinstance(a, str) else "ABCD".index(a) for a in x.answer]); return x, L, y
xd, Ld, yd = cat("dev"); xt, Lt, yt = cat("test")
def sm(L, T): z = L / T[None, :, None]; z = z - z.max(-1, keepdims=True); e = np.exp(z); return e / e.sum(-1, keepdims=True)
def fitT(L, y):
    T = []
    for m in range(L.shape[1]):
        best = min(np.arange(0.25, 8.01, 0.25), key=lambda t: -np.log(np.clip(sm(L[:, [m]], np.array([t]))[np.arange(len(y)), 0, y], 1e-9, 1)).mean()); T.append(best)
    return np.array(T)
T = fitT(Ld, yd)
def agg(L, S, kind):
    P = sm(L, T)[:, list(S)]; avg = P.sum(1)
    if kind == "avg": return avg.argmax(1)
    votes = np.zeros(avg.shape); a = P.argmax(2)
    for j in range(a.shape[1]): votes[np.arange(len(a)), a[:, j]] += 1
    return (votes + 1e-3 * avg).argmax(1)
def stats(L, y, S, kind):
    pred = agg(L, S, kind); acc = (pred == y).mean(); P = sm(L, T)[:, list(S)]; cov = (P.argmax(2) == y[:, None]).any(1).mean(); return acc, cov, cov - acc
out = {"n_dev": len(yd), "n_test": len(yt), "T": T.tolist(), "single_dev_acc": [float((sm(Ld, T)[:, m].argmax(1) == yd).mean()) for m in range(5)]}
K = 3; subs = list(itertools.combinations(range(5), K)); res = {}
for kind in ("plurality", "avg"):
    dev = {S: stats(Ld, yd, S, kind) for S in subs}; tst = {S: stats(Lt, yt, S, kind) for S in subs}
    def pick(f): return max(subs, key=lambda S: f(dev[S]))
    sel = {"topk_acc(single)": tuple(np.argsort(out["single_dev_acc"])[::-1][:K]), "greedy_coverage": pick(lambda d: d[1]), "aggregation_aware_acc": pick(lambda d: d[0]),
           "J_alpha0.5": pick(lambda d: 0.5 * d[1] + 0.5 * d[0]), "family_balanced": None}
    fb = []
    for f in ("qwen", "phi", "smol"):
        c = [m for m in range(5) if FAM[M[m]] == f]; fb.append(max(c, key=lambda m: out["single_dev_acc"][m]))
    sel["family_balanced"] = tuple(sorted(fb)); sel["topk_acc(single)"] = tuple(sorted(int(i) for i in sel["topk_acc(single)"]))
    r = {k: {"members": [M[i] for i in S], "test_acc": tst[tuple(S)][0], "test_cov": tst[tuple(S)][1], "test_supp": tst[tuple(S)][2], "dev_acc": dev[tuple(S)][0]} for k, S in sel.items()}
    r["retrospective_best_on_test(NOT a method)"] = max(({"members": [M[i] for i in S], "test_acc": tst[S][0]} for S in subs), key=lambda d: d["test_acc"])
    r["mean_over_all_triples"] = {"test_acc": float(np.mean([tst[S][0] for S in subs])), "test_acc_range": [float(min(tst[S][0] for S in subs)), float(max(tst[S][0] for S in subs))]}
    r["best_single_by_dev_test_acc"] = float((sm(Lt, T)[:, int(np.argmax(out["single_dev_acc"]))].argmax(1) == yt).mean()); res[kind] = r
out["K"] = K; out["results"] = res; (ROOT / "experiments/e43_composition.json").write_text(json.dumps(out, indent=1))
for kind, r in res.items():
    print(kind)
    for k, v in r.items(): print(" ", k, {a: (round(b, 4) if isinstance(b, float) else b) for a, b in v.items()} if isinstance(v, dict) else round(v, 4))
