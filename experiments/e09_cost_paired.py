"""E9 paired (cost scope corrected: only the retained datasets, question-weighted; budgets as multiples of gpt-5 cost)

Original docstring: E9 paired: cost-matched ensemble vs best single model, LLMRouterBench flagship pool.

Per seed (80/20 split stratified by dataset, seeds 0-4) and budget B (mean API cost per question,
summed over members): on calibration pick (a) the best single model with cost <= B and (b) the
best ensemble of 2..4 models with cost <= B (calibration plurality accuracy). Evaluate both on test.
Gap = ensemble - single, paired shared-question Poisson bootstrap (overall and worst-dataset).
Model costs are per-model means over the datasets used (not re-estimated per split).
"""
import itertools, json
from pathlib import Path
import numpy as np
from kpes.protocol import grouped_split, load_bench, vote_correct, paired_bootstrap_shared

HERE = Path(__file__).resolve().parent
root = Path("data/raw/llmrouterbench/extract/bench-release")
b = load_bench("llmrouterbench_flagship"); M = [str(m) for m in b.models]
cost = {}
share = np.bincount(b.g, minlength=b.G) / b.n          # retained question share per dataset
dsnames = [str(x) for x in b.group_names]
for m in M:
    best = {}
    for f in root.rglob(f"{m}/*.json"):
        meta = json.loads(f.read_text(encoding="utf-8")); ds = f.relative_to(root).parts[0]
        if ds in dsnames and meta.get("counts", 0) > best.get(ds, (0, 0))[0]:
            best[ds] = (meta["counts"], meta["cost"])
    assert set(best) == set(dsnames), (m, set(dsnames) - set(best))
    # question-weighted mean cost per question over exactly the retained datasets
    cost[m] = sum(share[dsnames.index(d)] * v[1] / v[0] for d, v in best.items())
c = np.array([cost[m] for m in M])
subs = [S for k in (1, 2, 3, 4) for S in itertools.combinations(range(len(M)), k)]
scost = np.array([c[list(S)].sum() for S in subs])
g5 = cost['gpt-5']
BUDGETS = [x * g5 * (1 + 1e-9) for x in (0.1, 0.5, 1.0, 1.1, 2.0, 3.0, 4.0)]  # multiples of the best single model's cost
seeds = range(5)
split = {s: grouped_split(b, s) for s in seeds}
res = {B: {"single": [], "ens": [], "picks": []} for B in BUDGETS}
tests, qids = [], []
for s in seeds:
    ci, ti = split[s]; bc, bt = b.subset(ci), b.subset(ti)
    acc_c = 1 - bc.E.mean(0)
    cal = np.array([vote_correct(bc, list(S), acc_c).mean() for S in subs])
    tests.append(bt.g); qids.append(ti)
    for B in BUDGETS:
        ok = scost <= B
        k1 = np.array([len(S) == 1 for S in subs]); k2 = np.array([len(S) >= 2 for S in subs])
        if not (ok & k1).any() or not (ok & k2).any():
            res[B]["single"].append(None); continue
        i1 = np.flatnonzero(ok & k1)[np.argmax(cal[ok & k1])]; i2 = np.flatnonzero(ok & k2)[np.argmax(cal[ok & k2])]
        res[B]["single"].append(vote_correct(bt, list(subs[i1]), acc_c)); res[B]["ens"].append(vote_correct(bt, list(subs[i2]), acc_c))
        res[B]["picks"].append(([M[j] for j in subs[i1]], [M[j] for j in subs[i2]], float(scost[i2])))
out = {"model_cost": cost, "budgets": {}}
for B in BUDGETS:
    r = res[B]
    if len(r["ens"]) < len(seeds):
        out["budgets"][B] = {"note": "no ensemble of >=2 models fits this budget"}; print(B, "no ensemble fits"); continue
    row = {"picks_seed0": r["picks"][0], "n_distinct_ensembles": len({tuple(p[1]) for p in r["picks"]}),
           "n_distinct_singles": len({tuple(p[0]) for p in r["picks"]}),
           "test_acc_single": float(np.mean([x.mean() for x in r["single"]])), "test_acc_ens": float(np.mean([x.mean() for x in r["ens"]]))}
    for st in ("overall", "worst"):
        row[st] = paired_bootstrap_shared(r["ens"], r["single"], qids, tests, b.G, st, 1000, seed=1)
    out["budgets"][B] = row
    print(f"B={B:5.3f} single {row['test_acc_single']:.3f} ens {row['test_acc_ens']:.3f} overall {100*row['overall']['gap']:+.2f} [{100*row['overall']['lo']:+.2f},{100*row['overall']['hi']:+.2f}] "
          f"worst {100*row['worst']['gap']:+.2f} [{100*row['worst']['lo']:+.2f},{100*row['worst']['hi']:+.2f}] ens0={row['picks_seed0'][1]} single0={row['picks_seed0'][0]}", flush=True)
(HERE / "e09_cost_paired.json").write_text(json.dumps(out, indent=1, default=str))
