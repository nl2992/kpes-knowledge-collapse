"""C3 evidence: calibration-vs-test optimism of worst-group coverage selection.

For each selector at full calibration (seeds 0-4), report worst-group oracle coverage on
the calibration questions it was selected on and on the held-out test questions of the
same groups, plus whether the worst group stays the same. Larger optimism = more
overfitting of the selection objective. Shared-question bootstrap for the test gap.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from kpes.protocol import covered, group_means, grouped_split, load_bench, paired_bootstrap_shared
from kpes.select import baselines as bl
from kpes.select.competitors import saturate
from kpes.select.robust import kpes2, kpes2_blend_cv

HERE = Path(__file__).resolve().parent
SEED = [0]


def worst(x, g, G):
    obs = np.bincount(g, minlength=G) > 0
    pg = np.where(obs, group_means(x, g, G), np.inf)
    return float(pg.min()), int(pg.argmin())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bench", default="helm_mmlu")
    args = ap.parse_args()
    b = load_bench(args.bench)
    sels = {"topk_accuracy": bl.topk_accuracy, "greedy_coverage": bl.greedy_coverage,
            "pairwise_diverse": bl.pairwise_diverse, "saturate": saturate, "kpes2": kpes2,
            "kpes2_blend": lambda c, k: kpes2_blend_cv(c, k, grid=(0.0, 0.25, 1.0), seed=SEED[0])[0]}
    res, ind, qids, gs = {}, {}, {}, {}
    for seed in range(5):
        SEED[0] = seed  # same inner validation split as e02_e04_selection.py
        ci, ti = grouped_split(b, seed)
        bc, bt = b.subset(ci), b.subset(ti)
        c = bl.Cal(bc)
        qids[seed], gs[seed] = ti, bt.g
        for k in (3, 5, 8):
            for name, fn in sels.items():
                S = fn(c, k)
                wc, gc = worst(covered(bc, S), bc.g, bc.G)
                xt = covered(bt, S)
                wt, gt = worst(xt, bt.g, bt.G)
                # test coverage of the group that was worst on calibration
                tc_of_cal_worst = float(group_means(xt, bt.g, bt.G)[gc])
                r = res.setdefault(k, {}).setdefault(name, {"cal_worst": [], "test_worst": [], "same_worst_group": [],
                                                           "test_cov_of_cal_worst_group": []})
                r["cal_worst"].append(wc); r["test_worst"].append(wt)
                r["same_worst_group"].append(gc == gt); r["test_cov_of_cal_worst_group"].append(tc_of_cal_worst)
                ind[(name, k, seed)] = xt
        print("seed", seed, "done", flush=True)
    out = {"bench": args.bench, "by_k": {}}
    for k, d in res.items():
        out["by_k"][k] = {}
        for name, r in d.items():
            out["by_k"][k][name] = {"cal_worst": float(np.mean(r["cal_worst"])), "test_worst": float(np.mean(r["test_worst"])),
                                    "optimism": float(np.mean(np.array(r["cal_worst"]) - np.array(r["test_worst"]))),
                                    "share_same_worst_group": float(np.mean(r["same_worst_group"])),
                                    "test_cov_of_cal_worst_group": float(np.mean(r["test_cov_of_cal_worst_group"]))}
        out["by_k"][k]["kpes2_minus_pairwise_diverse_test_worst"] = paired_bootstrap_shared(
            [ind[("kpes2", k, s)] for s in range(5)], [ind[("pairwise_diverse", k, s)] for s in range(5)],
            [qids[s] for s in range(5)], [gs[s] for s in range(5)], b.G, "worst", 1000, seed=k)
    sfx = "" if args.bench == "helm_mmlu" else f"_{args.bench}"
    (HERE / f"e04_optimism{sfx}.json").write_text(json.dumps(out, indent=1))
    for k, d in out["by_k"].items():
        for name, v in d.items():
            if "cal_worst" in v:
                print(k, f"{name:18s} cal {v['cal_worst']:.3f} test {v['test_worst']:.3f} optimism {v['optimism']:+.3f} same-worst {v['share_same_worst_group']:.1f}")


if __name__ == "__main__":
    main()
