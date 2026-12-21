"""E85 analysis (protocol reports/upgrade_v4/e85_protocol.md). Net gain over plurality, in percent of the 8,900 items, for question-plus-candidates judge (QC), candidates-only judge (C),
direct-answer restricted to the two candidates (D, cached E45 logits) and the E31 stacker rule. Override thresholds are fitted on the other outer language folds (floor 0)."""
import json, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(Path(__file__).parent))
import e31_diagnose as e31
from e76_nested_ladder import thr

df, _ = e31.load_all()
z = np.load(ROOT / "experiments/e31_pairs.npz", allow_pickle=True); N = [str(n) for n in z["names"]]; P = z["pairs"]; NIT = len(df)
item = P[:, 0].astype(int); a0 = P[:, N.index("a0")].astype(int); a1 = P[:, N.index("a1")].astype(int); g = P[:, N.index("ok1")] - P[:, N.index("ok0")]; fold = P[:, N.index("fold")].astype(int)
J = json.load(open(ROOT / "experiments/results/e85/judge.json")); L = json.load(open(ROOT / "experiments/results/e45/llama.json")); ids = df.item_id.values
S = {}
S["QC"] = np.array([J[f"{r}|QC"][1] - J[f"{r}|QC"][0] for r in range(len(item))])      # logit(a1 letter) - logit(a0 letter)
S["C"] = np.array([J[f"{r}|C"][1] - J[f"{r}|C"][0] for r in range(len(item))])
S["D"] = np.array([L[ids[i]][b] - L[ids[i]][a] for r, (i, a, b) in enumerate(zip(item, a0, a1))])
S["stacker"] = P[:, N.index("dp")]
dec = {}; fixed = {}
for a, s in S.items():
    d = np.zeros(len(g), bool)
    for k in np.unique(fold):
        te = fold == k; t = max(thr(s[~te], g[~te]), 0.0); d[te] = s[te] > t
    dec[a] = d; fixed[a] = s > 0
primary = fixed   # fixed zero threshold: fitted thresholds would reuse E31 first-stage predictions trained on the evaluation fold (ARIS round 7)
oracle = 100 * float((g > 0).sum()) / NIT
net = lambda d, idx: 100 * g[idx][d[idx]].sum() / NIT
lang = df.language.values[item]; ul = np.unique(lang); wl = {l: np.flatnonzero(lang == l) for l in ul}; nit = {l: int((df.language.values == l).sum()) for l in ul}
uit = np.unique(item); wi = {i: np.flatnonzero(item == i) for i in uit}; rng = np.random.default_rng(85); al = np.arange(len(g))
ci = lambda v: [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]
res = {"n_pairs": int(len(g)), "oracle_headroom_pct": oracle, "arms": {}, "paired": {}}
for a in S:
    res["arms"][a] = {"net_gain_pct_fitted_threshold_descriptive": float(net(dec[a], al)), "net_gain_pct": float(net(fixed[a], al)), "override_rate": float(fixed[a].mean()), "auroc_gain_positive": None}
    pos, neg = S[a][g > 0], S[a][g < 0]
    if len(pos) and len(neg): res["arms"][a]["auroc_gain_positive"] = float(np.mean([(p > neg).mean() + 0.5 * (p == neg).mean() for p in pos[:3000]]))
B = 1000; boot = {a: [] for a in S}; lboot = {a: [] for a in S}
for _ in range(B):
    idx = np.concatenate([wi[i] for i in rng.choice(uit, len(uit))])
    for a in S: boot[a].append(net(fixed[a], idx))
    ls = rng.choice(ul, len(ul)); idx = np.concatenate([wl[l] for l in ls]); den = sum(nit[l] for l in ls)
    for a in S: lboot[a].append(100 * g[idx][fixed[a][idx]].sum() / den)
for a in S: res["arms"][a]["ci_item"] = ci(boot[a]); res["arms"][a]["ci_language"] = ci(lboot[a])
for x, y in (("QC", "stacker"), ("QC", "D"), ("QC", "C"), ("D", "stacker")):
    db = np.array(boot[x]) - np.array(boot[y]); dl = np.array(lboot[x]) - np.array(lboot[y])
    res["paired"][f"{x}_minus_{y}"] = {"diff": float(net(fixed[x], al) - net(fixed[y], al)), "ci_item": ci(db), "ci_language": ci(dl)}
dacc = float(np.mean([np.argmax(L[ids[i]]) == df.gold.iloc[i] if hasattr(df, "gold") else np.nan for i in range(len(df))]))
res["llama_direct_accuracy_pct"] = 100 * dacc
json.dump(res, open(Path(__file__).with_suffix(".json"), "w"), indent=1); print(json.dumps(res, indent=1))
