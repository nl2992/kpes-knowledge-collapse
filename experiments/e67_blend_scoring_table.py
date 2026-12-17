"""E67: BLEnD three-way split of plurality error under the original (frozen, mismatched-prefix) and the corrected
(tokenisation-consistent, E14-S/E23) scoring conventions, on the same 3,489 test items (CPU, cached logits).
python experiments/e67_blend_scoring_table.py -> experiments/e67_blend_scoring_table.json
Selectors and plurality are fit on each convention's own calibration split (1,592 items); k=3 and k=5; top-k and greedy coverage.
"""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "experiments"))
from kpes.aggregate import Plurality, correct_of  # noqa: E402
from kpes.select import baselines as bl  # noqa: E402
from e23_reanalysis import POOL, make  # noqa: E402

man = pd.read_csv(ROOT / "experiments/blend/manifest.csv")
man["gold"] = man.answer_idx.map(dict(A=0, B=1, C=2, D=3))


def load(conv):
    out = {}
    for sp in ("calibration", "test"):
        d = man[man.split == sp].sort_values("mcqid").reset_index(drop=True)
        if conv == "corrected":
            R = {m: json.load(open(ROOT / "data/raw/blend/e23_natural" / m / "presentations.json")) for m in POOL}
            L = np.stack([np.array([R[m][f"{q}|0|0"] for q in d.mcqid]) for m in POOL], 1)
        else:
            R = {m: json.load(open(ROOT / "data/raw/blend/responses" / m / f"{sp}_primary.json")) for m in POOL}
            L = np.stack([np.array([R[m][q] for q in d.mcqid]) for m in POOL], 1)
        out[sp] = make(d, L, "country", "gold", "template")
    return out["calibration"], out["test"]


def split(te, S, pred, acc):
    n = te.n
    right = (1 - te.E).astype(bool)                      # (n, M) member correct
    any_pool = right.any(1); any_sel = right[:, S].any(1)
    ok = correct_of(te, pred, S, acc).astype(bool)
    absent = ~any_pool; omit = any_pool & ~any_sel; supp = any_sel & ~ok
    g = te.g
    macro = float(np.mean([ok[g == i].mean() for i in range(te.G)]))
    return {"acc_micro": float(ok.mean()), "acc_macro": macro, "pool_absence": float(absent.mean()), "selection_omission": float(omit.mean()),
            "suppression": float(supp.mean()), "error": float(1 - ok.mean()), "suppressed_share_of_error": float(supp.sum() / max(1, (~ok).sum())),
            "conditional_suppression": float(supp.sum() / max(1, any_sel.sum())), "n_test": int(n)}


res = {}
for conv in ("original", "corrected"):
    cal, te = load(conv); c = bl.Cal(cal)
    res[conv] = {"best_single": {"model": POOL[bl.best_single(c)[0]], "acc_micro": float((1 - te.E[:, bl.best_single(c)[0]]).mean())}}
    for k in (3, 5):
        S_top, S_gr = bl.topk_accuracy(c, k), bl.greedy_coverage(c, k)
        for name, S in (("topk", S_top), ("greedy", S_gr)):
            p = Plurality().fit(cal, S).predict(te)
            r = split(te, S, p, c.acc); r["S"] = [POOL[i] for i in S]; r["identical_to_topk"] = bool(S == S_top)
            res[conv][f"{name}_k{k}"] = r
(ROOT / "experiments/e67_blend_scoring_table.json").write_text(json.dumps(res, indent=1))
for conv, v in res.items():
    print(conv, v["best_single"])
    for key, r in v.items():
        if key != "best_single":
            print(f"  {key:10s} acc {r['acc_micro']:.3f} macro {r['acc_macro']:.3f} absent {r['pool_absence']:.3f} omit {r['selection_omission']:.3f} supp {r['suppression']:.3f} "
                  f"supp/err {r['suppressed_share_of_error']:.2f} cond {r['conditional_suppression']:.3f} same_as_topk {r['identical_to_topk']} {r['S']}")
