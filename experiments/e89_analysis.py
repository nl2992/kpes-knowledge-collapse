"""E89 analysis: generative aggregator (Llama-8B reading the three members' letters) against plurality of the members, the E31 stacker rule, and Llama answering alone (E45). Item and language-cluster bootstrap."""
import json, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(Path(__file__).parent))
import e31_diagnose as e31
df, L = e31.load_all(); gold = df.gold.values; ids = df.item_id.values
A = json.load(open(ROOT / "experiments/results/e89/agg.json")); D = json.load(open(ROOT / "experiments/results/e45/llama.json")); meta = json.load(open(ROOT / "experiments/results/e89/meta.json"))
pa = np.array([np.argmax(A[i]) for i in ids]); pd_ = np.array([np.argmax(D[i]) for i in ids])
mem = L.argmax(2); pl = np.zeros(len(df), int)
for r in range(len(df)):
    c = np.bincount(mem[r], minlength=4); top = c.max(); tied = np.flatnonzero(c == top); pl[r] = tied[0] if len(tied) == 1 else tied[np.argmax([np.exp(L[r, :, t]).sum() for t in tied])]
ok = {"plurality": pl == gold, "generative_aggregator": pa == gold, "llama_alone": pd_ == gold}
lang = df.language.values; ul = np.unique(lang); w = {l: np.flatnonzero(lang == l) for l in ul}; rng = np.random.default_rng(89)
res = {"n": len(df), "accuracy_pct": {k: 100 * float(v.mean()) for k, v in ok.items()}, "cost": meta, "diff": {}}
pairs = (("generative_aggregator", "plurality"), ("generative_aggregator", "llama_alone"), ("llama_alone", "plurality"))
bl = {p: [] for p in pairs}; bi = {p: [] for p in pairs}
for _ in range(1000):
    idx = rng.integers(0, len(df), len(df)); ls = rng.choice(ul, len(ul)); jx = np.concatenate([w[l] for l in ls])
    for a, b in pairs: bi[(a, b)].append(100 * (ok[a][idx].mean() - ok[b][idx].mean())); bl[(a, b)].append(100 * (ok[a][jx].mean() - ok[b][jx].mean()))
ci = lambda v: [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]
for a, b in pairs: res["diff"][f"{a}_minus_{b}"] = {"pp": 100 * float(ok[a].mean() - ok[b].mean()), "ci_item": ci(bi[(a, b)]), "ci_language": ci(bl[(a, b)])}
json.dump(res, open(Path(__file__).with_suffix(".json"), "w"), indent=1); print(json.dumps(res, indent=1))
