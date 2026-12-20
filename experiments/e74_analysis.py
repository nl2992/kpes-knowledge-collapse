"""E74 analysis: tournament (8), incremental value of the diagnosis (9), stage-action map (10), cost frontier (11). Protocol reports/upgrade_v4/e74_protocol.md."""
import json
from pathlib import Path
import numpy as np
from scipy.stats import spearmanr
from sklearn.ensemble import GradientBoostingRegressor

HERE = Path(__file__).resolve().parent
rows = json.load(open(HERE / "e74_action_table.json"))["rows"]
A = ["expand", "cov", "agg", "joint"]; BN = ["helm_mmlu", "lrb_small", "lrb_flagship", "culturalbench"]
n = len(rows); rng = np.random.default_rng(74)
T = np.array([[r["test"][a] for a in A] for r in rows]); base = np.array([r["test"]["base"] for r in rows]); single = np.array([r["test"]["single"] for r in rows])
CA = np.array([[r["cal"][a] for a in A] for r in rows]); G = T - base[:, None]; oracle = T.max(1)
SH = np.array([r["shares"] for r in rows]); bench = np.array([r["bench"] for r in rows]); seed = np.array([r["seed"] for r in rows]); kk = np.array([r["k"] for r in rows])
FC = ["mean_pool_acc", "max_pool_acc", "mean_sel_acc", "spread_sel_acc", "dep", "k", "n_init", "n_pool", "base_cal_acc"]
XC = np.array([[r["feats"][f] for f in FC] for r in rows]); OH = np.array([[b == x for x in BN] for b in bench], float)
cl = np.array([f"{r['bench']}|{r['k']}|{r['seed']}" for r in rows])
ncal = np.array([r["ncal"] for r in rows]); n_init = XC[:, FC.index("n_init")]; n_pool = XC[:, FC.index("n_pool")]


def boot(fn, idx, B=1000):
    c = cl[idx]; u = np.unique(c); pos = {x: np.flatnonzero(c == x) for x in u}; v = []
    for _ in range(B):
        sel = np.concatenate([pos[x] for x in rng.choice(u, len(u))]); v.append(fn(idx[sel]))
    return [float(fn(idx)), [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]]


# ---------- E74-8 tournament ----------
ch_v2 = np.where(SH[:, 0] >= 0.5, 0, 2)                      # expand else agg
ch_cal = CA.argmax(1)
U = {"diagnosis_v2": T[np.arange(n), ch_v2], "cal_acc": T[np.arange(n), ch_cal], "random": T.mean(1), "status_quo": base, "strongest_single": single, "oracle": oracle,
     **{f"always_{a}": T[:, i] for i, a in enumerate(A)}}
R = {k: oracle - v for k, v in U.items()}
allidx = np.arange(n)
out = {"n": n, "mean_util": {k: float(v.mean()) for k, v in U.items()}, "mean_regret": {k: float(v.mean()) for k, v in R.items()}}
best_fixed = max([f"always_{a}" for a in A], key=lambda p: U[p].mean()); out["strongest_fixed"] = best_fixed
out["tournament"] = {
    "regret_reduction_vs_cal_acc": boot(lambda i: 1 - R["diagnosis_v2"][i].mean() / R["cal_acc"][i].mean(), allidx),
    "diag_minus_cal_acc_pp": boot(lambda i: 100 * (U["diagnosis_v2"][i].mean() - U["cal_acc"][i].mean()), allidx),
    "diag_minus_strongest_fixed_pp": boot(lambda i: 100 * (U["diagnosis_v2"][i].mean() - U[best_fixed][i].mean()), allidx),
    "diag_minus_status_quo_pp": boot(lambda i: 100 * (U["diagnosis_v2"][i].mean() - base[i].mean()), allidx),
    "diag_minus_single_pp": boot(lambda i: 100 * (U["diagnosis_v2"][i].mean() - single[i].mean()), allidx)}
# ---------- E74-11 cost ----------
cost = {"diagnosis_v2": ncal * np.where(ch_v2 == 0, n_pool, n_init), "cal_acc": ncal * n_pool, "always_expand": ncal * n_pool,
        "always_agg": ncal * n_init, "always_cov": ncal * n_init, "always_joint": ncal * n_init}
out["cost_member_outputs_mean"] = {k: float(v.mean()) for k, v in cost.items()}
out["cost"] = {"saving_vs_cal_acc_all": float(1 - cost["diagnosis_v2"].sum() / cost["cal_acc"].sum()),
               "cpu_seconds_diag_mean": float(np.mean([r["t_diag"] for r in rows])), "cpu_seconds_four_candidate_eval_mean": float(np.mean([r["t_cal"] for r in rows])), "per_benchmark": {}}
for b in BN:
    m = bench == b
    out["cost"]["per_benchmark"][b] = {"saving_vs_cal_acc": float(1 - cost["diagnosis_v2"][m].sum() / cost["cal_acc"][m].sum()),
        "acc_diff_pp": float(100 * (U["diagnosis_v2"][m].mean() - U["cal_acc"][m].mean())), "ci": boot(lambda i: 100 * (U["diagnosis_v2"][i].mean() - U["cal_acc"][i].mean()), np.flatnonzero(m))[1],
        "expand_share": float((ch_v2[m] == 0).mean())}
