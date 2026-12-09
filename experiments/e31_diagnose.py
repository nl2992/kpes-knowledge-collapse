"""E31 (KPES 2.0): diagnose R3p recovery/destruction on pooled DEVELOPMENT data (CPU, cached logits, no model calls).
Pools INCLUDE E24 + E29 + E30 (30 languages, fixed ensemble Qwen2.5-3B / Phi-4-mini / SmolLM3), all of which have been inspected, so this is development, not confirmation.
Nested leave-languages-out: outer 5 folds by language; R3p scores on the outer training part are out-of-fold (inner 4 language folds); a second-stage gate is trained on those
out-of-fold pairs and evaluated on the outer held-out languages. Writes experiments/e31_pairs.npz and experiments/e31_diagnosis.json.
python experiments/e31_diagnose.py"""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(Path(__file__).parent))
import e23_reanalysis as e23  # noqa: E402
M3 = ["Qwen2.5-3B-Instruct", "Phi-4-mini-instruct", "SmolLM3-3B"]; e23.POOL = M3
from kpes.aggregate import weighted_vote  # noqa: E402
from kpes.retention import ProbStacker, _softmax  # noqa: E402
S = [0, 1, 2]


def load_all():
    parts = []
    for sample, d, sps in (("e24", "data/raw/include", ("dev", "test")), ("e29", "data/raw/include_e29", ("dev", "test")), ("e30", "data/raw/include_e30", ("dev", "test"))):
        s = pd.read_parquet(ROOT / ("experiments/blend/include_sample.parquet" if sample == "e24" else f"experiments/blend/{sample}_sample.parquet")); s["gold"] = s.answer.astype(int)
        for sp in sps:
            x = s[s.split == sp].reset_index(drop=True); R = {m: json.load(open(ROOT / d / m / f"{sp}.json")) for m in M3}
            x["src"] = sample; parts.append((x, np.stack([np.array([R[m][i] for i in x.item_id]) for m in M3], 1)))
    df = pd.concat([p[0] for p in parts], ignore_index=True); L = np.concatenate([p[1] for p in parts])
    return df, L


def sub(b, idx):
    o = b.subset(idx); o.L = b.L[idx]; o.cluster = b.cluster[idx]; return o


def pair_table(b, agg):
    """for each item: baseline (plurality) answer a0, best other candidate a1 with R3p scores p0,p1 and second-stage features. Rows only where a1 exists."""
    base = weighted_vote(b, agg.S, np.ones((b.n, len(agg.S))), agg.acc)
    qid, cand, p = agg.predict_scores(b)
    P = _softmax(b.L / agg.T[None, :, None])[:, agg.S, :]                      # calibrated member probs (n, 3, 4)
    d = {}
    for i, a, s in zip(qid, cand, p):
        r = d.setdefault(i, {"p0": 0.0, "a1": -1, "p1": -1.0})
        if a == base[i]: r["p0"] = s
        elif s > r["p1"]: r["a1"], r["p1"] = a, s
    rows = []
    gk = lambda i, a: float(((b.codes[i, agg.S] == a) & (b.E[i, agg.S] == 0)).any()) if a >= 0 else 0.0
    cod = b.codes[:, agg.S]
    for i, r in d.items():
        if r["a1"] < 0: continue
        a0, a1 = base[i], r["a1"]
        sup0, sup1 = (cod[i] == a0).sum(), (cod[i] == a1).sum()
        pm = P[i]; ent = -(pm * np.log(np.clip(pm, 1e-9, 1))).sum(1)
        top = np.sort(pm, 1); marg = top[:, -1] - top[:, -2]
        gacc = agg.tab[b.g[i]]
        rows.append([i, a0, a1, r["p0"], r["p1"], r["p1"] - r["p0"], sup0, sup1, *pm[:, a0], *pm[:, a1], *ent, *marg, *gacc, gk(i, a0), gk(i, a1)])
    return np.array(rows)


NAMES = ["i", "a0", "a1", "p0", "p1", "dp", "sup0", "sup1"] + [f"pm0_{j}" for j in range(3)] + [f"pm1_{j}" for j in range(3)] + [f"ent{j}" for j in range(3)] + [f"marg{j}" for j in range(3)] + [f"gacc{j}" for j in range(3)] + ["ok0", "ok1"]
FEAT = NAMES[3:-2]


def build(df, L, idx_fit, idx_apply, bench):
    a = ProbStacker().fit(sub(bench, idx_fit), S)
    return pair_table(sub(bench, idx_apply), a), a


