"""E80 (ARIS round 5, item 6): wrong-answer collision counterfactual on four-option multiple-choice questions. Correctness is preserved. Each wrong valid member answer is
redrawn uniformly from the three wrong options (independently), and, as a null control, wrong answers are permuted among members inside a question (the collision structure is kept).
Scenarios are the E74 test seeds 20 to 24. Writes experiments/e80_collision_counterfactual.json. Protocol reports/upgrade_v4/e80_protocol.md."""
import json
from pathlib import Path
import numpy as np
from e68_regime_map import vote
from e69_diagnosis_intervention import BENCH, KSET, sub
from kpes.protocol import grouped_split, load_bench
from kpes.select.baselines import Cal, topk_accuracy

HERE = Path(__file__).resolve().parent
tab = [r for r in json.load(open(HERE / "e74_action_table.json"))["rows"] if r["seed"] in range(20, 25)]
rng = np.random.default_rng(80); DRAWS = 20


def stats(codes, E, gold, invalid):
    k = codes.shape[1]; corr, elig = vote(codes, E, np.arange(k, dtype=float), invalid)
    return corr.mean(), elig.mean() - corr.mean()          # accuracy, suppression rate


def redraw(codes, E, gold, invalid):
    c = codes.copy(); valid = (c >= 0) & (c != invalid) & (E != 0)
    u = rng.integers(0, 3, c.shape); opt = u + (u >= gold[:, None]); c[valid] = opt[valid]; return c


def permute(codes, E, gold, invalid):
    c = codes.copy(); n, k = c.shape
    for i in range(n):
        m = np.flatnonzero((c[i] >= 0) & (c[i] != invalid) & (E[i] != 0))
        if len(m) > 1: c[i, m] = c[i, rng.permutation(m)]
    return c


res = {}
for name in ("helm_mmlu", "culturalbench"):        # native four-option multiple-choice benchmarks only (ARIS round 6: LRB codes are response strings, not options)
    b = load_bench(BENCH[name]); cache = {}; out = []
    for k in KSET[name]:
        for r in [x for x in tab if x["bench"] == name and x["k"] == k]:
            if r["seed"] not in cache:
                a, c = grouped_split(b, r["seed"]); cache[r["seed"]] = (b.subset(a), b.subset(c))
            cal, test = cache[r["seed"]]; init = np.array(r["init"]); ci = sub(cal, init); acc = 1 - ci.E.mean(0)
            S = list(topk_accuracy(Cal(ci), k)); S = [S[i] for i in np.argsort(-acc[S])]
            ti = sub(test, init); codes, E, gold = ti.codes[:, S], ti.E[:, S], ti.gold
            mc = (ti.codes.min(1) >= 0) & (ti.codes.max(1) <= 3) & (gold >= 0) & (gold <= 3)
            if mc.sum() < 100: continue
            codes, E, gold = codes[mc], E[mc], gold[mc]
            a0, s0 = stats(codes, E, gold, ti.invalid)
            ra = [stats(redraw(codes, E, gold, ti.invalid), E, gold, ti.invalid) for _ in range(DRAWS)]
            pa = [stats(permute(codes, E, gold, ti.invalid), E, gold, ti.invalid) for _ in range(DRAWS)]
            out.append({"k": k, "seed": r["seed"], "n_mc": int(mc.sum()), "acc": a0, "supp": s0, "acc_redraw": float(np.mean([x[0] for x in ra])), "supp_redraw": float(np.mean([x[1] for x in ra])),
                        "acc_perm": float(np.mean([x[0] for x in pa])), "supp_perm": float(np.mean([x[1] for x in pa]))})
    for kk in sorted({o["k"] for o in out}):
        o = [x for x in out if x["k"] == kk]; cl = np.array([x["seed"] for x in o]); uc = np.unique(cl)
        d_supp = np.array([100 * (x["supp"] - x["supp_redraw"]) for x in o]); d_perm = np.array([100 * (x["supp"] - x["supp_perm"]) for x in o]); d_acc = np.array([100 * (x["acc_redraw"] - x["acc"]) for x in o])
        def ci(v):
            bs = [np.mean(np.concatenate([v[cl == c] for c in rng.choice(uc, len(uc))])) for _ in range(1000)]; return [float(np.mean(v)), [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]]
        res[f"{name}|k{kk}"] = {"n_scenarios": len(o), "n_mc_median": float(np.median([x["n_mc"] for x in o])), "actual_acc_pct": float(100 * np.mean([x["acc"] for x in o])),
                               "actual_suppression_pp": float(100 * np.mean([x["supp"] for x in o])), "suppression_drop_pp_redraw": ci(d_supp), "accuracy_gain_pp_redraw": ci(d_acc),
                               "suppression_drop_pp_permutation_control": ci(d_perm)}
    print(name, flush=True)
json.dump(res, open(HERE / "e80_collision_counterfactual.json", "w"), indent=1)
for k, v in res.items(): print(k, v["n_scenarios"], v["n_mc_median"], round(v["actual_suppression_pp"], 2), v["suppression_drop_pp_redraw"][0], v["accuracy_gain_pp_redraw"][0], v["suppression_drop_pp_permutation_control"][0])
