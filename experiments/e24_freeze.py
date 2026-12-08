"""Freeze the KPES-R configuration for E24 using INCLUDE dev only (5-fold cluster CV on dev). Selector fixed a priori: top-k accuracy, k=3.
Method under test: r3p_specialist (primary), r4p_gate (secondary). Strongest baseline = best dev-CV accuracy among {plurality, group_competence, dawid_skene, stacked, family_balanced, r2_prob_average}.
"""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(Path(__file__).parent))
from e23_reanalysis import AGG, POOL, make  # noqa: E402
from kpes.aggregate import correct_of  # noqa: E402
from kpes.select import baselines as bl  # noqa: E402

s = pd.read_parquet(ROOT / "experiments/blend/include_sample.parquet"); s["gold"] = s.answer.astype(int)
d = s[s.split == "dev"].reset_index(drop=True)
R = {m: json.load(open(ROOT / "data/raw/include" / m / "dev.json")) for m in POOL}
L = np.stack([np.array([R[m][i] for i in d.item_id]) for m in POOL], 1)
b = make(d, L, "language", "gold", "cluster")
cl = np.unique(b.cluster); rng = np.random.default_rng(5); fold_of = dict(zip(cl, rng.permutation(len(cl)) % 5)); fo = np.array([fold_of[c] for c in b.cluster])


def sub(b, idx):
    o = b.subset(idx); o.L = b.L[idx]; o.cluster = b.cluster[idx]; return o


acc = {}; best_single = {}
for an, mk in AGG.items():
    ok = np.zeros(b.n)
    for k in range(5):
        tr, te = np.flatnonzero(fo != k), np.flatnonzero(fo == k); c, e = sub(b, tr), sub(b, te)
        S = bl.topk_accuracy(bl.Cal(c), 3); ag = mk().fit(c, S); ok[te] = correct_of(e, ag.predict(e), S, 1 - c.E.mean(0))
    acc[an] = float(ok.mean())
bs = np.zeros(b.n)
for k in range(5):
    tr, te = np.flatnonzero(fo != k), np.flatnonzero(fo == k); c = sub(b, tr); m = int(np.argmax(1 - c.E.mean(0))); bs[te] = 1 - b.E[te, m]
base = ["plurality", "group_competence", "dawid_skene", "stacked", "family_balanced", "r2_prob_average"]
strongest = max(base, key=lambda a: acc[a])
cfg = {"frozen": "2026-12-08", "dev_n": int(b.n), "dev_cv_acc": acc, "dev_cv_best_single": float(bs.mean()), "selector": "topk_accuracy", "k": 3, "primary_method": "r3p_specialist", "secondary_method": "r4p_gate", "strongest_baseline": strongest, "bootstrap": "paired cluster Poisson, 2000 reps, seed 20261211, 95% intervals (primary 97.5%)", "fit_data_for_test": "INCLUDE dev only"}
(ROOT / "experiments/e24_frozen_config.json").write_text(json.dumps(cfg, indent=1)); print(json.dumps(cfg, indent=1))
