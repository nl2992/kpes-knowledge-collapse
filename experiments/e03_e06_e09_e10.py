"""Remaining experiments on cached data.
E3  matched on accuracy + pairwise error correlation: does excess over pairwise-maxent predict plurality outcome?
E6  leave-one-family-out: does the coverage-vs-top-k contrast survive dropping any model family? (HELM MMLU)
E9  cost: LLMRouterBench flagship pool, per-question cost of ensembles, accuracy-vs-cost Pareto (descriptive)
E10 base vs instruct: no matched-checkpoint pairs exist in cached data; class-level proxy only.
Writes experiments/e03_e06_e09_e10_summary.json
"""
import itertools, json, re, glob
from pathlib import Path
import numpy as np
import pandas as pd
from kpes.data import family_of, LRB_FLAGSHIP
from kpes.protocol import covered, grouped_split, load_bench, vote_correct, evaluate, Bench
from kpes.select import baselines as bl

HERE = Path(__file__).resolve().parent
out = {}
h = load_bench("helm_mmlu")
Hm = [str(m) for m in h.models]
acc_all = 1 - h.E.mean(0)

# ---------------- E3 ----------------
sub = pd.read_parquet(HERE / "results" / "e01" / "subsets.parquet")
sub = sub[sub.kind.isin(["random"])].copy()
corr = np.corrcoef(h.E.T.astype(float))
rows = []
for _, r in sub.iterrows():
    S = [Hm.index(m) for m in r.S]
    c = corr[np.ix_(S, S)][np.triu_indices(len(S), 1)].mean()
    plur = vote_correct(h, S, acc_all)
    cov = covered(h, S)
    rows.append((r.k, r.mean_acc, c, r.ratio_pair, plur.mean(), (cov * (1 - plur)).mean(), 1 - cov.mean()))
d = pd.DataFrame(rows, columns=["k", "acc", "corr", "ratio_pair", "vote", "supp", "unav"])
e3 = {}
for k, g in d.groupby("k"):
    X = np.c_[np.ones(len(g)), g.acc, g["corr"]]
    X2 = np.c_[X, g.ratio_pair - 1]
    res = {}
    for y in ("vote", "supp"):
        yy = g[y].to_numpy()
        b0, *_ = np.linalg.lstsq(X, yy, rcond=None); b1, *_ = np.linalg.lstsq(X2, yy, rcond=None)
        r0 = 1 - ((yy - X @ b0) ** 2).sum() / ((yy - yy.mean()) ** 2).sum()
        r1 = 1 - ((yy - X2 @ b1) ** 2).sum() / ((yy - yy.mean()) ** 2).sum()
        rng = np.random.default_rng(0); bs = []
        for _ in range(500):
            ix = rng.integers(0, len(g), len(g)); bb, *_ = np.linalg.lstsq(X2[ix], yy[ix], rcond=None); bs.append(bb[3])
        res[y] = {"R2_base": float(r0), "R2_with_excess": float(r1), "coef_excess": float(b1[3]),
                  "ci": [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]}
    e3[int(k)] = {"n": len(g), **res}
    print("E3", k, json.dumps(res))
out["E3"] = {"note": "random subsets; subset bootstrap treats subsets as independent though they share models (CIs optimistic)", **e3}

# ---------------- E6 ----------------
fam = np.array([family_of(m) for m in Hm])
fams = [f for f in sorted(set(fam)) if (fam == f).sum() >= 3]
e6 = {}
for drop in [None] + fams:
    keep = np.where(fam != drop)[0] if drop else np.arange(len(Hm))
    bk = Bench(h.E[:, keep], h.codes[:, keep], h.gold, h.g, h.group_names, [Hm[i] for i in keep], h.invalid)
    for k in (3, 5, 8):
        gaps = {"worst_cov": [], "overall_vote": []}
        for s in range(3):
            ci, ti = grouped_split(bk, s)
            c = bl.Cal(bk.subset(ci)); bt = bk.subset(ti)
            A = evaluate(bt, bl.topk_accuracy(c, k), c.acc)
            B = evaluate(bt, bl.greedy_coverage(c, k), c.acc)
            gaps["worst_cov"].append(B["cov_worst"] - A["cov_worst"]); gaps["overall_vote"].append(B["vote_overall"] - A["vote_overall"])
        e6[f"{drop}|{k}"] = {m: float(np.mean(v)) for m, v in gaps.items()}
        print("E6", drop, k, e6[f"{drop}|{k}"], flush=True)
