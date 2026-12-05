"""Secondary, post-hoc sensitivity for H2 (added after the mock review, labelled secondary, not part of the frozen decision).
(1) Reliability measured on the 11 presentations other than the P0 presentation (r=0,f=0) used to classify acquired/retained, to remove selection-conditioning.
(2) Same-ensemble contrast: reliability in the greedy ensemble for both cohorts, and in the top-k ensemble for both.
Reliable = correct in at least 10/11 of the other presentations (closest to 10/12). Same template-cluster bootstrap as e14_analysis (seed 20261206)."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import e14_analysis as A

s, tag, gold, P = A.load(False)
n = len(s); corr = P == gold[None, :, None, None]
c12 = corr.reshape(len(A.POOL), n, 12)                  # index = r*3+f, so P0 is index 0
other = c12[:, :, 1:].mean(-1)                           # stability over the other 11
templ = s.template.to_numpy(); ut, tix = np.unique(templ, return_inverse=True)
rng = np.random.default_rng(A.SEED); Wt = np.vstack([np.ones(len(ut)), rng.poisson(1.0, (A.NB, len(ut))).astype(float)]); W = Wt[:, tix]
wm = lambda v, m: (W * m * v).sum(1) / np.where((W * m).sum(1) > 0, (W * m).sum(1), np.nan)
def ci(x):
    x = np.asarray(x); ok = ~np.isnan(x[1:])
    return {"est": float(x[0]), "lo": float(np.percentile(x[1:][ok], A.LO)), "hi": float(np.percentile(x[1:][ok], A.HI))}
ig, it = [A.POOL.index(m) for m in A.ENS["greedy"]], [A.POOL.index(m) for m in A.ENS["topk"]]
cg = np.any([corr[i][:, 0, 0] for i in ig], 0); ct = np.any([corr[i][:, 0, 0] for i in it], 0)
new, both = cg & ~ct, cg & ct
thr = 10 / 11 - 1e-9
rg = (other[ig] >= thr).any(0); rt = (other[it] >= thr).any(0)
out = {"n_acquired": int(new.sum()), "n_retained": int(both.sum()),
       "other11_mixed": {"acq_greedy": ci(wm(rg.astype(float), new)), "ret_topk": ci(wm(rt.astype(float), both)), "diff": ci(wm(rg.astype(float), new) - wm(rt.astype(float), both))},
       "other11_greedy_both": {"acq": ci(wm(rg.astype(float), new)), "ret": ci(wm(rg.astype(float), both)), "diff": ci(wm(rg.astype(float), new) - wm(rg.astype(float), both))},
       "other11_topk_both": {"acq": ci(wm(rt.astype(float), new)), "ret": ci(wm(rt.astype(float), both)), "diff": ci(wm(rt.astype(float), new) - wm(rt.astype(float), both))}}
print(json.dumps(out, indent=1)); (Path(__file__).resolve().parent / "e14_h2_sensitivity.json").write_text(json.dumps(out, indent=1))
