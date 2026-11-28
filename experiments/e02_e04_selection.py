"""R2 (E2 baselines) and R3 (E4 competitors + KPES-2) on HELM MMLU.

Protocol: 80/20 question split stratified by subject, seeds 0-4, k in {2,3,5,8},
groups = 57 MMLU subjects. Selection uses calibration labels only; metrics on test.
Outputs: experiments/results/e02_e04/{rows.parquet, indicators.npz}, and tracked
experiments/e02_summary.json, experiments/e04_summary.json.
"""
from __future__ import annotations

import argparse
import json
import math
import time
from pathlib import Path

import numpy as np
import pandas as pd

from kpes.protocol import covered, evaluate, grouped_split, load_bench, paired_bootstrap_gap, vote_correct
from kpes.select import baselines as bl
from kpes.select import competitors as cp
from kpes.select.robust import kpes2, kpes2_blend_cv, kpes2_discipline, kpes3

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "e02_e04"

E2_METHODS = ["best_single", "topk_accuracy", "random_k", "pairwise_diverse", "greedy_coverage", "exact_coverage"]
E4_METHODS = ["turkmen_greedy_mi", "cmoa_truth_prediction", "saturate", "cvar_groups_greedy", "kpes2", "kpes3", "kpes2_discipline", "kpes2_blend", "exact_worst_group"]
METRICS = ["cov_overall", "cov_worst", "cov_worst5", "vote_overall", "vote_worst", "vote_worst5"]