out["E6"] = {"note": "greedy_coverage minus topk_accuracy, 3 seeds, pool without the dropped family", "rows": e6}

# ---------------- E10 proxy ----------------
inst = np.array([bool(re.search(r"instruct|chat|-it\b|turbo", m)) for m in Hm])
e10 = {}
for name, mask in (("instruct_like", inst), ("base_like", ~inst)):
    idx = np.where(mask)[0]
    C = corr[np.ix_(idx, idx)][np.triu_indices(len(idx), 1)].mean()
    top = idx[np.argsort(-acc_all[idx])[:5]]
    plur = vote_correct(h, list(top), acc_all); cov = covered(h, list(top))
    e10[name] = {"n_models": int(len(idx)), "mean_acc": float(acc_all[idx].mean()), "mean_pairwise_err_corr": float(C),
                 "top5_plurality": float(plur.mean()), "top5_unavail": float(1 - cov.mean()), "top5_supp": float((cov * (1 - plur)).mean())}
    print("E10", name, e10[name])
out["E10"] = {"note": "class-level proxy (name-matched), not matched checkpoints; instruct class is larger/newer so confounded with capability and era", **e10}

# ---------------- E9 ----------------
root = Path("data/raw/llmrouterbench/extract/bench-release")
fl = load_bench("llmrouterbench_flagship"); Fm = [str(m) for m in fl.models]
cost = {}
for m in Fm:
    best = {}
    for f in root.rglob(f"{m}/*.json"):
        meta = json.loads(f.read_text(encoding="utf-8"))
        ds = f.relative_to(root).parts[0]
        if ds in [str(x) for x in fl.group_names] and meta.get("counts", 0) > best.get(ds, (0, 0))[0]:
            best[ds] = (meta["counts"], meta["cost"])
    cost[m] = sum(v[1] for v in best.values()) / max(1, sum(v[0] for v in best.values()))  # retained datasets only
acc_f = 1 - fl.E.mean(0)
res9 = []
for k in (1, 2, 3, 4, 5):
    for S in itertools.combinations(range(len(Fm)), k):
        plur = vote_correct(fl, list(S), acc_f); cov = covered(fl, list(S))
        res9.append(dict(S=[Fm[i] for i in S], k=k, cost=float(sum(cost[Fm[i]] for i in S)), vote=float(plur.mean()), cov=float(cov.mean())))
df9 = pd.DataFrame(res9)
def pareto(df, col):
    df = df.sort_values(["cost", col], ascending=[True, False]); best = -1; keep = []
    for i, r in df.iterrows():
        if r[col] > best: best = r[col]; keep.append(i)
    return df.loc[keep]
pv = pareto(df9, "vote")
single_best = df9[df9.k == 1].sort_values("vote", ascending=False).iloc[0]
e9 = {"per_model_cost_per_question": cost, "best_single": single_best.to_dict(),
      "vote_pareto": pv[["S", "k", "cost", "vote", "cov"]].to_dict("records"),
      "frac_pareto_points_k_ge2": float((pv.k >= 2).mean())}
for k in (2, 3, 5):
    sel = df9[df9.k == k].sort_values("vote", ascending=False).iloc[0]
    e9[f"best_vote_k{k}"] = sel[["S", "cost", "vote", "cov"]].to_dict()
print("E9 best single", single_best.to_dict()); print("E9 pareto", pv[["S", "k", "cost", "vote"]].to_string())
out["E9"] = {"note": "flagship pool, all subsets k<=5, accuracy/cost computed on ALL questions (descriptive, no split); cost = mean API cost per question over the datasets used", **e9}
(HERE / "e03_e06_e09_e10_summary.json").write_text(json.dumps(out, indent=1, default=str))
