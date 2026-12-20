"""E68: controlled failure-regime analysis on cached outputs (protocol reports/upgrade_v4/e68_protocol.md, frozen before running).
Writes experiments/e68_regime_map.json."""
import itertools
import json
import sys
from pathlib import Path

import numpy as np

from kpes.protocol import load_bench

HERE = Path(__file__).resolve().parent
BENCH = {"helm_mmlu": "helm_mmlu", "lrb_small": "llmrouterbench", "lrb_flagship": "llmrouterbench_flagship", "culturalbench": "culturalbench"}
KS = (3, 5, 8)
NPER = 150
KEYS = ["llama", "qwen", "deepseek", "gemma", "mistral", "mixtral", "phi", "gpt", "gemini", "claude", "glm", "yi", "olmo", "intern", "mimo", "kimi",
        "jamba", "palmyra", "command", "dbrx", "granite", "falcon", "smollm", "fin-r1", "nemotron", "openchat", "zephyr", "solar", "arctic", "grok"]


def family(name):
    n = str(name).lower()
    for k in KEYS:
        if k in n:
            return {"mixtral": "mistral", "nemotron": "llama"}.get(k, k)
    return n.replace("/", "_").split("_")[0].split("-")[0]


def vote(codes, E, rank_pos, invalid):
    """Plurality over members' codes; ties go to the best-ranked member. Returns (correct, elig_cov)."""
    n, k = codes.shape
    valid = codes >= 0
    if invalid >= 0:
        valid &= codes != invalid
    cnt = np.zeros((n, k))
    for i in range(k):
        for j in range(k):
            cnt[:, i] += (codes[:, i] == codes[:, j]) & valid[:, j]
    score = np.where(valid, cnt - 1e-3 * rank_pos[None, :], -np.inf)
    pick = score.argmax(1)
    none = ~np.isfinite(score.max(1))
    corr = 1.0 - E[np.arange(n), pick].astype(float)
    corr[none] = 0.0
    elig = ((E == 0) & valid).any(1)
    return corr, elig


def evaluate(b, S, A, B, accA):
    S = list(S)
    order = np.argsort(-accA[S]); S = [S[i] for i in order]
    rank_pos = np.arange(len(S), dtype=float)
    codes, E = b.codes[B][:, S], b.E[B][:, S]
    corr, elig = vote(codes, E, rank_pos, b.invalid)
    cov = (E == 0).any(1)
    acc = corr.mean()
    err = 1 - acc
    return {"acc": acc, "unavail": 1 - cov.mean(), "supp": elig.mean() - acc, "retention": float(corr[elig].mean()) if elig.any() else np.nan,
            "supp_share": (elig.mean() - acc) / err if err > 0 else np.nan, "best_member": float((1 - E.mean(0)).max())}


def features(b, S, A, accA, phi):
    S = list(S)
    a = accA[S]
    sub = phi[np.ix_(S, S)]
    return {"cap": float(a.mean()), "imb": float(a.std()), "dep": float(sub[np.triu_indices(len(S), 1)].mean()),
            "fam": len({family(b.models[m]) for m in S}) / len(S)}


def build_ensembles(b, accA, phi, rng):
    M = len(b.models)
    fams = np.array([family(m) for m in b.models])
    order = np.argsort(accA)
    t = np.array_split(order, 3)
    out = {}
    for k in KS:
        sch = {}
        sch["random"] = [rng.choice(M, k, replace=False) for _ in range(NPER)]
        for nm, grp in zip(("matched_low", "matched_mid", "matched_high"), t):
            if len(grp) >= k:
                sch[nm] = [rng.choice(grp, k, replace=False) for _ in range(NPER)]
        if len(t[0]) >= k - 1 and len(t[2]) >= 1:
            sch["imb_high"] = [np.concatenate([rng.choice(t[2], 1), rng.choice(t[0], k - 1, replace=False)]) for _ in range(NPER)]
            h = k // 2
            if len(t[2]) >= h and len(t[0]) >= k - h:
                sch["imb_mid"] = [np.concatenate([rng.choice(t[2], h, replace=False), rng.choice(t[0], k - h, replace=False)]) for _ in range(NPER)]
        big = [f for f in np.unique(fams) if (fams == f).sum() >= k]
        if big:
            sch["fam_same"] = [rng.choice(np.flatnonzero(fams == rng.choice(big)), k, replace=False) for _ in range(NPER)]
        if len(np.unique(fams)) >= k:
            def cross():
                fl = rng.choice(np.unique(fams), k, replace=False)
                return np.array([rng.choice(np.flatnonzero(fams == f)) for f in fl])
            sch["fam_cross"] = [cross() for _ in range(NPER)]
        for nm, sgn in (("dep_low", 1), ("dep_high", -1)):
            ens, seen = [], set()
            for st in rng.permutation(M)[:NPER]:
                S = [int(st)]
                while len(S) < k:
                    cand = [m for m in range(M) if m not in S]
                    S.append(cand[int(np.argmin(sgn * phi[np.ix_(cand, S)].mean(1)))])
                key = tuple(sorted(S))
                if key not in seen:
                    seen.add(key); ens.append(np.array(S))
            sch[nm] = ens
        out[k] = sch
    return out


