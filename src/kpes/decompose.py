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
