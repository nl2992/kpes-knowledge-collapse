"""Fixed-procedure coverage contrasts (replaces the test-selected exact/greedy headline).

For each k: gap in worst-subject oracle coverage vs top-k accuracy for (i) greedy_coverage,
(ii) exact_coverage, (iii) the procedure chosen per seed by CALIBRATION worst-group coverage.
Reads the E2 rows/indicators (same splits, seeds 0-4). Writes experiments/e09_fixed_coverage.json.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from kpes.protocol import covered, grouped_split, load_bench, paired_bootstrap_shared, group_means

HERE = Path(__file__).resolve().parent
R = HERE / "results" / "e02_e04"
b = load_bench("helm_mmlu")
rows = pd.read_parquet(R / "rows.parquet")
ind = np.load(R / "indicators.npz")
seeds = sorted(rows.seed.unique())
tests = {s: b.g[grouped_split(b, s)[1]] for s in seeds}
qids = {s: grouped_split(b, s)[1] for s in seeds}
cals = {s: grouped_split(b, s)[0] for s in seeds}


def cal_worst(s, S):
    ci = cals[s]
    x = covered(b.subset(ci), S)
    return float(group_means(x, b.g[ci], b.G).min())


def S_of(s, k, m):
    r = rows[(rows.seed == s) & (rows.k == k) & (rows.method == m)]
    return None if r.empty else list(map(b.models.index, r.iloc[0].S))


out = {}
for k in sorted(rows.k.unique()):
    k = int(k)
    res = {}
    cand = {}
    for s in seeds:
        c = {m: S_of(s, k, m) for m in ("greedy_coverage", "exact_coverage")}
        c = {m: v for m, v in c.items() if v is not None}
        pick = max(c, key=lambda m: cal_worst(s, c[m]))
        cand[s] = (pick, {m: cal_worst(s, v) for m, v in c.items()})
    procs = {"greedy_coverage": lambda s: "greedy_coverage"}
    if all(S_of(s, k, "exact_coverage") is not None for s in seeds):
        procs["exact_coverage"] = lambda s: "exact_coverage"
        procs["cal_selected"] = lambda s: cand[s][0]
    for name, f in procs.items():
        xa = [ind[f"{f(s)}|{k}|{s}|cov"] for s in seeds]
        xb = [ind[f"topk_accuracy|{k}|{s}|cov"] for s in seeds]
        res[name] = {st: paired_bootstrap_shared(xa, xb, [qids[s] for s in seeds], [tests[s] for s in seeds], b.G, st, 1000, seed=k)
                     for st in ("worst", "overall")}
    res["cal_pick_counts"] = {m: sum(1 for s in seeds if cand[s][0] == m) for m in ("greedy_coverage", "exact_coverage")}
    out[k] = res
(HERE / "e09_fixed_coverage.json").write_text(json.dumps(out, indent=1))
for k, r in out.items():
    for n, v in r.items():
        if n != "cal_pick_counts":
            w = v["worst"]; print(f"k={k} {n:16s} worst {100*w['gap']:+.1f} [{100*w['lo']:+.1f},{100*w['hi']:+.1f}]  overall {100*v['overall']['gap']:+.1f}")
    print("  cal picks", r["cal_pick_counts"])
