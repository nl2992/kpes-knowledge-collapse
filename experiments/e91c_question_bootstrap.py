"""E91c: question-level uncertainty for the E91/E91b pooling comparisons (conditional on the fitted temperatures, pools and splits).
For each scenario of E91b the paired per-question difference (restricted or unrestricted linear pool minus plurality) is stored for the test questions.
A question's value is its mean difference over the scenarios in which it was a test item, and the bootstrap resamples questions.
Writes experiments/e91c_question_bootstrap.json."""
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
rng = np.random.default_rng(912)


def main():
    df = load(); derived = df.src.str.startswith("ori_mmlu").values; res = {}
    for tag, mask in (("P", ~derived), ("S", derived), ("all", np.ones(len(df), bool))):
        b = load_bench(f"mmlu_pro_{tag}"); Zall = logits_for(b.models, mask); M = len(b.models); n = b.n; splits = {}
        D = {m: np.zeros(n) for m in ("restricted", "linear")}; cnt = np.zeros(n)
        for k in (3, 5):
            for seed in SEEDS:
                if seed not in splits: splits[seed] = grouped_split(b, seed)
                ia, ic = splits[seed]; cal, test = b.subset(ia), b.subset(ic); Zc, Zt = Zall[ia], Zall[ic]
                gold = test.gold.astype(int); T = fit_temps(Zc, cal.gold.astype(int)); r = np.random.default_rng(6900 + seed)
                for p in range(10):
                    init = np.sort(r.choice(M, max(k + 2, M // 2), replace=False)); acc_i = 1 - cal.E[:, init].mean(0)
                    ci, ti = sub(cal, init), sub(test, init); S_loc = list(topk_accuracy(Cal(ci), k)); S = [int(init[s]) for s in S_loc]
                    L = np.stack([logsm(Zt[:, j] / T[j]) for j in S], 1); P = np.exp(L).mean(1)
                    votes = np.stack([Zt[:, j].argmax(-1) for j in S], 1); cand = np.zeros_like(P, bool)
                    for c in range(votes.shape[1]): cand[np.arange(len(gold)), votes[:, c]] = True
                    lin = (P.argmax(1) == gold).astype(float); rst = (np.where(cand, P, -1).argmax(1) == gold).astype(float)
                    pl = plurality_acc(ti, S_loc, acc_i).astype(float)
                    D["restricted"][ic] += rst - pl; D["linear"][ic] += lin - pl; cnt[ic] += 1
        seen = cnt > 0; q = {m: D[m][seen] / cnt[seen] for m in D}; q["rescue_gap"] = q["linear"] - q["restricted"]; nq = int(seen.sum())
        def boot(v, B=4000):
            bs = [v[rng.integers(0, nq, nq)].mean() for _ in range(B)]
            return [float(100 * v.mean()), float(100 * np.percentile(bs, 2.5)), float(100 * np.percentile(bs, 97.5))]
        res[tag] = {"n_questions": nq, "restricted_minus_plurality_pp": boot(q["restricted"]), "linear_minus_plurality_pp": boot(q["linear"]), "linear_minus_restricted_pp": boot(q["rescue_gap"])}
        print(tag, json.dumps(res[tag]), flush=True)
    json.dump(res, open(HERE / "e91c_question_bootstrap.json", "w"), indent=1)


if __name__ == "__main__":
    main()
