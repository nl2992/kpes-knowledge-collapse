"""E8 (KPES-4): unavailability / suppression decomposition and aggregation.

Same protocol as E2-E5: 80/20 split stratified by group, seeds 0-4, k in {2,3,5,8}.
Selectors (fit on calibration): top-k, greedy coverage, pairwise-diverse, KPES-2.
Aggregators (fit on calibration only, fixed hyperparameters): see kpes.aggregate.
References: top-k + plurality; best single model; pool routing (route each question to
the calibration-best model of its group among ALL models, a k-independent reference).

Statistics (round-2 fix): every interval uses ONE Poisson bootstrap weight per test
question shared across the 5 seeds (test sets overlap), percentile CIs. Inference is
reported for a FIXED list of named contrasts; the "best combination per k" table is
selected on test and is exploratory only.

O6: a coverage- or diversity-selected ensemble (greedy coverage, pairwise-diverse) +
non-plurality aggregator recovers >= 10% of plurality-suppressed answers AND has
worst-group accuracy above top-k + plurality AND loses <= 1 pp overall accuracy.

Outputs: experiments/results/e08<_bench><_tag>/rows.parquet; tracked
experiments/e08_summary<_bench><_tag>.json.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from kpes.aggregate import GroupRouting, Plurality, all_aggregators, check_candidates, correct_of
from kpes.decompose import answer_format, decompose, suppression_recovery, suppression_types
from kpes.protocol import Bench, covered, grouped_split, load_bench, paired_bootstrap_shared, summarize
from kpes.select import baselines as bl
from kpes.select.robust import kpes2

HERE = Path(__file__).resolve().parent
SELECTORS = {"topk_accuracy": bl.topk_accuracy, "greedy_coverage": bl.greedy_coverage,
             "pairwise_diverse": bl.pairwise_diverse, "kpes2": kpes2}
CANDIDATE_SELECTORS = ("greedy_coverage", "pairwise_diverse")
REF = ("topk_accuracy", "plurality")
NAMED = [  # fixed contrasts (the reviewer-requested comparisons), each vs top-k + plurality
    ("greedy_coverage", "subject_competence"), ("greedy_coverage", "subject_exp_weighted"),
    ("greedy_coverage", "group_routing"), ("pairwise_diverse", "stacked_logistic"),
    ("topk_accuracy", "subject_competence"), ("topk_accuracy", "stacked_logistic"),
    ("best_single", "plurality"), ("pool_routing", "plurality")]


def restrict(b: Bench, groups) -> Bench:
    keep = [i for i, n in enumerate(b.group_names) if n in set(groups)]
    idx = np.flatnonzero(np.isin(b.g, keep))
    remap = {old: new for new, old in enumerate(keep)}
    return Bench(b.E[idx], b.codes[idx], b.gold[idx], np.array([remap[x] for x in b.g[idx]]),
                 [b.group_names[i] for i in keep], b.models, b.invalid)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bench", default="helm_mmlu")
    ap.add_argument("--groups", nargs="*", default=None, help="restrict to these groups (sensitivity runs)")
    ap.add_argument("--tag", default="")
    ap.add_argument("--seeds", type=int, default=5)
    ap.add_argument("--ks", type=int, nargs="+", default=[2, 3, 5, 8])
    ap.add_argument("--n_boot", type=int, default=1000)
    args = ap.parse_args()
    sfx = ("" if args.bench == "helm_mmlu" else f"_{args.bench}") + (f"_{args.tag}" if args.tag else "")
    out = HERE / "results" / f"e08{sfx}"
    out.mkdir(parents=True, exist_ok=True)
    b = load_bench(args.bench)
    if args.groups:
        b = restrict(b, args.groups)
    fmt = answer_format(b)
    rows, corr, tests, qids, stypes = [], {}, {}, {}, []
    for seed in range(args.seeds):
        cal_idx, test_idx = grouped_split(b, seed)
        bc, bt = b.subset(cal_idx), b.subset(test_idx)
        tests[seed], qids[seed] = bt.g, test_idx
        c = bl.Cal(bc)
        # k-independent references
        best = bl.best_single(c)
        x_best = correct_of(bt, Plurality().fit(bc, best).predict(bt), best, c.acc)
        allm = list(range(c.M))
        x_route = correct_of(bt, GroupRouting().fit(bc, allm).predict(bt), allm, c.acc)
        for k in args.ks:
            for name, x, S in (("best_single", x_best, best), ("pool_routing", x_route, allm)):
                acc = summarize(x, bt.g, bt.G)
                rows.append(dict(seed=seed, k=k, selector=name, aggregator="plurality", S=[b.models[m] for m in S][:20],
                                 acc_overall=acc["overall"], acc_worst=acc["worst"], acc_worst5=acc["worst5"]))
                corr[(name, "plurality", k, seed)] = x
            for sname, sel in SELECTORS.items():
                S = sel(c, k)
                plur = plur_pred = None
                for agg in all_aggregators():
                    pred = agg.fit(bc, S).predict(bt)
                    check_candidates(bt, S, pred)
                    x = correct_of(bt, pred, S, c.acc)
                    if agg.name == "plurality":
                        plur, plur_pred = x, pred
                        st = suppression_types(bt, S, plur_pred, plur)
                        for gi in range(bt.G):
                            m = (bt.g == gi) & (st["types"] >= 0)
                            stypes.append(dict(seed=seed, k=k, selector=sname, group=bt.group_names[gi],
                                               format=fmt[gi], n_supp=int(m.sum()),
                                               outvoted=int((st["types"][m] == 0).sum()),
                                               fragmented=int((st["types"][m] == 1).sum()),
                                               tie_lost=int((st["types"][m] == 2).sum())))
                    acc = summarize(x, bt.g, bt.G)
                    d = decompose(bt, S, x)
                    r = suppression_recovery(bt, S, x, plur)
                    rows.append(dict(seed=seed, k=k, selector=sname, aggregator=agg.name, S=[b.models[m] for m in S],
                                     acc_overall=acc["overall"], acc_worst=acc["worst"], acc_worst5=acc["worst5"],
                                     cov_overall=float(covered(bt, S).mean()), **{f"dec_{a}": v for a, v in d.items()},
                                     recovered=r["recovered"], broken=r["broken"]))
                    corr[(sname, agg.name, k, seed)] = x
            print(f"seed {seed} k={k} done", flush=True)
    df = pd.DataFrame(rows)
    df.to_parquet(out / "rows.parquet")
    st = pd.DataFrame(stypes)
    st.to_parquet(out / "suppression_types.parquet")
    num = [c for c in ["acc_overall", "acc_worst", "acc_worst5", "cov_overall", "dec_unavailable", "dec_suppressed",
                       "dec_suppression_share_of_error", "dec_worst_acc", "recovered", "broken"] if c in df]
    mean = df.groupby(["k", "selector", "aggregator"])[num].mean()
    seeds = range(args.seeds)

    def gap(a, ref, k, stat):
        return paired_bootstrap_shared([corr[(*a, k, s)] for s in seeds], [corr[(*ref, k, s)] for s in seeds],
                                       [qids[s] for s in seeds], [tests[s] for s in seeds], b.G, stat,
                                       args.n_boot, seed=k)

    summ = {"bench": args.bench, "groups": b.group_names, "n_questions": int(b.n), "n_models": len(b.models),
            "n_groups": b.G, "ci": "shared-question Poisson bootstrap (1,000), percentile",
            "table": {}, "suppression_gap": {}, "suppression_types": {}, "named_contrasts": {}, "O6": {},
            "exploratory_best_overall": {}}
    for (k, s, a), r in mean.iterrows():
        summ["table"].setdefault(int(k), {}).setdefault(s, {})[a] = {x: float(v) for x, v in r.items() if v == v}
    for k in args.ks:
        T = summ["table"][k]
        ref = T["topk_accuracy"]["plurality"]
        summ["suppression_gap"][k] = {
            s: {"acc_gap_topk_minus_sel": ref["acc_overall"] - T[s]["plurality"]["acc_overall"],
                "delta_unavailable": T[s]["plurality"]["dec_unavailable"] - ref["dec_unavailable"],
                "delta_suppressed": T[s]["plurality"]["dec_suppressed"] - ref["dec_suppressed"]}
            for s in SELECTORS if s != "topk_accuracy"}
        sk = st[st.k == k]
        summ["suppression_types"][k] = {}
        for s in SELECTORS:
            q = sk[sk.selector == s]
            tot = max(1, q.n_supp.sum())
            by_fmt = {f: {t: float(v[t].sum() / max(1, v.n_supp.sum())) for t in ("outvoted", "fragmented", "tie_lost")}
                      | {"n_supp": int(v.n_supp.sum())} for f, v in q.groupby("format")}
            by_grp = {g_: {t: float(v[t].sum() / max(1, v.n_supp.sum())) for t in ("outvoted", "fragmented", "tie_lost")}
                      | {"n_supp": int(v.n_supp.sum())} for g_, v in q.groupby("group")}
            summ["suppression_types"][k][s] = {"overall": {t: float(q[t].sum() / tot) for t in ("outvoted", "fragmented", "tie_lost")},
                                              "by_format": by_fmt, "by_group": by_grp}
        summ["named_contrasts"][k] = {}
        for a in NAMED:
            if a[1] not in T.get(a[0], {}):
                continue
            summ["named_contrasts"][k][f"{a[0]}+{a[1]}"] = {
                "acc_overall": T[a[0]][a[1]]["acc_overall"], "acc_worst": T[a[0]][a[1]]["acc_worst"],
                "overall_vs_ref": gap(a, REF, k, "overall"), "worst_vs_ref": gap(a, REF, k, "worst"),
                "worst5_vs_ref": gap(a, REF, k, "worst5"),
                "overall_vs_best_single": gap(a, ("best_single", "plurality"), k, "overall"),
                "worst_vs_best_single": gap(a, ("best_single", "plurality"), k, "worst"),
                "worst_vs_pool_routing": gap(a, ("pool_routing", "plurality"), k, "worst")}
        cands = []
        for s in CANDIDATE_SELECTORS:
            for a, v in T[s].items():
                if a == "plurality":
                    continue
                gw, go = gap((s, a), REF, k, "worst"), gap((s, a), REF, k, "overall")
                ok = v["recovered"] >= 0.10 and gw["gap"] > 0 and go["gap"] >= -0.01
                cands.append(dict(selector=s, aggregator=a, recovered=v["recovered"], broken=v["broken"],
                                  worst_acc_gap=gw, overall_acc_gap=go, pass_point=ok,
                                  pass_ci=bool(ok and gw["lo"] > 0 and go["lo"] >= -0.01)))
        summ["O6"][k] = {"reference": {"acc_overall": ref["acc_overall"], "acc_worst": ref["acc_worst"]},
                         "candidates": cands, "n_candidates": len(cands),
                         "any_pass_point": any(c["pass_point"] for c in cands),
                         "any_pass_ci": any(c["pass_ci"] for c in cands)}
        pairs = [(s, a) for s in T for a in T[s] if s not in ("best_single", "pool_routing")]
        bst = max(pairs, key=lambda sa: T[sa[0]][sa[1]]["acc_overall"])
        summ["exploratory_best_overall"][k] = {"best": list(bst), "acc_overall": T[bst[0]][bst[1]]["acc_overall"],
                                               "note": "selected on test; exploratory",
                                               "overall_gap": gap(bst, REF, k, "overall"), "worst_gap": gap(bst, REF, k, "worst")}
    (HERE / f"e08_summary{sfx}.json").write_text(json.dumps(summ, indent=1))
    for k in args.ks:
        print(k, "O6 any (point / CI):", summ["O6"][k]["any_pass_point"], summ["O6"][k]["any_pass_ci"])


if __name__ == "__main__":
    main()
