"""E75b (ARIS round 5, item 4): calibration-size reliability with the ensemble selected on one partition and the stages estimated on another, a benchmark-default
dominant-stage baseline, unconditional and gap-conditional accuracy, and 20 draws (protocol e74_protocol.md, E75 repeated with these controls)."""
import json
from pathlib import Path
import numpy as np
from e69_diagnosis_intervention import BENCH, KSET, sub, plurality_acc
from kpes.protocol import grouped_split, load_bench
from kpes.select.baselines import Cal, topk_accuracy

HERE = Path(__file__).resolve().parent
SIZES = [50, 100, 250, 500, 1000]; DRAWS = 20
tab = [r for r in json.load(open(HERE / "e74_action_table.json"))["rows"] if r["seed"] in range(20, 25)]
rng = np.random.default_rng(750)


def stage_rates(d, S, acc):
    pc, cv = (d.E == 0).any(1), (d.E[:, S] == 0).any(1)
    return np.array([1 - pc.mean(), pc.mean() - cv.mean(), cv.mean() - plurality_acc(d, S, acc).mean()])


res = {}
for name in BENCH:
    b = load_bench(BENCH[name]); cache = {}
    for k in KSET[name]:
        rr = [r for r in tab if r["bench"] == name and r["k"] == k]
        rec = {s: [] for s in SIZES}
        for r in rr:
            if r["seed"] not in cache:
                a, c = grouped_split(b, r["seed"]); cache[r["seed"]] = (b.subset(a), b.subset(c))
            cal, test = cache[r["seed"]]; init = np.array(r["init"]); perm = rng.permutation(cal.n); half = cal.n // 2
            selpart, diagpart = np.sort(perm[:half]), np.sort(perm[half:])
            sc = sub(cal.subset(selpart), init); acc_sel = 1 - sc.E.mean(0); S = list(topk_accuracy(Cal(sc), k))   # selection and ranking from partition 1 only
            ti = sub(test, init); ref = stage_rates(ti, S, acc_sel)                                                      # reference from the held-out half, same ensemble
            for s in SIZES:
                if s > len(diagpart): continue
                for _ in range(DRAWS):
                    d = sub(cal.subset(np.sort(rng.choice(diagpart, s, replace=False))), init)                           # diagnosis sample disjoint from selection sample
                    est = stage_rates(d, S, acc_sel)
                    rec[s].append((np.abs(est - ref), int(np.argmax(est)), int(np.argmax(ref)), float(np.sort(ref)[::-1][0] - np.sort(ref)[::-1][1])))
        out = {}
        for s, v in rec.items():
            if not v: continue
            truth = np.array([x[2] for x in v]); est = np.array([x[1] for x in v]); gap = np.array([x[3] for x in v]); g3 = gap >= 0.03
            default = np.bincount(truth).argmax()
            out[str(s)] = {"n_draws": len(v), "median_abs_err_pp": [float(100 * x) for x in np.median(np.array([x[0] for x in v]), 0)],
                           "dominant_acc_all": float((est == truth).mean()), "n_gap_ge3pp": int(g3.sum()),
                           "dominant_acc_gap_ge3pp": float((est == truth)[g3].mean()) if g3.any() else None,
                           "default_acc_all": float((truth == default).mean()), "default_acc_gap_ge3pp": float((truth == default)[g3].mean()) if g3.any() else None}
        res[f"{name}|k{k}"] = out; print(name, k, flush=True)
json.dump(res, open(HERE / "e75b_calibration_size_separated.json", "w"), indent=1)
