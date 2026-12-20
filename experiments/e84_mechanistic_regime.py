"""E84: mechanistic regime model for retention (protocol reports/upgrade_v4/e82_protocol.md). Features are measured on the feature half (A), retention on the outcome half (B).
Writes experiments/e84_mechanistic_regime.json."""
import json
from pathlib import Path
import numpy as np
from sklearn.ensemble import GradientBoostingRegressor
import e68_regime_map as e68

HERE = Path(__file__).resolve().parent
_orig = e68.features


def mech(b, S, A, accA):
    S = list(S); order = np.argsort(-accA[S]); S = [S[i] for i in order]
    E, C = b.E[A][:, S], b.codes[A][:, S]; k = len(S)
    valid = (C >= 0) & (C != b.invalid) if b.invalid >= 0 else C >= 0
    right = (E == 0) & valid; wrong = (E != 0) & valid
    has = right.any(1); nr = right.sum(1)
    single = float((nr[has] == 1).mean()) if has.any() else np.nan
    support = float((nr[has] / k).mean()) if has.any() else np.nan
    pairs = tot = 0
    for i in range(k):
        for j in range(i + 1, k):
            both = wrong[:, i] & wrong[:, j]
            if both.any(): pairs += float((C[both, i] == C[both, j]).sum()); tot += int(both.sum())
    coll = pairs / tot if tot else np.nan
    a = accA[S]; gap = float(a[0] - a[1:].mean())
    corr, elig = e68.vote(C, E, np.arange(k, dtype=float), b.invalid)
    plug = float(corr[elig].mean()) if elig.any() else np.nan
    return {"singleton": single, "support": support, "collision": coll, "gap": gap, "plugin": plug}


def features(b, S, A, accA, phi):
    f = _orig(b, S, A, accA, phi); a = accA[list(S)]; f["mx"] = float(a.max()); f["mn"] = float(a.min()); f.update(mech(b, S, A, accA)); return f


e68.features = features
rows = []
for name in e68.BENCH:
    for s in range(3):
        rows += e68.run_bench(name, s); print(name, s, len(rows), flush=True)
ok = np.array([np.isfinite(r["retention"]) and all(np.isfinite(r[f]) for f in ("singleton", "support", "collision", "plugin")) for r in rows]); bn = np.array([r["bench"] for r in rows])
y = np.array([r["retention"] for r in rows], float)
F = {"accuracy_only": ["cap", "k"], "regime_model": ["cap", "imb", "dep", "fam", "k"], "strong_linear": ["cap", "imb", "dep", "fam", "k", "mx", "mn"],
     "mechanistic": ["cap", "k", "singleton", "support", "collision", "gap"], "mechanistic_plus_capability": ["cap", "imb", "dep", "fam", "k", "mx", "mn", "singleton", "support", "collision", "gap"],
     "plugin_only": ["plugin"], "plugin_plus_mechanistic": ["plugin", "cap", "k", "singleton", "support", "collision", "gap"]}
X = lambda fs, m: np.column_stack([np.array([r[f] for r in rows], float)[m] for f in fs])
def ols(Xa, ya): X1 = np.column_stack([np.ones(len(Xa)), Xa]); return np.linalg.lstsq(X1, ya, rcond=None)[0]
def pr(be, Xa): return np.column_stack([np.ones(len(Xa)), Xa]) @ be
res = {"n": int(ok.sum()), "lobo_mae": {}}
for b in e68.BENCH:
    tr, te = ok & (bn != b), ok & (bn == b); r = {"mean_only": float(np.abs(y[te] - y[tr].mean()).mean())}
    for nm, fs in F.items(): r[nm] = float(np.abs(pr(ols(X(fs, tr), y[tr]), X(fs, te)) - y[te]).mean())
    g = GradientBoostingRegressor(n_estimators=200, max_depth=3, learning_rate=0.05, subsample=0.8, random_state=0).fit(X(F["strong_linear"], tr), y[tr]); r["strong_gb"] = float(np.abs(g.predict(X(F["strong_linear"], te)) - y[te]).mean())
    base = min(r["mean_only"], r["accuracy_only"], r["strong_linear"], r["strong_gb"]); r["strongest_e77_baseline"] = base
    r["mechanistic_vs_baseline_pct"] = float(100 * (1 - r["mechanistic"] / base)); r["mechanistic_plus_capability_vs_baseline_pct"] = float(100 * (1 - r["mechanistic_plus_capability"] / base))
    res["lobo_mae"][b] = r
json.dump(res, open(HERE / "e84_mechanistic_regime.json", "w"), indent=1)
for b, r in res["lobo_mae"].items(): print(b, {a: round(x, 4) for a, x in r.items()})
