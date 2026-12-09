"""E35: learn-then-test style certification of the override gate (development data, CPU).
Uses held-out-language R3p scores from e31_pairs.npz (INCLUDE E24+E29+E30). Repeated 50/50 splits by LANGUAGE: calibration languages certify a threshold on dp = p1 - p0 by fixed-sequence testing
(from strict to lenient; H_tau: expected per-item gain of overriding where dp>tau is <= 0; one-sided 95% cluster-robust lower bound must exceed 0); evaluation languages measure the realised gain. Fallback = plurality when nothing is certified."""
import json, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(Path(__file__).parent))
import e31_diagnose as E31  # noqa: E402
df, _ = E31.load_all(); z = np.load(ROOT / "experiments/e31_pairs.npz", allow_pickle=True); P = z["pairs"]; nm = list(z["names"]); n = len(df)
dp = np.full(n, -np.inf); g = np.zeros(n); i = P[:, nm.index("i")].astype(int); dp[i] = P[:, nm.index("dp")]; g[i] = P[:, nm.index("ok1")] - P[:, nm.index("ok0")]
lang = df.language.to_numpy(); clus = df.cluster.to_numpy(); L = np.unique(lang); taus = np.r_[np.quantile(dp[np.isfinite(dp)], np.linspace(0.95, 0.0, 20)), 0.0]; taus = np.unique(np.r_[taus[taus >= 0], 0.0])[::-1]
def lcb(idx, tau, z95=1.645):
    x = np.where(dp[idx] > tau, g[idx], 0.0); cl = clus[idx]; u = np.unique(cl); s = np.array([x[cl == c].sum() for c in u]); m = len(idx)
    mean = x.sum() / m; var = ((s - mean * np.array([(cl == c).sum() for c in u])) ** 2).sum() / m ** 2
    return mean - z95 * np.sqrt(var), mean
rng = np.random.default_rng(35); R = []
for rep in range(300):
    cal_l = rng.permutation(L)[: len(L) // 2]; ci = np.flatnonzero(np.isin(lang, cal_l)); ei = np.flatnonzero(~np.isin(lang, cal_l))
    chosen = np.inf
    for t in taus:                                   # strict -> lenient, stop at first failure
        l, _ = lcb(ci, t)
        if l > 0: chosen = t
        else: break
    gain = lambda t: np.where(dp[ei] > t, g[ei], 0.0).mean()
    R.append((chosen, gain(chosen) if np.isfinite(chosen) else 0.0, gain(0.0), np.isfinite(chosen)))
R = np.array(R, dtype=float)
out = {"reps": 300, "certified_fraction": float(R[:, 3].mean()), "mean_test_gain_certified_policy_pp": round(float(R[:, 1].mean() * 100), 3),
       "mean_test_gain_uncertified_R3p_pp": round(float(R[:, 2].mean() * 100), 3), "mean_test_gain_plurality_pp": 0.0,
       "violations_certified_test_gain_below_0": int(((R[:, 1] < 0) & (R[:, 3] == 1)).sum()), "min_test_gain_certified_pp": round(float(R[R[:, 3] == 1, 1].min() * 100), 3) if R[:, 3].any() else None,
       "P5_test_gain_certified_pp": round(float(np.percentile(R[:, 1], 5) * 100), 3), "P5_test_gain_R3p_pp": round(float(np.percentile(R[:, 2], 5) * 100), 3)}
(ROOT / "experiments/e35_certify.json").write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))
