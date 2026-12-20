"""E69: diagnosis-guided intervention selection on cached outputs (protocol reports/upgrade_v4/e69_protocol.md, frozen before running).
Writes experiments/e69_diagnosis_intervention.json."""
import json
from pathlib import Path

import numpy as np

from kpes.aggregate import GroupCompetence, correct_of
from kpes.protocol import Bench, grouped_split, load_bench, vote_correct
from kpes.select.baselines import Cal, greedy_coverage, topk_accuracy

HERE = Path(__file__).resolve().parent
BENCH = {"helm_mmlu": "helm_mmlu", "lrb_small": "llmrouterbench", "lrb_flagship": "llmrouterbench_flagship", "culturalbench": "culturalbench"}
KSET = {"helm_mmlu": (3, 5), "lrb_small": (3, 5), "lrb_flagship": (3,), "culturalbench": (3,)}
ACTIONS = ["expand", "cov", "agg", "joint"]


def sub(b, idx):
    idx = list(idx)
    return Bench(b.E[:, idx], b.codes[:, idx], b.gold, b.g, b.group_names, [b.models[i] for i in idx], b.invalid)


def plurality_acc(b, S, rank_acc):
    """rank_acc must come from calibration data (it breaks voting ties); ARIS round 4 found the first version used b's own labels."""
    return vote_correct(b, S, rank_acc)


def weighted_acc(cal, test, S):
    agg = GroupCompetence().fit(cal, S)
    return correct_of(test, agg.predict(test), S, agg.acc)


def run(name, k, seed, init):
    b = load_bench(BENCH[name]); cal, test = b.subset(grouped_split(b, seed)[0]), b.subset(grouped_split(b, seed)[1])
    res = {}
    # initial-pool views
    cal_i, test_i = sub(cal, init), sub(test, init)
    C_i, C_f = Cal(cal_i), Cal(cal)
    S_top = list(topk_accuracy(C_i, k)); S_cov = list(greedy_coverage(C_i, k)); S_exp = list(topk_accuracy(C_f, k))
    # diagnosis of the base ensemble on calibration
    pool_cov = (cal_i.E == 0).any(1); cov = (cal_i.E[:, S_top] == 0).any(1)
    acc_cal_i, acc_cal_f = 1.0 - cal_i.E.mean(0), 1.0 - cal.E.mean(0)
    acc_base = plurality_acc(cal_i, S_top, acc_cal_i).mean(); err = 1 - acc_base
    pa, so, su = 1 - pool_cov.mean(), pool_cov.mean() - cov.mean(), cov.mean() - acc_base
    sh = np.array([pa, so, su]) / err if err > 0 else np.zeros(3)
    if sh[0] >= 0.50: kpes = "expand"
    elif sh[2] >= 0.50: kpes = "agg"
    elif sh[1] >= 0.25: kpes = "cov"
    else: kpes = "joint"
    kpes2 = "expand" if sh[0] >= 0.50 else "agg"
    test_acc = {
        "expand": plurality_acc(test, S_exp, acc_cal_f).mean(),
        "cov": plurality_acc(test_i, S_cov, acc_cal_i).mean(),
        "agg": weighted_acc(cal_i, test_i, S_top).mean(),
        "joint": weighted_acc(cal_i, test_i, S_cov).mean(),
        "base": plurality_acc(test_i, S_top, acc_cal_i).mean(),
        "single": 1 - test_i.E[:, int(np.argmax(1 - cal_i.E.mean(0)))].mean(),
    }
    cal_acc = {
        "expand": plurality_acc(cal, S_exp, acc_cal_f).mean(), "cov": plurality_acc(cal_i, S_cov, acc_cal_i).mean(),
        "agg": weighted_acc(cal_i, cal_i, S_top).mean(), "joint": weighted_acc(cal_i, cal_i, S_cov).mean(),
    }
    return test_acc, cal_acc, kpes, sh, kpes2


