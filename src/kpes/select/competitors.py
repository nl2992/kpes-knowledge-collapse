"""E4 competitors, reimplemented on cached calibration labels.

- turkmen_greedy_mi: Turkmen, Buyukates & Bastopcu (arXiv 2602.08003), Eq. 13:
      score(j | S) = I(Y; X_j) - I(X_j; X_S) + I(E_j; E_S)
  plug-in (frequency-count) MI, X_S / E_S joint over the set, S starts empty.
  Deviations: native 4-way MMLU answers instead of their binarised queries; the joint
  X_S uses observed answer tuples (no Laplace smoothing over 4^|S| cells, which would
  swamp 11k items); the final ensemble is evaluated with the same plurality vote as
  every other method, not their MAP decoder.
- cmoa_truth_prediction: Complementary-MoA (arXiv 2605.24048) truth-prediction greedy:
  add the model that most increases calibration accuracy of the ensemble's predictor
  (plurality vote here). Starts from the most accurate model.
- saturate: Krause et al. (2008) SATURATE for max-min group coverage, budget k exactly
  (alpha = 1, the usual practical variant), binary search over the target level.
- cvar_groups_greedy: greedily maximise the mean coverage of the worst ceil(alpha * G) groups.
"""
from __future__ import annotations

import math

import numpy as np

from kpes.protocol import vote_correct
from kpes.select.baselines import Cal, _argbest


def _entropy_of_codes(codes: np.ndarray) -> float:
    _, cnt = np.unique(codes, return_counts=True)
    p = cnt / cnt.sum()
    return float(-(p * np.log2(p)).sum())


def _mi(a: np.ndarray, b: np.ndarray) -> float:
    """Plug-in MI between two integer-coded discrete variables (bits), floored at 0."""
    ab = a.astype(np.int64) * (int(b.max()) + 1) + b.astype(np.int64)
    return max(_entropy_of_codes(a) + _entropy_of_codes(b) - _entropy_of_codes(ab), 0.0)


def _tuple_codes(cols: np.ndarray) -> np.ndarray:
    """Integer id per row of a (n, s) code matrix (observed-tuple encoding)."""
    _, inv = np.unique(cols, axis=0, return_inverse=True)
    return inv.ravel()


def turkmen_greedy_mi(c: Cal, k: int):
    b = c.b
    Y = np.where(b.gold >= 0, b.gold, int(b.codes.max()) + 1).astype(np.int64)  # extra symbol = gold unknown
    X = b.codes.astype(np.int64) + 1  # shift so -1 (invalid) becomes a symbol >= 0
    Ebin = b.E.astype(np.int64)
    iy = np.array([_mi(Y, X[:, j]) for j in range(c.M)])
    S = []
    while len(S) < k:
        if S:
            xs, es = _tuple_codes(X[:, S]), _tuple_codes(Ebin[:, S])
            score = np.array([iy[j] - _mi(X[:, j], xs) + _mi(Ebin[:, j], es) for j in range(c.M)])
        else:
            score = iy.copy()
        S.append(_argbest(score, c.acc, S))
    return sorted(S)


def cmoa_truth_prediction(c: Cal, k: int):
    S = [int(c.order[0])]
    while len(S) < k:
        score = np.full(c.M, -np.inf)
        for m in range(c.M):
            if m not in S:
                score[m] = vote_correct(c.b, S + [m], c.acc).mean()
        S.append(_argbest(score, c.acc, S))
    return sorted(S)


def _group_cov_add(c: Cal, S):
    """(G, M) group coverage of S + {m}."""
    return 1.0 - c.group_fail_add(S) / np.maximum(c.n_g, 1)[:, None]


def saturate(c: Cal, k: int, iters: int = 30):
    obs = c.n_g > 0
    lo, hi, best = 0.0, 1.0, None
    for _ in range(iters):
        lvl = (lo + hi) / 2
        S = []
        while len(S) < k:
            F = np.minimum(_group_cov_add(c, S)[obs], lvl).sum(0)
            S.append(_argbest(F, c.acc, S))
        cov = 1.0 - (c.H * c.z(S)[:, None]).sum(0)[obs] / c.n_g[obs]
        if cov.min() >= lvl - 1e-12:
            lo, best = lvl, S
        else:
            hi = lvl
    if best is None:  # level 0 is always feasible; fall back to the last greedy run
        best = S
    return sorted(best)


def cvar_groups_greedy(c: Cal, k: int, alpha: float = 0.1):
    obs = c.n_g > 0
    t = max(1, math.ceil(alpha * obs.sum()))
    S = []
    while len(S) < k:
        F = np.sort(_group_cov_add(c, S)[obs], axis=0)[:t].mean(0)
        S.append(_argbest(F, c.acc, S))
    return sorted(S)
