"""E47 (DEVELOPMENT, CPU): ensembles around a strong member. Anchor = Llama-3.1-8B (4-bit); small members = Qwen2.5-3B, Phi-4-mini, SmolLM3.
Methods (all fit on training folds only, E36/E44/E45 leave-languages-out folds, micro accuracy, paired cluster bootstrap):
 anchor_alone | probavg4 (equal weights) | loglin_w (anchor weight w fit by train-fold NLL; small members weight 1) |
 cascade(tau) (anchor alone if anchor max-prob >= tau else loglin pool of all four; tau chosen on train folds as the smallest tau reaching a stated budget of small-member queries, plus the accuracy-optimal tau) | random_cascade (same query rate, random items).
Cost units = parameters touched per item (anchor 8.0, small members 9.8 total; full ensemble 17.8).
Writes experiments/e47_anchor.json."""
import json, sys
from pathlib import Path
import numpy as np
import pyarrow.parquet  # noqa: F401
sys.path.insert(0, str(Path(__file__).parent))
import e31_diagnose as E31
ROOT = E31.ROOT; df, L3 = E31.load_all(); R = json.load(open(ROOT / "experiments/results/e45/llama.json"))
L = np.concatenate([L3, np.array([R[i] for i in df.item_id])[:, None, :]], 1); y = df.gold.to_numpy().astype(int); n = len(y)
langs = np.array(sorted(df.language.unique())); mp = dict(zip(langs[np.random.default_rng(31).permutation(len(langs))], range(len(langs)))); of = np.array([mp[l] % 5 for l in df.language])
def lsm(z): z = z - z.max(-1, keepdims=True); return z - np.log(np.exp(z).sum(-1, keepdims=True))
def fitT(Lm, yy):
    out = []
    for m in range(Lm.shape[1]):
        out.append(min(np.arange(0.25, 8.01, 0.25), key=lambda t: -lsm(Lm[:, m] / t)[np.arange(len(yy)), yy].mean()))
    return np.array(out)
def pool(LL, T, w):
    lp = lsm(LL / T[None, :, None]); return (lp * w[None, :, None]).sum(1)
P_SMALL, P_ANCHOR = 9.8, 8.0
res = {k: np.zeros(n) for k in ("anchor_alone", "probavg4", "loglin_w")}; casc = {}; chosen = []
BUD = [0.1, 0.2, 0.3, 0.5, 0.7]
for b in BUD: casc[b] = np.zeros(n); casc[f"rand{b}"] = np.zeros(n); casc[f"q{b}"] = np.zeros(n)
casc["opt"] = np.zeros(n); casc["qopt"] = np.zeros(n); rng = np.random.default_rng(47)
for k in range(5):
    tr, te = np.flatnonzero(of != k), np.flatnonzero(of == k); T = fitT(L[tr], y[tr])
    res["anchor_alone"][te] = L[te][:, 3].argmax(1) == y[te]
    res["probavg4"][te] = pool(L[te], T, np.ones(4)).argmax(1) == y[te]
    ws = [1, 1.5, 2, 3, 4, 6]; nll = []
    for w in ws:
        s = pool(L[tr], T, np.array([1, 1, 1, w])); nll.append(-lsm(s)[np.arange(len(tr)), y[tr]].mean())
    w = ws[int(np.argmin(nll))]; chosen.append(w); W = np.array([1, 1, 1, w])
    res["loglin_w"][te] = pool(L[te], T, W).argmax(1) == y[te]
    conf_tr = np.exp(lsm(L[tr][:, 3] / T[3])).max(1); conf_te = np.exp(lsm(L[te][:, 3] / T[3])).max(1)
    pool_tr = pool(L[tr], T, W).argmax(1); anc_tr = L[tr][:, 3].argmax(1)
    for b in BUD:                                  # query small members on the least-confident b-fraction (threshold from TRAIN quantile)
        tau = np.quantile(conf_tr, b); q = conf_te < tau
        pred = np.where(q, pool(L[te], T, W).argmax(1), L[te][:, 3].argmax(1)); casc[b][te] = pred == y[te]; casc[f"q{b}"][te] = q
        rq = rng.random(len(te)) < q.mean(); pr = np.where(rq, pool(L[te], T, W).argmax(1), L[te][:, 3].argmax(1)); casc[f"rand{b}"][te] = pr == y[te]
    best = max(np.quantile(conf_tr, [0.1, 0.2, 0.3, 0.5, 0.7, 1.01 if False else 0.999]), key=lambda t: ((np.where(conf_tr < t, pool_tr, anc_tr)) == y[tr]).mean()); q = conf_te < best
    casc["opt"][te] = np.where(q, pool(L[te], T, W).argmax(1), L[te][:, 3].argmax(1)) == y[te]; casc["qopt"][te] = q
cl = df.cluster.values; u = np.unique(cl); ix = {g: np.flatnonzero(cl == g) for g in u}; rb = np.random.default_rng(5)
boots = [np.concatenate([ix[g] for g in rb.choice(u, len(u))]) for _ in range(2000)]
def ci(d): r = [d[s].mean() for s in boots]; return [100 * float(np.percentile(r, 2.5)), 100 * float(np.percentile(r, 97.5))]
out = {"n": n, "anchor_weight_chosen_per_fold": chosen, "acc_pct": {k: 100 * float(v.mean()) for k, v in res.items()}, "cascade": {}, "contrasts_pp": {}}
for b in BUD + ["opt"]:
    q = casc["q" + str(b)].mean() if b != "opt" else casc["qopt"].mean(); cost = P_ANCHOR + q * P_SMALL
    key = b if b != "opt" else "opt"
    out["cascade"][str(b)] = {"query_rate": float(q), "cost_rel_to_full_ensemble": float(cost / 17.8), "acc_pct": 100 * float(casc[key].mean()), **({"random_same_rate_acc_pct": 100 * float(casc[f"rand{b}"].mean())} if b != "opt" else {})}
def c(a, b2, name): d = a - b2; out["contrasts_pp"][name] = {"mean": 100 * float(d.mean()), "ci95": ci(d)}
c(res["loglin_w"], res["anchor_alone"], "loglin_w - anchor_alone"); c(res["loglin_w"], res["probavg4"], "loglin_w - probavg4"); c(res["probavg4"], res["anchor_alone"], "probavg4 - anchor_alone")
for b in BUD: c(casc[b], res["anchor_alone"], f"cascade{b} - anchor_alone"); c(casc[b], casc[f"rand{b}"], f"cascade{b} - random_cascade_same_rate")
c(casc["opt"], res["anchor_alone"], "cascade_opt - anchor_alone"); c(casc["opt"], res["loglin_w"], "cascade_opt - loglin_w")
np.savez(ROOT / "experiments/e47_items.npz", cluster=cl, language=df.language.values, anchor=res["anchor_alone"], full=res["probavg4"], cascade50=casc[0.5], cascade30=casc[0.3], random50=casc["rand0.5"], q50=casc["q0.5"])
(ROOT / "experiments/e47_anchor.json").write_text(json.dumps(out, indent=1)); print(json.dumps({k: out[k] for k in ("anchor_weight_chosen_per_fold", "acc_pct", "cascade")}, indent=1)); print(json.dumps(out["contrasts_pp"], indent=0)[:3500])
