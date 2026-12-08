"""E20 development search (CPU, cached outputs; protocol reports/overnight_protocol.md). Retrospective/development evidence only.
python experiments/e20_retention_dev.py --bench llmrouterbench_flagship [--seeds 5] [--ks 3 5]
For each seed (grouped 80/20 split as in E8): selectors fit on the 80%, aggregators fit on the 80%, everything scored on the 20%.
Writes experiments/e20_<bench>.json (per selector/k/aggregator means over seeds; recovered/destroyed relative to plurality of the SAME ensemble).
"""
import argparse, json, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from kpes.aggregate import GroupCompetence, GroupRouting, Plurality, Stacked, check_candidates, correct_of  # noqa: E402
from kpes.protocol import grouped_split, load_bench, summarize  # noqa: E402
from kpes.retention import FamilyBalanced, GatedOverride, SpecialistStacker  # noqa: E402
from kpes.select import baselines as bl  # noqa: E402

SEL = {"topk": bl.topk_accuracy, "greedy": bl.greedy_coverage, "pairwise": bl.pairwise_diverse}
AGG = {"plurality": Plurality, "group_competence": lambda: GroupCompetence("group"), "stacked": Stacked, "family_balanced": FamilyBalanced, "r3_specialist": SpecialistStacker, "r4_gate": GatedOverride}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--bench", default="llmrouterbench_flagship"); ap.add_argument("--seeds", type=int, default=5)
    ap.add_argument("--ks", type=int, nargs="+", default=[3, 5]); a = ap.parse_args()
    b = load_bench(a.bench); res = {}
    for seed in range(a.seeds):
        ci, ti = grouped_split(b, seed); bc, bt = b.subset(ci), b.subset(ti); c = bl.Cal(bc)
        best = bl.best_single(c); xb = correct_of(bt, Plurality().fit(bc, best).predict(bt), best, c.acc)
        sb = summarize(xb, bt.g, bt.G); res.setdefault("best_single", []).append(dict(overall=sb["overall"], worst=sb["worst"], worst5=sb["worst5"]))
        allm = list(range(c.M)); xr = correct_of(bt, GroupRouting().fit(bc, allm).predict(bt), allm, c.acc)
        res.setdefault("pool_routing", []).append(dict(overall=float(xr.mean())))
        for k in a.ks:
            for sn, sel in SEL.items():
                S = sel(c, k); xs = {}
                for an, mk in AGG.items():
                    ag = mk().fit(bc, S); p = ag.predict(bt); check_candidates(bt, S, p); xs[an] = correct_of(bt, p, S, c.acc)
                cov = (bt.E[:, S] == 0).any(1); supp = cov & (xs["plurality"] == 0)
                for an, x in xs.items():
                    s = summarize(x, bt.g, bt.G); rec = int(((xs["plurality"] == 0) & (x == 1)).sum()); des = int(((xs["plurality"] == 1) & (x == 0)).sum())
                    res.setdefault(f"{sn}@k{k}|{an}", []).append(dict(overall=s["overall"], worst=s["worst"], worst5=s["worst5"], vs_best=float(x.mean() - xb.mean()),
                        recovered=rec, destroyed=des, n=int(bt.n), n_supp_plur=int(supp.sum()), supp_recovery=float(((x == 1) & supp).sum() / max(supp.sum(), 1))))
        print("seed", seed, "done", flush=True)
    summ = {k: {m: float(np.mean([r[m] for r in v if m in r])) for m in v[0]} for k, v in res.items()}
    (ROOT / "experiments" / f"e20_{a.bench}.json").write_text(json.dumps(summ, indent=1))
    for k, v in summ.items():
        if "|" in k: print(f"{k:34s} acc {v['overall']:.4f} vs_best {v['vs_best']:+.4f} worst5 {v['worst5']:.4f} rec {v['recovered']:.0f} des {v['destroyed']:.0f}")


if __name__ == "__main__":
    main()
