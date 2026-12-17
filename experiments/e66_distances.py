"""E66 diagnostic (added after the results): why DBSCAN merged nothing. Cosine distances between model fingerprints
per calibration split and dataset, from the cached embeddings. Writes experiments/e66_distances.json."""
import json, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from kpes.protocol import grouped_split, load_bench  # noqa: E402

out = {}
for name in ("llmrouterbench", "llmrouterbench_flagship"):
    b = load_bench(name)
    Z = np.load(ROOT / f"experiments/results/e66/emb_{name}.npy").astype(np.float64)
    low, mid = [], []
    for seed in range(5):
        cal, _ = grouped_split(b, seed)
        for g in range(b.G):
            F = Z[cal[b.g[cal] == g]].mean(0)
            F /= np.linalg.norm(F, axis=1, keepdims=True)
            d = (1 - F @ F.T)[np.triu_indices(len(F), 1)]
            low.append(d.min())
            mid.append(np.median(d))
    out[name] = {"smallest_pair_distance": float(min(low)), "median_pair_distance": float(np.median(mid))}
(ROOT / "experiments/e66_distances.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
