"""Audit of the unavailable / suppressed / correct decomposition and of answer-string grouping.

Part A: independent per-question reconstruction (loops, not vectorised) of correct / unavailable /
        suppressed for top-8 plurality; check they partition the questions.
Part B: LRB answer grouping: exact case-sensitive strings (paper) vs normalised strings.
        Reports absolute rates and share of error, overall and by answer format.
Descriptive, all questions, top-8 by overall accuracy (no split), so numbers are not paper numbers.
"""
import json, re, sys
from pathlib import Path
import numpy as np
from kpes.data import LRB_FLAGSHIP, load_llmrouterbench
from kpes.protocol import Bench, covered, vote_correct
from kpes.decompose import answer_format

HERE = Path(__file__).resolve().parent


def norm_light(p):
    return re.sub(r"\s+", " ", p.lower()).strip().rstrip(".")


def norm_strong(p):
    p = p.lower()
    m = re.findall(r"\boxed\{(.*)\}", p)
    if m:
        p = m[-1]
    p = re.sub(r"[\s\$\{}()\[\]]", "", p)
    return p.strip(".,;:")


def build(pool, norm):
    E, codes, gold, groups, models, qids = load_llmrouterbench(pool_models=pool, norm=norm, exclude_datasets=("simpleqa",) if pool is not None else ())
    names, g = np.unique(groups, return_inverse=True)
    return Bench(E, codes, gold, g, list(names), models, -1)


def audit(b, k=8):
    acc = 1 - b.E.mean(0)
    S = list(np.argsort(-acc)[:k])
    plur = vote_correct(b, S, acc)
    cov = covered(b, S)
    unav, supp = 1 - cov, cov * (1 - plur)
    # Part A: independent loop reconstruction
    n_ok = n_un = n_su = 0
    for i in range(b.n):
        anyc = any(b.E[i, m] == 0 for m in S)
        if plur[i] == 1: n_ok += 1
        elif not anyc: n_un += 1
        else: n_su += 1
    assert n_ok + n_un + n_su == b.n and abs(n_un / b.n - unav.mean()) < 1e-12 and abs(n_su / b.n - supp.mean()) < 1e-12
    fmt = answer_format(b)
    out = {"k": k, "S": [b.models[m] for m in S], "n": b.n, "acc": float(plur.mean()), "unavailable": float(unav.mean()),
           "suppressed": float(supp.mean()), "supp_share_of_error": float(supp.mean() / (1 - plur.mean())), "by_format": {}}
    for f in sorted(set(fmt)):
        q = np.isin(b.g, np.where(fmt == f)[0])
        e = 1 - plur[q].mean()
        out["by_format"][f] = {"n": int(q.sum()), "acc": float(plur[q].mean()), "unavailable": float(unav[q].mean()),
                               "suppressed": float(supp[q].mean()), "share": float(supp[q].mean() / max(e, 1e-12))}
    return out


res = {}
for pname, pool in (("flagship", LRB_FLAGSHIP), ("full20", None)):
    res[pname] = {}
    for nname, nf in (("exact", None), ("light", norm_light), ("strong", norm_strong)):
        res[pname][nname] = audit(build(pool, nf), 8)
        r = res[pname][nname]
        print(pname, nname, f"acc {r['acc']:.3f} unav {r['unavailable']:.3f} supp {r['suppressed']:.3f} share {r['supp_share_of_error']:.2f}", flush=True)
        for f, v in r["by_format"].items():
            print(f"    {f:16s} n={v['n']:5d} acc {v['acc']:.3f} unav {v['unavailable']:.3f} supp {v['suppressed']:.3f} share {v['share']:.2f}")
(HERE / "e09_audit_normalisation.json").write_text(json.dumps(res, indent=1))
