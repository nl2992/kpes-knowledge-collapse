"""Code-suppression audit without executing any model-generated code.

Plurality over exact program text treats formatting, comments, docstrings and import preludes as different answers.
Here code answers are grouped by a normalised syntax tree instead (ast.parse only; nothing is executed):
imports and docstrings dropped, no position info, so reformatted or re-commented identical programs agree.
Compares exact-string and AST grouping for top-8 plurality on the code datasets (humaneval, mbpp, livecodebench):
accuracy, unavailable, suppressed, suppressed share of error, and how many distinct answers each question has.
Descriptive, all questions, top-8 by overall accuracy (same convention as e09_audit_normalisation.py).
Behavioural equivalence (running programs) is NOT done here; see reports/code_suppression_audit.md.
"""
import ast
import json
from pathlib import Path

import numpy as np

from kpes.data import LRB_FLAGSHIP, load_llmrouterbench
from kpes.decompose import answer_format
from kpes.protocol import Bench, covered, vote_correct

HERE = Path(__file__).resolve().parent


def norm_ast(p: str) -> str:
    if not p.strip():
        return ""                            # empty / failed output stays empty (not a shared answer)
    try:
        tree = ast.parse(p)
    except Exception:
        return " ".join(p.split())          # unparseable: whitespace-normalised text
    body = []
    for node in tree.body:
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            continue
        body.append(node)
    if not body:                             # import-only or docstring-only: keep the text so it never merges with real programs
        return " ".join(p.split())
    for node in ast.walk(ast.Module(body=body, type_ignores=[])):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Module)):
            b = node.body
            if b and isinstance(b[0], ast.Expr) and isinstance(getattr(b[0], "value", None), ast.Constant) and isinstance(b[0].value.value, str):
                node.body = b[1:] or [ast.Pass()]
    return ast.dump(ast.Module(body=body, type_ignores=[]), annotate_fields=False, include_attributes=False)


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
    fmt = answer_format(b)
    q = np.isin(b.g, np.where(fmt == "code")[0])
    sub = b.codes[q][:, S]
    distinct = np.array([len(set(r[r >= 0])) for r in sub])
    all_distinct = np.array([len(set(r[r >= 0])) == (r >= 0).sum() for r in sub])
    e = 1 - plur[q].mean()
    Eq = b.E[q][:, S]
    n_multi = n_conf = 0
    for r, er in zip(sub, Eq):
        for v in set(r[r >= 0]):
            m = r == v
            if m.sum() > 1:
                n_multi += 1
                n_conf += int(er[m].min() != er[m].max())
    per_ds = {}
    for gi in np.where(fmt == "code")[0]:
        m = b.g == gi
        per_ds[b.group_names[gi]] = {"n": int(m.sum()), "acc": float(plur[m].mean()), "unavailable": float(unav[m].mean()), "suppressed": float(supp[m].mean())}
    return {"n_code_questions": int(q.sum()), "acc": float(plur[q].mean()), "unavailable": float(unav[q].mean()), "suppressed": float(supp[q].mean()),
            "suppressed_share_of_error": float(supp[q].mean() / max(e, 1e-12)), "mean_distinct_answers": float(distinct.mean()), "merged_groups": n_multi, "merged_groups_mixed_correctness": n_conf,
            "share_all_answers_distinct": float(all_distinct.mean()), "by_dataset": per_ds}


res = {}
for pname, pool in (("flagship", LRB_FLAGSHIP), ("small20", None)):
    res[pname] = {}
    for nname, nf in (("exact", None), ("ast", norm_ast)):
        r = audit(build(pool, nf))
        res[pname][nname] = r
        print(f"{pname:9s} {nname:5s} n={r['n_code_questions']} acc {r['acc']:.3f} unav {r['unavailable']:.3f} supp {r['suppressed']:.3f} "
              f"share {r['suppressed_share_of_error']:.2f} merged {r['merged_groups']} mixed {r['merged_groups_mixed_correctness']} mean_distinct {r['mean_distinct_answers']:.2f} all_distinct {r['share_all_answers_distinct']:.2f}", flush=True)
        for d, v in r["by_dataset"].items():
            print(f"      {d:14s} n={v['n']:5d} acc {v['acc']:.3f} unav {v['unavailable']:.3f} supp {v['suppressed']:.3f}", flush=True)
(HERE / "e11_code_ast_audit.json").write_text(json.dumps(res, indent=1))
