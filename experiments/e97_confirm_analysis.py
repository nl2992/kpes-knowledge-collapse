"""E97: the confirmatory analysis for method v1 (order-crossed calibrated fusion). Frozen with the protocol before any confirmatory logit exists.

Method: temperatures and non-negative log-pool weights fit on INCLUDE development only (all three option orders pooled); each member sees a different option order.
H1 crossed fusion minus the anchor asked once (averaged over orders). H2 crossed fusion minus the anchor asked over K orders (matched passes). Both co-primary.
Secondary (Holm): H3 crossed minus same-order fusion; H4 retention among covered items, fusion minus plurality; H5 gated minus full (non-inferiority, -0.5);
H6 mean H2 gain on the lowest-accuracy quarter of languages (non-inferiority, -1.0).
Bootstrap: language-stratified over language x subject clusters, 10,000 draws. Sensitivity: t interval and sign-flip test on language means.

python experiments/e97_confirm_analysis.py --dry    dry run with synthetic extra orders and shuffled labels; every gain must be near zero
python experiments/e97_confirm_analysis.py          confirmatory run (needs results/e98 and config e97_frozen_config.json)"""
import argparse, itertools, json, sys
from pathlib import Path
import numpy as np
from scipy import stats
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(Path(__file__).parent))
import e31_diagnose as e31
from e94_fusion_scout import fit, lsm, temp
from e95_pilot_analysis import ORDER0

ANCHOR = "gemma"


def load_dev(dry, rng):
    df, _ = e31.load_all(); ids = [str(i) for i in df.item_id]; Z = {}
    for m, p in ORDER0.items():
        base = json.load(open(ROOT / p)); z0 = np.array([base[i] for i in ids])
        if dry:
            Z[m] = np.stack([z0, z0 + rng.normal(0, 0.5, z0.shape), z0 + rng.normal(0, 0.5, z0.shape)], 1)
        else:
            ex = json.load(open(ROOT / f"experiments/results/e95/{m}.json")); Z[m] = np.stack([z0, np.array([ex[i][0] for i in ids]), np.array([ex[i][1] for i in ids])], 1)
    return df, Z, df.gold.values.astype(int)


