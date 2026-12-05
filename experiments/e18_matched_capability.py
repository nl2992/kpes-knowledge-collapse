"""E18: does higher coverage at matched capability buy extra aggregation loss? (mock-review request, cached outputs, descriptive)
For random k=3 subsets (4000 per pool, seed 18): coverage C, plurality accuracy A (ties by pool accuracy), strongest member m, mean accuracy mu.
OLS of conditional suppression (C-A)/C and of A on C, controlling m and mu; plus item-level gains/losses of plurality versus the strongest member
within each subset (mean over subsets). Question-level bootstrap is not used: this is a descriptive regression over subsets (subsets overlap, so intervals are not given)."""
import json, itertools
from pathlib import Path
import numpy as np
from kpes.protocol import load_bench, vote_correct, covered

out = {}
for name in ("helm_mmlu", "llmrouterbench", "llmrouterbench_flagship"):
    b = load_bench(name); M = b.E.shape[1]; acc = 1 - b.E.mean(0); rng = np.random.default_rng(18)
    rows = []; gains = []; losses = []
    for _ in range(4000):
        S = sorted(rng.choice(M, 3, replace=False).tolist())
        C = covered(b, S).mean(); vc = vote_correct(b, S, acc).astype(bool); A = vc.mean()
        best = S[int(np.argmax(acc[S]))]; bc = (b.E[:, best] == 0)
        rows.append([C, A, acc[best], acc[S].mean()]); gains.append((vc & ~bc).mean()); losses.append((~vc & bc).mean())
    R = np.array(rows); C, A, m, mu = R.T
    X = np.column_stack([np.ones(len(C)), C, m, mu]); res = {}
    for lab, y in (("cond_suppression", (C - A) / C), ("plurality_acc", A)):
        beta = np.linalg.lstsq(X, y, rcond=None)[0]; res[lab] = {"coef_coverage": float(beta[1]), "coef_best": float(beta[2]), "coef_mean": float(beta[3])}
    res["mean_item_gain_vs_best"] = float(np.mean(gains)); res["mean_item_loss_vs_best"] = float(np.mean(losses))
    res["mean_plurality_minus_best"] = float((A - m).mean()); res["corr_coverage_best"] = float(np.corrcoef(C, m)[0, 1])
    out[name] = res; print(name, json.dumps(res), flush=True)
(Path(__file__).parent / "e18_matched_capability.json").write_text(json.dumps(out, indent=1))
