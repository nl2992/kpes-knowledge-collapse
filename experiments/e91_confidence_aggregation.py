"""E91: confidence-aware aggregation on the E90 sets, protocol reports/upgrade_v4/e91_protocol.md (frozen before running). Writes experiments/e91_confidence_aggregation.json."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from e69_diagnosis_intervention import plurality_acc, weighted_acc
from e90_score import load
from kpes.protocol import grouped_split, load_bench
from kpes.select.baselines import Cal, topk_accuracy

HERE = Path(__file__).resolve().parent; RES = HERE / "results/e90"
SEEDS = list(range(0, 5)) + list(range(10, 15)) + list(range(20, 25)); TEMPS = np.exp(np.linspace(np.log(0.25), np.log(8), 25))
rng = np.random.default_rng(91)


def logits_for(models, mask):
    df = load(); out = np.zeros((int(mask.sum()), len(models), 10), np.float32)
    for j, m in enumerate(models):
        r = json.loads((RES / f"{m}.json").read_text()); out[:, j] = np.array([r[str(q)] for q in df.question_id[mask]], np.float32)
    return out


def logsm(z): z = z - z.max(-1, keepdims=True); return z - np.log(np.exp(z).sum(-1, keepdims=True))


def fit_temps(Z, gold):
    T = np.ones(Z.shape[1])
    for j in range(Z.shape[1]):
        nll = [-logsm(Z[:, j] / t)[np.arange(len(gold)), gold].mean() for t in TEMPS]; T[j] = TEMPS[int(np.argmin(nll))]
    return T


def agg_acc(Z, gold, S, T, acc, kind):
    L = np.stack([logsm(Z[:, j] / T[j]) for j in S], 1)                      # (n, k, 10)
    if kind == "linear": sc = np.exp(L).mean(1)
    elif kind == "log": sc = L.sum(1)
    elif kind == "wlog":                                                       # frozen spec: log-odds clipped at zero (degenerate with ten options, kept for the record)
        a = np.clip(acc[S], 1e-3, 1 - 1e-3); w = np.maximum(np.log(a / (1 - a)), 0); sc = (L * w[None, :, None]).sum(1)
    else:                                                                      # post hoc: chance-corrected weights log(a (K-1) / (1-a)), K = 10, clipped at zero; wlin_chance pools probabilities, wlog_chance pools log-probabilities
        a = np.clip(acc[S], 1e-3, 1 - 1e-3); w = np.maximum(np.log(a * 9 / (1 - a)), 0)
        sc = (np.exp(L) * w[None, :, None]).sum(1) if kind == "wlin_chance" else (L * w[None, :, None]).sum(1)
    return (sc.argmax(1) == gold).astype(float)


def main():
    df = load(); derived = df.src.str.startswith("ori_mmlu").values; res = {}
    for tag, mask in (("P", ~derived), ("S", derived), ("all", np.ones(len(df), bool))):
        b = load_bench(f"mmlu_pro_{tag}"); Zall = logits_for(b.models, mask); M = len(b.models); splits = {}; rows = []
        for k in (3, 5):
            for seed in SEEDS:
                if seed not in splits:
                    a, c = grouped_split(b, seed); splits[seed] = (a, c)
                ia, ic = splits[seed]; cal, test = b.subset(ia), b.subset(ic); Zc, Zt = Zall[ia], Zall[ic]
                T = fit_temps(Zc, cal.gold.astype(int)); r = np.random.default_rng(6900 + seed)
                for p in range(10):
                    init = np.sort(r.choice(M, max(k + 2, M // 2), replace=False)); acc_i = 1 - cal.E[:, init].mean(0)
                    from e69_diagnosis_intervention import sub
                    ci, ti = sub(cal, init), sub(test, init); S_loc = list(topk_accuracy(Cal(ci), k)); S = [int(init[s]) for s in S_loc]
                    acc_full = 1 - cal.E.mean(0)
                    u = {"plurality": float(plurality_acc(ti, S_loc, acc_i).mean()), "group_competence": float(weighted_acc(ci, ti, S_loc).mean()),
                         "best_single": float(1 - ti.E[:, int(np.argmax(acc_i))].mean())}
                    for kind in ("linear", "log", "wlog", "wlin_chance", "wlog_chance"): u[kind] = float(agg_acc(Zt, test.gold.astype(int), S, T, acc_full, kind).mean())
                    rows.append({"k": k, "seed": seed, "util": u})
        U = {p: np.array([r["util"][p] for r in rows]) for p in rows[0]["util"]}
        cl = np.array([f'{r["k"]}|{r["seed"]}' for r in rows]); ucl = np.unique(cl)

        def boot(x, y, B=2000):
            v = []
            for _ in range(B):
                pick = rng.choice(len(ucl), len(ucl)); idx = np.concatenate([np.flatnonzero(cl == ucl[i]) for i in pick]); v.append(100 * (U[x][idx].mean() - U[y][idx].mean()))
            return float(100 * (U[x].mean() - U[y].mean())), [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]
        res[tag] = {"n_scenarios": len(rows), "mean_acc": {p: float(U[p].mean()) for p in U}, **{f"{a}_minus_plurality": boot(a, "plurality") for a in ("linear", "log", "wlog", "wlin_chance", "wlog_chance", "group_competence")}, **{f"{a}_minus_best_single": boot(a, "best_single") for a in ("wlin_chance", "wlog_chance")},
                    "linear_minus_best_single": boot("linear", "best_single"), "linear_minus_group_competence": boot("linear", "group_competence")}
        print(tag, json.dumps({k: res[tag][k] for k in res[tag] if k != "n_scenarios"}), flush=True)
    json.dump(res, open(HERE / "e91_confidence_aggregation.json", "w"), indent=1)


if __name__ == "__main__":
    main()
