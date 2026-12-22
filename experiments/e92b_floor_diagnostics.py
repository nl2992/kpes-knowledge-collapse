"""E92b: diagnostics for the E92 selectors on the same scenarios (no new selection rules): overall and worst-group oracle coverage, conditional retention (accuracy / coverage),
models replaced relative to top-k and share of scenarios whose selected set differs from top-k. Writes experiments/e92b_floor_diagnostics.json."""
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
                    sets = {"base": S_top, "cov": S_cov, "floor03": S3, "floor06": S6}; g = ti.g; gs = np.unique(g)
                    d = {}
                    for x, S in sets.items():
                        covq = (ti.E[:, S] == 0).any(1); accq = plurality_acc(ti, S, acc)
                        d[x] = {"acc": float(accq.mean()), "cov": float(covq.mean()), "worst_cov": float(min(covq[g == q].mean() for q in gs)), "retention": float(accq.mean() / max(covq.mean(), 1e-9)),
                                "replaced": float(len(set(S_top) - set(S))), "differs": float(set(S) != set(S_top))}
                    rows.append({"k": k, "seed": seed, "d": d})
        res[name] = {"n_scenarios": len(rows), **{x: {m: float(np.mean([r["d"][x][m] for r in rows])) for m in rows[0]["d"][x]} for x in ("base", "cov", "floor03", "floor06")}}
        print(name, json.dumps({x: {m: round(v, 4) for m, v in res[name][x].items()} for x in ("base", "cov", "floor03", "floor06")}), flush=True)
    json.dump(res, open(HERE / "e92b_floor_diagnostics.json", "w"), indent=1)


if __name__ == "__main__":
    main()
