"""E94 (SCOUTING, not confirmatory): calibrated log-linear fusion of one strong "anchor" model with three small members.
Weights and temperatures are fit on the 8,900 INCLUDE development items only; evaluation is on the E48 (INCLUDE) and E49 (Global-MMLU-Lite) items,
which earlier experiments have already inspected. Intervals resample language|subject clusters. Cached logits only. Writes experiments/e94_fusion_scout.json."""
import json, sys
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(Path(__file__).parent))
import e31_diagnose as e31, e48_score as S48, e49_score as S49

SM = ["Qwen2.5-3B-Instruct", "Phi-4-mini-instruct", "SmolLM3-3B"]
J = lambda p: json.load(open(ROOT / p))


def lsm(z):
    z = z - z.max(-1, keepdims=True); return z - np.log(np.exp(z).sum(-1, keepdims=True))


def temp(z, y):
    f = lambda t: -lsm(z / np.exp(t[0]))[np.arange(len(y)), y].mean()
    return float(np.exp(minimize(f, [0.0], method="L-BFGS-B").x[0]))


def fit(F, y, l2=1e-3):
    m = F.shape[1]
    f = lambda w: -lsm(np.einsum("nmc,m->nc", F, w))[np.arange(len(y)), y].mean() + l2 * ((w - 1 / m) ** 2).sum()
    return minimize(f, np.ones(m) / m, bounds=[(0, None)] * m, method="L-BFGS-B").x


def labels(df):
    return np.array([int(a) if not isinstance(a, str) else "ABCD".index(a) for a in df.answer])


def main():
    dev_df, dev_L = e31.load_all(); e48 = S48.build_df(); e49 = S49.build_df()
    data = {"dev": (dev_df, dev_L, dev_df.gold.values)}
    for name, df in (("e48", e48), ("e49", e49)):
        R = {m: J(f"experiments/results/{name}/{m}.json") for m in SM}
        data[name] = (df, np.stack([np.array([R[m][i] for i in df.item_id]) for m in SM], 1), labels(df))
    llama = {"dev": "experiments/results/e45/llama.json", "e48": "experiments/results/e48/Llama-3.1-8B-Instruct-bnb-4bit.json", "e49": "experiments/results/e49/Llama-3.1-8B-Instruct-bnb-4bit.json"}
    anchors = {"llama8b": llama, "qwen7b": {s: f"experiments/results/e53/{s}.json" for s in data}, "gemma9b": {s: f"experiments/results/e57/{s}.json" for s in data}}
    Z = {}
    for a, p in anchors.items():
        Z[a] = {}
        for s in data:
            R = J(p[s]); Z[a][s] = np.array([R[i] for i in data[s][0].item_id])
    out = {}; rng = np.random.default_rng(94); ok_alone = {}
    for a in anchors:
        _, Lm, y = data["dev"]; full = np.concatenate([Lm, Z[a]["dev"][:, None]], 1)
        T = [temp(full[:, j], y) for j in range(4)]; F = np.stack([lsm(full[:, j] / T[j]) for j in range(4)], 1); w = fit(F, y); wm = fit(F[:, :3], y)
        acc = (F.argmax(2) == y[:, None]).mean(0)
        for s in ("e48", "e49"):
            df, Lm, y_ = data[s]; full = np.concatenate([Lm, Z[a][s][:, None]], 1); F_ = np.stack([lsm(full[:, j] / T[j]) for j in range(4)], 1)
            votes = F_.argmax(2); cnt = np.stack([(votes == c).sum(1) for c in range(4)], 1); rank = np.argsort(-acc)
            plur = np.array([next(votes[i, j] for j in rank if cnt[i, votes[i, j]] == cnt[i].max()) for i in range(len(y_))])
            fused = np.einsum("nmc,m->nc", F_, w); cand = cnt > 0
            preds = {"anchor_alone": F_[:, 3].argmax(1), "plurality4": plur, "uniform_log_pool": F_.sum(1).argmax(1), "uniform_linear_pool": np.exp(F_).sum(1).argmax(1),
                     "members_weighted_pool": np.einsum("nmc,m->nc", F_[:, :3], wm).argmax(1), "fused": fused.argmax(1), "fused_candidates_only": np.where(cand, fused, -np.inf).argmax(1)}
            ok = {k: (v == y_).astype(float) for k, v in preds.items()}; ok_alone[(a, s)] = ok["anchor_alone"]
            cl = (df.cluster.astype(str) if s == "e49" else df.language.astype(str) + "|" + df.subject.astype(str)).values; u, inv = np.unique(cl, return_inverse=True); idx = [np.flatnonzero(inv == i) for i in range(len(u))]
            boot = [np.concatenate([idx[i] for i in rng.integers(0, len(u), len(u))]) for _ in range(2000)]
            def ci(d):
                v = [100 * d[b].mean() for b in boot]; return [float(100 * d.mean()), float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]
            covany = (votes == y_[:, None]).any(1)
            out[f"{a}|{s}"] = {"n": len(y_), "weights": [float(x) for x in w], "accuracy_pct": {k: float(100 * v.mean()) for k, v in ok.items()},
                               "fused_minus": {k: ci(ok["fused"] - ok[k]) for k in ok if k != "fused"},
                               "coverage_pct": float(100 * covany.mean()), "retention_pct": {k: float(100 * ok[k][covany].mean()) for k in ("plurality4", "fused")},
                               "rescue_pct": float(100 * (ok["fused"] * ~covany).mean())}
            print(a, s, {k: round(100 * v.mean(), 2) for k, v in ok.items()}, "fused-anchor", [round(x, 2) for x in out[f'{a}|{s}']['fused_minus']['anchor_alone']], "w", np.round(w, 2).tolist(), flush=True)
    for s in ("e48", "e49"):
        for a in ("llama8b", "qwen7b"):
            out[f"{a}|{s}"]["fused_minus_gemma9b_alone_pp"] = float(out[f"{a}|{s}"]["accuracy_pct"]["fused"] - 100 * ok_alone[("gemma9b", s)].mean())
            print("vs gemma alone", a, s, round(out[f"{a}|{s}"]["fused_minus_gemma9b_alone_pp"], 2))
    json.dump(out, open(ROOT / "experiments/e94_fusion_scout.json", "w"), indent=1)


if __name__ == "__main__":
    main()