def analyse(dev, test, K, n_boot=10000, seed=97):
    (ddf, dZ, dy), (tdf, tZ, y) = dev, test
    members = ["gemma", "qwen", "llama"][:K]
    T = {m: temp(dZ[m].reshape(-1, 4), np.repeat(dy, 3)) for m in members}
    dP = {m: lsm(dZ[m] / T[m]) for m in members}; P = {m: lsm(tZ[m] / T[m]) for m in members}
    w = fit(np.concatenate([np.stack([dP[m][:, o] for m in members], 1) for o in range(3)]), np.tile(dy, 3))
    tau = float(np.median(np.exp(dP[ANCHOR]).max(-1)))
    hit = lambda s: (s.argmax(-1) == y).astype(float)
    cross = list(itertools.permutations(range(3), K))
    fused = lambda o: sum(w[j] * P[m][:, o[j]] for j, m in enumerate(members))
    ok = {"fused_crossed": np.mean([hit(fused(o)) for o in cross], 0),
          "fused_same_order": np.mean([hit(fused((o,) * K)) for o in range(3)], 0),
          "anchor_single": np.mean([hit(P[ANCHOR][:, o]) for o in range(3)], 0),
          "anchor_self_k": np.mean([hit(sum(P[ANCHOR][:, o] for o in c)) for c in itertools.combinations(range(3), K)], 0),
          "uniform_log_pool": np.mean([hit(sum(P[m][:, o[j]] for j, m in enumerate(members))) for o in cross], 0),
          "uniform_linear_pool": np.mean([hit(sum(np.exp(P[m][:, o[j]]) for j, m in enumerate(members))) for o in cross], 0),
          "uncalibrated_pool": np.mean([hit(sum(lsm(tZ[m][:, o[j]]) for j, m in enumerate(members))) for o in cross], 0)}
    for m in members: ok[f"single_{m}"] = np.mean([hit(P[m][:, o]) for o in range(3)], 0)
    plur, conf, cov, gated = [], [], [], []
    rank = np.argsort([-(lsm(dZ[m][:, 0] / T[m]).argmax(-1) == dy).mean() for m in members])
    for o in cross:
        V = np.stack([P[m][:, o[j]].argmax(-1) for j, m in enumerate(members)], 1); cnt = np.stack([(V == c).sum(1) for c in range(4)], 1)
        pv = np.array([next(V[i, j] for j in rank if cnt[i, V[i, j]] == cnt[i].max()) for i in range(len(y))])
        plur.append((pv == y).astype(float)); cov.append((V == y[:, None]).any(1).astype(float))
        C = np.stack([np.exp(P[m][:, o[j]]).max(-1) for j, m in enumerate(members)], 1); conf.append((V[np.arange(len(y)), C.argmax(1)] == y).astype(float))
        q = np.exp(P[ANCHOR][:, o[0]]).max(-1) < tau
        gated.append(np.where(q, hit(fused(o)), hit(P[ANCHOR][:, o[0]])))
    ok["plurality"] = np.mean(plur, 0); ok["most_confident"] = np.mean(conf, 0); ok["fused_gated"] = np.mean(gated, 0)
    cov = np.array(cov); fus_o = np.array([hit(fused(o)) for o in cross]); ret_gain = (fus_o - np.array(plur)) * cov
    lang = tdf.language.values; ul = np.unique(lang); cl = (tdf.language.astype(str) + "|" + tdf.subject.astype(str)).values
    u, inv = np.unique(cl, return_inverse=True); idx = [np.flatnonzero(inv == i) for i in range(len(u))]; by = {l: np.unique(inv[lang == l]) for l in ul}
    rng = np.random.default_rng(seed)
    boot = [np.concatenate([idx[c] for l in ul for c in rng.choice(by[l], len(by[l]))]) for _ in range(n_boot)]

    def test_of(d, margin=0.0):
        v = np.array([100 * d[b].mean() for b in boot]); lm = np.array([100 * d[lang == l].mean() for l in ul]); n = len(ul)
        se = lm.std(ddof=1) / np.sqrt(n); tq = stats.t.ppf(0.975, n - 1)
        flips = np.array([(lm * rng.choice([-1, 1], n)).mean() for _ in range(20000)])
        return {"pp": float(100 * d.mean()), "ci95": [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))], "p_one_sided": float((np.sum(v <= margin) + 1) / (len(v) + 1)),
                "language_mean_pp": float(lm.mean()), "language_t_ci95": [float(lm.mean() - tq * se), float(lm.mean() + tq * se)], "sign_flip_p_two_sided": float((np.abs(flips) >= abs(lm.mean())).mean())}

    low = [l for l, _ in sorted(((l, ok["anchor_self_k"][lang == l].mean()) for l in ul), key=lambda x: x[1])][:max(1, len(ul) // 4)]
    d2 = ok["fused_crossed"] - ok["anchor_self_k"]; lowmask = np.isin(lang, low)
    res = {"n": len(y), "K": K, "weights": [float(x) for x in w], "temperatures": T, "gate_threshold": tau, "accuracy_pct": {k: float(100 * v.mean()) for k, v in ok.items()},
           "H1_minus_anchor_single": test_of(ok["fused_crossed"] - ok["anchor_single"]), "H2_minus_anchor_self_k": test_of(d2),
           "H3_crossed_minus_same_order": test_of(ok["fused_crossed"] - ok["fused_same_order"]),
           "H4_retention_minus_plurality": test_of(ret_gain.mean(0) / max(cov.mean(), 1e-9)),
           "H5_gated_minus_full": test_of(ok["fused_gated"] - ok["fused_crossed"], -0.5),
           "H6_low_quarter": {"languages": [str(x) for x in low], "pp": float(100 * d2[lowmask].mean()),
                              "ci95": [float(x) for x in np.percentile([100 * d2[b][lowmask[b]].mean() for b in boot], [2.5, 97.5])]},
           "per_language_H2_pp": {str(l): float(100 * d2[lang == l].mean()) for l in ul}}
    ps = sorted((res[k]["p_one_sided"], k) for k in ("H3_crossed_minus_same_order", "H4_retention_minus_plurality", "H5_gated_minus_full"))
    res["holm_secondary"] = {k: bool(all(p2 <= 0.025 / (len(ps) - j) for j, (p2, _) in enumerate(ps[:i + 1]))) for i, (_, k) in enumerate(ps)}
    res["method_pass"] = bool(res["H1_minus_anchor_single"]["ci95"][0] > 0 and res["H2_minus_anchor_self_k"]["ci95"][0] > 0)
    return res


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--dry", action="store_true"); a = ap.parse_args(); rng = np.random.default_rng(970)
    dev = load_dev(a.dry, rng)
    if a.dry:
        df, Z, y = dev; res = {f"K{K}": analyse(dev, (df, Z, rng.permutation(y)), K, n_boot=300) for K in (2, 3)}
        for K, r in res.items():
            print(K, "acc", {k: round(v, 1) for k, v in r["accuracy_pct"].items()})
            print(K, {h: round(r[h]["pp"], 2) for h in r if h.startswith("H") and "pp" in r[h]}, "pass", r["method_pass"])
            assert all(abs(r[h]["pp"]) < 1.5 for h in r if h.startswith("H") and "pp" in r[h]) and not r["method_pass"]
        print("dry run ok"); return
    import pandas as pd
    cfg = json.load(open(ROOT / "experiments/e97_frozen_config.json")); df = pd.read_parquet(ROOT / "data/raw/method_v1/items.parquet"); ids = list(df.item_id); Z = {}
    for m in ["gemma", "qwen", "llama"][:cfg["K"]]:
        r = json.load(open(ROOT / f"experiments/results/e98/{m}.json")); Z[m] = np.array([r[i] for i in ids])      # (n, 3 orders, 4), mapped to original options
    res = analyse(dev, (df, Z, df.answer.values.astype(int)), cfg["K"])
    json.dump(res, open(ROOT / "experiments/e97_confirm_analysis.json", "w"), indent=1); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
