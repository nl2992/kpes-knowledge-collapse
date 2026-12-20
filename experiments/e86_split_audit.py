"""E86: split-overlap and unit audit (C3). Checks that calibration and test halves are disjoint in questions and in groups for every benchmark and seed used in E68 to E85,
and counts questions shared between the two LRB pools. Writes experiments/e86_split_audit.json."""
import json
from pathlib import Path
import numpy as np
from kpes.protocol import grouped_split, load_bench

HERE = Path(__file__).resolve().parent
B = {"helm_mmlu": "helm_mmlu", "lrb_small": "llmrouterbench", "lrb_flagship": "llmrouterbench_flagship", "culturalbench": "culturalbench"}
out = {}
for n, bn in B.items():
    b = load_bench(bn); rows = []
    for seed in list(range(0, 5)) + list(range(10, 15)) + list(range(20, 25)):
        ia, ic = grouped_split(b, seed); ga, gc = set(b.g[ia]), set(b.g[ic])
        rows.append({"seed": seed, "n_cal": int(len(ia)), "n_test": int(len(ic)), "question_overlap": int(len(set(ia) & set(ic))), "group_overlap": int(len(ga & gc)), "n_groups": int(len(set(b.g)))})
    out[n] = {"n_questions": int(b.n), "n_models": len(b.models), "splits_disjoint_in_questions": all(r["question_overlap"] == 0 for r in rows),
              "splits_disjoint_in_groups": all(r["group_overlap"] == 0 for r in rows), "n_groups": rows[0]["n_groups"], "min_n_cal": min(r["n_cal"] for r in rows), "min_n_test": min(r["n_test"] for r in rows)}
z = np.load(HERE / "e68_lrb_qids.npz"); out["lrb_pool_shared_questions"] = int(len(set(z["qs"]) & set(z["qf"])))
json.dump(out, open(HERE / "e86_split_audit.json", "w"), indent=1); print(json.dumps(out, indent=1))
