"""R4 (E5): KPES-3 vs KPES-2 and ablations under scarce calibration, HELM MMLU.

For each seed (0-4) the 80/20 split is fixed; from the 80% calibration pool we draw
n_cal in {50,100,250,500,1000} questions (4 draws per seed = 20 replicates):
  natural  uniform over questions -> natural (unequal) MMLU subject proportions
  skewed   question weight proportional to its subject's size -> group share ~ n_g^2
Selection sees only the drawn questions; metrics use the full 20% test split.
Outputs: experiments/results/e05/{rows.parquet, indicators.npz}; tracked experiments/e05_summary.json.
"""
from __future__ import annotations

import argparse
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from kpes.protocol import covered, evaluate, grouped_split, load_bench, paired_bootstrap_gap
from kpes.select import baselines as bl
from kpes.select.competitors import cmoa_truth_prediction, saturate, turkmen_greedy_mi
from kpes.select.robust import kpes2_blend_cv, kpes2_discipline, robust_select

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "e05"
NCALS = [50, 100, 250, 500, 1000]
VARIANTS = ["natural", "skewed"]
ROBUST = {"kpes2": "empirical", "cp": "cp", "tau0": "tau0", "shrink_only": "shrink", "kpes3": "kpes3"}
KS = [2, 3, 5, 8]


def draw(b, cal_idx, n_cal, variant, rng):
    if variant == "natural":
        return np.sort(rng.choice(cal_idx, n_cal, replace=False))
    sizes = np.bincount(b.g[cal_idx], minlength=b.G)
    w = sizes[b.g[cal_idx]].astype(float)
    return np.sort(rng.choice(cal_idx, n_cal, replace=False, p=w / w.sum()))


def job(args):
    seed, rep, bench = args
    b = load_bench(bench)
    cal_idx, test_idx = grouped_split(b, seed)
    bt = b.subset(test_idx)
    rng = np.random.default_rng(10_000 * seed + rep)
    rows, ind = [], {}
    for variant in VARIANTS:
        for n_cal in NCALS:
            sub = draw(b, cal_idx, n_cal, variant, rng)
            c = bl.Cal(b.subset(sub))
            n_groups_obs = int((c.n_g > 0).sum())
            for k in KS:
                sets = {name: robust_select(c, k, mode) for name, mode in ROBUST.items()}
                sets["kpes2_discipline"] = kpes2_discipline(c, k)
                sets["kpes2_blend"] = kpes2_blend_cv(c, k, grid=(0.0, 0.25, 1.0), seed=seed * 100 + rep)[0]
                sets["greedy_coverage"] = bl.greedy_coverage(c, k)
                sets["topk_accuracy"] = bl.topk_accuracy(c, k)
                sets["saturate"] = saturate(c, k)
                sets["pairwise_diverse"] = bl.pairwise_diverse(c, k)
                sets["turkmen_greedy_mi"] = turkmen_greedy_mi(c, k)
                sets["cmoa_truth_prediction"] = cmoa_truth_prediction(c, k)
                for name, S in sets.items():
                    r = evaluate(bt, S, c.acc)
                    rows.append(dict(seed=seed, rep=rep, variant=variant, n_cal=n_cal, k=k, method=name,
                                     groups_observed=n_groups_obs, S=list(S), **r))
                    ind[f"{variant}|{n_cal}|{k}|{name}"] = covered(bt, S).astype(np.int8)
    print(f"seed {seed} rep {rep} done", flush=True)
    return rows, ind, test_idx


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=5)
    ap.add_argument("--reps", type=int, default=4)
    ap.add_argument("--n_boot", type=int, default=1000)
    ap.add_argument("--workers", type=int, default=12)
    ap.add_argument("--bench", default="helm_mmlu")
    args = ap.parse_args()
    sfx = "" if args.bench == "helm_mmlu" else f"_{args.bench}"
    out = OUT.with_name(OUT.name + sfx)
    out.mkdir(parents=True, exist_ok=True)
    load_bench(args.bench)  # build cache once before workers start
    jobs = [(s, r, args.bench) for s in range(args.seeds) for r in range(args.reps)]
    with ProcessPoolExecutor(args.workers) as ex:
        results = list(ex.map(job, jobs))
    b = load_bench(args.bench)
    rows = [r for res in results for r in res[0]]
    df = pd.DataFrame(rows)
    df.to_parquet(out / "rows.parquet")
    inds = [res[1] for res in results]
    gs = [b.g[res[2]] for res in results]
    np.savez_compressed(out / "indicators.npz", **{f"{i}|{key}": v for i, d in enumerate(inds) for key, v in d.items()})

    metrics = ["cov_overall", "cov_worst", "cov_worst5", "vote_overall", "vote_worst", "vote_worst5"]
    table = df.groupby(["variant", "n_cal", "k", "method"])[metrics].mean()
    summ = {"protocol": __doc__.strip().splitlines()[2:7], "replicates": len(jobs), "table": {}, "O4": {}}
    for (variant, n_cal, k), t in table.groupby(level=[0, 1, 2]):
        summ["table"].setdefault(variant, {}).setdefault(int(n_cal), {})[int(k)] = {
            m: {x: float(v) for x, v in row.items()} for (_, _, _, m), row in t.iterrows()}
    for variant in VARIANTS:
        for n_cal in NCALS:
            for k in KS:
                key = f"{variant}|{n_cal}|{k}"
                a = [d[f"{key}|kpes3"].astype(float) for d in inds]
                bb = [d[f"{key}|kpes2"].astype(float) for d in inds]
                gw = paired_bootstrap_gap(a, bb, gs, b.G, "worst", args.n_boot, seed=n_cal + k)
                go = paired_bootstrap_gap(a, bb, gs, b.G, "overall", args.n_boot, seed=n_cal + k + 1)
                sub = df[(df.variant == variant) & (df.n_cal == n_cal) & (df.k == k)].pivot_table(
                    index=["seed", "rep"], columns="method", values="cov_worst")
                d = (sub["kpes3"] - sub["kpes2"]).to_numpy()
                summ["O4"].setdefault(variant, {}).setdefault(int(n_cal), {})[int(k)] = {
                    "worst_cov_gap_kpes3_minus_kpes2": gw, "overall_cov_gap": go,
                    "replicate_gap_mean": float(d.mean()), "replicate_gap_se": float(d.std(ddof=1) / np.sqrt(len(d))),
                    "frac_reps_kpes3_better": float((d > 0).mean()), "frac_reps_tied": float((d == 0).mean()),
                    "pass": bool(gw["lo"] > 0 and d.mean() > 0)}
                # Secondary (not O4): KPES-2 vs the best non-robust reference at this cell.
                refs = ["greedy_coverage", "topk_accuracy", "saturate", "pairwise_diverse", "turkmen_greedy_mi", "cmoa_truth_prediction"]
                best_ref = max(refs, key=lambda m: sub[m].mean())
                r = [d_[f"{key}|{best_ref}"].astype(float) for d_ in inds]
                summ.setdefault("kpes2_vs_best_reference", {}).setdefault(variant, {}).setdefault(int(n_cal), {})[int(k)] = {
                    "best_reference": best_ref,
                    "worst_cov_gap": paired_bootstrap_gap(bb, r, gs, b.G, "worst", args.n_boot, seed=n_cal + k + 2),
                    "overall_cov_gap": paired_bootstrap_gap(bb, r, gs, b.G, "overall", args.n_boot, seed=n_cal + k + 3)}
    (HERE / f"e05_summary{sfx}.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps(summ["O4"], indent=1))


if __name__ == "__main__":
    main()
