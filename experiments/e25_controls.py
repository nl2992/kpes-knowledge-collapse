"""E25 matched-cost control on the 640 E14 items (E14-S logits, CPU): same-model self-ensemble (3 presentations of one model) vs 3-model plurality (3 calls).
Presentations: rotation r in 0..3, prompt f in 0..2; votes mapped back to original options. Paired template-cluster bootstrap 2,000 reps seed 20261212. Retrospective."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(Path(__file__).parent))
from e14_presentations import load_rows, render  # noqa: E402
POOL = ["Qwen2.5-1.5B-Instruct", "Qwen2.5-3B-Instruct", "Qwen3-1.7B", "Phi-4-mini-instruct", "SmolLM3-3B"]
s = pd.read_csv(ROOT / "experiments/blend/e14_sample.csv"); rows = load_rows(s.mcqid); n = len(s)
gold = np.array(["ABCD".index(a) for a in s.answer_idx])
P = np.zeros((5, n, 4, 3), dtype=int)
for mi, m in enumerate(POOL):
    L = json.load(open(ROOT / "data/raw/blend/e14_natural" / m / "presentations.json"))
    for qi, q in enumerate(s.mcqid):
        for r in range(4):
            for f in range(3):
                P[mi, qi, r, f] = render(rows.loc[q], r, f)[2][int(np.argmax(L[f"{q}|{r}|{f}"]))]
def vote(cols):                      # cols: list of (n,) original-option predictions; ties -> first
    sc = np.zeros((n, 4))
    for j, c in enumerate(cols):
        sc[np.arange(n), c] += 1 + 1e-3 * (len(cols) - j)
    return sc.argmax(1)
acc0 = [(P[m, :, 0, 0] == gold).mean() for m in range(5)]; best = int(np.argmax(acc0))
x = {"best_single_P0": (P[best, :, 0, 0] == gold).astype(float)}
topk = [1, 2, 4]; order = sorted(topk, key=lambda m: -acc0[m])
x["3model_plurality_P0"] = (vote([P[m, :, 0, 0] for m in order]) == gold).astype(float)
for m in range(5):
    x[f"self_{POOL[m]}_3prompts"] = (vote([P[m, :, 0, f] for f in range(3)]) == gold).astype(float)
    x[f"self_{POOL[m]}_3rotations"] = (vote([P[m, :, r, 0] for r in range(3)]) == gold).astype(float)
ut, ti = np.unique(s.template, return_inverse=True); rng = np.random.default_rng(20261212)
W = np.vstack([np.ones(len(ut)), rng.poisson(1.0, (2000, len(ut)))])[:, ti]; cu, cg = np.unique(s.country, return_inverse=True); H = np.eye(len(cu))[cg]
mac = lambda v: ((W * v) @ H / np.maximum(W @ H, 1e-9)).mean(1)
ref = mac(x["3model_plurality_P0"]); out = {"best_single_model": POOL[best], "acc_macro": {k: float(mac(v)[0]) for k, v in x.items()}}
out["vs_3model_plurality"] = {k: [float(d[0]), float(np.percentile(d[1:], 2.5)), float(np.percentile(d[1:], 97.5))] for k, v in x.items() if k.startswith("self_") or k == "best_single_P0" for d in [mac(v) - ref]}
(ROOT / "experiments/e25_controls.json").write_text(json.dumps(out, indent=1))
print(out["best_single_model"], {k: round(v, 4) for k, v in out["acc_macro"].items()})
for k, v in out["vs_3model_plurality"].items(): print(f"{k:42s} {v[0]:+.4f} [{v[1]:+.4f},{v[2]:+.4f}]")
