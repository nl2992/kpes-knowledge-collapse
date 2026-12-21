"""E90 analysis (H1, H2, H3, H5): protocol reports/upgrade_v4/e90_protocol.md. Needs data/processed/mmlu_pro_{all,P,S}_bench.npz from e90_build_bench.py.
Writes experiments/e90_analysis.json. python experiments/e90_analysis.py"""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from e69_diagnosis_intervention import sub, plurality_acc, weighted_acc, ACTIONS
from kpes.protocol import grouped_split, load_bench
from kpes.select.baselines import Cal, greedy_coverage, topk_accuracy

HERE = Path(__file__).resolve().parent
SEEDS = list(range(0, 5)) + list(range(10, 15)) + list(range(20, 25)); SETS = {"P": "mmlu_pro_P", "S": "mmlu_pro_S", "all": "mmlu_pro_all"}
rng = np.random.default_rng(90)


def scenario(b, k, seed, init, splits):
    if seed not in splits:
        a, c = grouped_split(b, seed); splits[seed] = (b.subset(a), b.subset(c))
    cal, test = splits[seed]; cal_i, test_i = sub(cal, init), sub(test, init)
    acc_i, acc_f = 1.0 - cal_i.E.mean(0), 1.0 - cal.E.mean(0)
    C_i, C_f = Cal(cal_i), Cal(cal)
    S_top = list(topk_accuracy(C_i, k)); S_cov = list(greedy_coverage(C_i, k)); S_exp = list(topk_accuracy(C_f, k))
    pool_cov = (cal_i.E == 0).any(1); cov = (cal_i.E[:, S_top] == 0).any(1)
    acc_base = plurality_acc(cal_i, S_top, acc_i).mean(); err = 1 - acc_base
    pa, so, su = 1 - pool_cov.mean(), pool_cov.mean() - cov.mean(), cov.mean() - acc_base
    sh = np.array([pa, so, su]) / err if err > 0 else np.zeros(3)
    ta = {"expand": plurality_acc(test, S_exp, acc_f).mean(), "cov": plurality_acc(test_i, S_cov, acc_i).mean(),
          "agg": weighted_acc(cal_i, test_i, S_top).mean(), "joint": weighted_acc(cal_i, test_i, S_cov).mean(),
          "base": plurality_acc(test_i, S_top, acc_i).mean(), "single": 1 - test_i.E[:, int(np.argmax(acc_i))].mean()}
    ca = {"expand": plurality_acc(cal, S_exp, acc_f).mean(), "cov": plurality_acc(cal_i, S_cov, acc_i).mean(),
          "agg": weighted_acc(cal_i, cal_i, S_top).mean(), "joint": weighted_acc(cal_i, cal_i, S_cov).mean()}
    v2 = "expand" if sh[0] >= 0.50 else "agg"; cal_choice = max(ca, key=ca.get)
    u = {a: float(ta[a]) for a in ACTIONS}
    return {"k": k, "seed": seed, "shares": [float(x) for x in sh], "v2": v2, "cal_choice": cal_choice,
            "util": {"v2": u[v2], "cal_acc": u[cal_choice], "base": float(ta["base"]), "single": float(ta["single"]), **{f"always_{a}": u[a] for a in ACTIONS}},
            "pool_cov_test": float((test_i.E == 0).any(1).mean())}


def boot(rows, fn, B=2000):
    cl = np.array([f'{r["k"]}|{r["seed"]}' for r in rows]); ucl = np.unique(cl); v = []
    for _ in range(B):
        pick = rng.choice(len(ucl), len(ucl)); idx = np.concatenate([np.flatnonzero(cl == ucl[i]) for i in pick]); v.append(fn(idx))
    return float(fn(np.arange(len(rows)))), [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]


def decomposition(b, seeds=(0, 1, 2, 3, 4)):
    out = {}
    for k in (3, 5, 8):
        rs = []
        for seed in seeds:
            a, c = grouped_split(b, seed); cal, test = b.subset(a), b.subset(c); C = Cal(cal); S = list(topk_accuracy(C, k)); acc = 1 - cal.E.mean(0)
            pc = (test.E == 0).any(1); cv = (test.E[:, S] == 0).any(1); v = plurality_acc(test, S, acc)
            rs.append([1 - pc.mean(), pc.mean() - cv.mean(), cv.mean() - v.mean(), v.mean()])
        m = np.mean(rs, 0); out[f"k{k}"] = {"pool_absence": float(m[0]), "selection_omission": float(m[1]), "suppression": float(m[2]), "plurality_acc": float(m[3])}
    return out


def main():
    res = {}
    for tag, name in SETS.items():
        b = load_bench(name); M = len(b.models); rows = []; splits = {}
        for k in (3, 5):
            for seed in SEEDS:
                r = np.random.default_rng(6900 + seed)
                for p in range(10):
                    init = np.sort(r.choice(M, max(k + 2, M // 2), replace=False)); rows.append({"pool": p, **scenario(b, k, seed, init, splits)})
        U = {p: np.array([r["util"][p] for r in rows]) for p in rows[0]["util"]}
        d = lambda x, y: (lambda i: 100 * (U[x][i].mean() - U[y][i].mean()))
        out = {"n_items": int(b.n), "n_scenarios": len(rows), "models": b.models, "mean_acc": {p: float(U[p].mean()) for p in U},
               "H1_v2_minus_cal_acc_pp": boot(rows, d("v2", "cal_acc")), "H1_v2_minus_base_pp": boot(rows, d("v2", "base")),
               "H2_cov_minus_base_pp": boot(rows, d("always_cov", "base")), "H2_cov_minus_base_by_k": {},
               "H5_agg_minus_base_pp": boot(rows, d("always_agg", "base")), "expand_minus_base_pp": boot(rows, d("always_expand", "base")),
               "v2_choice_counts": {a: int(sum(r["v2"] == a for r in rows)) for a in ("expand", "agg")}, "mean_shares": np.mean([r["shares"] for r in rows], 0).tolist(),
               "decomposition": decomposition(b)}
        for k in (3, 5):
            idx = np.array([r["k"] == k for r in rows]); out["H2_cov_minus_base_by_k"][f"k{k}"] = float(100 * (U["always_cov"][idx].mean() - U["base"][idx].mean()))
        out["H2_share_cells_cov_not_better"] = float(np.mean([np.mean([U["always_cov"][i] <= U["base"][i] + 0.005 for i in np.flatnonzero((np.array([r['k'] for r in rows]) == k) & (np.array([r['seed'] for r in rows]) == s))]) for k in (3, 5) for s in SEEDS]))
        res[tag] = out; print(tag, json.dumps({k: out[k] for k in out if k.startswith("H") or k in ("mean_acc", "v2_choice_counts", "mean_shares")}, indent=1), flush=True)
    json.dump(res, open(HERE / "e90_analysis.json", "w"), indent=1)


if __name__ == "__main__":
    main()
