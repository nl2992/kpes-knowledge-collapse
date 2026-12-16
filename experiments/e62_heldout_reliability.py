"""E62: held-out re-analysis of the E55 / E58 reliable-singleton result. POST HOC (prompted by external review,
2026-12-15; the reviewer's point estimates were already known). Uses cached logits only; 0 model passes.

E55/E58 picked singletons on all 12 presentations and measured plurality error on the same 12. Here the member is
picked on the four stage-1 presentations (f=0, r=0..3: the frozen screen, one member 4/4 and the other two <=2/4)
and every outcome is measured on the eight stage-2 presentations (f=1,2 x r=0..3). One direction only: stage-2
presentations exist only for screen-passing items, so a reverse split would still inherit the f=0 screen.
The population is therefore screen-passing items, not the 10/12 singletons of E55/E58.

Bootstrap exactly as e55_analysis.py / e58_analysis.py: Poisson weights over all clusters of the full sample,
default_rng(20261206), 2000 draws, percentiles 1.25 / 98.75. Writes experiments/e62_heldout_reliability.json."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import e14_presentations as e14
import e58_common as e58

ROOT = Path(__file__).resolve().parents[1]
NAMES = ["Qwen2.5-3B-Instruct", "Qwen3-1.7B", "SmolLM3-3B"]
CAL = json.load(open(ROOT / "experiments/e12_blend_analysis_test_primary.json"))["rules"]["acc"]
ORDER = sorted(range(3), key=lambda i: (-CAL[NAMES[i]], NAMES[i]))
NB, SEED, LO, HI = 2000, 20261206, 1.25, 98.75


def plurality(P):
    sc = np.zeros(P.shape[1:] + (4,))
    for j, mi in enumerate(ORDER):
        for o in range(4):
            sc[..., o] += (P[mi] == o) * (1.0 + 0.5 ** (j + 1) / 4)
    return sc.argmax(-1)


def run(sample, qid, raw_dir, cand_path, rows, render):
    s = pd.read_csv(sample)
    gold = np.array(["ABCD".index(a) for a in s.answer_idx])
    n = len(s)
    P = np.full((3, n, 4, 3), -1, int)
    for mi, nm in enumerate(NAMES):
        L = json.load(open(raw_dir / nm / "stage1.json"))
        L.update(json.load(open(raw_dir / nm / "stage2.json")))
        for qi, q in enumerate(s[qid]):
            for r in range(4):
                for f in range(3):
                    k = f"{q}|{r}|{f}"
                    if k in L:
                        P[mi, qi, r, f] = render(rows.loc[q], r, f)[2][int(np.argmax(L[k]))]
    corr = P == gold[None, :, None, None]
    c0 = corr[:, :, :, 0].sum(-1)  # (3, n) correct over the 4 stage-1 presentations
    screen = ((c0 == 4).sum(0) == 1) & ((c0 <= 2).sum(0) == 2)
    cand = json.load(open(cand_path))
    assert set(s[qid][screen]) == set(cand["candidates"]), "screen does not reproduce the scored candidates"
    assert (P[:, screen] >= 0).all(), "missing presentations on screened items"
    picked = c0.argmax(0)  # the 4/4 member (unique on screened items)

    held = slice(1, 3)  # f = 1, 2
    wrong = plurality(P)[:, :, held] != gold[:, None, None]
    member_right = corr[:, :, :, held]  # (3, n, 4, 2)
    sel_right = member_right[picked, np.arange(n)]
    none_right = ~member_right.any(0)
    mean = lambda x: x.reshape(n, 8).mean(1)
    q = {
        "plurality_error": mean(wrong),
        "unavailable": mean(none_right),
        "suppressed": mean(wrong & ~none_right),
        "selected_member_wrong": mean(~sel_right),
        "selected_member_acc": mean(sel_right),
        "other_members_acc": (np.stack([mean(member_right[i]) for i in range(3)]).sum(0) - mean(sel_right)) / 2,
    }
    assert np.allclose(q["plurality_error"][screen], (q["unavailable"] + q["suppressed"])[screen])  # unscreened items lack stage-2 data

    ut, tix = np.unique(s.template.to_numpy(), return_inverse=True)
    rng = np.random.default_rng(SEED)
    W = np.vstack([np.ones(len(ut)), rng.poisson(1.0, (NB, len(ut))).astype(float)])[:, tix]

    def ci(v):
        w = W * screen
        x = (w * v).sum(1) / np.where(w.sum(1) > 0, w.sum(1), np.nan)
        b = x[1:][~np.isnan(x[1:])]
        return {"est": float(x[0]), "lo": float(np.percentile(b, LO)), "hi": float(np.percentile(b, HI)), "n_valid": len(b)}

    out = {"n_items": n, "n_screen_items": int(screen.sum()), "n_clusters": int(s.template[screen].nunique())}
    out |= {k: ci(v) for k, v in q.items()}
    out["by_rotation_plurality_error"] = {r: ci(wrong[:, r, :].mean(1)) for r in range(4)}
    out["by_wording_plurality_error"] = {f: ci(wrong[:, :, f - 1].mean(1)) for f in (1, 2)}
    e = out["plurality_error"]
    out["verdict_same_rule"] = ("no_verdict" if screen.sum() < 20 else "replicated" if e["lo"] > 0.5
                                else "directionally_consistent_not_replicated_under_rule" if e["est"] > 0.5 else "not_replicated")
    return out


def crossfit_e14(subdir):
    """Same problem in the original E14 / E14-S H1. Every item there has all 12 presentations, so no screen
    conditioning: pick on the 4 rotations of one wording (member 4/4, other two <=2/4), measure on the other 8,
    and repeat for each of the 3 wordings."""
    s = pd.read_csv(ROOT / "experiments/blend/e14_sample.csv")
    rows = e14.load_rows(s.mcqid)
    gold = np.array(["ABCD".index(a) for a in s.answer_idx])
    n = len(s)
    P = np.zeros((3, n, 4, 3), int)
    for mi, nm in enumerate(NAMES):
        L = json.load(open(ROOT / f"data/raw/blend/{subdir}/{nm}/presentations.json"))
        for qi, q in enumerate(s.mcqid):
            for r in range(4):
                for f in range(3):
                    P[mi, qi, r, f] = e14.render(rows.loc[q], r, f)[2][int(np.argmax(L[f"{q}|{r}|{f}"]))]
    corr = P == gold[None, :, None, None]
    wrong = plurality(P) != gold[:, None, None]
    none_right = ~corr.any(0)
    ut, tix = np.unique(s.template.to_numpy(), return_inverse=True)
    rng = np.random.default_rng(SEED)
    W = np.vstack([np.ones(len(ut)), rng.poisson(1.0, (NB, len(ut))).astype(float)])[:, tix]
    keys = ["plurality_error", "unavailable", "suppressed", "selected_member_acc"]
    num = {k: 0 for k in keys}
    den, folds = 0, {}
    for sf in range(3):
        c = corr[:, :, :, sf].sum(-1)
        sel = ((c == 4).sum(0) == 1) & ((c <= 2).sum(0) == 2)
        held = [f for f in range(3) if f != sf]
        mean = lambda x: x[:, :, held].reshape(n, 8).mean(1)
        v = {"plurality_error": mean(wrong), "unavailable": mean(none_right), "suppressed": mean(wrong & ~none_right),
             "selected_member_acc": mean(corr[c.argmax(0), np.arange(n)])}
        w = W * sel
        d = w.sum(1)
        for k in keys:
            num[k] = num[k] + (w * v[k]).sum(1)
        den = den + d
        folds[sf] = {"n_items": int(sel.sum()), "n_clusters": int(s.template[sel].nunique()),
                     "plurality_error": float((v["plurality_error"] * sel).sum() / sel.sum())}

    def ci(x):
        b = x[1:][~np.isnan(x[1:])]
        return {"est": float(x[0]), "lo": float(np.percentile(b, LO)), "hi": float(np.percentile(b, HI)), "n_valid": len(b)}

    return {"selection_wording_folds": folds, **{k: ci(num[k] / np.where(den > 0, den, np.nan)) for k in keys}}


if __name__ == "__main__":
    s55 = pd.read_csv(ROOT / "experiments/blend/e55_sample.csv")
    s58 = pd.read_csv(e58.SAMPLE)
    out = {
        "note": "post hoc held-out re-analysis; see module docstring",
        "E55_BLEnD": run(ROOT / "experiments/blend/e55_sample.csv", "mcqid", ROOT / "data/raw/blend/e55",
                         ROOT / "experiments/blend/e55_candidates.json", e14.load_rows(s55.mcqid), e14.render),
        "E58_MMLU_Redux": run(e58.SAMPLE, "qid", ROOT / "data/raw/mmlu/e58",
                              ROOT / "experiments/mmlu/e58_candidates.json", e58.load_rows(s58.qid), e58.render),
        "E14S_natural_crossfit": crossfit_e14("e14_natural"),
        "E14_frozen_scoring_crossfit": crossfit_e14("e14"),
    }
    (ROOT / "experiments/e62_heldout_reliability.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
