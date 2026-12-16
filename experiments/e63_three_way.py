"""E63: three-way split of plurality-ensemble error, from cached E2 indicators (no model calls, no re-selection).

    error = pool absence          no model in the full candidate pool is correct
          + selection omission    some pool model is correct, no selected member is
          + aggregation suppression  some selected member is correct, plurality is wrong

The first two sum to the earlier "unavailability". Test questions of each E2 seed (grouped_split(b, seed)); values
are means over seeds. Intervals: one Poisson(1) weight per question shared across seeds and replicates (as E13),
2000 draws, 95% percentile. Fixed before computing: the worst group is, per seed (and per bootstrap replicate), the
group with the lowest voted accuracy, and its three terms are reported (a min statistic, so its interval is biased).
Pool absence depends on pool size and membership, so it is not comparable across benchmarks.
Writes experiments/e63_three_way.json."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from kpes.protocol import grouped_split, load_bench

HERE = Path(__file__).resolve().parent
BENCHES = {"helm_mmlu": "", "llmrouterbench": "_llmrouterbench", "llmrouterbench_flagship": "_llmrouterbench_flagship",
           "culturalbench": "_culturalbench"}
SELECTORS = ["topk_accuracy", "greedy_coverage", "pairwise_diverse"]
TERMS = ["pool_absence", "selection_omission", "suppression", "error"]
NB, SEED = 2000, 20261215


def ci(x):
    return {"est": float(x[0]), "lo": float(np.percentile(x[1:], 2.5)), "hi": float(np.percentile(x[1:], 97.5))}


def analyse(name, sfx):
    b = load_bench(name)
    res = HERE / "results" / f"e02_e04{sfx}"
    rows, ind = pd.read_parquet(res / "rows.parquet"), np.load(res / "indicators.npz")
    seeds = sorted(int(s) for s in rows.seed.unique())
    test = {s: grouped_split(b, s)[1] for s in seeds}
    W = np.vstack([np.ones(b.n), np.random.default_rng(SEED).poisson(1.0, (NB, b.n)).astype(float)])
    in_pool = (b.E == 0).any(1)

    def terms(sel, k, seed):
        q = test[seed]
        cov, vote = ind[f"{sel}|{k}|{seed}|cov"], ind[f"{sel}|{k}|{seed}|vote"]
        assert len(cov) == len(q) and (vote <= cov).all() and (cov <= in_pool[q]).all()
        S = rows[(rows.seed == seed) & (rows.k == k) & (rows.method == sel)].S.iloc[0]
        ix = [b.models.index(m) for m in S]
        assert np.array_equal(cov, (b.E[q][:, ix] == 0).any(1)), "cached coverage does not match the bench"
        t = np.stack([1.0 - in_pool[q], in_pool[q] - cov, cov - vote, 1.0 - vote], 1)
        assert np.allclose(t[:, :3].sum(1), t[:, 3])
        return t

    def stats(sel, k):
        overall, worst = 0, 0
        for s in seeds:
            q, t = test[s], terms(sel, k, s)
            w = W[:, q]
            overall = overall + (w @ t) / w.sum(1)[:, None]
            H = np.eye(b.G)[b.g[q]]
            den = w @ H  # (B, G)
            num = np.stack([(w * t[:, j]) @ H for j in range(4)], 2)  # (B, G, 4)
            per_group = num / np.maximum(den, 1e-12)[:, :, None]
            idx = np.where(den > 0, per_group[:, :, 3], -np.inf).argmax(1)  # highest error = lowest accuracy
            worst = worst + per_group[np.arange(len(w)), idx]
        return overall / len(seeds), worst / len(seeds)

    ks = sorted(int(k) for k in rows.k.unique())
    raw = {(sel, k): stats(sel, k) for k in ks for sel in SELECTORS}
    out = {"n_questions": b.n, "pool_size": b.E.shape[1], "n_groups": b.G, "k": {}}
    for k in ks:
        out["k"][k] = {}
        for sel in SELECTORS:
            o, w = raw[sel, k]
            out["k"][k][sel] = {
                "overall": {n: ci(o[:, j]) for j, n in enumerate(TERMS)},
                "share_of_error": {n: ci(o[:, j] / o[:, 3]) for j, n in enumerate(TERMS[:3])},
                "worst_group": {n: ci(w[:, j]) for j, n in enumerate(TERMS)},
            }
        for sel in SELECTORS[1:]:
            d = raw[sel, k][0] - raw["topk_accuracy", k][0]
            out["k"][k][f"{sel}_minus_topk"] = {n: ci(d[:, j]) for j, n in enumerate(TERMS)}
    return out


if __name__ == "__main__":
    out = {name: analyse(name, sfx) for name, sfx in BENCHES.items()}
    (HERE / "e63_three_way.json").write_text(json.dumps(out, indent=1))
    for name, o in out.items():
        for k in (3, 8):
            for sel in SELECTORS:
                v = o["k"][k][sel]
                print(f"{name:24s} k={k} {sel:17s} " + " ".join(f"{n}={100 * v['overall'][n]['est']:.1f}" for n in TERMS)
                      + " | share " + "/".join(f"{100 * v['share_of_error'][n]['est']:.0f}" for n in TERMS[:3])
                      + " | worst " + "/".join(f"{100 * v['worst_group'][n]['est']:.1f}" for n in TERMS))
        for sel in SELECTORS[1:]:
            d = o["k"][8][f"{sel}_minus_topk"]
            print(f"   {sel}-topk k=8: " + " ".join(f"{n}={100 * d[n]['est']:+.1f}[{100 * d[n]['lo']:+.1f},{100 * d[n]['hi']:+.1f}]" for n in TERMS))