def run_bench(name, split_seed):
    b = load_bench(BENCH[name])
    rng = np.random.default_rng(20261220 + split_seed)
    perm = rng.permutation(b.n); A, B = np.sort(perm[: b.n // 2]), np.sort(perm[b.n // 2:])
    accA = 1 - b.E[A].mean(0)
    Ef = b.E[A].astype(float); Ef -= Ef.mean(0)
    sd = Ef.std(0); sd[sd == 0] = 1
    phi = (Ef.T @ Ef) / len(A) / np.outer(sd, sd)
    rows = []
    for k, sch in build_ensembles(b, accA, phi, rng).items():
        for nm, ens in sch.items():
            for S in ens:
                f = features(b, S, A, accA, phi); r = evaluate(b, S, A, B, accA)
                rows.append({"bench": name, "split": split_seed, "k": k, "scheme": nm, "members": tuple(sorted(int(x) for x in S)), **f, **r})
    return rows


def e68a():
    z = np.load(HERE / "e68_lrb_qids.npz"); qs, qf = list(z["qs"]), list(z["qf"])
    shared = sorted(set(qs) & set(qf))
    ps, pf = {q: i for i, q in enumerate(qs)}, {q: i for i, q in enumerate(qf)}
    bs, bf = load_bench("llmrouterbench"), load_bench("llmrouterbench_flagship")
    ix_s, ix_f = np.array([ps[q] for q in shared]), np.array([pf[q] for q in shared])
    rng = np.random.default_rng(20261221)
    perm = rng.permutation(len(shared)); A, B = perm[: len(perm) // 2], perm[len(perm) // 2:]

    def three(b, ix, models, k):
        Es, Cs = b.E[ix][:, models], b.codes[ix][:, models]
        acc_cal = 1 - Es[A].mean(0)
        pool_cov = (Es == 0).any(1)[B]
        S = np.argsort(-acc_cal)[:k]
        corr, elig = vote(Cs[B][:, S], Es[B][:, S], np.arange(k, dtype=float), b.invalid)
        cov = (Es[B][:, S] == 0).any(1)
        acc = corr.mean(); err = 1 - acc
        pa, so, su = 1 - pool_cov.mean(), pool_cov.mean() - cov.mean(), elig.mean() - acc
        return {"pool_absence": pa, "selection_omission": so, "suppression": su, "error": err, "acc": acc,
                "share_pool_absence": pa / err, "share_selection": so / err, "share_suppression": su / err}
    res = {"n_shared_questions": len(shared)}
    for k in KS:
        sm = [three(bs, ix_s, list(rng.choice(len(bs.models), 12, replace=False)), k) for _ in range(400)]
        res[f"k{k}"] = {"small12": {m: float(np.mean([r[m] for r in sm])) for m in sm[0]},
                        "small12_sd": {m: float(np.std([r[m] for r in sm])) for m in sm[0]},
                        "flagship": three(bf, ix_f, list(range(len(bf.models))), k)}
    return res


def ols(X, y):
    X1 = np.column_stack([np.ones(len(X)), X])
    return np.linalg.lstsq(X1, y, rcond=None)[0]


def pred(beta, X):
    return np.column_stack([np.ones(len(X)), X]) @ beta


def main():
    rows = []
    for name in BENCH:
        for s in range(3):
            rows += run_bench(name, s)
            print(name, s, len(rows), flush=True)
    keys = ["bench", "split", "k", "scheme", "cap", "imb", "dep", "fam", "acc", "unavail", "supp", "retention", "supp_share", "best_member"]
    arr = {k: np.array([r[k] for r in rows]) for k in keys}
    ok = np.isfinite(arr["retention"])
    out = {"n_ensembles": int(ok.sum())}
    rng = np.random.default_rng(7)
    # scheme table
    tab = {}
    for bn in BENCH:
        for k in KS:
            for sc in sorted(set(arr["scheme"])):
                m = ok & (arr["bench"] == bn) & (arr["k"] == k) & (arr["scheme"] == sc)
                if m.sum():
                    tab[f"{bn}|{k}|{sc}"] = {"n": int(m.sum()), **{q: float(np.nanmean(arr[q][m])) for q in ("cap", "imb", "dep", "fam", "acc", "unavail", "supp", "retention", "supp_share")}}
    out["scheme_table"] = tab
    # S1/S2 within-bin imbalance contrast
    s12 = {}
    for bn in BENCH:
        for k in (5, 8):
            per_split = []
            for s in range(3):
                m = ok & (arr["bench"] == bn) & (arr["k"] == k) & (arr["split"] == s)
                cap, imb, ret = arr["cap"][m], arr["imb"][m], arr["retention"][m]
                bins = np.floor(cap / 0.03).astype(int)
                num = den = 0.0
                for bi in np.unique(bins):
                    mm = bins == bi
                    if mm.sum() < 12: continue
                    lo, hi = np.quantile(imb[mm], [1 / 3, 2 / 3])
                    top, bot = ret[mm & (imb >= hi)], ret[mm & (imb <= lo)]
                    if len(top) >= 3 and len(bot) >= 3:
                        num += (top.mean() - bot.mean()) * mm.sum(); den += mm.sum()
                per_split.append(float(num / den) if den else float("nan"))
            m = ok & (arr["bench"] == bn) & (arr["k"] == k)
            idx = np.flatnonzero(m); bt = []
            cap, imb, ret = arr["cap"], arr["imb"], arr["retention"]
            for _ in range(300):
                pick = rng.choice(idx, len(idx)); num = den = 0.0
                bins = np.floor(cap[pick] / 0.03).astype(int)
                for bi in np.unique(bins):
                    mm = bins == bi
                    if mm.sum() < 12: continue
                    lo, hi = np.quantile(imb[pick][mm], [1 / 3, 2 / 3])
                    t_, b_ = ret[pick][mm & (imb[pick] >= hi)], ret[pick][mm & (imb[pick] <= lo)]
                    if len(t_) >= 3 and len(b_) >= 3:
                        num += (t_.mean() - b_.mean()) * mm.sum(); den += mm.sum()
                if den: bt.append(num / den)
            s12[f"{bn}|k{k}"] = {"per_split": per_split, "pooled_ci95": [float(np.percentile(bt, 2.5)), float(np.percentile(bt, 97.5))] if bt else None,
                                 "pooled_mean": float(np.nanmean(per_split))}
    out["s1_s2_imbalance_effect_on_retention_within_accuracy_bins"] = s12
    # S3 prediction
    F1, F0 = ["cap", "imb", "dep", "fam", "k"], ["cap", "k"]
    X = lambda fs, m: np.column_stack([arr[f][m].astype(float) for f in fs])
    s3 = {"lobo": {}, "lofo_helm": None}
    for bn in BENCH:
        tr, te = ok & (arr["bench"] != bn), ok & (arr["bench"] == bn)
        e1 = np.abs(pred(ols(X(F1, tr), arr["retention"][tr]), X(F1, te)) - arr["retention"][te]).mean()
        e0 = np.abs(pred(ols(X(F0, tr), arr["retention"][tr]), X(F0, te)) - arr["retention"][te]).mean()
        s3["lobo"][bn] = {"mae_regime_model": float(e1), "mae_accuracy_only": float(e0), "mae_mean_baseline": float(np.abs(arr["retention"][te] - arr["retention"][tr].mean()).mean())}
    # leave-one-family-out on HELM (ensembles containing the held-out family are test, the rest train)
    b = load_bench("helm_mmlu"); fams = np.array([family(m) for m in b.models])
    hm = np.flatnonzero(ok & (arr["bench"] == "helm_mmlu"))
    mem = [rows[i]["members"] for i in hm]
    lofo = {}
    for f in sorted(set(fams)):
        if (fams == f).sum() < 3: continue
        has = np.array([any(fams[m] == f for m in S) for S in mem])
        if has.sum() < 40 or (~has).sum() < 40: continue
        tr, te = hm[~has], hm[has]
        Xf = lambda fs, ix: np.column_stack([arr[q][ix].astype(float) for q in fs])
        e1 = np.abs(pred(ols(Xf(F1, tr), arr["retention"][tr]), Xf(F1, te)) - arr["retention"][te]).mean()
        e0 = np.abs(pred(ols(Xf(F0, tr), arr["retention"][tr]), Xf(F0, te)) - arr["retention"][te]).mean()
        lofo[f] = {"n_test": int(has.sum()), "mae_regime_model": float(e1), "mae_accuracy_only": float(e0)}
    s3["lofo_helm"] = lofo
    s3["lofo_helm_share_regime_model_better"] = float(np.mean([v["mae_regime_model"] < v["mae_accuracy_only"] for v in lofo.values()])) if lofo else None
    out["s3_prediction"] = s3
    json.dump(out, open(HERE / "e68_regime_map.json", "w"), indent=1)
    out["e68a"] = e68a()
    json.dump(out, open(HERE / "e68_regime_map.json", "w"), indent=1)
    print("done")


if __name__ == "__main__":
    main()
