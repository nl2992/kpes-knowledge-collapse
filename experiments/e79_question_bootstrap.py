"""E79 (ARIS round 5, item 1): dependence-aware uncertainty for the E74 tournament. Regenerates the 900 E74 scenarios keeping per-question correctness, then resamples
questions, and separately split groups (subjects or datasets), within each benchmark so that scenarios sharing questions move together. Policy choices stay fixed.
Protocol reports/upgrade_v4/e80_protocol.md. Writes experiments/e79_question_bootstrap.json."""
import json
from pathlib import Path
import numpy as np
from e69_diagnosis_intervention import BENCH, KSET, sub, plurality_acc, weighted_acc
from kpes.protocol import grouped_split, load_bench
from kpes.select.baselines import Cal, greedy_coverage, topk_accuracy

HERE = Path(__file__).resolve().parent
tab = json.load(open(HERE / "e74_action_table.json"))["rows"]
SEEDS = list(range(0, 5)) + list(range(10, 15)) + list(range(20, 25))
A = ["expand", "cov", "agg", "joint"]
rng = np.random.default_rng(79); B = 400
per = {}                                                           # bench -> list of (ids, corr(n,6), choice_v2, choice_cal, cost info)
meta = {}
it = iter(tab)
for name in BENCH:
    b = load_bench(BENCH[name]); M = len(b.models); splits = {}; scen = []
    for k in KSET[name]:
        for seed in SEEDS:
            r2 = np.random.default_rng(6900 + seed)
            for p in range(10):
                init = np.sort(r2.choice(M, max(k + 2, M // 2), replace=False)); row = next(it)
                assert row["bench"] == name and row["k"] == k and row["seed"] == seed and row["pool"] == p and row["init"] == [int(x) for x in init]
                if seed not in splits:
                    ia, ic = grouped_split(b, seed); splits[seed] = (b.subset(ia), b.subset(ic), ic)
                cal, test, ic = splits[seed]
                cal_i, test_i = sub(cal, init), sub(test, init); acc_i, acc_f = 1 - cal_i.E.mean(0), 1 - cal.E.mean(0)
                S_top = list(topk_accuracy(Cal(cal_i), k)); S_cov = list(greedy_coverage(Cal(cal_i), k)); S_exp = list(topk_accuracy(Cal(cal), k))
                corr = np.column_stack([plurality_acc(test, S_exp, acc_f), plurality_acc(test_i, S_cov, acc_i), weighted_acc(cal_i, test_i, S_top), weighted_acc(cal_i, test_i, S_cov),
                                        plurality_acc(test_i, S_top, acc_i), 1 - test_i.E[:, int(np.argmax(acc_i))]]).astype(np.float32)
                assert abs(corr[:, 4].mean() - row["test"]["base"]) < 1e-9, (name, seed)
                ch_v2 = 0 if row["shares"][0] >= 0.5 else 2; ch_cal = int(np.argmax([row["cal"][a] for a in A]))
                scen.append((np.asarray(ic), corr, ch_v2, ch_cal))
    per[name] = (b, scen); print(name, len(scen), flush=True)

res = {}; names = list(BENCH)
def contrasts(util):                                    # util: dict policy -> (B,) arrays aggregated over all scenarios
    return {"diag_minus_cal_acc_pp": 100 * (util["diag"] - util["cal"]), "diag_minus_always_expand_pp": 100 * (util["diag"] - util["expand"]),
            "diag_minus_status_quo_pp": 100 * (util["diag"] - util["base"]), "diag_minus_initial_pool_single_pp": 100 * (util["diag"] - util["single"])}

for unit in ("question", "group"):
    acc = {n: {p: np.zeros(B + 1) for p in ("diag", "cal", "expand", "base", "single")} for n in names}
    for n in names:
        b, scen = per[n]; N = b.n
        if unit == "question": uid = np.arange(N); nu = N
        else: uid = np.unique(b.g, return_inverse=True)[1]; nu = uid.max() + 1
        W = np.vstack([np.ones(nu), np.vstack([np.bincount(rng.integers(0, nu, nu), minlength=nu) for _ in range(B)])]).astype(np.float32)   # row 0 = observed
        for ids, corr, c2, cc in scen:
            w = W[:, uid[ids]]; den = w.sum(1)
            m = (w @ corr) / den[:, None]
            acc[n]["diag"] += m[:, c2]; acc[n]["cal"] += m[:, cc]; acc[n]["expand"] += m[:, 0]; acc[n]["base"] += m[:, 4]; acc[n]["single"] += m[:, 5]
    tot = {p: sum(acc[n][p] for n in names) / len(tab) for p in ("diag", "cal", "expand", "base", "single")}
    for kname, v in contrasts(tot).items():
        res.setdefault(kname, {})[unit] = {"estimate": float(v[0]), "ci95": [float(np.percentile(v[1:], 2.5)), float(np.percentile(v[1:], 97.5))]}
    # per benchmark diag minus cal_acc
    for n in names:
        v = 100 * (acc[n]["diag"] - acc[n]["cal"]) / sum(1 for r in tab if r["bench"] == n)
        res.setdefault(f"diag_minus_cal_acc_pp|{n}", {})[unit] = {"estimate": float(v[0]), "ci95": [float(np.percentile(v[1:], 2.5)), float(np.percentile(v[1:], 97.5))]}
json.dump(res, open(HERE / "e79_question_bootstrap.json", "w"), indent=1)
for k, v in res.items(): print(k, {u: (round(x["estimate"], 2), [round(y, 2) for y in x["ci95"]]) for u, x in v.items()})
