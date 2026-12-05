"""E17: reproduce the Kim et al. (2025) correlated-errors diagnostic on our pools.
For every model pair: P(same answer | both wrong, both valid). Pair-averaged, with a question-level bootstrap (200 reps, seed 17).
Chance reference for HELM MMLU (4 options): two wrong answers drawn uniformly from the 3 wrong options agree with prob 1/3.
LRB answers are free strings (exact-match codes), so no chance reference is given there. Cached outputs only."""
import json, itertools
from pathlib import Path
import numpy as np
from kpes.protocol import load_bench

HERE = Path(__file__).parent
out = {}
for name in ("helm_mmlu", "llmrouterbench", "llmrouterbench_flagship"):
    b = load_bench(name); M = b.E.shape[1]; inv = b.invalid
    wrong = b.E == 1; valid = b.codes != inv
    both = np.zeros((M, M)); same = np.zeros((M, M))
    pm = wrong & valid
    for i, j in itertools.combinations(range(M), 2):
        m = pm[:, i] & pm[:, j]
        both[i, j] = m.sum(); same[i, j] = (m & (b.codes[:, i] == b.codes[:, j])).sum()
    iu = np.triu_indices(M, 1)
    ok = both[iu] >= 30                    # pairs with enough joint-wrong questions
    rate = same[iu][ok] / both[iu][ok]
    est = float(rate.mean())
    # pooled over pairs weighted by joint-wrong count
    pooled = float(same[iu][ok].sum() / both[iu][ok].sum())
    rng = np.random.default_rng(17); bs = []
    for _ in range(200):
        w = np.bincount(rng.integers(0, b.n, b.n), minlength=b.n).astype(float)
        num = den = 0.0
        for i, j in itertools.combinations(range(M), 2):
            m = (pm[:, i] & pm[:, j]) * w
            d = m.sum()
            if d > 0 and both[i, j] >= 30:
                num += (m * (b.codes[:, i] == b.codes[:, j])).sum(); den += d
        bs.append(num / den)
    out[name] = {"models": M, "pairs_used": int(ok.sum()), "pair_mean": est, "pooled": pooled,
                 "pooled_ci95": [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))],
                 "chance_if_4option_uniform": 1 / 3 if name == "helm_mmlu" else None}
    print(name, out[name], flush=True)
(HERE / "e17_kim_diagnostic.json").write_text(json.dumps(out, indent=1))