# ---------- E74-9 incremental value ----------
def gb(): return GradientBoostingRegressor(n_estimators=150, max_depth=2, learning_rate=0.05, subsample=0.8, random_state=0)


def policy_regret(Xtr_fn, tr, te, Xte_fn=None):
    Xtr, Xte = Xtr_fn(tr), (Xte_fn or Xtr_fn)(te)
    P = np.column_stack([gb().fit(Xtr, G[tr, j]).predict(Xte) for j in range(4)])
    return oracle[te] - T[te, P.argmax(1)] if False else None, P.argmax(1)


def run_setting(tr, te, with_bench):
    ext = (lambda X, i: np.column_stack([X[i], OH[i]])) if with_bench else (lambda X, i: X[i])
    res = {}
    def fit_pred(Ftr, Fte):
        P = np.column_stack([gb().fit(Ftr, G[tr, j]).predict(Fte) for j in range(4)]); return T[te, P.argmax(1)]
    res["C"] = fit_pred(ext(XC, tr), ext(XC, te))
    XCD = np.column_stack([XC, SH])
    res["C+D"] = fit_pred(ext(XCD, tr), ext(XCD, te))
    sh_ut = []
    for s in range(5):
        r2 = np.random.default_rng(100 + s); Sh = SH.copy()
        for b in BN:
            ix = np.flatnonzero(bench == b); Sh[ix] = SH[r2.permutation(ix)]
        X2 = np.column_stack([XC, Sh]); sh_ut.append(fit_pred(ext(X2, tr), ext(X2, te)))
    res["C+shuffled D"] = np.mean(sh_ut, 0)
    if with_bench: res["benchmark only"] = fit_pred(OH[tr], OH[te])
    res["D only"] = fit_pred(SH[tr], SH[te])
    return res


settings = {}
for b in BN:
    tr, te = np.flatnonzero(bench != b), np.flatnonzero(bench == b)
    settings[f"hold_out_{b}"] = (tr, te, False)
settings["seeds_0_14_to_20_24"] = (np.flatnonzero(seed < 20), np.flatnonzero(seed >= 20), True)
inc = {}
for nm, (tr, te, wb) in settings.items():
    u = run_setting(tr, te, wb); r = {k: oracle[te] - v for k, v in u.items()}
    cll = cl[te]; uc = np.unique(cll); pos = {x: np.flatnonzero(cll == x) for x in uc}
    def bfn(fn, B=1000):
        v = []
        for _ in range(B):
            s = np.concatenate([pos[x] for x in rng.choice(uc, len(uc))]); v.append(fn(s))
        return [float(fn(np.arange(len(te)))), [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]]
    inc[nm] = {"n": int(len(te)), "mean_util": {k: float(v.mean()) for k, v in u.items()}, "mean_regret": {k: float(v.mean()) for k, v in r.items()},
               "oracle": float(oracle[te].mean()), "status_quo": float(base[te].mean()), "diagnosis_v2": float(U["diagnosis_v2"][te].mean()), "cal_acc": float(U["cal_acc"][te].mean()),
               "regret_reduction_CD_vs_C": bfn(lambda s: 1 - r["C+D"][s].mean() / r["C"][s].mean()),
               "regret_reduction_CD_vs_shuffled": bfn(lambda s: 1 - r["C+D"][s].mean() / r["C+shuffled D"][s].mean()),
               "acc_diff_CD_minus_C_pp": bfn(lambda s: 100 * (u["C+D"][s].mean() - u["C"][s].mean()))}
out["incremental_value"] = inc
# ---------- E74-10 stage-action map ----------
pairs = {"pool_absence->expand": (0, 0), "selection_omission->cov": (1, 1), "suppression->agg": (2, 2)}
sam = {}
for nm, (si, ai) in pairs.items():
    cells = {}
    for b in BN:
        for k in sorted(set(kk[bench == b])):
            m = np.flatnonzero((bench == b) & (kk == k))
            rho = float(spearmanr(SH[m, si], G[m, ai])[0]); v = []
            sd = np.unique(seed[m])
            for _ in range(500):
                s = np.concatenate([m[seed[m] == x] for x in rng.choice(sd, len(sd))]); v.append(spearmanr(SH[s, si], G[s, ai])[0])
            lo, hi = np.nanpercentile(v, [2.5, 97.5]); cells[f"{b}|k{k}"] = {"rho": rho, "ci": [float(lo), float(hi)], "positive_sig": bool(lo > 0)}
    sam[nm] = {"cells": cells, "n_positive_sig": int(sum(c["positive_sig"] for c in cells.values())), "n_cells": len(cells),
               "n_negative_sig": int(sum(c["ci"][1] < 0 for c in cells.values()))}
out["stage_action_map"] = sam
json.dump(out, open(HERE / "e74_analysis.json", "w"), indent=1)
print(json.dumps(out, indent=1))
