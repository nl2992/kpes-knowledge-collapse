"""E82: coverage-transition cohorts. Compares top-k accuracy selection with greedy coverage selection (same plurality aggregator, calibration-only rankings) on the same
held-out questions and splits delta A = delta C - delta L into four cohorts (newly covered, coverage lost, persistently covered, persistently uncovered), with correct supporters,
largest wrong bloc and ties. Protocol reports/upgrade_v4/e82_protocol.md. Writes experiments/e82_coverage_transition.json."""
import json
from pathlib import Path
import numpy as np
from e68_regime_map import vote
from kpes.protocol import grouped_split, load_bench
from kpes.select.baselines import Cal, greedy_coverage, topk_accuracy

HERE = Path(__file__).resolve().parent
BENCH = {"helm_mmlu": ("helm_mmlu", (3, 5, 8)), "lrb_small": ("llmrouterbench", (3, 5, 8)), "lrb_flagship": ("llmrouterbench_flagship", (3, 5, 8)), "culturalbench": ("culturalbench", (3, 5, 8))}
SEEDS = range(5)


def ens_stats(b, S, accA):
    S = [S[i] for i in np.argsort(-accA[S])]
    codes, E = b.codes[:, S], b.E[:, S]; n, k = codes.shape
    valid = (codes >= 0) & (codes != b.invalid) if b.invalid >= 0 else codes >= 0
    corr, elig = vote(codes, E, np.arange(k, dtype=float), b.invalid)
    m = ((E == 0) & valid).sum(1)
    w = np.zeros(n)
    for j in range(k):
        wrong = valid[:, j] & (E[:, j] != 0)
        same = ((codes == codes[:, [j]]) & valid & (E != 0)).sum(1)
        w = np.maximum(w, np.where(wrong, same, 0))
    c = np.zeros(n)
    for j in range(k):
        right = valid[:, j] & (E[:, j] == 0)
        same = ((codes == codes[:, [j]]) & valid & (E == 0)).sum(1)
        c = np.maximum(c, np.where(right, same, 0))
    tie = (c > 0) & (c == w)
    return corr, elig.astype(bool), m, w, tie


res = {}
for name, (bn, ks) in BENCH.items():
    b = load_bench(bn)
    for k in ks:
        if len(b.models) < k + 1: continue
        acc = {c: {"n": 0, "dA": 0.0, "dC": 0.0, "dL": 0.0, "m_old": [], "m_new": [], "w_old": [], "w_new": [], "tie_old": [], "tie_new": [], "acc_old": [], "acc_new": [], "supp_old": 0.0, "supp_new": 0.0, "cov_old": 0.0, "cov_new": 0.0} for c in ("newly_covered", "coverage_lost", "persistently_covered", "persistently_uncovered")}
        tot = {"n": 0, "dA": 0.0, "dC": 0.0, "dL": 0.0}
        for seed in SEEDS:
            ia, ic = grouped_split(b, seed); cal, test = b.subset(ia), b.subset(ic)
            accA = 1 - cal.E.mean(0); C = Cal(cal)
            So, Sn = list(topk_accuracy(C, k)), list(greedy_coverage(C, k))
            co, eo, mo, wo, to = ens_stats(test, So, accA); cn, en, mn, wn, tn = ens_stats(test, Sn, accA)
            cov_o, cov_n = (test.E[:, So] == 0).any(1), (test.E[:, Sn] == 0).any(1)
            n = test.n; tot["n"] += n; tot["dA"] += cn.sum() - co.sum(); tot["dC"] += cov_n.sum() - cov_o.sum(); tot["dL"] += (cov_n & (cn == 0)).sum() - (cov_o & (co == 0)).sum()
            for cname, msk in (("newly_covered", ~cov_o & cov_n), ("coverage_lost", cov_o & ~cov_n), ("persistently_covered", cov_o & cov_n), ("persistently_uncovered", ~cov_o & ~cov_n)):
                a = acc[cname]; a["n"] += int(msk.sum())
                a["dA"] += float(cn[msk].sum() - co[msk].sum()); a["dC"] += float(cov_n[msk].sum() - cov_o[msk].sum()); a["dL"] += float((cov_n[msk] & (cn[msk] == 0)).sum() - (cov_o[msk] & (co[msk] == 0)).sum())
                for key, arr in (("m_old", mo), ("m_new", mn), ("w_old", wo), ("w_new", wn), ("tie_old", to), ("tie_new", tn), ("acc_old", co), ("acc_new", cn)):
                    a[key].append((float(arr[msk].sum()), int(msk.sum())))
                a["cov_old"] += float(cov_o[msk].sum()); a["cov_new"] += float(cov_n[msk].sum()); a["supp_old"] += float((cov_o[msk] & (co[msk] == 0)).sum()); a["supp_new"] += float((cov_n[msk] & (cn[msk] == 0)).sum())
        out = {"n_question_splits": tot["n"], "delta_accuracy_pp": 100 * tot["dA"] / tot["n"], "delta_coverage_pp": 100 * tot["dC"] / tot["n"], "delta_suppression_pp": 100 * tot["dL"] / tot["n"], "cohorts": {}}
        for cname, a in acc.items():
            nn = max(a["n"], 1); mean = lambda lst: float(sum(x for x, _ in lst) / nn)
            out["cohorts"][cname] = {"share_of_questions_pct": 100 * a["n"] / tot["n"], "contrib_dA_pp": 100 * a["dA"] / tot["n"], "contrib_dC_pp": 100 * a["dC"] / tot["n"], "contrib_dL_pp": 100 * a["dL"] / tot["n"],
                                     "mean_correct_supporters_old": mean(a["m_old"]), "mean_correct_supporters_new": mean(a["m_new"]), "mean_largest_wrong_bloc_old": mean(a["w_old"]), "mean_largest_wrong_bloc_new": mean(a["w_new"]),
                                     "tie_rate_old": mean(a["tie_old"]), "tie_rate_new": mean(a["tie_new"]), "accuracy_old": mean(a["acc_old"]), "accuracy_new": mean(a["acc_new"]),
                                     "retention_old": (1 - a["supp_old"] / a["cov_old"]) if a["cov_old"] else None, "retention_new": (1 - a["supp_new"] / a["cov_new"]) if a["cov_new"] else None}
        res[f"{name}|k{k}"] = out; print(name, k, round(out["delta_accuracy_pp"], 2), round(out["delta_coverage_pp"], 2), round(out["delta_suppression_pp"], 2), flush=True)
json.dump(res, open(HERE / "e82_coverage_transition.json", "w"), indent=1)