def main(seed_base=0, tag="", rule="v1"):
    rows = []
    for name in BENCH:
        b0 = load_bench(BENCH[name]); M = len(b0.models)
        for k in KSET[name]:
            for seed in range(seed_base, seed_base + 5):
                rng = np.random.default_rng(6900 + seed)
                for r in range(10):
                    init = np.sort(rng.choice(M, max(k + 2, M // 2), replace=False))
                    ta, ca, kp, sh, kp2 = run(name, k, seed, init)
                    U = {a: ta[a] for a in ACTIONS}
                    best = max(U.values())
                    pol = {"kpes": U[kp], "kpes_v2": U[kp2], "cal_acc": U[max(ca, key=ca.get)], "random": float(np.mean(list(U.values()))),
                           "oracle": best, **{f"always_{a}": U[a] for a in ACTIONS}, "base": ta["base"], "single": ta["single"]}
                    rows.append({"bench": name, "k": k, "seed": seed, "pool": r, "kpes_choice": kp, "kpes2_choice": kp2, "gains": {a: float(U[a] - ta["base"]) for a in ACTIONS}, "cal_choice": max(ca, key=ca.get),
                                 "shares": [float(x) for x in sh], "oracle_choice": max(U, key=U.get), "util": {a: float(v) for a, v in pol.items()}})
        print(name, len(rows), flush=True)
    pols = ["kpes", "kpes_v2", "cal_acc", "random", "always_expand", "always_cov", "always_agg", "always_joint", "base", "single", "oracle"]
    util = {p: np.array([r["util"][p] for r in rows]) for p in pols}
    cl = np.array([f'{r["bench"]}|{r["k"]}|{r["seed"]}' for r in rows]); ucl = np.unique(cl)
    rng = np.random.default_rng(69)
    regret = {p: util["oracle"] - util[p] for p in pols}
    out = {"n_scenarios": len(rows), "mean_utility": {p: float(util[p].mean()) for p in pols}, "mean_regret": {p: float(regret[p].mean()) for p in pols}}

    def boot(fn, B=2000):
        v = []
        for _ in range(B):
            pick = rng.choice(len(ucl), len(ucl)); idx = np.concatenate([np.flatnonzero(cl == ucl[i]) for i in pick])
            v.append(fn(idx))
        return float(fn(np.arange(len(rows)))), [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]
    best_fixed = max(["always_expand", "always_cov", "always_agg", "always_joint"], key=lambda p: util[p].mean())
    out["best_fixed_policy"] = best_fixed
    out["E69a_regret_reduction_vs_cal_acc"] = {"est_ci": boot(lambda i: 1 - regret["kpes"][i].mean() / regret["cal_acc"][i].mean())}
    out["E69a_regret_difference_cal_minus_kpes"] = {"est_ci": boot(lambda i: regret["cal_acc"][i].mean() - regret["kpes"][i].mean())}
    out["E69b_acc_diff_kpes_minus_best_fixed_pp"] = {"est_ci": boot(lambda i: 100 * (util["kpes"][i].mean() - util[best_fixed][i].mean()))}
    out["E69c_acc_diff_kpes_minus_cal_acc_pp"] = {"est_ci": boot(lambda i: 100 * (util["kpes"][i].mean() - util["cal_acc"][i].mean()))}
    out["E69_kpes_minus_random_pp"] = {"est_ci": boot(lambda i: 100 * (util["kpes"][i].mean() - util["random"][i].mean()))}
    out["v2_vs_cal_acc_pp"] = {"est_ci": boot(lambda i: 100 * (util["kpes_v2"][i].mean() - util["cal_acc"][i].mean()))}
    out["v2_vs_best_fixed_pp"] = {"est_ci": boot(lambda i: 100 * (util["kpes_v2"][i].mean() - util[best_fixed][i].mean()))}
    out["v2_vs_base_pp"] = {"est_ci": boot(lambda i: 100 * (util["kpes_v2"][i].mean() - util["base"][i].mean()))}
    out["v2_vs_random_pp"] = {"est_ci": boot(lambda i: 100 * (util["kpes_v2"][i].mean() - util["random"][i].mean()))}
    out["v2_regret_reduction_vs_cal_acc"] = {"est_ci": boot(lambda i: 1 - regret["kpes_v2"][i].mean() / regret["cal_acc"][i].mean())}
    from scipy.stats import spearmanr
    sh = np.array([r["shares"] for r in rows]); gn = {a: np.array([r["gains"][a] for r in rows]) for a in ACTIONS}
    out["association_spearman"] = {"pool_absence_share_vs_gain_expand": float(spearmanr(sh[:, 0], gn["expand"])[0]),
        "suppression_share_vs_gain_agg": float(spearmanr(sh[:, 2], gn["agg"])[0]), "selection_omission_share_vs_gain_cov": float(spearmanr(sh[:, 1], gn["cov"])[0])}
    out["cost_calibration_ensembles_evaluated"] = {"kpes": 1, "cal_acc": 4}
    per = {}
    for bn in BENCH:
        for k in KSET[bn]:
            m = np.array([(r["bench"] == bn and r["k"] == k) for r in rows])
            per[f"{bn}|k{k}"] = {"n": int(m.sum()), **{p: float(util[p][m].mean()) for p in pols},
                                 "kpes_choice_counts": {a: int(sum(r["kpes_choice"] == a for r, mm in zip(rows, m) if mm)) for a in ACTIONS},
                                 "oracle_choice_counts": {a: int(sum(r["oracle_choice"] == a for r, mm in zip(rows, m) if mm)) for a in ACTIONS},
                                 "kpes_hits_oracle": float(np.mean([r["kpes_choice"] == r["oracle_choice"] for r, mm in zip(rows, m) if mm]))}
    out["per_benchmark"] = per
    out["rows"] = rows
    by_reg = {}
    for a in ACTIONS:
        m = np.array([r["kpes_choice"] == a for r in rows])
        if m.sum():
            by_reg[a] = {"n": int(m.sum()), "kpes": float(util["kpes"][m].mean()), "cal_acc": float(util["cal_acc"][m].mean()), "base": float(util["base"][m].mean()),
                         **{f"always_{x}": float(util[f"always_{x}"][m].mean()) for x in ACTIONS}, "oracle": float(util["oracle"][m].mean())}
    out["by_diagnosed_regime"] = by_reg
    json.dump(out, open(HERE / f"e69_diagnosis_intervention{tag}.json", "w"), indent=1)
    print(json.dumps({k: out[k] for k in out if k not in ("per_benchmark",)}, indent=1))


if __name__ == "__main__":
    import sys
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 0, sys.argv[2] if len(sys.argv) > 2 else "")
