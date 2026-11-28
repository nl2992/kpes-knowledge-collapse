"""Round-2 fix: recompute the retained E2/E4/E5 contrasts with ONE Poisson bootstrap weight
per test question shared across every seed / replicate in which it appears (E2/E4: test
sets overlap across 5 seeds; E5: the same test split is reused by 10 calibration draws).
Uses cached per-question indicators only; nothing is re-selected.

Output: experiments/shared_ci_e02_e05<_bench>.json
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from kpes.protocol import grouped_split, load_bench, paired_bootstrap_shared

HERE = Path(__file__).resolve().parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bench", default="helm_mmlu")
    ap.add_argument("--n_boot", type=int, default=1000)
    ap.add_argument("--reps", type=int, default=10)
    args = ap.parse_args()
    sfx = "" if args.bench == "helm_mmlu" else f"_{args.bench}"
    b = load_bench(args.bench)
    splits = {s: grouped_split(b, s)[1] for s in range(5)}
    G = b.G
    out = {"bench": args.bench, "ci": "shared-question Poisson bootstrap, 1,000, percentile", "E2_O2": {}, "E4_O3": {}, "E5": {}}

    # ---- E2 / E4 (full calibration, 5 seeds)
    ind = np.load(HERE / "results" / f"e02_e04{sfx}" / "indicators.npz")
    e2 = json.load(open(HERE / f"e02_summary{sfx}.json"))
    e4 = json.load(open(HERE / f"e04_summary{sfx}.json"))

    def g24(a, ref, k, stat, what="cov"):
        xa = [ind[f"{a}|{k}|{s}|{what}"] for s in range(5)]
        xb = [ind[f"{ref}|{k}|{s}|{what}"] for s in range(5)]
        return paired_bootstrap_shared(xa, xb, [splits[s] for s in range(5)], [b.g[splits[s]] for s in range(5)],
                                       G, stat, args.n_boot, seed=int(k))

    for k, o in e2["O2"].items():
        out["E2_O2"][k] = {"coverage_method": o["coverage_method"],
                           "worst_cov_vs_topk": g24(o["coverage_method"], "topk_accuracy", k, "worst"),
                           "overall_vote_vs_topk": g24(o["coverage_method"], "topk_accuracy", k, "overall", "vote")}
    for k, o in e4["O3"].items():
        out["E4_O3"][k] = {"strongest_baseline": o["strongest_baseline"], "best_named_competitor": o["best_named_competitor"]}
        for ours in ("kpes2", "kpes3", "kpes2_blend", "kpes2_discipline"):
            for lab, ref in (("vs_strongest", o["strongest_baseline"]), ("vs_named", o["best_named_competitor"])):
                out["E4_O3"][k][f"{ours}_{lab}"] = {"worst_cov": g24(ours, ref, k, "worst"),
                                                    "overall_cov": g24(ours, ref, k, "overall")}
        print("E4 k", k, "done", flush=True)

    # ---- E5 (50 replicates = 5 seeds x 10 calibration draws, test split shared within seed)
    p5 = HERE / "results" / f"e05{sfx}" / "indicators.npz"
    if not p5.exists():
        print("no E5 indicators; skipping E5")
    else:
        z = np.load(p5)
        n_jobs = 5 * args.reps
        seed_of = [i // args.reps for i in range(n_jobs)]
        q = [splits[seed_of[i]] for i in range(n_jobs)]
        gg = [b.g[x] for x in q]
        for variant in ("natural", "skewed"):
            for n_cal in (50, 100, 250, 500, 1000):
                for k in (2, 3, 5, 8):
                    key = f"{variant}|{n_cal}|{k}"

                    def g5(a, ref):
                        return paired_bootstrap_shared([z[f"{i}|{key}|{a}"].astype(float) for i in range(n_jobs)],
                                                       [z[f"{i}|{key}|{ref}"].astype(float) for i in range(n_jobs)],
                                                       q, gg, G, "worst", args.n_boot, seed=n_cal + k)

                    out["E5"].setdefault(variant, {}).setdefault(n_cal, {})[k] = {
                        "kpes3_minus_kpes2": g5("kpes3", "kpes2"),
                        "kpes2_minus_pairwise_diverse": g5("kpes2", "pairwise_diverse"),
                        "kpes2_blend_minus_kpes2": g5("kpes2_blend", "kpes2"),
                        "kpes2_blend_minus_pairwise_diverse": g5("kpes2_blend", "pairwise_diverse")}
                print("E5", variant, n_cal, "done", flush=True)
    (HERE / f"shared_ci_e02_e05{sfx}.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
