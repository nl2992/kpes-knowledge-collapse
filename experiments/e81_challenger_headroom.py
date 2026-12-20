"""E81 (ARIS round 5 and 6): how much recovery headroom does choosing a single challenger exclude? Compares the chosen-challenger oracle (base wrong, chosen challenger right)
with the all-selected-member oracle (base wrong, some selected member right) on the E31 outer language folds. Cached INCLUDE logits only.
Writes experiments/e81_challenger_headroom.json."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import e31_diagnose as e31
import e23_reanalysis as e23

HERE = Path(__file__).resolve().parent
df, L = e31.load_all(); bench = e23.make(df, L, "language", "gold", "cluster")
langs = np.array(sorted(df.language.unique())); rng = np.random.default_rng(31); perm = rng.permutation(len(langs)); lang_fold = {l: k % 5 for k, l in zip(range(len(langs)), langs[perm])}
of = np.array([lang_fold[l] for l in df.language]); N = e31.NAMES
item, chosen, allm, lang = [], [], [], []
for k in range(5):
    tr = np.flatnonzero(of != k); te = np.flatnonzero(of == k)
    Te, _ = e31.build(df, L, tr, te, bench); idx = te[Te[:, 0].astype(int)]
    ok0, ok1 = Te[:, N.index("ok0")] > 0, Te[:, N.index("ok1")] > 0
    anyok = (bench.E[idx][:, e31.S] == 0).any(1)
    item.append(idx); chosen.append((~ok0) & ok1); allm.append((~ok0) & anyok)
item = np.concatenate(item); chosen = np.concatenate(chosen); allm = np.concatenate(allm); lang = df.language.values[item]
NIT = bench.n; res = {"n_items": int(NIT), "n_items_with_alternative": int(len(item))}
res["chosen_challenger_oracle_pct_items"] = 100 * chosen.sum() / NIT; res["all_member_oracle_pct_items"] = 100 * allm.sum() / NIT
res["missed_fraction"] = float(1 - chosen.sum() / allm.sum()); res["chosen_subset_of_all"] = bool((chosen <= allm).all())
r2 = np.random.default_rng(81); ul = np.unique(lang); wl = {l: np.flatnonzero(lang == l) for l in ul}; nit = {l: int((df.language.values == l).sum()) for l in ul}
bs = []; bi = []
uit = np.unique(item); wi = {i: np.flatnonzero(item == i) for i in uit}
for _ in range(1000):
    pick = r2.choice(ul, len(ul)); idx = np.concatenate([wl[l] for l in pick]); bs.append(1 - chosen[idx].sum() / allm[idx].sum())
    pk = r2.choice(uit, len(uit)); ix = np.concatenate([wi[i] for i in pk]); bi.append(1 - chosen[ix].sum() / allm[ix].sum())
ci = lambda v: [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]
res["missed_fraction_ci_language"] = ci(bs); res["missed_fraction_ci_item"] = ci(bi)
res["interpretation_thresholds"] = {"small": 0.10, "substantial": 0.25}
json.dump(res, open(HERE / "e81_challenger_headroom.json", "w"), indent=1); print(json.dumps(res, indent=1))
