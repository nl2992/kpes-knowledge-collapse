"""E27 ensemble-composition / family-holdout sensitivity (CPU, cached logits, no tuning). For every k=3 subset of the 5-model pool,
aggregators fitted on calibration/dev as in the frozen config, evaluated on test. Subsets are tagged by which family they omit
(families: Qwen x3, Phi, SmolLM3). Exploratory: reports r3p and r4p versus plurality with paired cluster bootstrap (95%)."""
import itertools, json, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(Path(__file__).parent))
from e23_reanalysis import AGG, POOL, load, macro  # noqa: E402
from kpes.aggregate import correct_of  # noqa: E402
from kpes.select import baselines as bl  # noqa: E402
from kpes.retention import family_of  # noqa: E402

out = {}
for bench in ("include", "blend"):
    cal, te = load(bench); c = bl.Cal(cal)
    ut, ti = np.unique(te.cluster, return_inverse=True); rng = np.random.default_rng(20261211)
    W = np.vstack([np.ones(len(ut)), rng.poisson(1.0, (2000, len(ut)))])[:, ti]
    ci = lambda d: [round(float(d[0]), 4), round(float(np.percentile(d[1:], 2.5)), 4), round(float(np.percentile(d[1:], 97.5)), 4)]
    rows = []
    for S in itertools.combinations(range(5), 3):
        S = list(S); fams = sorted({family_of(POOL[i]) for i in S})
        xs = {}
        for an in ("plurality", "r3p_specialist", "r4p_gate"):
            p = AGG[an]().fit(cal, S).predict(te); xs[an] = correct_of(te, p, S, c.acc).astype(float)
        bs = max(S, key=lambda i: 1 - cal.E[:, i].mean()); xb = (1 - te.E[:, bs]).astype(float)
        M = {k: macro(v, W, te.g, te.G) for k, v in {**xs, "best": xb}.items()}
        cov = (te.E[:, S] == 0).any(1)
        r = {"members": [POOL[i] for i in S], "families": fams, "best_in_subset": POOL[bs], "plurality_acc": round(float(M["plurality"][0]), 4)}
        for m in ("r3p_specialist", "r4p_gate"):
            r[m] = {"acc": round(float(M[m][0]), 4), "vs_plurality": ci(M[m] - M["plurality"]), "vs_best_in_subset": ci(M[m] - M["best"]),
                    "recovered": int(((xs["plurality"] == 0) & (xs[m] == 1)).sum()), "destroyed": int(((xs["plurality"] == 1) & (xs[m] == 0)).sum())}
        r["plurality_vs_best_in_subset"] = ci(M["plurality"] - M["best"])
        rows.append(r)
    out[bench] = rows
    print(bench)
    for r in rows:
        print(" ", [m[:8] for m in r["members"]], "plur", r["plurality_acc"], "plur-best", r["plurality_vs_best_in_subset"][0], "r3p-plur", r["r3p_specialist"]["vs_plurality"], "r4p-plur", r["r4p_gate"]["vs_plurality"][0])
(ROOT / "experiments/e27_subsets.json").write_text(json.dumps(out, indent=1))
