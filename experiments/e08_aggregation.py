"""E8 (KPES-4): unavailability / suppression decomposition and aggregation.

Same protocol as E2-E5: 80/20 split stratified by group, seeds 0-4, k in {2,3,5,8}.
Selectors (fit on calibration): top-k, greedy coverage, pairwise-diverse, KPES-2.
Aggregators (fit on calibration only, fixed hyperparameters): see kpes.aggregate.
Reference = top-k + plurality. Paired bootstrap 1,000 (BCa for the min statistics).

O6: some aggregator on coverage- or diversity-selected ensembles (greedy coverage,
pairwise-diverse) recovers >= 10% of plurality-suppressed answers AND has worst-group
accuracy above top-k + plurality AND loses <= 1 pp overall accuracy.

Outputs: experiments/results/e08<_bench>/rows.parquet; tracked experiments/e08_summary<_bench>.json.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from kpes.aggregate import all_aggregators, correct_of
from kpes.decompose import decompose, suppression_recovery
from kpes.protocol import covered, grouped_split, load_bench, paired_bootstrap_gap, summarize
from kpes.select import baselines as bl
from kpes.select.robust import kpes2

HERE = Path(__file__).resolve().parent
SELECTORS = {"topk_accuracy": bl.topk_accuracy, "greedy_coverage": bl.greedy_coverage,
             "pairwise_diverse": bl.pairwise_diverse, "kpes2": kpes2}
CANDIDATE_SELECTORS = ("greedy_coverage", "pairwise_diverse")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bench", default="helm_mmlu")
    ap.add_argument("--seeds", type=int, default=5)
    ap.add_argument("--ks", type=int, nargs="+", default=[2, 3, 5, 8])
    ap.add_argument("--n_boot", type=int, default=1000)
    args = ap.parse_args()
    sfx = "" if args.bench == "helm_mmlu" else f"_{args.bench}"
    out = HERE / "results" / f"e08{sfx}"
    out.mkdir(parents=True, exist_ok=True)
    b = load_bench(args.bench)
    rows, corr, tests = [], {}, {}
    for seed in range(args.seeds):
        cal_idx, test_idx = grouped_split(b, seed)
        bc, bt = b.subset(cal_idx), b.subset(test_idx)
        tests[seed] = bt.g
        c = bl.Cal(bc)
        for k in args.ks:
            for sname, sel in SELECTORS.items():
                S = sel(c, k)
                plur = None
                for agg in all_aggregators():
                    pred = agg.fit(bc, S).predict(bt)
                    x = correct_of(bt, pred)
                    if agg.name == "plurality":
                        plur = x
                    acc = summarize(x, bt.g, bt.G)
                    d = decompose(bt, S, x)
                    r = suppression_recovery(bt, S, x, plur)
                    rows.append(dict(seed=seed, k=k, selector=sname, aggregator=agg.name, S=[b.models[m] for m in S],
                                     acc_overall=acc["overall"], acc_worst=acc["worst"], acc_worst5=acc["worst5"],
                                     cov_overall=float(covered(bt, S).mean()), **{f"dec_{a}": v for a, v in d.items()},
                                     recovered=r["recovered"], broken=r["broken"]))
                    corr[(sname, agg.name, k, seed)] = x
                corr[(sname, "oracle", k, seed)] = covered(bt, S)
            print(f"seed {seed} k={k} done", flush=True)
    df = pd.DataFrame(rows)
    df.to_parquet(out / "rows.parquet")
    num = ["acc_overall", "acc_worst", "acc_worst5", "cov_overall", "dec_unavailable", "dec_suppressed",
           "dec_suppression_share_of_error", "dec_worst_acc", "dec_worst_unavailable", "dec_worst_suppressed",
           "recovered", "broken"]
    mean = df.groupby(["k", "selector", "aggregator"])[num].mean()
    seeds = range(args.seeds)

    def gap(a, ref, k, stat):
        return paired_bootstrap_gap([corr[(*a, k, s)] for s in seeds], [corr[(*ref, k, s)] for s in seeds],
                                    [tests[s] for s in seeds], b.G, stat, args.n_boot, seed=k,
                                    ci="bca" if stat != "overall" else "percentile")

    summ = {"bench": args.bench, "n_questions": int(b.n), "n_models": len(b.models), "n_groups": b.G,
            "table": {}, "suppression_gap": {}, "O6": {}, "best_overall_vs_reference": {}}
    for (k, s, a), r in mean.iterrows():
        summ["table"].setdefault(int(k), {}).setdefault(s, {})[a] = {x: float(v) for x, v in r.items()}
    for k in args.ks:
        T = summ["table"][k]
        # how much of the top-k vs coverage accuracy gap (plurality) is suppression
        ref = T["topk_accuracy"]["plurality"]
        summ["suppression_gap"][k] = {
            s: {"acc_gap_topk_minus_sel": ref["acc_overall"] - T[s]["plurality"]["acc_overall"],
                "delta_unavailable": T[s]["plurality"]["dec_unavailable"] - ref["dec_unavailable"],
                "delta_suppressed": T[s]["plurality"]["dec_suppressed"] - ref["dec_suppressed"]}
            for s in SELECTORS if s != "topk_accuracy"}
        cands = []
        for s in CANDIDATE_SELECTORS:
            for a, v in T[s].items():
                if a == "plurality":
                    continue
                gw = gap((s, a), ("topk_accuracy", "plurality"), k, "worst")
                go = gap((s, a), ("topk_accuracy", "plurality"), k, "overall")
                ok = v["recovered"] >= 0.10 and gw["gap"] > 0 and go["gap"] >= -0.01
                cands.append(dict(selector=s, aggregator=a, recovered=v["recovered"], broken=v["broken"],
                                  worst_acc_gap=gw, overall_acc_gap=go, pass_point=ok,
                                  pass_ci=bool(ok and gw["lo"] > 0 and go["lo"] >= -0.01)))
        summ["O6"][k] = {"reference": {"acc_overall": ref["acc_overall"], "acc_worst": ref["acc_worst"]},
                         "candidates": cands, "any_pass_point": any(c["pass_point"] for c in cands),
                         "any_pass_ci": any(c["pass_ci"] for c in cands)}
        best = max(((s, a) for s in SELECTORS for a in T[s]), key=lambda sa: T[sa[0]][sa[1]]["acc_overall"])
        summ["best_overall_vs_reference"][k] = {
            "best": list(best), "acc_overall": T[best[0]][best[1]]["acc_overall"],
            "overall_gap": gap(best, ("topk_accuracy", "plurality"), k, "overall"),
            "worst_gap": gap(best, ("topk_accuracy", "plurality"), k, "worst")}
    (HERE / f"e08_summary{sfx}.json").write_text(json.dumps(summ, indent=1))
    for k in args.ks:
        print(k, "O6 any (point / CI):", summ["O6"][k]["any_pass_point"], summ["O6"][k]["any_pass_ci"],
              "best:", summ["best_overall_vs_reference"][k]["best"], round(summ["best_overall_vs_reference"][k]["overall_gap"]["gap"], 4))


if __name__ == "__main__":
    main()
