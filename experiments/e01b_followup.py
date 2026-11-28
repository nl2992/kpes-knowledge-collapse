"""E1 follow-ups on HELM MMLU.

--part irt      Does a latent-factor (IRT) model explain joint failure? Item parameters are
                cross-fitted: models go into 5 folds, item params come from the other 4
                folds, and abilities for in-fold models are fitted with items fixed. Subsets
                are drawn within a fold. Compares R_emp with R_pair (Ising) and R_IRT for d = 1, 2, 3.
--part subject  Higher-order ratio R_emp / R_pair inside each MMLU subject (k = 5), with
                question-level bootstrap CIs.
--part redux    Repeat the global comparison on questions MMLU-Redux marks as error-free
                vs flagged (needs data/raw/mmlu_redux and the question-text map).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from kpes.data import load_helm_mmlu
from kpes.dependence import collective_failure, maxent_allwrong_batch, pairwise_maxent_failure, pattern_index
from kpes.irt import fit_abilities, fit_irt, irt_collective_failure, irt_error_probs

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "e01b"


def part_irt(d, rng, ks=(3, 5, 8), n_per_fold=100, folds=5, dims=(1, 2, 3)):
    E = d.E.astype(float)
    A = 1 - E
    M = E.shape[1]
    fold_of = rng.permutation(np.arange(M) % folds)
    Q = {dim: np.zeros_like(E) for dim in dims}
    fit_quality = {}
    for f in range(folds):
        tr, te = np.where(fold_of != f)[0], np.where(fold_of == f)[0]
        for dim in dims:
            alpha, c, _ = fit_irt(A[:, tr], d=dim, seed=f)
            theta = fit_abilities(A[:, te], alpha, c)
            Q[dim][:, te] = irt_error_probs(alpha, c, theta)
        print(f"fold {f} fitted")
    for dim in dims:  # held-out log-loss and marginal calibration
        P = np.clip(Q[dim], 1e-6, 1 - 1e-6)
        fit_quality[dim] = {
            "heldout_logloss": float(-(E * np.log(P) + (1 - E) * np.log(1 - P)).mean()),
            "mean_abs_err_rate_gap": float(np.abs(P.mean(0) - E.mean(0)).mean()),
        }
    rows = []
    for k in ks:
        for f in range(folds):
            members = np.where(fold_of == f)[0]
            for _ in range(n_per_fold):
                S = tuple(sorted(rng.choice(members, k, replace=False)))
                row = dict(k=k, fold=f, S=[d.models[m] for m in S],
                           r_emp=collective_failure(E, S),
                           r_pair=pairwise_maxent_failure(E, S, iters=500, tol=1e-9))
                for dim in dims:
                    row[f"r_irt{dim}"] = irt_collective_failure(Q[dim], S)
                rows.append(row)
        print(f"k={k} done")
    df = pd.DataFrame(rows).drop_duplicates(subset=["k", "fold", "r_emp"])
    df.to_parquet(OUT / "irt_subsets.parquet")
    summ = {"fit_quality": fit_quality, "by_k": {}}
    for k in ks:
        s = df[df.k == k]
        entry = {"n_subsets": len(s), "median_r_emp": float(s.r_emp.median()),
                 "median_ratio_pair": float((s.r_emp / s.r_pair).median())}
        for dim in dims:
            r = s.r_emp / s[f"r_irt{dim}"]
            entry[f"median_ratio_irt{dim}"] = float(r.median())
            entry[f"q10_q90_ratio_irt{dim}"] = [float(r.quantile(.1)), float(r.quantile(.9))]
            entry[f"median_abs_log_ratio_irt{dim}"] = float(np.abs(np.log(r)).median())
        entry["median_abs_log_ratio_pair"] = float(np.abs(np.log(s.r_emp / s.r_pair)).median())
        summ["by_k"][k] = entry
    return summ


def part_subject(d, rng, k=5, n_subsets=20, n_boot=30):
    E = d.E
    M = E.shape[1]
    subsets = [tuple(sorted(rng.choice(M, k, replace=False))) for _ in range(n_subsets)]
    rows = []
    for subj in np.unique(d.groups):
        idx = np.where(d.groups == subj)[0]
        Es = E[idx]
        n = len(idx)

        def pooled(w=None):
            emp = sum(collective_failure(Es, S, w) for S in subsets)
            pair = sum(pairwise_maxent_failure(Es, S, iters=300, tol=1e-8, weights=w) for S in subsets)
            return emp, pair

        emp, pair = pooled()
        boots = []
        for _ in range(n_boot):
            w = rng.multinomial(n, np.full(n, 1 / n)).astype(float)
            e, p = pooled(w)
            boots.append(e / p if p > 0 else np.nan)
        lo, hi = np.nanpercentile(boots, [2.5, 97.5])
        rows.append(dict(subject=subj, n=n, r_emp=emp / n_subsets, r_pair=pair / n_subsets,
                         ratio=emp / pair if pair > 0 else np.nan, lo=lo, hi=hi))
        print(f"{subj:40s} n={n:5d} ratio={rows[-1]['ratio']:.3f} [{lo:.3f},{hi:.3f}]")
    df = pd.DataFrame(rows).sort_values("ratio")
    df.to_parquet(OUT / "subjects.parquet")
    return {
        "k": k, "n_subsets": n_subsets, "n_boot": n_boot, "n_subjects": len(df),
        "median_ratio": float(df.ratio.median()),
        "n_ci_above_1": int((df.lo > 1).sum()), "n_ci_below_1": int((df.hi < 1).sum()),
        "subjects_ci_above_1": df[df.lo > 1][["subject", "n", "ratio", "lo", "hi"]].to_dict("records"),
        "lowest5": df.head(5)[["subject", "ratio"]].to_dict("records"),
        "highest5": df.tail(5)[["subject", "ratio"]].to_dict("records"),
    }


def part_redux(d, rng, ks=(3, 5, 8), n_subsets=300):
    m = pd.read_parquet(HERE.parent / "data" / "processed" / "mmlu_redux_map.parquet")  # qid, ok(bool)
    ok = m.set_index("qid").reindex(d.qids)["ok"]
    out = {"n_matched": int(ok.notna().sum()), "n_ok": int((ok == True).sum()), "n_flagged": int((ok == False).sum()), "by_k": {}}  # noqa: E712
    M = d.E.shape[1]
    for k in ks:
        subsets = [tuple(sorted(rng.choice(M, k, replace=False))) for _ in range(n_subsets)]
        entry = {}
        for name, mask in [("ok", (ok == True).to_numpy()), ("flagged", (ok == False).to_numpy()), ("all_matched", ok.notna().to_numpy())]:  # noqa: E712
            Es = d.E[mask]
            r = [collective_failure(Es, S) / pairwise_maxent_failure(Es, S, iters=500, tol=1e-9) for S in subsets]
            entry[name] = {"n": int(mask.sum()), "median_ratio_pair": float(np.median(r)),
                           "median_r_emp": float(np.median([collective_failure(Es, S) for S in subsets]))}
        out["by_k"][k] = entry
        print(k, entry)
    return out


def _boot_weights(n, n_boot, rng):
    return rng.multinomial(n, np.full(n, 1 / n), size=n_boot).astype(float)  # (B, n)


def _pooled_ratios(E, Q, subsets, k, W):
    """Pooled-over-subsets R_emp, R_pair, R_irt for the point estimate (row 0) and each
    bootstrap weight row of W. Returns dict of (1 + B,) arrays plus max residual."""
    n = E.shape[0]
    Wall = np.vstack([np.ones((1, n)), W])
    tot = Wall.sum(1)
    emp = np.zeros(len(Wall)); pair = np.zeros(len(Wall)); irt = np.zeros(len(Wall))
    max_resid = 0.0
    for S in subsets:
        pat = pattern_index(E, S)
        onehot = np.zeros((n, 2 ** k)); onehot[np.arange(n), pat] = 1
        probs = (Wall @ onehot) / tot[:, None]
        r, resid, _ = maxent_allwrong_batch(probs, k, iters=1000, tol=1e-8)
        emp += probs[:, -1]
        pair += r
        irt += (Wall @ np.prod(Q[:, list(S)], axis=1)) / tot
        max_resid = max(max_resid, float(resid.max()))
    return emp, pair, irt, max_resid


def _r1_task(args):
    E, Q, subsets, k, n_boot, wseed = args
    W = _boot_weights(E.shape[0], n_boot, np.random.default_rng(wseed))
    return _pooled_ratios(E, Q, subsets, k, W)


def _ci(x):
    return [float(v) for v in np.percentile(x, [2.5, 97.5])]


def part_r1(d, rng, ks=(3, 5, 8), n_global=(100, 100, 20), k_subj=5, n_subj_sets=20, n_boot=1000, folds=5, workers=20):
    """R1: 2PL IRT (d=1, cross-fitted) vs pairwise max-ent vs empirical, globally and per
    subject, 1,000 question-level bootstrap resamples (IRT item parameters held fixed
    within the bootstrap; max-ent refitted in every resample, IPF capped at 1,000 sweeps), max-ent residuals logged."""
    E = d.E.astype(np.int8)
    A = 1.0 - E
    M = E.shape[1]
    fold_of = rng.permutation(np.arange(M) % folds)
    Q = np.zeros(E.shape)
    for f in range(folds):
        tr, te = np.where(fold_of != f)[0], np.where(fold_of == f)[0]
        alpha, c, _ = fit_irt(A[:, tr], d=1, seed=f)
        Q[:, te] = irt_error_probs(alpha, c, fit_abilities(A[:, te], alpha, c))
    print("IRT fitted")

    def draw(k, count):
        out = []
        for t in range(count):
            members = np.where(fold_of == t % folds)[0]
            out.append(tuple(sorted(rng.choice(members, k, replace=False))))
        return out

    res = {"n_boot": n_boot, "irt": "2PL (d=1), 5-fold cross-fitted over models", "global": {}, "subjects": []}
    from concurrent.futures import ProcessPoolExecutor
    subsets = draw(k_subj, n_subj_sets)
    subjects = list(np.unique(d.groups))
    global_sets = {k: draw(k, cnt) for k, cnt in zip(ks, n_global)}
    with ProcessPoolExecutor(workers) as ex:
        subj_tasks = []
        for si, subj in enumerate(subjects):
            idx = np.where(d.groups == subj)[0]
            subj_tasks.append(ex.submit(_r1_task, (E[idx], Q[idx], subsets, k_subj, n_boot, 1000 + si)))
        glob_tasks = {k: [ex.submit(_r1_task, (E, Q, [S], k, n_boot, 50 + k)) for S in global_sets[k]] for k in ks}
        for si, (subj, fut) in enumerate(zip(subjects, subj_tasks)):
            emp, pair, irt, mr = fut.result()
            rp, ri = emp / pair, emp / irt
            row = dict(subject=subj, n=int((d.groups == subj).sum()), R_emp=emp[0] / n_subj_sets, ratio_pair=rp[0],
                       ci_pair=_ci(rp[1:]), ratio_irt=ri[0], ci_irt=_ci(ri[1:]), max_maxent_residual=mr,
                       better_fit="irt" if abs(np.log(ri[0])) < abs(np.log(rp[0])) else "pairwise")
            res["subjects"].append(row)
            print(f"{subj:40s} n={row['n']:5d} pair={rp[0]:.3f} {row['ci_pair']} irt={ri[0]:.3f} {row['ci_irt']} -> {row['better_fit']}", flush=True)
        for k in ks:  # same bootstrap weights (seed 50 + k) across subsets of one k, so sums are paired
            parts = [f.result() for f in glob_tasks[k]]
            emp, pair, irt = (sum(p[i] for p in parts) for i in range(3))
            mr = max(p[3] for p in parts)
            cnt = len(parts)
            rp, ri = emp / pair, emp / irt
            res["global"][k] = {"n_subsets": cnt, "R_emp": emp[0] / cnt, "R_pair": pair[0] / cnt, "R_irt": irt[0] / cnt,
                                "ratio_pair": rp[0], "ci_pair": _ci(rp[1:]), "ratio_irt": ri[0], "ci_irt": _ci(ri[1:]),
                                "max_maxent_residual": mr}
            print(k, res["global"][k], flush=True)
    sj = res["subjects"]
    res["subject_summary"] = {
        "k": k_subj, "n_subsets": n_subj_sets, "n_subjects": len(sj),
        "better_fit_counts": {m: sum(r["better_fit"] == m for r in sj) for m in ("irt", "pairwise")},
        "n_emp_exceeds_both_ci_gt_1": sum(r["ci_pair"][0] > 1 and r["ci_irt"][0] > 1 for r in sj),
        "n_emp_exceeds_pair_ci_gt_1": sum(r["ci_pair"][0] > 1 for r in sj),
        "n_emp_exceeds_irt_ci_gt_1": sum(r["ci_irt"][0] > 1 for r in sj),
        "n_emp_below_pair_ci_lt_1": sum(r["ci_pair"][1] < 1 for r in sj),
        "n_emp_below_irt_ci_lt_1": sum(r["ci_irt"][1] < 1 for r in sj),
        "median_ratio_pair": float(np.median([r["ratio_pair"] for r in sj])),
        "median_ratio_irt": float(np.median([r["ratio_irt"] for r in sj])),
        "max_maxent_residual": max(r["max_maxent_residual"] for r in sj),
    }
    pd.DataFrame(sj).to_parquet(OUT / "r1_subjects.parquet")
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", choices=["irt", "subject", "redux", "r1"], required=True)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(args.seed)
    d = load_helm_mmlu()
    res = {"irt": part_irt, "subject": part_subject, "redux": part_redux, "r1": part_r1}[args.part](d, rng)
    (HERE / f"e01b_{args.part}_summary.json").write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    main()
