"""Capability-controlled cached comparison on CulturalBench (region groups).

Pools: all 10; open-only (6); gpt-only (4); leave-one-model-out; capability bands (models within
`band` pp of each other); each at its full size (<=8) plus top-k by calibration accuracy.
Per pool: capability spread (max-min accuracy), best single, plurality, competence-weighted vote,
unavailable / suppressed, and plurality 'broken' vs weighted. 5 seeds of the 80/20 split.
"""
import itertools, json
from pathlib import Path
import numpy as np
from kpes.protocol import Bench, covered, grouped_split, load_bench, vote_correct, answer_correct
from kpes.aggregate import weighted_vote

HERE = Path(__file__).resolve().parent
b = load_bench("culturalbench")
M = b.models
print(b.E.shape, b.invalid, {m: round(1 - b.E[:, i].mean(), 3) for i, m in enumerate(M)})


def pools():
    idx = {m: i for i, m in enumerate(M)}
    acc = {m: 1 - b.E[:, idx[m]].mean() for m in M}
    order = sorted(M, key=lambda m: -acc[m])
    gpt = [m for m in M if m.startswith("gpt")]
    opn = [m for m in M if not m.startswith("gpt")]
    P = {"all10": M, "open6": opn, "gpt4": gpt}
    for m in M:
        P[f"drop:{m}"] = [x for x in M if x != m]
    # capability bands: all subsets of size>=3 with accuracy spread <= band (sliding windows on sorted accuracy)
    for band in (0.10, 0.20):
        for i in range(len(order)):
            w = [m for m in order[i:] if acc[order[i]] - acc[m] <= band]
            if len(w) >= 3:
                P[f"band{int(band*100)}:{order[i]}..{w[-1]}"] = w
    return P


def run(S_names, seeds=range(5)):
    S = [M.index(m) for m in S_names]
    rec = []
    for s in seeds:
        ci, ti = grouped_split(b, s)
        bc, bt = b.subset(ci), b.subset(ti)
        a_cal = 1 - bc.E.mean(0)
        a_all = np.zeros(len(M)); a_all[:] = a_cal
        Sl = sorted(S, key=lambda m: -a_cal[m])
        plur = vote_correct(bt, Sl, a_cal)
        p = np.clip(a_cal[Sl], 0.51, 0.99)
        W = np.tile(np.log(p / (1 - p)), (bt.n, 1))
        wv = answer_correct(bt, weighted_vote(bt, Sl, W, a_cal), Sl, a_cal)
        cov = covered(bt, Sl)
        single = 1 - bt.E[:, Sl[0]]
        rec.append(dict(single=single.mean(), plural=plur.mean(), weighted=wv.mean(), unav=(1 - cov).mean(),
                        supp=(cov * (1 - plur)).mean(), broken=((plur == 1) & (wv == 0)).mean(),
                        recovered=((plur == 0) & (wv == 1)).mean(),
                        spread=a_cal[Sl].max() - a_cal[Sl].min()))
    return {k: float(np.mean([r[k] for r in rec])) for k in rec[0]}


out = {}
for name, pool in pools().items():
    if len(pool) < 3: continue
    r = run(pool); r["size"] = len(pool); out[name] = r
    print(f"{name:34s} n={len(pool):2d} spread {r['spread']:.2f} single {r['single']:.3f} plur {r['plural']:.3f} wvote {r['weighted']:.3f} "
          f"unav {r['unav']:.3f} supp {r['supp']:.3f} share {r['supp']/max(1e-9,1-r['plural']):.2f} rec {r['recovered']:.3f} brk {r['broken']:.3f}")
(HERE / "e09_capability.json").write_text(json.dumps(out, indent=1))
