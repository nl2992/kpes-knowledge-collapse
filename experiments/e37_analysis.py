"""E37 confirmation analysis, exactly per reports/kpes_rc_protocol.md. Fit R3p on `fit`, certify threshold on `cal` (fixed-sequence, one-sided 95% cluster-robust LCB on per-item gain > 0, fallback plurality),
evaluate on `test`; regimes U (unseen families) and S (seen families); baselines chosen on fit+cal (macro accuracy), not on test. Paired cluster Poisson bootstrap, 2,000 reps, seed 20261211."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(Path(__file__).parent))
import e23_reanalysis as e23  # noqa: E402
from kpes.aggregate import Plurality, correct_of  # noqa: E402
from kpes.retention import ProbAverage, ProbStacker, _group_acc, _softmax  # noqa: E402
from kpes.select import baselines as bl  # noqa: E402
REG = {"U": ["granite-3.3-2b-instruct", "Falcon3-3B-Instruct", "SmolLM2-1.7B-Instruct"], "S": ["Qwen2.5-3B-Instruct", "Phi-4-mini-instruct", "SmolLM3-3B"]}
s = pd.read_parquet(ROOT / "experiments/blend/e37_sample.parquet"); s["gold"] = s.answer.astype(int)
def sub(b, idx): o = b.subset(idx); o.L = b.L[idx]; o.cluster = b.cluster[idx]; return o
def getL(models, part_df, sp): return np.stack([np.array([json.load(open(ROOT / "data/raw/include_e37" / m / f"{sp}.json"))[i] for i in part_df.item_id]) for m in models], 1)
def votes(b, S, w):
    V = np.zeros((b.n, 4))
    for j, m in enumerate(S): V[np.arange(b.n), b.codes[:, m]] += w[:, j]
    return V
out = {}
for reg, models in REG.items():
    e23.POOL = models; S = [0, 1, 2]
    dv = s[s.split == "dev"].reset_index(drop=True); te_df = s[s.split == "test"].reset_index(drop=True)
    bd = e23.make(dv, getL(models, dv, "dev"), "language", "gold", "cluster"); bt = e23.make(te_df, getL(models, te_df, "test"), "language", "gold", "cluster")
    fit = np.flatnonzero(dv.part == "fit"); cal = np.flatnonzero(dv.part == "cal"); fc = np.arange(bd.n)
    # --- KPES-RC: stacker on fit; threshold certified on cal
    st = ProbStacker().fit(sub(bd, fit), S); acc_fit = 1 - sub(bd, fit).E.mean(0)
    def scores(b):
        base = Plurality().fit(sub(bd, fit), S).predict(b); qid, cand, p = st.predict_scores(b); d = {}
        for i, a, sc in zip(qid, cand, p):
            r = d.setdefault(i, {"p0": 0.0, "a1": -1, "p1": -1.0})
            if a == base[i]: r["p0"] = sc
            elif sc > r["p1"]: r["a1"], r["p1"] = a, sc
        dp = np.full(b.n, -np.inf); a1 = np.full(b.n, -1)
        for i, r in d.items():
            if r["a1"] >= 0: dp[i], a1[i] = r["p1"] - r["p0"], r["a1"]
        return base, dp, a1
    bc = sub(bd, cal); basec, dpc, a1c = scores(bc)
    okb = correct_of(bc, basec, S, acc_fit); alt = np.where(a1c >= 0, a1c, basec); oka = correct_of(bc, alt, S, acc_fit); gc = oka.astype(float) - okb.astype(float)
    cl = bc.cluster; taus = np.unique(np.r_[np.quantile(dpc[np.isfinite(dpc)], np.linspace(0.95, 0.0, 20)), 0.0]); taus = taus[taus >= 0][::-1] if (taus >= 0).any() else np.array([0.0])
    def lcb(tau):
        x = np.where(dpc > tau, gc, 0.0); u = np.unique(cl); sums = np.array([x[cl == c].sum() for c in u]); cnt = np.array([(cl == c).sum() for c in u]); m = len(x); mean = x.sum() / m
        return mean - 1.645 * np.sqrt(((sums - mean * cnt) ** 2).sum() / m ** 2)
    chosen = np.inf
    for t in taus:
        if lcb(t) > 0: chosen = t
        else: break
    # --- test predictions
    base, dp, a1 = scores(bt); pred_rc = np.where(dp > chosen, a1, base) if np.isfinite(chosen) else base
    P = {"plurality": base, "kpes_rc": pred_rc}
    pa = ProbAverage().fit(sub(bd, fit), S); P["prob_avg"] = pa.predict(bt)
    Pm = _softmax(bt.L)[:, S, :]; P["conf_sum"] = Pm.sum(1).argmax(1)
    tab = _group_acc(sub(bd, fit), S); w = np.exp(5.0 * tab[bt.g]); P["dfpe_style"] = votes(bt, S, w).argmax(1)
    accs = 1 - sub(bd, fc).E.mean(0); X = {k: correct_of(bt, v, S, acc_fit).astype(float) for k, v in P.items()}; best_member = int(np.argmax(accs)); X["best_single"] = (1 - bt.E[:, best_member]).astype(float)
    # strongest baseline chosen on dev (fit+cal) accuracy among baselines, not test
    dev_acc = {}
    for nm, fn in (("plurality", lambda b: Plurality().fit(sub(bd, fit), S).predict(b)), ("prob_avg", lambda b: pa.predict(b)), ("conf_sum", lambda b: _softmax(b.L)[:, S, :].sum(1).argmax(1)), ("dfpe_style", lambda b: votes(b, S, np.exp(5.0 * tab[b.g])).argmax(1))):
        dev_acc[nm] = float(correct_of(sub(bd, cal), fn(sub(bd, cal)), S, acc_fit).mean())
    strongest = max(dev_acc, key=dev_acc.get)
    ut, ti = np.unique(bt.cluster, return_inverse=True); rng = np.random.default_rng(20261211); W = np.vstack([np.ones(len(ut)), rng.poisson(1.0, (2000, len(ut)))])[:, ti]
    M = {k: e23.macro(v, W, bt.g, bt.G) for k, v in X.items()}
    ci = lambda d: [round(float(d[0]), 4), round(float(np.percentile(d[1:], 2.5)), 4), round(float(np.percentile(d[1:], 97.5)), 4)]
    cov = (bt.E[:, S] == 0).any(1); sp = lambda x: int((cov & (x == 0)).sum())
    def lq(x): r = np.sort([x[bt.g == i].mean() for i in range(bt.G)]); return float(r[:max(1, bt.G // 4)].mean())
    r = {"members": models, "n_test": int(bt.n), "certified_tau": None if not np.isfinite(chosen) else float(chosen), "acc_macro": {k: round(float(M[k][0]), 4) for k in M}, "strongest_baseline_by_dev": strongest, "dev_acc_cal": dev_acc,
         "kpes_rc_vs_plurality": ci(M["kpes_rc"] - M["plurality"]), "kpes_rc_vs_strongest": ci(M["kpes_rc"] - M[strongest]), "kpes_rc_vs_best_single": ci(M["kpes_rc"] - M["best_single"]),
         "prob_avg_vs_plurality": ci(M["prob_avg"] - M["plurality"]), "recovered": int(((X["plurality"] == 0) & (X["kpes_rc"] == 1)).sum()), "destroyed": int(((X["plurality"] == 1) & (X["kpes_rc"] == 0)).sum()),
         "suppression_reduction": round(1 - sp(X["kpes_rc"]) / max(sp(X["plurality"]), 1), 4), "lq_diff": round(lq(X["kpes_rc"]) - lq(X["plurality"]), 4)}
    r["criteria"] = {"vs_plurality_ge_2pp_ci_pos": bool(r["kpes_rc_vs_plurality"][0] >= 0.02 and r["kpes_rc_vs_plurality"][1] > 0), "vs_strongest_ge_1pp_ci_pos": bool(r["kpes_rc_vs_strongest"][0] >= 0.01 and r["kpes_rc_vs_strongest"][1] > 0),
                     "suppression_reduction_ge_15pct": bool(r["suppression_reduction"] >= 0.15), "lq_noninferior": bool(r["lq_diff"] >= -0.01)}
    out[reg] = r
out["all_criteria_met_both_regimes"] = bool(all(all(out[g]["criteria"].values()) for g in REG))
(ROOT / "experiments/e37_analysis.json").write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))
