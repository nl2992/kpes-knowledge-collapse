"""E14/E15 analysis (protocol: reports/confirmatory_protocol_v2.md). CPU only; reads data/raw/blend/e14/*/presentations.json.

python experiments/e14_analysis.py [--dry]   --dry uses synthetic logits to exercise the code (no outcome is read)
Writes experiments/e14_analysis.json.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from e14_presentations import ROOT, load_rows, render  # noqa: E402

import os
VARIANT = os.environ.get("E14_VARIANT", "frozen")
assert VARIANT in ("frozen", "natural"), f"E14_VARIANT must be frozen or natural, got {VARIANT!r}"
E14DIR = "e14" if VARIANT == "frozen" else "e14_natural"
NB, SEED = 2000, 20261206
POOL = ["Qwen2.5-1.5B-Instruct", "Qwen2.5-3B-Instruct", "Qwen3-1.7B", "Phi-4-mini-instruct", "SmolLM3-3B"]
ENS = {"topk": ["Qwen2.5-3B-Instruct", "Qwen3-1.7B", "SmolLM3-3B"], "greedy": ["Phi-4-mini-instruct", "Qwen2.5-3B-Instruct", "SmolLM3-3B"]}
CAL_ACC = json.load(open(ROOT / "experiments" / "e12_blend_analysis_test_primary.json"))["rules"]["acc"]
LO, HI = 1.25, 98.75   # primary: 97.5% two-sided (nominal Bonferroni bound 3.75% over three directional claims)


def load(dry):
    s = pd.read_csv(ROOT / "experiments" / "blend" / "e14_sample.csv")
    rows = load_rows(s.mcqid)
    n = len(s)
    tags = [json.loads(rows.loc[q].choice_countries) for q in s.mcqid]
    tag = np.array([[t[k] for k in "ABCD"] for t in tags])            # (n, 4) tag of each ORIGINAL option
    gold = np.array(["ABCD".index(a) for a in s.answer_idx])
    rng = np.random.default_rng(0)
    P = np.zeros((len(POOL), n, 4, 3), dtype=int)                       # original option chosen
    for mi, m in enumerate(POOL):
        L = None if dry else json.load(open(ROOT / "data" / "raw" / "blend" / E14DIR / m / "presentations.json"))
        for qi, q in enumerate(s.mcqid):
            for r in range(4):
                for f in range(3):
                    perm = render(rows.loc[q], r, f)[2]
                    if dry:
                        lg = rng.normal(size=4) + 1.5 * (np.array(perm) == gold[qi]) * (mi + 1) / len(POOL)
                    else:
                        lg = np.array(L[f"{q}|{r}|{f}"])
                    P[mi, qi, r, f] = perm[int(np.argmax(lg))]
    return s, tag, gold, P


def plurality(P, members, rank):
    """P (M, n, 4, 3) -> winner original option index (n, 4, 3); ties -> best calibration-ranked tied option."""
    idx = [POOL.index(m) for m in members]
    sc = np.zeros(P.shape[1:] + (4,))
    for j, mi in enumerate(sorted(idx, key=lambda i: rank[i])):
        for o in range(4):
            sc[..., o] += (P[mi] == o) * (1.0 + 0.5 ** (j + 1) / 4)
    return sc.argmax(-1)


def main(dry=False):
    s, tag, gold, P = load(dry)
    n = len(s)
    rank = {i: k for k, i in enumerate(sorted(range(len(POOL)), key=lambda i: (-CAL_ACC[POOL[i]], POOL[i])))}
    corr = P == gold[None, :, None, None]                                # (M, n, 4, 3)
    stab = corr.reshape(len(POOL), n, 12).mean(-1)
    templ = s.template.to_numpy(); ut, tix = np.unique(templ, return_inverse=True)
    ctry = s.country.to_numpy(); uc, cix = np.unique(ctry, return_inverse=True)
    rng = np.random.default_rng(SEED)
    Wt = np.vstack([np.ones(len(ut)), rng.poisson(1.0, (NB, len(ut))).astype(float)])
    W = Wt[:, tix]                                                       # (B+1, n) item weights, shared by everything

    def ci(x, prim=False):
        x = np.asarray(x); ok = ~np.isnan(x[1:])
        if ok.sum() == 0:
            return {"est": float("nan"), "lo": float("nan"), "hi": float("nan"), "n_boot_valid": 0}
        return {"est": float(x[0]), "lo": float(np.percentile(x[1:][ok], LO if prim else 2.5)), "hi": float(np.percentile(x[1:][ok], HI if prim else 97.5)), "n_boot_valid": int(ok.sum())}

    def wmean(v, mask):                                                  # weighted mean of v over mask items, per replicate
        w = W * mask
        return (w * v).sum(1) / np.where(w.sum(1) > 0, w.sum(1), np.nan)

    out = {"n_items": n, "dry": dry, "intervals_primary": "97.5% two-sided, endpoints 1.25/98.75"}
    for thr_hi, thr_lo in ((10, 4), (9, 3), (11, 5)):                    # (10,4) is primary
        for name, mem in ENS.items():
            idx = [POOL.index(m) for m in mem]
            win = plurality(P, mem, rank)
            wrong = (win != gold[:, None, None])                         # (n, 4, 3)
            hi_ = stab[idx] >= thr_hi / 12
            lo_ = stab[idx] <= thr_lo / 12
            single = (hi_.sum(0) == 1) & ((hi_ | lo_).sum(0) == len(idx))
            qrel = wrong.reshape(n, 12).mean(1)
            key = f"{name}_{thr_hi}of12_{thr_lo}of12"
            res = {"n_reliable_singletons": int(single.sum()), "Q_rel": ci(wmean(qrel, single), prim=(thr_hi == 10)),
                   "Q_all_items_plurality_wrong": ci(wmean(qrel, np.ones(n)))}
            # items with a correct member at P0 (r=0,f=0) but no reliable member: incidental coverage
            cov0 = np.any([corr[i][:, 0, 0] for i in idx], axis=0)
            incidental = cov0 & (hi_.sum(0) == 0)
            res["n_covered_P0"] = int(cov0.sum()); res["n_incidental_covered_P0"] = int(incidental.sum())
            res["Q_incidental"] = ci(wmean(qrel, incidental))
            nocorr = (~np.any([corr[i] for i in idx], axis=0)).reshape(n, 12).mean(1)   # no member correct in the presentation
            res["Q_rel_unavailable_part"] = ci(wmean(nocorr, single)); res["Q_rel_suppressed_part"] = ci(wmean(qrel - nocorr, single))
            res["n_templates_reliable_singletons"] = int(len(np.unique(templ[single])))
            res["by_rotation_Q_rel"] = {int(r): ci(wmean(wrong[:, r, :].mean(1), single)) for r in range(4)}
            out[key] = res
    # H2: acquired (G minus T) vs retained (G and T) coverage at P0; reliability in greedy for acquired, in top-k for retained
    ig, it = [POOL.index(m) for m in ENS["greedy"]], [POOL.index(m) for m in ENS["topk"]]
    cg = np.any([corr[i][:, 0, 0] for i in ig], axis=0); ct = np.any([corr[i][:, 0, 0] for i in it], axis=0)
    relg = (stab[ig] >= 10 / 12).any(0); relt = (stab[it] >= 10 / 12).any(0)
    new, both = cg & ~ct, cg & ct
    a, b_ = wmean(relg.astype(float), new), wmean(relt.astype(float), both)
    out["H2_reliable_share"] = {"n_acquired": int(new.sum()), "n_retained": int(both.sum()), "n_templates_acquired": int(len(np.unique(templ[new]))), "acquired_greedy": ci(a), "retained_topk": ci(b_), "diff_acquired_minus_retained": ci(a - b_, prim=True)}
    # H3 (E15): US/UK winner share vs members' own wrong answers, on suppressed (item, presentation) pairs, top-k ensemble
    win = plurality(P, ENS["topk"], rank)
    mem_idx = [POOL.index(m) for m in ENS["topk"]]
    usuk = np.isin(tag, ["US", "UK"])                                    # (n, 4) by original option
    supp = np.any([corr[i] for i in mem_idx], axis=0) & (win != gold[:, None, None])   # (n, 4, 3)
    win_us = np.zeros((n, 4, 3)); mem_us = np.zeros((n, 4, 3)); mem_w = np.zeros((n, 4, 3))
    for q in range(n):
        win_us[q] = usuk[q][win[q]]
        for i in mem_idx:
            wr = P[i, q] != gold[q]
            mem_us[q] += wr * usuk[q][P[i, q]]
            mem_w[q] += wr
    sup_c = np.array([bool(supp[cix == c].any()) for c in range(len(uc))])   # frozen country support (observed)
    drops = {"n": 0}

    def country_macro(rot=None, num=None, den=None):
        rr = slice(None) if rot is None else slice(rot, rot + 1)
        m = supp[:, rr, :]
        sa = (m * num[:, rr, :]).sum((1, 2)); sd = (m * den[:, rr, :]).sum((1, 2))
        vals = []
        for c in np.where(sup_c)[0]:
            sel = cix == c
            num_c = (W[:, sel] * sa[sel]).sum(1); den_c = (W[:, sel] * sd[sel]).sum(1)
            vals.append(np.where(den_c > 0, num_c / np.where(den_c > 0, den_c, 1), np.nan))
        v = np.stack(vals, 1)
        drops["n"] = int(np.isnan(v[1:]).sum())
        return np.nanmean(v, 1), int(sup_c.sum())
    ones = np.ones((n, 4, 3))
    wsh, nc = country_macro(None, win_us, ones)
    n_drop = drops["n"]
    msh, _ = country_macro(None, mem_us, mem_w)
    # suppressed pairs split into wrong-consensus (two wrong members agree) and three-way tie
    tie = np.zeros((n, 4, 3), dtype=bool); agree = np.zeros((n, 4, 3), dtype=bool)
    for q in range(n):
        for r_ in range(4):
            for f_ in range(3):
                if not supp[q, r_, f_]:
                    continue
                ans = [P[i, q, r_, f_] for i in mem_idx]
                wrong_ans = [a_ for a_ in ans if a_ != gold[q]]
                (agree if len(set(wrong_ans)) == 1 and len(wrong_ans) == 2 else tie)[q, r_, f_] = True
    out["H3"] = {"n_suppressed_pairs": int(supp.sum()), "n_wrong_consensus_pairs": int(agree.sum()), "n_three_way_tie_pairs": int(tie.sum()), "n_country_drops_in_bootstrap": n_drop, "n_countries_with_suppressed_pairs": nc,
                 "winner_usuk_share": ci(wsh), "member_wrong_usuk_share": ci(msh), "D": ci(wsh - msh, prim=True),
                 "by_rotation_D": {int(r): ci(country_macro(r, win_us, ones)[0] - country_macro(r, mem_us, mem_w)[0]) for r in range(4)}}
    (ROOT / "experiments" / ("e14_analysis_dry.json" if dry else ("e14_analysis.json" if VARIANT == "frozen" else "e14_analysis_natural.json"))).write_text(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    o = main("--dry" in sys.argv)
    for k in ("topk_10of12_4of12", "greedy_10of12_4of12"):
        print(k, o[k]["n_reliable_singletons"], o[k]["Q_rel"])
    print("H2", o["H2_reliable_share"]["diff_acquired_minus_retained"]); print("H3", o["H3"]["D"])
