"""E74 generation: corrected action-outcome table with calibration-only features, costs and timings (reports/upgrade_v4/e74_protocol.md).
Writes experiments/e74_action_table.json. python experiments/e74_action_table.py"""
import json, time, sys
from pathlib import Path
import numpy as np
from e69_diagnosis_intervention import BENCH, KSET, ACTIONS, sub, plurality_acc, weighted_acc
from kpes.protocol import grouped_split, load_bench
from kpes.select.baselines import Cal, greedy_coverage, topk_accuracy

HERE = Path(__file__).resolve().parent
SEEDS = list(range(0, 5)) + list(range(10, 15)) + list(range(20, 25))
cache = {n: load_bench(BENCH[n]) for n in BENCH}
splits = {}


def scenario(name, k, seed, init):
    b = cache[name]
    if (name, seed) not in splits:
        a, c = grouped_split(b, seed); splits[(name, seed)] = (b.subset(a), b.subset(c))
    cal, test = splits[(name, seed)]
    M = len(b.models); ncal = cal.n
    cal_i, test_i = sub(cal, init), sub(test, init)
    acc_i, acc_f = 1.0 - cal_i.E.mean(0), 1.0 - cal.E.mean(0)
    t0 = time.process_time()
    C_i = Cal(cal_i); S_top = list(topk_accuracy(C_i, k))
    pool_cov = (cal_i.E == 0).any(1); cov = (cal_i.E[:, S_top] == 0).any(1)
    acc_base = plurality_acc(cal_i, S_top, acc_i).mean(); err = 1 - acc_base
    pa, so, su = 1 - pool_cov.mean(), pool_cov.mean() - cov.mean(), cov.mean() - acc_base
    sh = np.array([pa, so, su]) / err if err > 0 else np.zeros(3)
    t_diag = time.process_time() - t0
    Ef = cal_i.E[:, S_top].astype(float); Ef -= Ef.mean(0); sd = Ef.std(0); sd[sd == 0] = 1
    phi = (Ef.T @ Ef) / ncal / np.outer(sd, sd); dep = float(phi[np.triu_indices(k, 1)].mean())
    sel_acc = acc_i[S_top]
    feats = {"mean_pool_acc": float(acc_i.mean()), "max_pool_acc": float(acc_i.max()), "mean_sel_acc": float(sel_acc.mean()), "spread_sel_acc": float(sel_acc.std()),
             "dep": dep, "k": k, "n_init": len(init), "n_pool": M, "base_cal_acc": float(acc_base), "err": float(err)}
    t0 = time.process_time()
    C_f = Cal(cal)
    S_cov = list(greedy_coverage(C_i, k)); S_exp = list(topk_accuracy(C_f, k))
    ca = {"expand": plurality_acc(cal, S_exp, acc_f).mean(), "cov": plurality_acc(cal_i, S_cov, acc_i).mean(),
          "agg": weighted_acc(cal_i, cal_i, S_top).mean(), "joint": weighted_acc(cal_i, cal_i, S_cov).mean()}
    t_cal = time.process_time() - t0
    ta = {"expand": plurality_acc(test, S_exp, acc_f).mean(), "cov": plurality_acc(test_i, S_cov, acc_i).mean(),
          "agg": weighted_acc(cal_i, test_i, S_top).mean(), "joint": weighted_acc(cal_i, test_i, S_cov).mean(),
          "base": plurality_acc(test_i, S_top, acc_i).mean(), "single": 1 - test_i.E[:, int(np.argmax(acc_i))].mean()}
    return {"bench": name, "k": k, "seed": seed, "shares": [float(x) for x in sh], "rates": [float(pa), float(so), float(su)], "feats": feats,
            "test": {a: float(v) for a, v in ta.items()}, "cal": {a: float(v) for a, v in ca.items()}, "ncal": int(ncal),
            "t_diag": t_diag, "t_cal": t_cal, "init": [int(x) for x in init]}


rows = []
for name in BENCH:
    M = len(cache[name].models)
    for k in KSET[name]:
        for seed in SEEDS:
            rng = np.random.default_rng(6900 + seed)
            for r in range(10):
                init = np.sort(rng.choice(M, max(k + 2, M // 2), replace=False))
                rows.append({"pool": r, **scenario(name, k, seed, init)})
    print(name, len(rows), flush=True)
json.dump({"rows": rows}, open(HERE / "e74_action_table.json", "w"))
