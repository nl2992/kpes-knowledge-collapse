"""E92: accuracy-floored coverage selection, protocol reports/upgrade_v4/e91_protocol.md (frozen before running). Writes experiments/e92_floored_coverage.json."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from e69_diagnosis_intervention import BENCH, KSET, sub, plurality_acc
from kpes.protocol import grouped_split, load_bench
from kpes.select.baselines import Cal, greedy_coverage, topk_accuracy

HERE = Path(__file__).resolve().parent; SEEDS = list(range(0, 5)) + list(range(10, 15)) + list(range(20, 25)); rng = np.random.default_rng(92)
B = {**BENCH, "mmlu_pro_P": "mmlu_pro_P", "mmlu_pro_S": "mmlu_pro_S"}; KS = {**KSET, "mmlu_pro_P": (3, 5), "mmlu_pro_S": (3, 5)}


def floored(cal_i, acc_i, k, delta):
    order = list(np.argsort(-acc_i)); cand = [j for j in order if acc_i[j] >= acc_i.max() - delta]
    if len(cand) <= k: return (cand + [j for j in order if j not in cand])[:k]
    C = Cal(sub(cal_i, np.array(cand))); loc = list(greedy_coverage(C, k)); S = [cand[i] for i in loc]
    if order[0] not in S: S[-1] = order[0]
    return S


def main():
    res = {}
    for name in B:
        b = load_bench(B[name]); M = len(b.models); rows = []; sp = {}
        for k in KS[name]:
            for seed in SEEDS:
                if seed not in sp: a, c = grouped_split(b, seed); sp[seed] = (b.subset(a), b.subset(c))
                cal, test = sp[seed]; r = np.random.default_rng(6900 + seed)
                for p in range(10):
                    init = np.sort(r.choice(M, max(k + 2, M // 2), replace=False)); ci, ti = sub(cal, init), sub(test, init); acc = 1 - ci.E.mean(0)
                    S_top = list(topk_accuracy(Cal(ci), k)); S_cov = list(greedy_coverage(Cal(ci), k)); S3 = floored(ci, acc, k, 0.03); S6 = floored(ci, acc, k, 0.06)
                    u = {x: float(plurality_acc(ti, S, acc).mean()) for x, S in (("base", S_top), ("cov", S_cov), ("floor03", S3), ("floor06", S6))}
                    rows.append({"k": k, "seed": seed, "util": u})
        U = {p: np.array([r["util"][p] for r in rows]) for p in rows[0]["util"]}; cl = np.array([f'{r["k"]}|{r["seed"]}' for r in rows]); ucl = np.unique(cl)

        def boot(x, y, Bn=2000):
            v = []
            for _ in range(Bn):
                pick = rng.choice(len(ucl), len(ucl)); idx = np.concatenate([np.flatnonzero(cl == ucl[i]) for i in pick]); v.append(100 * (U[x][idx].mean() - U[y][idx].mean()))
            return float(100 * (U[x].mean() - U[y].mean())), [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]
        res[name] = {"n_scenarios": len(rows), "mean_acc": {p: float(U[p].mean()) for p in U}, **{f"{x}_minus_base": boot(x, "base") for x in ("cov", "floor03", "floor06")}}
        print(name, {k: [round(res[name][k][0], 2), [round(t, 2) for t in res[name][k][1]]] for k in res[name] if k.endswith("_base")}, flush=True)
    json.dump(res, open(HERE / "e92_floored_coverage.json", "w"), indent=1)


if __name__ == "__main__":
    main()
