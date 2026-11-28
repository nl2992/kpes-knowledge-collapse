"""E1: do pairwise statistics underestimate collective failure in real LLM pools?

For model subsets S of size k, compare the empirical probability that all of S is wrong,
R(S), against two predictions:
  * independence:      prod_m P(E_m = 1)
  * pairwise max-ent:  the max-entropy distribution matching all marginals and pairwise
                       joint error rates (Ising model), i.e. everything that pairwise
                       correlation analyses use
ratio_pair = R_emp / R_pair > 1 means higher-order dependence adds joint failure that
pairwise statistics miss.

Subsets: random samples, top-k by accuracy, and greedy pairwise-diverse picks.
CIs: question-level bootstrap (refitting the max-ent model on each resample) for a
sample of subsets per k.

Usage: uv run python experiments/e01_higher_order.py [--n-subsets 1000] [--n-boot 200]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from kpes.data import load_helm_mmlu
from kpes.dependence import collective_failure, pairwise_maxent_failure

OUT = Path(__file__).resolve().parent / "results" / "e01"


def evaluate(E, S, w=None):
    X = E[:, list(S)]
    if w is not None:  # bootstrap via integer weights -> materialise rows
        X = np.repeat(X, w, axis=0)
    r_emp = collective_failure(X, range(len(S)))
    r_ind = float(np.prod(X.mean(0)))
    r_pair = pairwise_maxent_failure(X, range(len(S)), iters=500, tol=1e-9)
    return r_emp, r_ind, r_pair


def pairwise_diverse(E, k, start):
    """Greedy: add the model with the lowest mean error correlation to the current set."""
    C = np.corrcoef(E.T)
    S = [start]
    while len(S) < k:
        cand = [m for m in range(E.shape[1]) if m not in S]
        S.append(min(cand, key=lambda m: C[m, S].mean()))
    return tuple(S)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ks", type=int, nargs="+", default=[3, 5, 8])
    ap.add_argument("--n-subsets", type=int, default=1000)
    ap.add_argument("--n-boot", type=int, default=200)
    ap.add_argument("--n-boot-subsets", type=int, default=30)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()
    rng = np.random.default_rng(args.seed)
    OUT.mkdir(parents=True, exist_ok=True)

    d = load_helm_mmlu()
    E, M = d.E, len(d.models)
    acc = 1 - E.mean(0)
    order = np.argsort(-acc)
    print(f"n={E.shape[0]} questions, M={M} models, accuracy {acc.min():.3f}-{acc.max():.3f}")

    rows = []
    for k in args.ks:
        subsets = {tuple(sorted(rng.choice(M, k, replace=False))): "random" for _ in range(args.n_subsets)}
        subsets[tuple(sorted(order[:k]))] = "top_k"
        for s in order[:5]:
            subsets[tuple(sorted(pairwise_diverse(E, k, s)))] = "pairwise_diverse"
        for S, kind in subsets.items():
            r_emp, r_ind, r_pair = evaluate(E, S)
            fams = {d.families[m] for m in S}
            rows.append(dict(k=k, kind=kind, S=[d.models[m] for m in S], n_families=len(fams),
                             mean_acc=float(acc[list(S)].mean()), r_emp=r_emp, r_ind=r_ind, r_pair=r_pair))
        print(f"k={k}: {len(subsets)} subsets done")
    df = pd.DataFrame(rows)
    df["ratio_ind"] = df.r_emp / df.r_ind
    df["ratio_pair"] = df.r_emp / df.r_pair
    df["excess_pair"] = df.r_emp - df.r_pair
    df.to_parquet(OUT / "subsets.parquet")

    # Bootstrap CIs for a sample of random subsets + all special subsets.
    n = E.shape[0]
    boot = []
    for k in args.ks:
        sub = df[(df.k == k)]
        pick = pd.concat([sub[sub.kind != "random"], sub[sub.kind == "random"].sample(args.n_boot_subsets, random_state=args.seed)])
        for _, r in pick.iterrows():
            S = [d.models.index(m) for m in r.S]
            ratios = []
            for _ in range(args.n_boot):
                w = rng.multinomial(n, np.full(n, 1 / n))
                e, _, p = evaluate(E, S, w)
                ratios.append(e / p if p > 0 else np.nan)
            lo, hi = np.nanpercentile(ratios, [2.5, 97.5])
            boot.append(dict(k=k, kind=r.kind, S=r.S, ratio_pair=r.ratio_pair, lo=lo, hi=hi))
        print(f"bootstrap k={k} done")
    bdf = pd.DataFrame(boot)
    bdf.to_parquet(OUT / "bootstrap.parquet")

    summary = {"n_questions": int(E.shape[0]), "n_models": M, "models": d.models, "by_k": {}}
    for k in args.ks:
        s = df[df.k == k]
        r = s[s.kind == "random"]
        b = bdf[bdf.k == k]
        summary["by_k"][k] = {
            "random_median_ratio_ind": float(r.ratio_ind.median()),
            "random_median_ratio_pair": float(r.ratio_pair.median()),
            "random_q10_q90_ratio_pair": [float(r.ratio_pair.quantile(.1)), float(r.ratio_pair.quantile(.9))],
            "random_frac_ratio_pair_gt_1": float((r.ratio_pair > 1).mean()),
            "random_median_r_emp": float(r.r_emp.median()),
            "random_median_r_pair": float(r.r_pair.median()),
            "boot_frac_ci_above_1": float((b.lo > 1).mean()),
            "boot_frac_ci_below_1": float((b.hi < 1).mean()),
            "top_k": s[s.kind == "top_k"][["S", "mean_acc", "r_emp", "r_ind", "r_pair", "ratio_pair"]].to_dict("records"),
            "pairwise_diverse_median_ratio_pair": float(s[s.kind == "pairwise_diverse"].ratio_pair.median()),
        }
    (Path(__file__).resolve().parent / "e01_summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "top_k"} for k, v in summary["by_k"].items()}, indent=1))


if __name__ == "__main__":
    main()
