"""E64: how much of the suppression under exact-string voting could answer equivalence remove? Post hoc; cached data only.

Oracle merge: on each question, every correct, voteable answer becomes one candidate; wrong answers stay as separate
strings. No truth-preserving equivalence judge can give the correct side more votes, or the wrong side fewer, so the
resulting suppression is a lower bound on suppression under any such judge (merging wrong answers could only raise it).
Same E2 selections, splits, tie-break and seeds as the paper. Intervals: one Poisson(1) weight per question shared
across seeds, 2000 draws, 95%. Writes experiments/e64_equivalence_bound.json."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from kpes.protocol import Bench, grouped_split, load_bench, vote_correct

HERE = Path(__file__).resolve().parent
CODE = {"humaneval", "livecodebench", "mbpp"}
NB, SEED = 2000, 20261216


def ci(x):
    return {"est": float(x[0]), "lo": float(np.percentile(x[1:], 2.5)), "hi": float(np.percentile(x[1:], 97.5))}


def run(name):
    b = load_bench(name)
    res = HERE / "results" / f"e02_e04_{name}"
    rows, ind = pd.read_parquet(res / "rows.parquet"), np.load(res / "indicators.npz")
    seeds = sorted(int(s) for s in rows.seed.unique())
    W = np.vstack([np.ones(b.n), np.random.default_rng(SEED).poisson(1.0, (NB, b.n)).astype(float)])
    code = np.isin(np.array(b.group_names)[b.g], list(CODE))
    out = {}
    for k in sorted(int(k) for k in rows.k.unique()):
        acc = {}  # (subset) -> sums of exact suppression, merged suppression, exact error, merged error
        for s in seeds:
            cal, test = grouped_split(b, s)
            S = [b.models.index(m) for m in rows[(rows.seed == s) & (rows.k == k) & (rows.method == "topk_accuracy")].S.iloc[0]]
            rank = 1.0 - b.E[cal].mean(0)
            exact = vote_correct(b.subset(test), S, rank)
            assert np.array_equal(exact, ind[f"topk_accuracy|{k}|{s}|vote"]), "exact vote does not reproduce E2"
            # strings that a *selected* member gave and was scored correct join one candidate, which counts as correct;
            # identical strings with mixed labels (rare, <0.1%) are resolved upward
            C, E = b.codes[:, S], b.E[:, S]
            good = np.stack([((C == C[:, [j]]) & (E == 0)).any(1) for j in range(len(S))], 1) & (C >= 0)
            merged, Em = b.codes.astype(np.int64).copy(), b.E.copy()
            merged[:, S] = np.where(good, int(b.codes.max()) + 1, C)
            Em[:, S] = np.where(good, 0, E)
            after = vote_correct(Bench(Em, merged, b.gold, b.g, b.group_names, b.models, b.invalid).subset(test), S, rank)
            cov = ind[f"topk_accuracy|{k}|{s}|cov"].astype(float)
            assert (after >= exact).all() and (after <= cov).all()
            for label, mask in (("all", np.ones(len(test), bool)), ("code", code[test]), ("non_code", ~code[test])):
                if not mask.any():
                    continue
                w = W[:, test[mask]]
                v = np.stack([cov[mask] - exact[mask], cov[mask] - after[mask], 1 - exact[mask], 1 - after[mask]], 1)
                acc[label] = acc.get(label, 0) + (w @ v) / w.sum(1)[:, None]
        out[k] = {}
        for label, m in acc.items():
            m = m / len(seeds)
            out[k][label] = {"suppressed_exact": ci(m[:, 0]), "suppressed_merged": ci(m[:, 1]),
                             "removed_by_merge": ci(m[:, 0] - m[:, 1]),
                             "share_of_error_exact": ci(m[:, 0] / m[:, 2]), "share_of_error_merged": ci(m[:, 1] / m[:, 3])}
    return out


if __name__ == "__main__":
    out = {n: run(n) for n in ("llmrouterbench", "llmrouterbench_flagship")}
    (HERE / "e64_equivalence_bound.json").write_text(json.dumps(out, indent=1))
    for n, o in out.items():
        for label, v in o[8].items():
            print(n, "k=8", label, " ".join(f"{m}={100 * x['est']:.1f}[{100 * x['lo']:.1f},{100 * x['hi']:.1f}]" for m, x in v.items()))
