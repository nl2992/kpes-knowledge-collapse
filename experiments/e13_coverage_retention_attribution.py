"""E13 (audit A01): coverage / retention accounting and exact selector-difference attribution.

For an ensemble: C = oracle coverage, A = plurality accuracy, R = A / C (retention), Q = 1 - R (conditional
suppression), (C - A) absolute suppression, (C - A) / (1 - A) suppression share of error.
For greedy_coverage (1) vs topk_accuracy (0), same questions:  dA = Rbar dC + Cbar dR  (exact; symmetric means).
Estimates are macro over groups (equal weight per group) and micro (pooled questions), averaged over the stored
E2 seeds; CIs from one Poisson(1) weight per question shared across seeds (percentile, 2000 reps).
Writes experiments/e13_coverage_retention_attribution.json.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from kpes.protocol import grouped_split, load_bench

HERE = Path(__file__).resolve().parent
DIRS = {"helm_mmlu": "e02_e04", "llmrouterbench": "e02_e04_llmrouterbench", "llmrouterbench_flagship": "e02_e04_llmrouterbench_flagship",
        "culturalbench": "e02_e04_culturalbench", "culturalbench_country": "e02_e04_culturalbench_country"}
NB, A_M, B_M = 2000, "greedy_coverage", "topk_accuracy"


def stat(ind, qs, gs, G, W, macro):
    """ind: list over seeds of (cov, vote) arrays; returns C, A averaged over seeds for weights W (B, Q)."""
    Cs, As = [], []
    for (cov, vote), q, g in zip(ind, qs, gs):
        w = W[:, q]
        if macro:
            den = np.stack([w[:, g == k].sum(1) for k in range(G)], 1)
            c = np.stack([(w[:, g == k] * cov[g == k]).sum(1) for k in range(G)], 1) / np.maximum(den, 1e-12)
            a = np.stack([(w[:, g == k] * vote[g == k]).sum(1) for k in range(G)], 1) / np.maximum(den, 1e-12)
            ok = den > 0
            Cs.append((c * ok).sum(1) / ok.sum(1)); As.append((a * ok).sum(1) / ok.sum(1))
        else:
            Cs.append((w * cov).sum(1) / w.sum(1)); As.append((w * vote).sum(1) / w.sum(1))
    return np.mean(Cs, 0), np.mean(As, 0)


def ci(x):
    return {"est": float(x[0]), "lo": float(np.percentile(x[1:], 2.5)), "hi": float(np.percentile(x[1:], 97.5))}


out = {}
for name, d in DIRS.items():
    R = HERE / "results" / d
    if not (R / "rows.parquet").exists():
        continue
    b = load_bench(name)
    rows, ind = pd.read_parquet(R / "rows.parquet"), np.load(R / "indicators.npz")
    seeds = sorted(rows.seed.unique())
    splits = {s: grouped_split(b, s)[1] for s in seeds}
    uq = np.unique(np.concatenate(list(splits.values())))
    pos = {q: i for i, q in enumerate(uq)}
    rng = np.random.default_rng(20261204)
    W = np.vstack([np.ones(len(uq)), rng.poisson(1.0, (NB, len(uq))).astype(float)])
    qs = [np.array([pos[q] for q in splits[s]]) for s in seeds]
    gs = [b.g[splits[s]] for s in seeds]
    out[name] = {}
    for k in sorted(int(x) for x in rows.k.unique()):
        if f"{A_M}|{k}|{seeds[0]}|cov" not in ind:
            continue
        get = lambda m: [(ind[f"{m}|{k}|{s}|cov"].astype(float), ind[f"{m}|{k}|{s}|vote"].astype(float)) for s in seeds]
        res = {}
        for lab, macro in (("macro", True), ("micro", False)):
            C1, A1 = stat(get(A_M), qs, gs, b.G, W, macro)
            C0, A0 = stat(get(B_M), qs, gs, b.G, W, macro)
            R1, R0 = A1 / C1, A0 / C0
            dC, dR, dA = C1 - C0, R1 - R0, A1 - A0
            Rb, Cb = (R1 + R0) / 2, (C1 + C0) / 2
            assert np.allclose(dA, Rb * dC + Cb * dR)   # exact identity
            res[lab] = {
                "greedy": {"C": ci(C1), "A": ci(A1), "R": ci(R1), "Q_cond_suppression": ci(1 - R1), "abs_suppression": ci(C1 - A1), "suppression_share_of_error": ci((C1 - A1) / (1 - A1))},
                "topk": {"C": ci(C0), "A": ci(A0), "R": ci(R0), "Q_cond_suppression": ci(1 - R0), "abs_suppression": ci(C0 - A0), "suppression_share_of_error": ci((C0 - A0) / (1 - A0))},
                "delta": {"dC": ci(dC), "dR": ci(dR), "dA": ci(dA), "acquisition_term_Rbar_dC": ci(Rb * dC), "retention_term_Cbar_dR": ci(Cb * dR)}}
        out[name][k] = res
        d_ = res["macro"]["delta"]
        print(f"{name:24s} k={k} dC {100*d_['dC']['est']:+.1f}  dA {100*d_['dA']['est']:+.1f} = acq {100*d_['acquisition_term_Rbar_dC']['est']:+.1f} + ret {100*d_['retention_term_Cbar_dR']['est']:+.1f}  | topk Q {100*res['macro']['topk']['Q_cond_suppression']['est']:.1f}%")
(HERE / "e13_coverage_retention_attribution.json").write_text(json.dumps(out, indent=1))
