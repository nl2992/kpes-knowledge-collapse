"""E69b: recalibrated threshold rule (reports/upgrade_v4/e69b_protocol.md, frozen before the test seeds were inspected)."""
import json
from pathlib import Path
import numpy as np

H = Path(__file__).resolve().parent
ld = lambda n: json.load(open(H / n))["rows"]
dev = ld("e69_diagnosis_intervention_dev.json") + ld("e69_diagnosis_intervention_val.json")
test = ld("e69_diagnosis_intervention_test.json")
grid = np.round(np.arange(0.10, 0.91, 0.05), 2)

def util(r, tau):
    return r["util"]["always_expand"] if r["shares"][0] >= tau else r["util"]["always_agg"]

mean = {float(t): float(np.mean([util(r, t) for r in dev])) for t in grid}
tau = max(mean, key=mean.get)
tau_k = {}
for key in sorted({(r["bench"] == "helm_mmlu" or r["bench"] == "lrb_small") and r["k"] or 0 for r in dev}):
    sel = [r for r in dev if ((r["bench"] in ("helm_mmlu", "lrb_small")) and r["k"] or 0) == key]
    m = {float(t): np.mean([util(r, t) for r in sel]) for t in grid}; tau_k[key] = max(m, key=m.get)
def util_b(r):
    key = (r["bench"] in ("helm_mmlu", "lrb_small")) and r["k"] or 0
    return util(r, tau_k[key])

U = lambda f: np.array([f(r) for r in test])
pol = {"v3": U(lambda r: util(r, tau)), "v3b": U(util_b), "v2_fixed_0.5": U(lambda r: util(r, 0.5)), "cal_acc": U(lambda r: r["util"]["cal_acc"]),
       "always_expand": U(lambda r: r["util"]["always_expand"]), "always_agg": U(lambda r: r["util"]["always_agg"]), "base": U(lambda r: r["util"]["base"]),
       "random": U(lambda r: r["util"]["random"]), "oracle": U(lambda r: r["util"]["oracle"])}
cl = np.array([f'{r["bench"]}|{r["k"]}|{r["seed"]}' for r in test]); ucl = np.unique(cl); rng = np.random.default_rng(691)
def boot(fn, B=2000):
    v = []
    for _ in range(B):
        idx = np.concatenate([np.flatnonzero(cl == ucl[i]) for i in rng.choice(len(ucl), len(ucl))]); v.append(fn(idx))
    return [float(fn(np.arange(len(test)))), [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]]
reg = {k: pol["oracle"] - v for k, v in pol.items()}
res = {"tau": tau, "tau_by_k": {str(k): v for k, v in tau_k.items()}, "dev_mean_by_tau": mean, "n_test": len(test), "mean_util": {k: float(v.mean()) for k, v in pol.items()}}
for v in ("v3", "v3b"):
    res[v] = {"regret_reduction_vs_cal_acc": boot(lambda i: 1 - reg[v][i].mean() / reg["cal_acc"][i].mean()),
              "minus_best_fixed_pp": boot(lambda i: 100 * (pol[v][i].mean() - pol["always_expand"][i].mean())),
              "minus_cal_acc_pp": boot(lambda i: 100 * (pol[v][i].mean() - pol["cal_acc"][i].mean())),
              "minus_base_pp": boot(lambda i: 100 * (pol[v][i].mean() - pol["base"][i].mean())),
              "minus_v2_pp": boot(lambda i: 100 * (pol[v][i].mean() - pol["v2_fixed_0.5"][i].mean()))}
json.dump(res, open(H / "e69b_recalibrated_rule.json", "w"), indent=1)
print(json.dumps(res, indent=1))
