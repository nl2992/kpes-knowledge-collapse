"""E77: stronger regime-prediction baselines and denominator stress (reports/upgrade_v4/e74_protocol.md)."""
import json, sys
from pathlib import Path
import numpy as np
from sklearn.ensemble import GradientBoostingRegressor
import e68_regime_map as e68

HERE = Path(__file__).resolve().parent
_orig = e68.features
def features(b, S, A, accA, phi):
    f = _orig(b, S, A, accA, phi); a = accA[list(S)]; f["mx"] = float(a.max()); f["mn"] = float(a.min()); return f
e68.features = features
rows = []
for name in e68.BENCH:
    for s in range(3):
        rows += e68.run_bench(name, s); print(name, s, len(rows), flush=True)
ok = np.array([np.isfinite(r["retention"]) for r in rows]); bn = np.array([r["bench"] for r in rows])
F = {"mean_only": [], "accuracy_only": ["cap", "k"], "regime_model": ["cap", "imb", "dep", "fam", "k"], "strong_linear": ["cap", "imb", "dep", "fam", "k", "mx", "mn"]}
X = lambda fs, m: np.column_stack([np.array([r[f] for r in rows], float)[m] for f in fs]) if fs else None
y = np.array([r["retention"] for r in rows], float)
def ols(Xa, ya): X1 = np.column_stack([np.ones(len(Xa)), Xa]); return np.linalg.lstsq(X1, ya, rcond=None)[0]
def pr(be, Xa): return np.column_stack([np.ones(len(Xa)), Xa]) @ be
res = {"n": int(ok.sum()), "lobo_mae": {}}
for b in e68.BENCH:
    tr, te = ok & (bn != b), ok & (bn == b); r = {}
    r["mean_only"] = float(np.abs(y[te] - y[tr].mean()).mean())
    for nm in ("accuracy_only", "regime_model", "strong_linear"):
        r[nm] = float(np.abs(pr(ols(X(F[nm], tr), y[tr]), X(F[nm], te)) - y[te]).mean())
    g = GradientBoostingRegressor(n_estimators=200, max_depth=3, learning_rate=0.05, subsample=0.8, random_state=0).fit(X(F["strong_linear"], tr), y[tr])
    r["strong_gb"] = float(np.abs(g.predict(X(F["strong_linear"], te)) - y[te]).mean())
    r["strongest_baseline"] = min(r["accuracy_only"], r["strong_linear"], r["strong_gb"], r["mean_only"])
    r["regime_vs_strongest_pct"] = float(100 * (1 - r["regime_model"] / r["strongest_baseline"]))
    res["lobo_mae"][b] = r
# denominator stress from E68A
j = json.load(open(HERE / "e68_regime_map.json"))["e68a"]; den = {}
for k in (3, 5, 8):
    d = j[f"k{k}"]
    for pool, v in (("small12", d["small12"]), ("flagship", d["flagship"])):
        st = {"pool_absence": v["pool_absence"], "selection_omission": v["selection_omission"], "suppression": v["suppression"]}
        srt = sorted(st.values(), reverse=True)
        den[f"k{k}|{pool}"] = {"stage_rates_pct_of_questions": {a: 100 * b_ for a, b_ in st.items()}, "error_pct": 100 * v["error"], "dominant": max(st, key=st.get),
                               "gap_top_two_pp": 100 * (srt[0] - srt[1])}
res["denominator"] = den
json.dump(res, open(HERE / "e77_regime_baselines.json", "w"), indent=1); print(json.dumps(res, indent=1))
