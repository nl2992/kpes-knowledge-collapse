"""E23/E24 reanalysis on logit benchmarks (CPU). python experiments/e23_reanalysis.py --bench blend [--k 3]
blend: fit on manifest calibration, evaluate on manifest test (E14-S logits from data/raw/blend/e23_natural, P0). Corrected reanalysis of an inspected benchmark.
include: fit on dev, evaluate on test (data/raw/include/<model>/{dev,test}.json). Paired template/cluster Poisson bootstrap, 2,000 reps, seed 20261211, 95% intervals.
"""
import argparse, json, sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from kpes.aggregate import DawidSkene, GroupCompetence, Plurality, Stacked, check_candidates, correct_of  # noqa: E402
from kpes.protocol import Bench  # noqa: E402
from kpes.retention import FamilyBalanced, GatedOverride, ProbAverage, ProbGate, ProbStacker, SpecialistStacker  # noqa: E402
from kpes.select import baselines as bl  # noqa: E402

POOL = ["Qwen2.5-1.5B-Instruct", "Qwen2.5-3B-Instruct", "Qwen3-1.7B", "Phi-4-mini-instruct", "SmolLM3-3B"]
SEL = {"topk": bl.topk_accuracy, "greedy": bl.greedy_coverage, "pairwise": bl.pairwise_diverse}
AGG = {"plurality": Plurality, "group_competence": lambda: GroupCompetence("group"), "dawid_skene": DawidSkene, "stacked": Stacked, "family_balanced": FamilyBalanced,
       "r2_prob_average": ProbAverage, "r3_specialist": SpecialistStacker, "r4_gate": GatedOverride, "r3p_specialist": ProbStacker, "r4p_gate": ProbGate}


def make(df, L, group_col, gold_idx, cluster):
    gold = df[gold_idx].to_numpy().astype(np.int8); names = sorted(df[group_col].unique())
    g = df[group_col].map({c: i for i, c in enumerate(names)}).to_numpy()
    codes = L.argmax(2).astype(np.int8)
    b = Bench(E=(codes != gold[:, None]).astype(np.int8), codes=codes, gold=gold, g=g, group_names=names, models=POOL, invalid=-1)
    b.L = L; b.cluster = df[cluster].to_numpy(); return b


def load(bench):
    if bench == "blend":
        man = pd.read_csv(ROOT / "experiments/blend/manifest.csv"); man["gold"] = man.answer_idx.map(dict(A=0, B=1, C=2, D=3))
        R = {m: json.load(open(ROOT / "data/raw/blend/e23_natural" / m / "presentations.json")) for m in POOL}
        out = {}
        for sp in ("calibration", "test"):
            d = man[man.split == sp].sort_values("mcqid").reset_index(drop=True)
            L = np.stack([np.array([R[m][f"{q}|0|0"] for q in d.mcqid]) for m in POOL], 1)
            out[sp] = make(d, L, "country", "gold", "template")
        return out["calibration"], out["test"]
    s = pd.read_parquet(ROOT / "experiments/blend/include_sample.parquet"); s["gold"] = s.answer.astype(int)
    out = {}
    for sp in ("dev", "test"):
        d = s[s.split == sp].reset_index(drop=True)
        R = {m: json.load(open(ROOT / "data/raw/include" / m / f"{sp}.json")) for m in POOL}
        out[sp] = make(d, np.stack([np.array([R[m][i] for i in d.item_id]) for m in POOL], 1), "language", "gold", "cluster")
    return out["dev"], out["test"]


def macro(x, W, g, G):
    """per-replicate macro-group mean of x with item weights W (B+1, n)."""
    H = np.eye(G)[g]; num = (W * x) @ H; den = W @ H
    return (num / np.maximum(den, 1e-9)).mean(1)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--bench", default="blend"); ap.add_argument("--k", type=int, default=3); a = ap.parse_args()
    cal, te = load(a.bench); c = bl.Cal(cal)
    ut, ti = np.unique(te.cluster, return_inverse=True); rng = np.random.default_rng(20261211)
    W = np.vstack([np.ones(len(ut)), rng.poisson(1.0, (2000, len(ut)))])[:, ti]
    res = {"bench": a.bench, "n_cal": int(cal.n), "n_test": int(te.n), "k": a.k, "cal_acc": dict(zip(POOL, (1 - cal.E.mean(0)).round(4).tolist()))}
    best = bl.best_single(c); xb = (1 - te.E[:, best[0]]).astype(float); mb = macro(xb, W, te.g, te.G)
    res["best_single"] = {"model": POOL[best[0]], "acc_macro": float(mb[0])}
    X = {}
    for sn, sel in SEL.items():
        S = sel(c, a.k)
        for an, mk in AGG.items():
            ag = mk().fit(cal, S); p = ag.predict(te)
            if an != "r2_prob_average": check_candidates(te, S, p)
            X[(sn, an)] = (correct_of(te, p, S, c.acc).astype(float), S)
    for (sn, an), (x, S) in X.items():
        m = macro(x, W, te.g, te.G); xp = X[(sn, "plurality")][0]; xg = X[(sn, "group_competence")][0]
        mp, mg = macro(xp, W, te.g, te.G), macro(xg, W, te.g, te.G)
        ci = lambda d: [float(d[0]), float(np.percentile(d[1:], 2.5)), float(np.percentile(d[1:], 97.5))]
        rg = np.sort(np.array([x[te.g == i].mean() for i in range(te.G)]))
        res[f"{sn}|{an}"] = {"S": [POOL[i] for i in S], "acc_macro": float(m[0]), "vs_best_single": ci(m - mb), "vs_plurality": ci(m - mp), "vs_group_competence": ci(m - mg),
                             "recovered_vs_plurality": int(((xp == 0) & (x == 1)).sum()), "destroyed_vs_plurality": int(((xp == 1) & (x == 0)).sum()),
                             "lower_quartile_acc": float(rg[:max(1, te.G // 4)].mean())}
    (ROOT / "experiments" / f"e23_reanalysis_{a.bench}_k{a.k}.json").write_text(json.dumps(res, indent=1))
    print(res["best_single"], res["cal_acc"])
    for k, v in res.items():
        if "|" in k and k.split("|")[1] in ("plurality", "group_competence", "stacked", "r2_prob_average", "r3p_specialist", "r4p_gate"):
            print(f"{k:32s} {v['acc_macro']:.4f} vsBest {v['vs_best_single'][0]:+.4f} [{v['vs_best_single'][1]:+.4f},{v['vs_best_single'][2]:+.4f}] vsGC {v['vs_group_competence'][0]:+.4f} rec {v['recovered_vs_plurality']} des {v['destroyed_vs_plurality']}")


if __name__ == "__main__":
    main()
