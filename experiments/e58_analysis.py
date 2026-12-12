"""E58 analysis exactly as reports/upgrade_v3/e58_protocol.md. Run ONCE. Writes experiments/e58_analysis.json."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
from e58_common import ROOT, SAMPLE, load_rows, render
NAMES = ["Qwen2.5-3B-Instruct", "Qwen3-1.7B", "SmolLM3-3B"]; NB, SEED = 2000, 20261206; LO, HI = 1.25, 98.75
CAL = json.load(open(ROOT / "experiments/e12_blend_analysis_test_primary.json"))["rules"]["acc"]; order = sorted(range(3), key=lambda i: (-CAL[NAMES[i]], NAMES[i]))
def plurality(P):
    sc = np.zeros(P.shape[1:] + (4,))
    for j, mi in enumerate(order):
        for o in range(4): sc[..., o] += (P[mi] == o) * (1.0 + 0.5 ** (j + 1) / 4)
    return sc.argmax(-1)
s = pd.read_csv(SAMPLE); rows = load_rows(s.qid); gold = np.array(["ABCD".index(a) for a in s.answer_idx]); n = len(s)
cand = json.load(open(ROOT / "experiments/mmlu/e58_candidates.json"))
L = {}
for nm in NAMES:
    a = json.load(open(ROOT / f"data/raw/mmlu/e58/{nm}/stage1.json")); a.update(json.load(open(ROOT / f"data/raw/mmlu/e58/{nm}/stage2.json"))); L[nm] = a
P = np.full((3, n, 4, 3), -1, int); have = np.zeros(n, bool)
for qi, q in enumerate(s.qid):
    if all(f"{q}|{r}|{f}" in L[NAMES[0]] for r in range(4) for f in range(3)): have[qi] = True
    for mi, nm in enumerate(NAMES):
        for r in range(4):
            for f in range(3):
                k = f"{q}|{r}|{f}"
                if k in L[nm]: P[mi, qi, r, f] = render(rows.loc[q], r, f)[2][int(np.argmax(L[nm][k]))]
ut, tix = np.unique(s.template.to_numpy(), return_inverse=True); rng = np.random.default_rng(SEED); Wt = np.vstack([np.ones(len(ut)), rng.poisson(1.0, (NB, len(ut))).astype(float)]); W = Wt[:, tix]
def wm(v, m): w = W * m; return (w * v).sum(1) / np.where(w.sum(1) > 0, w.sum(1), np.nan)
def ci(x): ok = ~np.isnan(x[1:]); return {"est": float(x[0]), "lo": float(np.percentile(x[1:][ok], LO)), "hi": float(np.percentile(x[1:][ok], HI)), "n_valid": int(ok.sum())}
# primary (12 presentations, stage-2 items only)
corr = (P == gold[None, :, None, None]); stab = corr.reshape(3, n, 12).mean(-1)
single = have & ((stab >= 10 / 12).sum(0) == 1) & (((stab >= 10 / 12) | (stab <= 4 / 12)).sum(0) == 3)
win = plurality(P); wrong = win != gold[:, None, None]; qrel = wrong.reshape(n, 12).mean(1); nocorr = (~corr.any(0)).reshape(n, 12).mean(1)
out = {"n_items": n, "screen": {k: v for k, v in cand.items() if k != "candidates"}, "n_reliable_singletons": int(single.sum()), "n_subjects_with_singleton": int(len(np.unique(s.template.to_numpy()[single]))), "total_passes": n * 12 + cand["n_scored"] * 24}
if single.sum():
    out["Q_rel_97.5"] = ci(wm(qrel, single)); out["unavailable_part"] = ci(wm(nocorr, single)); out["suppressed_part"] = ci(wm(qrel - nocorr, single))
    out["by_rotation_Q_rel"] = {int(r): ci(wm(wrong[:, r, :].mean(1), single)) for r in range(4)}
gate = out["n_reliable_singletons"] >= 20; q = out.get("Q_rel_97.5", {})
out["verdict"] = "no_verdict_not_enough_singletons" if not gate else ("replicated" if q["lo"] > 0.5 else ("directionally_consistent_not_replicated_under_rule" if q["est"] > 0.5 else "not_replicated"))
# secondary descriptive, stage 1 only (f=0), all items
c0 = corr[:, :, :, 0]; w0 = wrong[:, :, 0]; allitems = np.ones(n, bool)
acc = {nm: float(c0[i].mean()) for i, nm in enumerate(NAMES)}; pl = float((~w0).mean())
err = w0.mean(1); un = (w0 & ~c0.any(0)).mean(1)
out["secondary_f0_all_items"] = {"member_acc": acc, "plurality_acc": pl, "best_single_acc": max(acc.values()), "plurality_error_rate": ci(wm(err, allitems)), "unavailable_share_of_errors": ci(wm(un, allitems) / wm(err, allitems)), "suppressed_share_of_errors": ci(wm(err - un, allitems) / wm(err, allitems))}
(ROOT / "experiments/e58_analysis.json").write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))
