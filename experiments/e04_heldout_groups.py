"""Held-out-GROUP evaluation (complements the held-out-question protocol of E2/E4).

Groups are split into 5 folds; selectors are fit on all questions of the other 4 folds
and evaluated on the held-out fold's groups, which they never saw. Reported: worst-group
and worst-5 oracle coverage over all groups (each group scored once, when held out),
overall coverage, and plurality-vote accuracy. Repeated for 5 random fold assignments.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from kpes.protocol import Bench, covered, summarize, vote_correct
from kpes.protocol import load_bench
from kpes.select import baselines as bl
from kpes.select.competitors import saturate, turkmen_greedy_mi
from kpes.select.robust import kpes2

HERE = Path(__file__).resolve().parent
SELS = {"topk_accuracy": bl.topk_accuracy, "greedy_coverage": bl.greedy_coverage,
        "pairwise_diverse": bl.pairwise_diverse, "turkmen_greedy_mi": turkmen_greedy_mi,
        "saturate": saturate, "kpes2": kpes2}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bench", default="helm_mmlu")
    args = ap.parse_args()
    b = load_bench(args.bench)
    res = {}
    for rep in range(5):
        rng = np.random.default_rng(500 + rep)
        fold_of_group = rng.permutation(np.arange(b.G) % 5)
        for k in (3, 5, 8):
            cov = {m: np.zeros(b.n) for m in SELS}
            vote = {m: np.zeros(b.n) for m in SELS}
            for f in range(5):
                tr = np.flatnonzero(fold_of_group[b.g] != f)
                te = np.flatnonzero(fold_of_group[b.g] == f)
                c = bl.Cal(b.subset(tr))
                bt = b.subset(te)
                for m, fn in SELS.items():
                    S = fn(c, k)
                    cov[m][te] = covered(bt, S)
                    vote[m][te] = vote_correct(bt, S, c.acc)
            for m in SELS:
                r = res.setdefault(str(k), {}).setdefault(m, {"cov": [], "vote": []})
                r["cov"].append(summarize(cov[m], b.g, b.G))
                r["vote"].append(summarize(vote[m], b.g, b.G))
        print("rep", rep, "done", flush=True)
    out = {"bench": args.bench, "protocol": __doc__.strip(), "by_k": {}}
    for k, d in res.items():
        out["by_k"][k] = {m: {f"{w}_{s}": float(np.mean([x[s] for x in v[w]])) for w in ("cov", "vote")
                              for s in ("overall", "worst", "worst5")} | {"cov_worst_sd": float(np.std([x["worst"] for x in v["cov"]]))}
                          for m, v in d.items()}
    sfx = "" if args.bench == "helm_mmlu" else f"_{args.bench}"
    (HERE / f"e04_heldout_groups{sfx}.json").write_text(json.dumps(out, indent=1))
    for k, d in out["by_k"].items():
        for m, v in d.items():
            print(k, f"{m:18s} covW {v['cov_worst']:.3f} (sd {v['cov_worst_sd']:.3f}) covW5 {v['cov_worst5']:.3f} cov {v['cov_overall']:.4f} vote {v['vote_overall']:.4f}")


if __name__ == "__main__":
    main()
