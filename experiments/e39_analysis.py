"""E39 analysis (reports/upgrade_v3/e39_protocol.md). Development data. python experiments/e39_analysis.py [model_stem ...]
Writes experiments/e39_analysis.json."""
import json, sys
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GroupKFold
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(Path(__file__).parent))
RES = ROOT / "experiments/results/e39"; B = 2000; rng = np.random.default_rng(1)


def lsm(x): x = np.asarray(x, float); return x - np.log(np.exp(x - x.max()).sum()) - x.max()


def features(res, c, rows):
    f = {k: [] for k in ("v1", "v2", "v3", "v5")}; bias = {"pos_AminusB": [], "v1_a0": [], "v1_a1": []}
    for r in rows:
        x = res[str(r)]; a0, a1 = int(c["a0"][r]), int(c["a1"][r]); y = lambda t: x[t][0] - x[t][1]
        f["v1"].append(y("v1_a1") - y("v1_a0")); f["v2"].append(-y("v2_01")); f["v3"].append((-y("v2_01") + y("v2_10")) / 2)
        l = lsm(x["v5"]); f["v5"].append(l[a1] - l[a0])
        bias["pos_AminusB"].append((y("v2_01") + y("v2_10")) / 2); bias["v1_a0"].append(y("v1_a0")); bias["v1_a1"].append(y("v1_a1"))
    return {k: np.array(v) for k, v in f.items()}, {k: float(np.mean(v)) for k, v in bias.items()}


def oof(X, y, grp, train_mask, k=5):
    p = np.full(len(y), np.nan)
    for tr, te in GroupKFold(k).split(X, y, grp):
        tr = tr[train_mask[tr]]; m = LogisticRegression(C=1.0, max_iter=1000).fit(X[tr], y[tr]); p[te] = m.predict_proba(X[te])[:, 1]
    return p


def boot(fn, cl, n=B):
    u = np.unique(cl); idx = {g: np.where(cl == g)[0] for g in u}; out = []
    for _ in range(n):
        s = np.concatenate([idx[g] for g in rng.choice(u, len(u))]); out.append(fn(s))
    return [float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))]


def main():
    import e31_diagnose as e31
    df, _ = e31.load_all()
    z = np.load(ROOT / "experiments/e31_pairs.npz", allow_pickle=True); c = {str(n): z["pairs"][:, k] for k, n in enumerate(z["names"])}
    stems = sys.argv[1:] or [p.stem for p in sorted(RES.glob("*.json")) if not p.stem.endswith(("meta", "cache", "smoke"))]
    out = {}
    for st in stems:
        res = json.load(open(RES / f"{st}.json")); rows = np.array(sorted(map(int, res)))
        ok0, ok1, dp = c["ok0"][rows], c["ok1"][rows], c["dp"][rows]
        rec, des = ok1 > ok0, ok0 > ok1; sc = rec | des; ov = dp > 0
        d = df.iloc[c["i"][rows].astype(int)]; grp = d.language.values; cl = d.cluster.values
        F, bias = features(res, c, rows); o = {"n_pairs": len(rows), "n_single_correct": int(sc.sum()), "n_deployed_override_single_correct": int((sc & ov).sum()), "bias": bias}
        o["auc_dp_primary"] = float(roc_auc_score(rec[sc], dp[sc]))
        for k, v in F.items():
            o[f"auc_{k}_primary"] = float(roc_auc_score(rec[sc], v[sc])); o[f"auc_{k}_overridden"] = float(roc_auc_score(rec[sc & ov], v[sc & ov])) if (sc & ov).sum() > 20 and len(set(rec[sc & ov])) == 2 else None
        # incremental: dp-only vs dp+verifier scores (leave-language-out)
        base = oof(dp[:, None], rec.astype(int), grp, sc); a_base = roc_auc_score(rec[sc], base[sc])
        for name, cols in (("dp+v1", ["v1"]), ("dp+v3", ["v3"]), ("dp+v5", ["v5"]), ("dp+all", ["v1", "v3", "v5"])):
            X = np.column_stack([dp] + [F[k] for k in cols]); p = oof(X, rec.astype(int), grp, sc); a = roc_auc_score(rec[sc], p[sc])
            sidx = np.where(sc)[0]; delta = lambda s, p=p: roc_auc_score(rec[sidx][s], p[sidx][s]) - roc_auc_score(rec[sidx][s], base[sidx][s])
            ci = boot(lambda s: delta(s), cl[sidx]); o[name] = {"auc": float(a), "auc_dp_only": float(a_base), "delta": float(a - a_base), "delta_ci95": ci,
                "net_gain_per_pair": float(((p > .5) & rec).sum() - ((p > .5) & des).sum()) / len(rows)}
        o["net_gain_per_pair_dp_gt0"] = float((ov & rec).sum() - (ov & des).sum()) / len(rows)
        out[st] = o; print(st, json.dumps(o, indent=1))
    (ROOT / "experiments/e39_analysis.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
