"""E30 analysis (reports/e30_protocol.md). Fit on E29 (dev+test) + E30 dev; evaluate on E30 test."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(Path(__file__).parent))
import e23_reanalysis as e23  # noqa: E402
M3 = ["Qwen2.5-3B-Instruct", "Phi-4-mini-instruct", "SmolLM3-3B"]; e23.POOL = M3
from kpes.aggregate import correct_of  # noqa: E402
from kpes.select import baselines as bl  # noqa: E402
def frame(sample, d, tag):
    s = pd.read_parquet(ROOT / sample); s["gold"] = s.answer.astype(int); return s
def logits(s, d, sp=None):
    return np.stack([np.array([json.load(open(ROOT / d / m / f"{sp}.json"))[i] for i in s.item_id]) for m in M3], 1)
parts = []
for sample, d, sps in (("experiments/blend/e29_sample.parquet", "data/raw/include_e29", ("dev", "test")), ("experiments/blend/e30_sample.parquet", "data/raw/include_e30", ("dev",))):
    s = frame(sample, d, None)
    for sp in sps:
        x = s[s.split == sp].reset_index(drop=True); parts.append((x, np.stack([np.array([json.load(open(ROOT / d / m / f"{sp}.json"))[i] for i in x.item_id]) for m in M3], 1)))
fit_df = pd.concat([p[0] for p in parts], ignore_index=True); fitL = np.concatenate([p[1] for p in parts])
s30 = frame("experiments/blend/e30_sample.parquet", None, None); tdf = s30[s30.split == "test"].reset_index(drop=True)
tL = np.stack([np.array([json.load(open(ROOT / "data/raw/include_e30" / m / "test.json"))[i] for i in tdf.item_id]) for m in M3], 1)
cal = e23.make(fit_df, fitL, "language", "gold", "cluster"); te = e23.make(tdf, tL, "language", "gold", "cluster")
S = [0, 1, 2]; c = bl.Cal(cal)
ut, ti = np.unique(te.cluster, return_inverse=True); rng = np.random.default_rng(20261211)
W = np.vstack([np.ones(len(ut)), rng.poisson(1.0, (2000, len(ut)))])[:, ti]
ci = lambda d, lo=2.5, hi=97.5: [round(float(d[0]), 4), round(float(np.percentile(d[1:], lo)), 4), round(float(np.percentile(d[1:], hi)), 4)]
best = int(np.argmax(1 - cal.E.mean(0))); xb = (1 - te.E[:, best]).astype(float); Mb = e23.macro(xb, W, te.g, te.G)
def lq(x): r = np.sort([x[te.g == i].mean() for i in range(te.G)]); return float(r[:max(1, te.G // 4)].mean())
xs = {}
for an in ("plurality", "r3p_specialist", "r4p_gate"):
    p = e23.AGG[an]().fit(cal, S).predict(te); xs[an] = correct_of(te, p, S, c.acc).astype(float)
M = {k: e23.macro(v, W, te.g, te.G) for k, v in xs.items()}; cov = (te.E[:, S] == 0).any(1); sp = lambda x: int((cov & (x == 0)).sum())
out = {"n_test": int(te.n), "n_clusters": int(len(ut)), "n_fit": int(cal.n), "members": M3, "best_member": M3[best], "best_member_acc": round(float(Mb[0]), 4),
       "plurality_acc": round(float(M["plurality"][0]), 4), "plurality_vs_best": ci(M["plurality"] - Mb)}
for m in ("r3p_specialist", "r4p_gate"):
    out[m] = {"acc": round(float(M[m][0]), 4), "vs_plurality": ci(M[m] - M["plurality"]), "vs_best": ci(M[m] - Mb),
              "recovered": int(((xs["plurality"] == 0) & (xs[m] == 1)).sum()), "destroyed": int(((xs["plurality"] == 1) & (xs[m] == 0)).sum()),
              "suppression_reduction": round(1 - sp(xs[m]) / max(sp(xs["plurality"]), 1), 4), "lq_diff": round(lq(xs[m]) - lq(xs["plurality"]), 4)}
d = out["r3p_specialist"]["vs_plurality"]; out["primary_supported"] = bool(d[1] > 0 and d[0] >= 0.01)
e29 = json.load(open(ROOT / "experiments/e29_analysis.json"))["mixed"]["r3p_specialist"]["vs_plurality"]
se = lambda ci_: (ci_[2] - ci_[1]) / 3.92; w = [1 / se(e29) ** 2, 1 / se(d) ** 2]; pm = (w[0] * e29[0] + w[1] * d[0]) / sum(w); ps = sum(w) ** -0.5
out["pooled_e29_e30_vs_plurality"] = [round(pm, 4), round(pm - 1.96 * ps, 4), round(pm + 1.96 * ps, 4)]
(ROOT / "experiments/e30_analysis.json").write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))
