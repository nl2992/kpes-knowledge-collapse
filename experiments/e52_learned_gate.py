"""E52 learned gate (EXPLORATORY; no new generation). Gate uses ANCHOR-ONLY features (no small-member cost): calibrated max-prob, margin, entropy, sorted probs, option-letter one-hot of anchor answer, prompt length not used.
Train on the 8,900 development items (E45 Llama + E31 small models cached; gain target needs the small members only for the labels), then apply once to E48 and E49 (already-consumed confirmation data: results are descriptive).
Two targets: (A) anchor wrong; (B) gain = full-pool correct - anchor correct (regression via gradient boosting). Compare with the frozen max-prob gate at matched query rates. Gate configurations fixed here before looking at test numbers."""
import json, sys
from pathlib import Path
import numpy as np
import pyarrow.parquet  # noqa: F401
sys.path.insert(0, str(Path(__file__).parent))
import e31_diagnose as E31, e48_score as S48, e49_score as S49
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from sklearn.linear_model import LogisticRegression
ROOT = E31.ROOT; cfg = json.load(open(ROOT / "experiments/e47_frozen_config.json")); T = np.array(cfg["temperatures_dev_fit"])
def lsm(z): z = z - z.max(-1, keepdims=True); return z - np.log(np.exp(z).sum(-1, keepdims=True))
def feats(la):  # la: anchor logits (n,4)
    p = np.exp(lsm(la / T[3])); s = np.sort(p, 1); ent = -(p * np.log(p + 1e-12)).sum(1); oh = np.eye(4)[p.argmax(1)]
    return np.column_stack([s[:, ::-1], s[:, -1] - s[:, -2], ent, oh])
df, L3 = E31.load_all(); R = json.load(open(ROOT / "experiments/results/e45/llama.json")); L = np.concatenate([L3, np.array([R[i] for i in df.item_id])[:, None, :]], 1)
y = df.gold.to_numpy().astype(int); lp = np.stack([lsm(L[:, m] / T[m]) for m in range(4)], 1); full = lp.sum(1).argmax(1); anchor = L[:, 3].argmax(1)
Xd = feats(L[:, 3]); wrong = (anchor != y).astype(int); gain = (full == y).astype(float) - (anchor == y).astype(float)
gA = LogisticRegression(max_iter=2000).fit(Xd, wrong); gB = HistGradientBoostingRegressor(max_iter=100, learning_rate=0.05, max_depth=3, random_state=0).fit(Xd, gain)
gC = HistGradientBoostingClassifier(max_iter=100, learning_rate=0.05, max_depth=3, random_state=0).fit(Xd, wrong)
def run(S, res):
    d = S.build_df(); D = {m: json.load(open(ROOT / f"experiments/results/{res}/{m}.json")) for m in ["Qwen2.5-3B-Instruct", "Phi-4-mini-instruct", "SmolLM3-3B", "Llama-3.1-8B-Instruct-bnb-4bit"]}
    Lt = np.stack([np.array([D[m][i] for i in d.item_id]) for m in D], 1); yt = np.array([int(a) if not isinstance(a, str) else "ABCD".index(a) for a in d.answer]); n = len(yt)
    lpt = np.stack([lsm(Lt[:, m] / T[m]) for m in range(4)], 1); ft = lpt.sum(1).argmax(1); an = Lt[:, 3].argmax(1); X = feats(Lt[:, 3]); oa = (an == yt).astype(float)
    cl = d.cluster.values; u, inv = np.unique(cl, return_inverse=True); k = len(u); W = np.random.default_rng(5).multinomial(k, np.ones(k) / k, size=2000).astype(float); cnt = np.bincount(inv, minlength=k).astype(float)
    ci = lambda v: [100 * float(np.percentile((W @ np.bincount(inv, weights=v, minlength=k)) / (W @ cnt), q)) for q in (2.5, 97.5)]
    sig = {"maxprob(frozen)": -np.exp(lsm(Lt[:, 3] / T[3])).max(1), "logit_wrong": gA.predict_proba(X)[:, 1] if False else gA.decision_function(X), "gb_wrong": gC.predict_proba(X)[:, 1], "gb_gain": gB.predict(X)}
    out = {"anchor": 100 * oa.mean(), "full": 100 * float((ft == yt).mean())}
    for r in (0.25, 0.43, 0.54, 0.75):
        row = {}; base = None
        for nm, sc in sig.items():
            qm = sc >= np.quantile(sc, 1 - r); v = (np.where(qm, ft, an) == yt).astype(float); row[nm] = dict(acc=100 * float(v.mean()), vs_anchor=100 * float((v - oa).mean()))
            if nm == "maxprob(frozen)": base = v
            else: row[nm]["vs_maxprob_gate_pp"] = 100 * float((v - base).mean()); row[nm]["ci"] = ci(v - base)
        out[f"rate={r}"] = row
    return out
res = {"E48": run(S48, "e48"), "E49": run(S49, "e49")}; (ROOT / "experiments/e52_learned_gate.json").write_text(json.dumps(res, indent=1))
for ds, r in res.items():
    print(ds, "anchor %.2f full %.2f" % (r["anchor"], r["full"]))
    for k, row in r.items():
        if k.startswith("rate"): print(" ", k, {nm: (round(v["acc"], 2), round(v.get("vs_maxprob_gate_pp", 0), 2), [round(x, 2) for x in v["ci"]] if "ci" in v else None) for nm, v in row.items()})