def selectors(c, k, rng, seed=0):
    out = {
        "best_single": lambda: bl.best_single(c),
        "topk_accuracy": lambda: bl.topk_accuracy(c, k),
        "pairwise_diverse": lambda: bl.pairwise_diverse(c, k),
        "greedy_coverage": lambda: bl.greedy_coverage(c, k),
        "turkmen_greedy_mi": lambda: cp.turkmen_greedy_mi(c, k),
        "cmoa_truth_prediction": lambda: cp.cmoa_truth_prediction(c, k),
        "saturate": lambda: cp.saturate(c, k),
        "cvar_groups_greedy": lambda: cp.cvar_groups_greedy(c, k),
        "kpes2": lambda: kpes2(c, k),
        "kpes3": lambda: kpes3(c, k),
        "kpes2_discipline": lambda: kpes2_discipline(c, k),
        "kpes2_blend": lambda: kpes2_blend_cv(c, k, grid=(0.0, 0.25, 1.0), seed=seed)[0],
    }
    if k <= 3:
        out["exact_coverage"] = lambda: bl.exact_coverage(c, k)
        out["exact_worst_group"] = lambda: bl.exact_worst_group(c, k)
    elif math.comb(c.M, k) <= 200_000:
        out["exact_coverage"] = lambda: bl.exact_coverage(c, k)  # small pool: all models
    elif k == 5:
        out["exact_coverage"] = lambda: bl.exact_coverage(c, k, pool=30)  # top-30 pool
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=5)
    ap.add_argument("--ks", type=int, nargs="+", default=[2, 3, 5, 8])
    ap.add_argument("--n_random", type=int, default=20)
    ap.add_argument("--n_boot", type=int, default=1000)
    ap.add_argument("--bench", default="helm_mmlu")
    args = ap.parse_args()
    sfx = "" if args.bench == "helm_mmlu" else f"_{args.bench}"
    out = OUT.with_name(OUT.name + sfx)
    out.mkdir(parents=True, exist_ok=True)
    b = load_bench(args.bench)
    rows, ind = [], {}  # ind[(method, k, seed)] = (cov vector, vote vector)
    tests = {}
    for seed in range(args.seeds):
        cal_idx, test_idx = grouped_split(b, seed)
        bc, bt = b.subset(cal_idx), b.subset(test_idx)
        tests[seed] = bt.g
        c = bl.Cal(bc)
        rng = np.random.default_rng(1000 + seed)
        for k in args.ks:
            for name, fn in selectors(c, k, rng, seed).items():
                t0 = time.time()
                S = fn()
                r = evaluate(bt, S, c.acc)
                rows.append(dict(seed=seed, k=k, method=name, S=[b.models[m] for m in S], secs=time.time() - t0, **r))
                ind[(name, k, seed)] = (covered(bt, S), vote_correct(bt, S, c.acc))
                print(f"seed={seed} k={k} {name:24s} covW={r['cov_worst']:.3f} cov={r['cov_overall']:.4f} "
                      f"voteW={r['vote_worst']:.3f} vote={r['vote_overall']:.4f} ({time.time() - t0:.1f}s)", flush=True)
            rs = [evaluate(bt, bl.random_k(c, k, rng), c.acc) for _ in range(args.n_random)]
            rows.append(dict(seed=seed, k=k, method="random_k", S=None, secs=0.0,
                             **{m: float(np.mean([x[m] for x in rs])) for m in METRICS}))
    df = pd.DataFrame(rows)
    df.to_parquet(out / "rows.parquet")
    np.savez_compressed(out / "indicators.npz", **{f"{m}|{k}|{s}|{w}": v[i] for (m, k, s), v in ind.items()
                                                   for i, w in enumerate(("cov", "vote"))})
    G = b.G
    mean = df.groupby(["k", "method"])[METRICS].mean()

    def gap(a, bb, k, stat, what="cov"):
        i = 0 if what == "cov" else 1
        return paired_bootstrap_gap([ind[(a, k, s)][i] for s in range(args.seeds)],
                                    [ind[(bb, k, s)][i] for s in range(args.seeds)],
                                    [tests[s] for s in range(args.seeds)], G, stat, args.n_boot, seed=k)

    table = {int(k): {m: {x: float(v) for x, v in mean.loc[k].loc[m].items()} for m in mean.loc[k].index}
             for k in args.ks}
    # ---- E2 / O2: does top-k lose >= 2 pp worst-group coverage vs coverage selection?
    e2 = {"protocol": "80/20 split by subject, 5 seeds, test metrics averaged over seeds; random_k = mean of 20 draws",
          "table": {k: {m: v for m, v in t.items() if m in E2_METHODS} for k, t in table.items()}, "O2": {}}
    for k in args.ks:
        best_cov = max(["greedy_coverage", "exact_coverage"] if (("exact_coverage", k, 0) in ind) else ["greedy_coverage"],
                       key=lambda m: table[k][m]["cov_worst"])
        g_ = gap(best_cov, "topk_accuracy", k, "worst")
        e2["O2"][k] = {"coverage_method": best_cov, "worst_cov_gain_over_topk": g_,
                       "overall_cov_gain": gap(best_cov, "topk_accuracy", k, "overall"),
                       "vote_overall_change": gap(best_cov, "topk_accuracy", k, "overall", "vote"),
                       "pass_2pp": g_["gap"] >= 0.02}
    (HERE / f"e02_summary{sfx}.json").write_text(json.dumps(e2, indent=1))
    # ---- E4 / O3: KPES-2 vs every baseline and vs best of Turkmen / C-MoA / Saturate
    e4 = {"table": {k: {m: v for m, v in t.items() if m in E4_METHODS} for k, t in table.items()}, "O3": {}}
    for k in args.ks:
        cands = [m for m in E2_METHODS + E4_METHODS if m not in ("kpes2", "kpes3", "kpes2_discipline", "kpes2_blend", "exact_worst_group", "random_k", "best_single")
                 and (m, k, 0) in ind]
        strongest = max(cands, key=lambda m: table[k][m]["cov_worst"])
        named = max(["turkmen_greedy_mi", "cmoa_truth_prediction", "saturate"], key=lambda m: table[k][m]["cov_worst"])
        entry = {"strongest_baseline": strongest, "best_named_competitor": named}
        for ours in ("kpes2", "kpes3", "kpes2_discipline", "kpes2_blend"):
            for label, ref in (("vs_strongest", strongest), ("vs_named", named)):
                entry[f"{ours}_{label}"] = {
                    "worst_cov": gap(ours, ref, k, "worst"), "worst5_cov": gap(ours, ref, k, "worst5"),
                    "overall_cov": gap(ours, ref, k, "overall"), "overall_vote": gap(ours, ref, k, "overall", "vote"),
                    "worst_vote": gap(ours, ref, k, "worst", "vote")}
                v = entry[f"{ours}_{label}"]
                entry[f"{ours}_{label}"]["pass"] = v["worst_cov"]["gap"] >= 0.02 and v["overall_cov"]["gap"] >= -0.015
        if ("exact_worst_group", k, 0) in ind:
            entry["kpes2_cal_objective_matches_exact"] = float(
                (df[(df.k == k) & (df.method == "kpes2")].S.map(tuple).values ==
                 df[(df.k == k) & (df.method == "exact_worst_group")].S.map(tuple).values).mean())
        e4["O3"][k] = entry
    (HERE / f"e04_summary{sfx}.json").write_text(json.dumps(e4, indent=1))
    print(json.dumps({"O2": e2["O2"], "O3": e4["O3"]}, indent=1))


if __name__ == "__main__":
    main()
