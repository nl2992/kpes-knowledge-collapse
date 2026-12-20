"""E76: nested information-set ladder (reports/upgrade_v4/e74_protocol.md). Reuses the E31 outer/inner language-fold construction so the first-stage features of the
gate training pairs are out-of-fold. Writes experiments/e76_nested_ladder.json."""
import json, sys
from pathlib import Path
import numpy as np
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
sys.path.insert(0, str(Path(__file__).parent))
import e31_diagnose as e31
import e23_reanalysis as e23

HERE = Path(__file__).resolve().parent
N = e31.NAMES; ix = lambda fs: [N.index(f) for f in fs]
SETS = {"I0": ["p0", "p1"], "I1": ["p0", "p1", "sup0", "sup1"], "I2": ["p0", "p1", "sup0", "sup1", "pm0_0", "pm0_1", "pm0_2", "pm1_0", "pm1_1", "pm1_2"]}
SETS["I3"] = SETS["I2"] + ["ent0", "ent1", "ent2", "marg0", "marg1", "marg2"]; SETS["I4"] = SETS["I3"] + ["gacc0", "gacc1", "gacc2"]


def thr(sc, y):
    grid = np.unique(np.quantile(sc, np.linspace(0, 1, 101))); net = [(y[sc > t].sum(), t) for t in grid] + [(0.0, np.inf)]
    return max(net, key=lambda x: (x[0], x[1]))[1]


def main():
    df, L = e31.load_all(); bench = e23.make(df, L, "language", "gold", "cluster")
    langs = np.array(sorted(df.language.unique())); rng = np.random.default_rng(31); perm = rng.permutation(len(langs)); lang_fold = {l: k % 5 for k, l in zip(range(len(langs)), langs[perm])}
    of = np.array([lang_fold[l] for l in df.language]); NIT = bench.n
    arms = list(SETS) + ["I4_gb", "stacker"]
    rec = {a: [] for a in arms}; items = []; gains = []; folds = []
    for k in range(5):
        tr = np.flatnonzero(of != k); te = np.flatnonzero(of == k)
        inner = np.array(sorted(set(df.language.iloc[tr]))); ip = np.random.default_rng(100 + k).permutation(len(inner)); ifold = {l: j % 4 for j, l in zip(range(len(inner)), inner[ip])}
        iof = np.array([ifold[l] for l in df.language.iloc[tr]]); oof = []
        for j in range(4):
            ft, ap = tr[iof != j], tr[iof == j]; T, _ = e31.build(df, L, ft, ap, bench); T[:, 0] = ap[T[:, 0].astype(int)]; oof.append(T)
        Tr = np.vstack(oof); Te, _ = e31.build(df, L, tr, te, bench); Te[:, 0] = te[Te[:, 0].astype(int)]
        gain = lambda T: T[:, -1] - T[:, -2]; ytr, yte = gain(Tr), gain(Te); mtr = ytr != 0
        for a in SETS:
            c = ix(SETS[a]); m = make_pipeline(StandardScaler(), LogisticRegression(C=0.5, max_iter=3000)).fit(Tr[mtr][:, c], (ytr[mtr] > 0).astype(int))
            t = thr(m.decision_function(Tr[:, c]), ytr); rec[a].append(m.decision_function(Te[:, c]) > t)
        c = ix(SETS["I4"]); gbm = GradientBoostingClassifier(n_estimators=120, max_depth=2, learning_rate=0.05, subsample=0.8, random_state=0).fit(Tr[mtr][:, c], (ytr[mtr] > 0).astype(int))
        rec["I4_gb"].append(gbm.decision_function(Te[:, c]) > thr(gbm.decision_function(Tr[:, c]), ytr))
        dpi = N.index("dp"); rec["stacker"].append(Te[:, dpi] > max(thr(Tr[:, dpi], ytr), 0.0))
        items.append(Te[:, 0].astype(int)); gains.append(yte); folds.append(np.full(len(Te), k)); print("fold", k, flush=True)
    item = np.concatenate(items); g = np.concatenate(gains); fold = np.concatenate(folds); dec = {a: np.concatenate(rec[a]) for a in arms}
    oracle = 100 * float((g > 0).sum()) / NIT
    uit = np.unique(item); where = {i: np.flatnonzero(item == i) for i in uit}; r2 = np.random.default_rng(76)
    net = lambda a, idx: 100 * g[idx][dec[a][idx]].sum() / NIT
    B = 1000; bs = {a: [] for a in arms}; bd = {a: [] for a in arms}
    for _ in range(B):
        idx = np.concatenate([where[i] for i in r2.choice(uit, len(uit))])
        for a in arms: bs[a].append(net(a, idx))
        for a in arms: bd[a].append(bs[a][-1] - bs["stacker"][-1])
    ci = lambda v: [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]; al = np.arange(len(g))
    res = {"n_pairs": int(len(g)), "oracle_headroom_pct": oracle, "arms": {}}
    for a in arms:
        n_ = net(a, al); res["arms"][a] = {"net_gain_pct_items": float(n_), "ci": ci(bs[a]), "minus_stacker": float(n_ - net("stacker", al)), "minus_stacker_ci": ci(bd[a]),
                                         "headroom_captured": float(n_ / oracle), "override_rate": float(dec[a].mean())}
    lang = df.language.values[item]; ul = np.unique(lang); wl = {l: np.flatnonzero(lang == l) for l in ul}; r3 = np.random.default_rng(761); lb = {a: [] for a in arms}; ld = {a: [] for a in arms}
    nit = {l: int((df.language.values == l).sum()) for l in ul}                      # all items of a language, including those with no competing pair
    for _ in range(B):
        pick = r3.choice(ul, len(ul)); idx = np.concatenate([wl[l] for l in pick]); den = sum(nit[l] for l in pick)
        for a in arms: lb[a].append(100 * g[idx][dec[a][idx]].sum() / den)
        for a in arms: ld[a].append(lb[a][-1] - lb["stacker"][-1])
    for a in arms: res["arms"][a]["language_cluster_ci"] = ci(lb[a]); res["arms"][a]["minus_stacker_language_cluster_ci"] = ci(ld[a])
    json.dump(res, open(HERE / "e76_nested_ladder.json", "w"), indent=1); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
