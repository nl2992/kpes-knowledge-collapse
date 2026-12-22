"""E91b: does probability pooling keep member answers or rescue answers no selected member gave? (ARIS round 8, P0 accounting check.)
Same scenarios as E91 (E90 logits, linear pool of temperature-calibrated probabilities, k in {3,5}, seeds 0-4, 10-14, 20-24, ten initial-pool draws).
Reports, as shares of test questions: unrestricted linear pool, candidate-restricted linear pool (argmax over letters some selected member chose),
plurality, recovery (plurality wrong, pool right, some member right), destruction (plurality right, pool wrong) and rescue (pool right, no selected member right).
Writes experiments/e91b_restricted_pooling.json."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from e69_diagnosis_intervention import plurality_acc, sub
from e91_confidence_aggregation import SEEDS, fit_temps, logits_for, logsm
from kpes.protocol import grouped_split, load_bench
from kpes.select.baselines import Cal, topk_accuracy
from e90_score import load

HERE = Path(__file__).resolve().parent
rng = np.random.default_rng(911)


def main():
    df = load(); derived = df.src.str.startswith("ori_mmlu").values; res = {}
    for tag, mask in (("P", ~derived), ("S", derived), ("all", np.ones(len(df), bool))):
        b = load_bench(f"mmlu_pro_{tag}"); Zall = logits_for(b.models, mask); M = len(b.models); rows = []; splits = {}
        for k in (3, 5):
            for seed in SEEDS:
                if seed not in splits: splits[seed] = grouped_split(b, seed)
                ia, ic = splits[seed]; cal, test = b.subset(ia), b.subset(ic); Zc, Zt = Zall[ia], Zall[ic]
                gold = test.gold.astype(int); T = fit_temps(Zc, cal.gold.astype(int)); r = np.random.default_rng(6900 + seed)
                for p in range(10):
                    init = np.sort(r.choice(M, max(k + 2, M // 2), replace=False)); acc_i = 1 - cal.E[:, init].mean(0)
                    ci, ti = sub(cal, init), sub(test, init); S_loc = list(topk_accuracy(Cal(ci), k)); S = [int(init[s]) for s in S_loc]
                    L = np.stack([logsm(Zt[:, j] / T[j]) for j in S], 1); P = np.exp(L).mean(1)                  # (n, 10)
                    votes = np.stack([Zt[:, j].argmax(-1) for j in S], 1)                                         # member answers
                    cand = np.zeros_like(P, bool)
                    for c in range(votes.shape[1]): cand[np.arange(len(gold)), votes[:, c]] = True
                    lin = P.argmax(1) == gold; rst = np.where(cand, P, -1).argmax(1) == gold
                    pl = plurality_acc(ti, S_loc, acc_i).astype(bool); any_ok = (votes == gold[:, None]).any(1)
                    rows.append({"k": k, "seed": seed, "linear": lin.mean(), "restricted": rst.mean(), "plurality": pl.mean(),
                                 "recovery": (~pl & lin & any_ok).mean(), "destruction": (pl & ~lin).mean(), "rescue": (lin & ~any_ok).mean(),
                                 "restricted_recovery": (~pl & rst).mean(), "restricted_destruction": (pl & ~rst).mean()})
        cl = np.array([f'{r["k"]}|{r["seed"]}' for r in rows]); ucl = np.unique(cl)
        U = {m: np.array([r[m] for r in rows]) for m in rows[0] if m not in ("k", "seed")}

        def boot(x, y, B=2000):
            v = []
            for _ in range(B):
                pick = rng.choice(len(ucl), len(ucl)); idx = np.concatenate([np.flatnonzero(cl == ucl[i]) for i in pick]); v.append(100 * (U[x][idx].mean() - U[y][idx].mean()))
            return [float(100 * (U[x].mean() - U[y].mean())), float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]
        res[tag] = {"n_scenarios": len(rows), "means_pct": {m: float(100 * U[m].mean()) for m in U},
                    "linear_minus_plurality": boot("linear", "plurality"), "restricted_minus_plurality": boot("restricted", "plurality"), "linear_minus_restricted": boot("linear", "restricted")}
        print(tag, json.dumps(res[tag]), flush=True)
    json.dump(res, open(HERE / "e91b_restricted_pooling.json", "w"), indent=1)


if __name__ == "__main__":
    main()
