"""Shared-question Poisson bootstrap CIs for the capability-controlled CulturalBench pools.

Same pools, splits (5 seeds, 80/20 by region) and aggregators as e09_capability.py. One Poisson(1)
weight per question is shared across seeds (test sets overlap). Reports, per pool, 95% percentile CIs for
plurality, best single (calibration-best member), weighted vote, plurality - single, weighted - plurality,
suppressed rate and suppressed share of plurality error. Question-level resampling only (models fixed).
"""
import json
from pathlib import Path
import numpy as np
from kpes.protocol import covered, grouped_split, load_bench, vote_correct, answer_correct
from kpes.aggregate import weighted_vote

HERE = Path(__file__).resolve().parent
b = load_bench("culturalbench"); M = [str(m) for m in b.models]
acc = {m: 1 - b.E[:, i].mean() for i, m in enumerate(M)}
order = sorted(M, key=lambda m: -acc[m])
gpt = [m for m in M if m.startswith("gpt")]; opn = [m for m in M if not m.startswith("gpt")]
P = {"all10": M, "open6": opn, "gpt4": gpt, "drop:gpt-6.2-sol": [m for m in M if m != "gpt-6.2-sol"]}
for band in (10, 20):
    for i in range(len(order)):
        w = [m for m in order[i:] if acc[order[i]] - acc[m] <= band / 100]
        if len(w) >= 3: P[f"band{band}:{order[i]}..{w[-1]}"] = w
splits = {s: grouped_split(b, s) for s in range(5)}
uq = np.arange(b.n); B = 2000
W = np.random.default_rng(0).poisson(1.0, (B, b.n)).astype(float)


def per_q(S_names):
    S = [M.index(m) for m in S_names]; rec = []
    for s in range(5):
        ci, ti = splits[s]; bc, bt = b.subset(ci), b.subset(ti)
        a = 1 - bc.E.mean(0); Sl = sorted(S, key=lambda m: -a[m])
        plur = vote_correct(bt, Sl, a); p = np.clip(a[Sl], 0.51, 0.99)
        wv = answer_correct(bt, weighted_vote(bt, Sl, np.tile(np.log(p / (1 - p)), (bt.n, 1)), a), Sl, a)
        cov = covered(bt, Sl)
        rec.append((ti, dict(single=1 - bt.E[:, Sl[0]], plur=plur, wv=wv, supp=cov * (1 - plur))))
    return rec


def stat(rec, f):  # f maps dict of seed-wise weighted means -> scalar; weights shared across seeds
    pt = {k: np.mean([v[k].mean() for _, v in rec]) for k in rec[0][1]}
    bs = {k: np.mean([(W[:, ti] @ v[k]) / W[:, ti].sum(1) for ti, v in rec], axis=0) for k in rec[0][1]}
    return float(f(pt)), np.percentile(f(bs), [2.5, 97.5])


F = {"single": lambda d: d["single"], "plurality": lambda d: d["plur"], "weighted": lambda d: d["wv"],
     "plurality_minus_single": lambda d: d["plur"] - d["single"], "weighted_minus_plurality": lambda d: d["wv"] - d["plur"],
     "suppressed": lambda d: d["supp"], "suppressed_share_of_error": lambda d: d["supp"] / (1 - d["plur"])}
out = {}
for name, pool in P.items():
    rec = per_q(pool); out[name] = {"size": len(pool)}
    for k, f in F.items():
        pt, ci = stat(rec, f); out[name][k] = [pt, float(ci[0]), float(ci[1])]
    o = out[name]
    print(f"{name:34s} n={len(pool):2d} plur-single {100*o['plurality_minus_single'][0]:+.1f} [{100*o['plurality_minus_single'][1]:+.1f},{100*o['plurality_minus_single'][2]:+.1f}] "
          f"w-plur {100*o['weighted_minus_plurality'][0]:+.1f} [{100*o['weighted_minus_plurality'][1]:+.1f},{100*o['weighted_minus_plurality'][2]:+.1f}] "
          f"supp {100*o['suppressed'][0]:.1f} [{100*o['suppressed'][1]:.1f},{100*o['suppressed'][2]:.1f}] "
          f"share {100*o['suppressed_share_of_error'][0]:.0f} [{100*o['suppressed_share_of_error'][1]:.0f},{100*o['suppressed_share_of_error'][2]:.0f}]", flush=True)
(HERE / "e09_capability_ci.json").write_text(json.dumps(out, indent=1))
