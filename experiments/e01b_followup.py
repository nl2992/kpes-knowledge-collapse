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
from kpes.dependence import collective_failure, pairwise_maxent_failure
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", choices=["irt", "subject", "redux"], required=True)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(args.seed)
    d = load_helm_mmlu()
    res = {"irt": part_irt, "subject": part_subject, "redux": part_redux}[args.part](d, rng)
    (HERE / f"e01b_{args.part}_summary.json").write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    main()