def main():
    df, L = load_all(); bench = e23.make(df, L, "language", "gold", "cluster")
    langs = np.array(sorted(df.language.unique())); rng = np.random.default_rng(31); perm = rng.permutation(len(langs)); lang_fold = {l: k % 5 for k, l in zip(range(len(langs)), langs[perm])}
    of = np.array([lang_fold[l] for l in df.language])
    out = {"n_items": int(bench.n), "n_languages": int(len(langs)), "sources": df.src.value_counts().to_dict()}
    res = {k: [] for k in ("always_challenge", "r3p", "gate_lr", "gate_gb", "gate_r4like")}; auc_rows = []; allpairs = []
    for k in range(5):
        tr = np.flatnonzero(of != k); te = np.flatnonzero(of == k)
        # inner OOF pairs on training languages
        inner_langs = np.array(sorted(set(df.language.iloc[tr]))); ip = np.random.default_rng(100 + k).permutation(len(inner_langs)); ifold = {l: j % 4 for j, l in zip(range(len(inner_langs)), inner_langs[ip])}
        iof = np.array([ifold[l] for l in df.language.iloc[tr]]); oof_rows = []
        for j in range(4):
            ft, ap = tr[iof != j], tr[iof == j]
            T, _ = build(df, L, ft, ap, bench); T[:, 0] = ap[T[:, 0].astype(int)]; oof_rows.append(T)
        Tr = np.vstack(oof_rows)
        Te, agg = build(df, L, tr, te, bench); Te[:, 0] = te[Te[:, 0].astype(int)]
        for arr in (Tr, Te):                                                      # outcome among changed items
            pass
        gain = lambda T: T[:, -1] - T[:, -2]
        ytr, yte = gain(Tr), gain(Te); mtr, mte = ytr != 0, yte != 0
        X = lambda T: T[:, [NAMES.index(f) for f in FEAT]]
        lr = LogisticRegression(C=0.5, max_iter=2000).fit((lambda x: x)(X(Tr)[mtr]), (ytr[mtr] > 0).astype(int)); sc_lr = lr.decision_function(X(Te))
        gb = GradientBoostingClassifier(n_estimators=120, max_depth=2, learning_rate=0.05, subsample=0.8, random_state=0).fit(X(Tr)[mtr], (ytr[mtr] > 0).astype(int)); sc_gb = gb.decision_function(X(Te))
        def thr(model_sc_tr, y):                                                  # threshold maximising net gain on inner OOF training pairs
            grid = np.unique(np.quantile(model_sc_tr, np.linspace(0, 1, 101))); net = [(y[model_sc_tr > t].sum(), t) for t in grid] + [(0.0, np.inf)]
            return max(net, key=lambda x: (x[0], x[1]))[1]
        t_lr = thr(lr.decision_function(X(Tr)), ytr); t_gb = thr(gb.decision_function(X(Tr)), ytr); t_r4 = max(thr(Tr[:, NAMES.index("dp")], ytr), 0.0)
        ntot = len(te); base_ok = Te[:, -2].sum()
        auc_rows.append({"fold": k, "n_changed_test": int(mte.sum()), "recov": int((yte > 0).sum()), "destr": int((yte < 0).sum()),
                         "auc_dp": float(roc_auc_score(yte[mte] > 0, Te[mte, NAMES.index("dp")])) if mte.sum() > 5 and len(set(yte[mte] > 0)) == 2 else None,
                         "auc_lr": float(roc_auc_score(yte[mte] > 0, sc_lr[mte])) if mte.sum() > 5 and len(set(yte[mte] > 0)) == 2 else None,
                         "auc_gb": float(roc_auc_score(yte[mte] > 0, sc_gb[mte])) if mte.sum() > 5 and len(set(yte[mte] > 0)) == 2 else None})
        res["always_challenge"].append(yte.sum() / ntot); res["r3p"].append(yte[Te[:, NAMES.index("dp")] > 0].sum() / ntot)
        res["gate_lr"].append(yte[sc_lr > t_lr].sum() / ntot); res["gate_gb"].append(yte[sc_gb > t_gb].sum() / ntot); res["gate_r4like"].append(yte[Te[:, NAMES.index("dp")] > t_r4].sum() / ntot)
        allpairs.append(np.hstack([Te, np.full((len(Te), 1), k), sc_lr[:, None], sc_gb[:, None]]))
    # NOTE items with no alternative candidate (all members agree) have gain 0 and are included in the denominators only via ntot.
    out["auc_by_fold"] = auc_rows
    out["net_gain_over_plurality_micro_per_fold"] = {k: [round(float(x), 4) for x in v] for k, v in res.items() if v}
    out["net_gain_mean"] = {k: round(float(np.mean(v)), 4) for k, v in res.items() if v}
    ap = np.vstack(allpairs); out["pooled_changed"] = {"recovered": int(((ap[:, -5] - ap[:, -6 + 0 - 0 + 0 - 0] if False else 0) == 1).sum())} if False else {}
    g = ap[:, NAMES.index("ok1")] - ap[:, NAMES.index("ok0")]
    dpv = ap[:, NAMES.index("dp")]; out["pooled_always_challenge"] = {"recovered": int((g > 0).sum()), "destroyed": int((g < 0).sum())}; out["pooled_r3p_actual_dp_gt0"] = {"recovered": int((g[dpv > 0] > 0).sum()), "destroyed": int((g[dpv > 0] < 0).sum())}
    mm = g != 0
    for nm, col in (("dp", ap[:, NAMES.index("dp")]), ("lr", ap[:, -2]), ("gb", ap[:, -1])):
        out[f"pooled_auc_{nm}"] = round(float(roc_auc_score(g[mm] > 0, col[mm])), 4)
    np.savez(ROOT / "experiments/e31_pairs.npz", pairs=ap, names=np.array(NAMES + ["fold", "sc_lr", "sc_gb"]))
    (ROOT / "experiments/e31_diagnosis.json").write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
