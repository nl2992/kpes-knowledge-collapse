"""E93: chance baseline for suppression, and mean calibration accuracy of the selected members (post hoc, from cached E2 selections, no model calls).

Null: for each test question that plurality gets wrong, the number of distinct valid answers is kept and the gold option is taken to fall
at random among the other options, so the chance that some member holds it is (distinct - 1) / (options - 1). Expected null suppression is the
mean of that probability over all test questions (zero where plurality is right). Fixed four-option benchmarks only (HELM MMLU, CulturalBench);
the LRB pools mix answer formats. Seeds and selected sets are those of E2/E63. Also INCLUDE: the headroom a random challenger would supply.
Writes experiments/e93_chance_null.json."""
import json, sys
from pathlib import Path
import numpy as np
import pandas as pd
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
from e69_diagnosis_intervention import plurality_acc
from kpes.protocol import grouped_split, load_bench

OPTIONS = 4


def main():
    res = {}
    for name, sfx in (("helm_mmlu", ""), ("culturalbench", "_culturalbench")):
        b = load_bench(name); rows = pd.read_parquet(HERE / "results" / f"e02_e04{sfx}" / "rows.parquet"); out = {}
        for k in (3, 5, 8):
            for sel in ("topk_accuracy", "greedy_coverage"):
                acc_rows = []
                for seed in sorted(int(s) for s in rows.seed.unique()):
                    ia, ic = grouped_split(b, seed); cal, test = b.subset(ia), b.subset(ic); accA = 1 - cal.E.mean(0)
                    S = [b.models.index(m) for m in rows[(rows.seed == seed) & (rows.k == k) & (rows.method == sel)].S.iloc[0]]
                    win = plurality_acc(test, S, accA).astype(bool); cov = (test.E[:, S] == 0).any(1); codes = test.codes[:, S]
                    valid = (codes >= 0) & (codes != b.invalid) if b.invalid >= 0 else codes >= 0
                    distinct = sum(((codes == a) & valid).any(1).astype(int) for a in range(OPTIONS))
                    null = np.where(~win, np.clip(distinct - 1, 0, None) / (OPTIONS - 1), 0.0)
                    acc_rows.append((float((cov & ~win).mean()), float(null.mean()), float(accA[S].mean())))
                m = np.mean(acc_rows, 0)
                out[f"{sel}|k{k}"] = {"suppression_pp": 100 * float(m[0]), "null_suppression_pp": 100 * float(m[1]), "mean_member_cal_acc": float(m[2])}
                print(name, sel, k, {x: round(v, 3) for x, v in out[f"{sel}|k{k}"].items()}, flush=True)
        res[name] = out
    competing_wrong, challenger_right, n = 1807 + 2219, 1807, 8900   # E31 pooled counts, Section 7
    res["include_random_challenger"] = {"plurality_wrong_competing": competing_wrong, "challenger_right": challenger_right, "n_items": n,
                                        "oracle_headroom_pp": 100 * challenger_right / n, "random_challenger_headroom_pp": 100 * competing_wrong / (OPTIONS - 1) / n}
    print(res["include_random_challenger"])
    json.dump(res, open(HERE / "e93_chance_null.json", "w"), indent=1)


if __name__ == "__main__":
    main()
