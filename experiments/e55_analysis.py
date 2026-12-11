"""E55 analysis exactly as reports/upgrade_v3/e55_reliability_protocol.md. Run ONCE. Writes experiments/e55_analysis.json."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
from e14_presentations import ROOT, load_rows, render
NAMES = ["Qwen2.5-3B-Instruct", "Qwen3-1.7B", "SmolLM3-3B"]; NB, SEED = 2000, 20261206; LO, HI = 1.25, 98.75
CAL = json.load(open(ROOT / "experiments/e12_blend_analysis_test_primary.json"))["rules"]["acc"]; order = sorted(range(3), key=lambda i: (-CAL[NAMES[i]], NAMES[i]))  # best calibration rank first
def plurality(P):  # P (3, n, 4, 3) original option chosen -> winner (n, 4, 3); ties -> best calibration-ranked tied option
    sc = np.zeros(P.shape[1:] + (4,))
    for j, mi in enumerate(order):
        for o in range(4): sc[..., o] += (P[mi] == o) * (1.0 + 0.5 ** (j + 1) / 4)
    return sc.argmax(-1)
def build(s, load):
    rows = load_rows(s.mcqid); gold = np.array(["ABCD".index(a) for a in s.answer_idx]); n = len(s); P = np.full((3, n, 4, 3), -1, int); have = np.zeros(n, bool)
    for mi, nm in enumerate(NAMES):
        L = load(nm)
        for qi, q in enumerate(s.mcqid):
            if all(f"{q}|{r}|{f}" in L for r in range(4) for f in range(3)):
                have[qi] = True
                for r in range(4):
                    for f in range(3): P[mi, qi, r, f] = render(rows.loc[q], r, f)[2][int(np.argmax(L[f"{q}|{r}|{f}"]))]
    return gold, P, have
def stats(s, gold, P, have, mask_extra=None, label=""):
    n = len(s); corr = (P == gold[None, :, None, None]); stab = corr.reshape(3, n, 12).mean(-1)
    single = have & ((stab >= 10 / 12).sum(0) == 1) & (((stab >= 10 / 12) | (stab <= 4 / 12)).sum(0) == 3)
    if mask_extra is not None: single &= mask_extra
    win = plurality(P); wrong = win != gold[:, None, None]; qrel = wrong.reshape(n, 12).mean(1); nocorr = (~corr.any(0)).reshape(n, 12).mean(1)
    ut, tix = np.unique(s.template.to_numpy(), return_inverse=True); rng = np.random.default_rng(SEED); Wt = np.vstack([np.ones(len(ut)), rng.poisson(1.0, (NB, len(ut))).astype(float)]); W = Wt[:, tix]
    def wm(v, m): w = W * m; return (w * v).sum(1) / np.where(w.sum(1) > 0, w.sum(1), np.nan)
    def ci(x): ok = ~np.isnan(x[1:]); return {"est": float(x[0]), "lo": float(np.percentile(x[1:][ok], LO)), "hi": float(np.percentile(x[1:][ok], HI)), "n_valid": int(ok.sum())} if ok.sum() else {"est": float("nan")}
    out = {"n_items": n, "n_reliable_singletons": int(single.sum()), "n_templates": int(len(np.unique(s.template.to_numpy()[single])))}
    if single.sum():
        out["Q_rel_97.5"] = ci(wm(qrel, single)); out["reliable_member_wrong"] = ci(wm(qrel - (qrel - nocorr), single) * 0 + wm(((P[[int(np.argmax(stab[:, q])) for q in range(n)], np.arange(n)] != gold[:, None, None]).reshape(n, 12).mean(1)), single))
        out["unavailable_part"] = ci(wm(nocorr, single)); out["suppressed_part"] = ci(wm(qrel - nocorr, single)); out["by_rotation_Q_rel"] = {int(r): ci(wm(wrong[:, r, :].mean(1), single)) for r in range(4)}
    out["_single_mask"] = single.tolist(); out["_qrel"] = qrel.tolist(); return out
# E55
s55 = pd.read_csv(ROOT / "experiments/blend/e55_sample.csv"); cand = json.load(open(ROOT / "experiments/blend/e55_candidates.json"))
def ld55(nm):
    a = json.load(open(ROOT / f"data/raw/blend/e55/{nm}/stage1.json")); b = json.load(open(ROOT / f"data/raw/blend/e55/{nm}/stage2.json")); a.update(b); return a
g, P, have = build(s55, ld55); R55 = stats(s55, g, P, have)
# E14-S (same rule, all 640 items) and restricted to screen-passing items (what the screen does to the estimand)
s14 = pd.read_csv(ROOT / "experiments/blend/e14_sample.csv"); g14, P14, have14 = build(s14, lambda nm: json.load(open(ROOT / f"data/raw/blend/e14_natural/{nm}/presentations.json")))
R14 = stats(s14, g14, P14, have14)
stab14 = (P14 == g14[None, :, None, None]).reshape(3, len(s14), 12); f0 = (P14[:, :, :, 0] == g14[None, :, None]).sum(-1)  # (3, n) correct over 4 rotations at f=0
scr14 = ((f0 == 4).sum(0) == 1) & ((f0 <= 2).sum(0) == 2); R14s = stats(s14, g14, P14, have14, mask_extra=scr14)
# pooled (descriptive): concatenate samples
sp = pd.concat([s14, s55]).reset_index(drop=True); gp = np.concatenate([g14, g]); Pp = np.concatenate([P14, P], 1); hp = np.concatenate([have14, have]); Rp = stats(sp, gp, Pp, hp, mask_extra=np.concatenate([scr14, np.ones(len(s55), bool)]))
def strip(d): return {k: v for k, v in d.items() if not k.startswith("_")}
q = R55.get("Q_rel_97.5", {}); gate = R55["n_reliable_singletons"] >= 20
verdict = "no_verdict_not_enough_singletons" if not gate else ("replicated" if q["lo"] > 0.5 else ("directionally_consistent_not_replicated_under_rule" if q["est"] > 0.5 else "not_replicated"))
out = {"verdict_H1_rep": verdict, "gate_ge20": bool(gate), "screen": {k: v for k, v in cand.items() if k != "candidates"}, "total_passes": 1296 * 4 * 3 + cand["n_scored"] * 24, "E55": strip(R55), "E14S_all_items_same_rule": strip(R14), "E14S_screen_passing_only": strip(R14s), "pooled_E14S_screen_plus_E55_descriptive": strip(Rp)}
(ROOT / "experiments/e55_analysis.json").write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))
