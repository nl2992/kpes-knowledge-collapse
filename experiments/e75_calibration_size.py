"""E75: calibration-sample-size reliability of the three stage estimates (reports/upgrade_v4/e74_protocol.md)."""
import json
from pathlib import Path
import numpy as np
from e69_diagnosis_intervention import BENCH, KSET, sub, plurality_acc
from kpes.protocol import grouped_split, load_bench
from kpes.select.baselines import Cal, topk_accuracy

HERE = Path(__file__).resolve().parent
SIZES = [50, 100, 250, 500, 1000]; DRAWS = 10
tab = json.load(open(HERE / "e74_action_table.json"))["rows"]
tab = [r for r in tab if r["seed"] in range(20, 25)]
rng = np.random.default_rng(75)


def rates(cal, test, init, k):
    ci, ti = sub(cal, init), sub(test, init)
    acc = 1 - ci.E.mean(0); S = list(topk_accuracy(Cal(ci), k))
    f = lambda d: (lambda pc, cv, a: np.array([1 - pc.mean(), pc.mean() - cv.mean(), cv.mean() - a]))((d.E == 0).any(1), (d.E[:, S] == 0).any(1), plurality_acc(d, S, acc).mean())
    return f(ci), f(ti)


res = {}
for name in BENCH:
    b = load_bench(BENCH[name]); cache = {}
    for k in KSET[name]:
        rr = [r for r in tab if r["bench"] == name and r["k"] == k]
        out = {s: {"err": [], "dom_ok": [], "dom_ok_gap3": [], "n_gap3": 0} for s in ["full"] + SIZES}
        for r in rr:
            if r["seed"] not in cache:
                a, c = grouped_split(b, r["seed"]); cache[r["seed"]] = (b.subset(a), b.subset(c))
            cal, test = cache[r["seed"]]; init = np.array(r["init"])
            for s in ["full"] + SIZES:
                if s != "full" and s >= cal.n: continue
                for _ in range(1 if s == "full" else DRAWS):
                    c2 = cal if s == "full" else cal.subset(np.sort(rng.choice(cal.n, s, replace=False)))
                    est, ref = rates(c2, test, init, k)
                    out[s]["err"].append(np.abs(est - ref))
                    srt = np.sort(ref)[::-1]; ok = int(np.argmax(est) == np.argmax(ref))
                    out[s]["dom_ok"].append(ok)
                    if srt[0] - srt[1] >= 0.03: out[s]["dom_ok_gap3"].append(ok)
        res[f"{name}|k{k}"] = {str(s): {"n": len(v["err"]), "median_abs_err_pp": [float(100 * x) for x in np.median(np.array(v["err"]), 0)] if v["err"] else None,
                              "dominant_acc_all": float(np.mean(v["dom_ok"])) if v["dom_ok"] else None,
                              "dominant_acc_gap_ge3pp": float(np.mean(v["dom_ok_gap3"])) if v["dom_ok_gap3"] else None, "n_gap_ge3pp": len(v["dom_ok_gap3"])}
                          for s, v in out.items() if v["err"]}
        print(name, k, flush=True)
json.dump(res, open(HERE / "e75_calibration_size.json", "w"), indent=1)
