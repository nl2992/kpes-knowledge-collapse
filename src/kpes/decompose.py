"""Error = unavailability + suppression.

For an ensemble S and an aggregator's correctness vector on the same questions:
  unavailable  every model in S is wrong (no aggregator can recover it)
  suppressed   some model in S is right but the aggregate answer is wrong
so 1 - accuracy = unavailable + suppressed, overall and within every group.
"""
from __future__ import annotations

import numpy as np

from kpes.protocol import Bench, covered, group_means


def decompose(b: Bench, S, correct: np.ndarray) -> dict:
    cov = covered(b, S)
    unavail = 1.0 - cov
    supp = cov * (1.0 - correct)
    G = b.G
    acc_g = group_means(correct, b.g, G)
    obs = np.bincount(b.g, minlength=G) > 0
    worst = int(np.argmin(np.where(obs, acc_g, np.inf)))
    u_g, s_g = group_means(unavail, b.g, G), group_means(supp, b.g, G)
    return {
        "acc": float(correct.mean()), "unavailable": float(unavail.mean()), "suppressed": float(supp.mean()),
        "suppression_share_of_error": float(supp.mean() / max(1e-12, 1 - correct.mean())),
        "worst_group": b.group_names[worst], "worst_acc": float(acc_g[worst]),
        "worst_unavailable": float(u_g[worst]), "worst_suppressed": float(s_g[worst]),
    }


def suppression_recovery(b: Bench, S, correct: np.ndarray, plurality_correct: np.ndarray) -> dict:
    """Of the questions plurality suppresses (covered but wrong), the share this aggregator
    gets right; and of the questions plurality gets right, the share it breaks."""
    cov = covered(b, S)
    supp = (cov == 1) & (plurality_correct == 0)
    ok = plurality_correct == 1
    return {"recovered": float(correct[supp].mean()) if supp.any() else 0.0,
            "broken": float((1 - correct[ok]).mean()) if ok.any() else 0.0,
            "n_suppressed_by_plurality": int(supp.sum())}


def suppression_types(b: Bench, S, plurality_pred: np.ndarray, plurality_correct: np.ndarray) -> dict:
    """Classify plurality-suppressed questions (some member right, plurality wrong):
      outvoted    the winning wrong answer has more votes than ALL correct members together
      fragmented  correct members together match or outnumber the winner, but are split
                  across distinct correct strings, each with fewer votes than the winner
      tie_lost    the best correct string ties the winner and loses the tie-break
    Returns per-question type codes (-1 = not suppressed) and overall shares."""
    S = list(S)
    codes, E = b.codes[:, S], b.E[:, S]
    cov = (E == 0).any(1)
    supp = cov & (plurality_correct == 0)
    t = np.full(b.n, -1)
    for i in np.flatnonzero(supp):
        row, ok = codes[i], E[i] == 0
        valid = row >= 0
        if b.invalid >= 0:
            valid &= row != b.invalid
        w = int((row[valid] == plurality_pred[i]).sum())
        corr_codes = row[ok & valid]
        if len(corr_codes) == 0:  # only unparseable correct answers
            t[i] = 0
            continue
        best_c = max(int((row[valid] == cc).sum()) for cc in set(corr_codes))
        tot_c = int((ok & valid).sum())
        t[i] = 2 if best_c == w else (1 if tot_c >= w else 0)
    n = max(1, supp.sum())
    return {"types": t, "outvoted": float((t == 0).sum() / n), "fragmented": float((t == 1).sum() / n),
            "tie_lost": float((t == 2).sum() / n), "n_suppressed": int(supp.sum())}


FORMAT = {
    **{d: "multiple_choice" for d in ["arcc", "gpqa", "mmlupro", "medqa", "winogrande"]},
    **{d: "label" for d in ["emorynlp", "meld", "bbh", "kandk", "korbench"]},
    **{d: "math" for d in ["aime", "math500", "mathbench", "livemathbench", "finqa"]},
    **{d: "code" for d in ["humaneval", "mbpp", "livecodebench"]},
    **{d: "open_text" for d in ["hle", "simpleqa", "arc-agi"]},
}


def answer_format(b: Bench) -> np.ndarray:
    """Per-group answer format. MMLU subjects are all 4-way multiple choice; LRB datasets
    use the map above (bbh / kandk / korbench are short-label tasks)."""
    if b.invalid == 4:
        return np.array(["multiple_choice"] * b.G)
    from kpes.aggregate import CULTURAL_DISCIPLINE  # CulturalBench regions/countries: 4-way multiple choice
    return np.array([FORMAT.get(str(g), "multiple_choice" if str(g) in CULTURAL_DISCIPLINE else "open_text")
                     for g in b.group_names])
