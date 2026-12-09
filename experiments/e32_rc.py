"""E32/E33: recovery-destruction estimators and dependence-aware features (development data, CPU, cached logits).
python experiments/e32_rc.py [include|blend]   nested leave-groups-out (5 outer / 4 inner folds by language or country)."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
sys.path.insert(0, str(Path(__file__).parent))
import e31_diagnose as E31  # noqa: E402
import e23_reanalysis as e23  # noqa: E402
ROOT = E31.ROOT; NAMES = E31.NAMES; S = E31.S; sub = E31.sub; pair_table = E31.pair_table
from kpes.retention import ProbStacker  # noqa: E402

def load_blend():
    import json as J
    man = pd.read_csv(ROOT / "experiments/blend/manifest.csv"); man["gold"] = man.answer_idx.map(dict(A=0, B=1, C=2, D=3)); man = man.sort_values("mcqid").reset_index(drop=True)
    R = {m: J.load(open(ROOT / "data/raw/blend/e23_natural" / m / "presentations.json")) for m in E31.M3}
    L = np.stack([np.array([R[m][f"{q}|0|0"] for q in man.mcqid]) for m in E31.M3], 1)
    man["language"] = man.country; man["cluster"] = man.template; return man, L

def dep_stats(fit):
    """historical stats from a fit bench: error phi between members, per-pattern and per-group dissenter accuracy."""
    E = fit.E[:, S].astype(float); phi = np.corrcoef(E.T); cod = fit.codes[:, S]; n = fit.n
    maj = np.array([np.bincount(c, minlength=4).argmax() for c in cod]); cnt = np.array([np.bincount(c, minlength=4).max() for c in cod])
    dis = np.full(n, -1)
    for i in range(n):
        if cnt[i] == 2: dis[i] = int(np.flatnonzero(cod[i] != maj[i])[0])
    st = {"phi": phi, "dis_acc": np.full(3, 0.3), "maj_acc": np.full(3, 0.5), "g_dis": {}, "G": fit.G}
    for j in range(3):
        m = dis == j
        if m.sum() > 5: st["dis_acc"][j] = (E[m, j] == 0).mean(); st["maj_acc"][j] = np.mean([(fit.codes[i, S[0]] * 0 + 1) and ((cod[i, k] == maj[i]) and E[i, k] == 0 for k in range(3) if k != j).__next__() for i in np.flatnonzero(m)]) if False else (1 - E[m][:, [k for k in range(3) if k != j]].mean())
    st["g_gap"] = np.zeros(fit.G)                                   # group-level: accuracy of best member minus plurality-like (mean member)
    for g in range(fit.G):
        m = fit.g == g
        if m.sum() > 5: st["g_gap"][g] = (1 - E[m].mean(0)).max() - (1 - E[m].mean())
    return st

def extend(T, bench_ap, idx_ap, st):
    cod = bench_ap.codes[:, S]; ex = []
    for r in T:
        i = int(r[0]); a0, a1 = int(r[1]), int(r[2]); c = cod[i]
        sup1 = np.flatnonzero(c == a1); sup0 = np.flatnonzero(c == a0)
        ph = lambda s: np.mean([st["phi"][p, q] for p in s for q in s if p < q]) if len(s) > 1 else 0.0
        dj = sup1[0] if len(sup1) == 1 and len(sup0) == 2 else -1
        ex.append([ph(sup0), ph(sup1), float(len(sup1) == 1 and len(sup0) == 2), st["dis_acc"][dj] if dj >= 0 else 0.0, st["g_gap"][bench_ap.g[i]], float(len(set(c)) == 3)])
    return np.hstack([T, np.array(ex)])

XN = NAMES[3:-2] + ["ph0", "ph1", "twoone", "hist_dis_acc", "g_gap", "alldiff"]

def run(kind):
    if kind == "include": df, L = E31.load_all()
    else: df, L = load_blend()
    bench = e23.make(df, L, "language", "gold", "cluster")
    langs = np.array(sorted(df.language.unique())); fold = lambda seed, K: dict(zip(langs[np.random.default_rng(seed).permutation(len(langs))], range(len(langs))))
    lf = {l: k % 5 for l, k in fold(31, 5).items()}; of = np.array([lf[l] for l in df.language])
    cols = lambda T, names: T[:, [(NAMES + XN[len(NAMES[3:-2]):]).index(f) if f in NAMES else 0 for f in names]]
    ALL = NAMES + ["ph0", "ph1", "twoone", "hist_dis_acc", "g_gap", "alldiff"]; ix = {n: i for i, n in enumerate(ALL)}
    X = lambda T, feats: T[:, [ix[f] for f in feats]]
    base_f = NAMES[3:-2]; ext_f = XN
    out = {"kind": kind, "n_items": int(bench.n), "n_groups": int(len(langs))}; res = {}; pairs = []
    for k in range(5):
        tr, te = np.flatnonzero(of != k), np.flatnonzero(of == k)
        ig = np.array(sorted(set(df.language.iloc[tr]))); im = {l: j % 4 for l, j in zip(ig[np.random.default_rng(100 + k).permutation(len(ig))], range(len(ig)))}
        iof = np.array([im[l] for l in df.language.iloc[tr]]); rows = []
        for j in range(4):
            ft, ap = tr[iof != j], tr[iof == j]
            a = ProbStacker().fit(sub(bench, ft), S); T = pair_table(sub(bench, ap), a); T[:, 0] = ap[T[:, 0].astype(int)]
            st = dep_stats(sub(bench, ft)); rows.append(extend(T, sub(bench, np.arange(bench.n)), None, st) if False else None)
            Tb = pair_table(sub(bench, ap), a); st = dep_stats(sub(bench, ft)); Te_ = extend(Tb, sub(bench, ap), None, st); Te_[:, 0] = ap[Tb[:, 0].astype(int)]; rows[-1] = Te_
        Tr = np.vstack(rows)
        a = ProbStacker().fit(sub(bench, tr), S); Tb = pair_table(sub(bench, te), a); st = dep_stats(sub(bench, tr)); Te = extend(Tb, sub(bench, te), None, st); Te[:, 0] = te[Tb[:, 0].astype(int)]
        gtr = Tr[:, ix["ok1"]] - Tr[:, ix["ok0"]]; gte = Te[:, ix["ok1"]] - Te[:, ix["ok0"]]; n = len(te)
        yR = lambda g: (g > 0).astype(int); yD = lambda g: (g < 0).astype(int)
        def fit_pair(feats, kind_):
            if kind_ == "lr":
                mk = lambda: LogisticRegression(C=0.5, max_iter=3000)
            else:
                mk = lambda: GradientBoostingClassifier(n_estimators=120, max_depth=2, learning_rate=0.05, subsample=0.8, random_state=0)
            return mk().fit(X(Tr, feats), yR(gtr)), mk().fit(X(Tr, feats), yD(gtr))
        def policy(feats, kind_, lam_grid=(1.0, 1.5, 2.0, 3.0)):
            mR, mD = fit_pair(feats, kind_)
            def sc(T, lam): return mR.predict_proba(X(T, feats))[:, 1] - lam * mD.predict_proba(X(T, feats))[:, 1]
            best = (-1e9, 0, 0.0)
            for lam in lam_grid:
                s = sc(Tr, lam)
                for t in np.unique(np.r_[np.quantile(s, np.linspace(0, 1, 61)), 0.0]):
                    v = gtr[s > t].sum()
                    if v > best[0] + 1e-9 or (abs(v - best[0]) < 1e-9 and t > best[2]): best = (v, lam, t)
            return (sc(Te, best[1]) > best[2]), mR, mD
        out_k = {}
        dp = Te[:, ix["dp"]]; out_k["plurality"] = 0.0; out_k["R3p_dp>0"] = gte[dp > 0].sum() / n
        m = gte != 0
        out_k["auc_dp"] = roc_auc_score(gte[m] > 0, dp[m]) if len(set(gte[m] > 0)) == 2 else np.nan
        for name, feats, kd in (("RC-2 (pR,pD lr)", base_f, "lr"), ("RC-4 (+dependence lr)", ext_f, "lr"), ("RC-5 (+dependence gb)", ext_f, "gb")):
            g, mR, mD = policy(feats, kd); out_k[name] = gte[g].sum() / n
            sc2 = mR.predict_proba(X(Te, feats))[:, 1] - mD.predict_proba(X(Te, feats))[:, 1]
            out_k["auc_" + name.split()[0]] = roc_auc_score(gte[m] > 0, sc2[m]) if len(set(gte[m] > 0)) == 2 else np.nan
            out_k["n_override_" + name.split()[0]] = int(g.sum()); out_k["rec_" + name.split()[0]] = int((gte[g] > 0).sum()); out_k["des_" + name.split()[0]] = int((gte[g] < 0).sum())
        for kx, v in out_k.items(): res.setdefault(kx, []).append(float(v))
    out["mean_over_outer_folds"] = {k: round(float(np.nanmean(v)), 4) for k, v in res.items()}; out["per_fold"] = {k: [round(x, 4) for x in v] for k, v in res.items() if not k.startswith(("n_o", "rec", "des"))}
    out["sum_counts"] = {k: int(np.sum(v)) for k, v in res.items() if k.startswith(("n_o", "rec", "des"))}
    (ROOT / f"experiments/e32_rc_{kind}.json").write_text(json.dumps(out, indent=1)); print(json.dumps(out["mean_over_outer_folds"], indent=1)); print(out["sum_counts"])

if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else "include")
