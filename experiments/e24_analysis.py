"""E24 frozen analysis (reports/e24_protocol.md addendum; config experiments/e24_frozen_config.json). Fit on INCLUDE dev, evaluate on test (scored once).
Primary contrasts (macro-language accuracy, paired cluster Poisson bootstrap 2,000 reps seed 20261211): r3p vs best single, r3p vs plurality;
suppression reduction = 1 - supp(r3p)/supp(plurality) where supp = a member right and the aggregate wrong (conditional on member coverage);
lower-quartile language accuracy difference r3p - plurality. All frozen methods are reported."""
import json, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(Path(__file__).parent))
from e23_reanalysis import AGG, POOL, load, macro  # noqa: E402
from kpes.aggregate import check_candidates, correct_of  # noqa: E402
from kpes.select import baselines as bl  # noqa: E402

cfg = json.load(open(ROOT / "experiments/e24_frozen_config.json"))
cal, te = load("include"); c = bl.Cal(cal); S = bl.topk_accuracy(c, cfg["k"])
ut, ti = np.unique(te.cluster, return_inverse=True); rng = np.random.default_rng(20261211)
W = np.vstack([np.ones(len(ut)), rng.poisson(1.0, (2000, len(ut)))])[:, ti]
best = bl.best_single(c)[0]; xs = {"best_single": (1 - te.E[:, best]).astype(float)}
for an, mk in AGG.items():
    ag = mk().fit(cal, S); p = ag.predict(te)
    if an != "r2_prob_average": check_candidates(te, S, p)
    xs[an] = correct_of(te, p, S, c.acc).astype(float)
cov = (te.E[:, S] == 0).any(1)
ci = lambda d, lo=2.5, hi=97.5: [float(d[0]), float(np.percentile(d[1:], lo)), float(np.percentile(d[1:], hi))]
M = {k: macro(v, W, te.g, te.G) for k, v in xs.items()}
def lq(x): r = np.sort([x[te.g == i].mean() for i in range(te.G)]); return float(r[:max(1, te.G // 4)].mean())
sp = lambda x: (cov & (x == 0))
out = {"S": [POOL[i] for i in S], "best_single_model": POOL[best], "n_test": int(te.n), "n_clusters": int(len(ut)), "acc_macro": {k: float(M[k][0]) for k in M}}
for m in ("r3p_specialist", "r4p_gate"):
    out[m] = {"vs_best_single": ci(M[m] - M["best_single"], 1.25, 98.75), "vs_best_single_95": ci(M[m] - M["best_single"]), "vs_plurality": ci(M[m] - M["plurality"], 1.25, 98.75), "vs_plurality_95": ci(M[m] - M["plurality"]),
              "vs_strongest_baseline": cfg["strongest_baseline"],
              "recovered": int(((xs["plurality"] == 0) & (xs[m] == 1)).sum()), "destroyed": int(((xs["plurality"] == 1) & (xs[m] == 0)).sum()),
              "supp_plurality": int(sp(xs["plurality"]).sum()), "supp_method": int(sp(xs[m]).sum()),
              "suppression_reduction_relative": float(1 - sp(xs[m]).sum() / max(sp(xs["plurality"]).sum(), 1)),
              "lower_quartile_method": lq(xs[m]), "lower_quartile_plurality": lq(xs["plurality"]), "lower_quartile_diff": lq(xs[m]) - lq(xs["plurality"])}
out["criteria"] = {"c1_vs_best_single_ge_2pp_and_ci_pos": bool(out["r3p_specialist"]["vs_best_single"][0] >= 0.02 and out["r3p_specialist"]["vs_best_single"][1] > 0),
                   "c2_vs_strongest_baseline_ge_1pp_and_ci_pos": bool(out["r3p_specialist"]["vs_plurality"][0] >= 0.01 and out["r3p_specialist"]["vs_plurality"][1] > 0),
                   "c3_suppression_reduction_ge_20pct": bool(out["r3p_specialist"]["suppression_reduction_relative"] >= 0.20),
                   "c4_lower_quartile_noninferior_1pp": bool(out["r3p_specialist"]["lower_quartile_diff"] >= -0.01)}
out["other_methods_vs_plurality"] = {k: ci(M[k] - M["plurality"]) for k in xs if k not in ("plurality",)}
(ROOT / "experiments/e24_analysis.json").write_text(json.dumps(out, indent=1)); print(json.dumps(out["criteria"]), out["acc_macro"])
