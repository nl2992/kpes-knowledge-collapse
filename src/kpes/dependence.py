"""Collective-failure statistics for LLM ensembles.

E is an (n, M) binary error matrix: E[i, m] = 1 if model m is wrong on item i.
"""
from __future__ import annotations

import itertools

import numpy as np


def collective_failure(E: np.ndarray, S, weights: np.ndarray | None = None) -> float:
    """R(S) = P(all models in S are wrong), empirical (optionally weighted)."""
    all_wrong = E[:, list(S)].all(axis=1).astype(float)
    if weights is None:
        return float(all_wrong.mean())
    return float(np.average(all_wrong, weights=weights))


def amplification(E: np.ndarray, S) -> float:
    """A(S) = R(S) / prod_m P(E_m = 1). >1 means more joint failure than independence."""
    p = E[:, list(S)].mean(axis=0)
    denom = float(np.prod(p))
    return collective_failure(E, S) / denom if denom > 0 else float("nan")


def _states(k: int) -> np.ndarray:
    return np.array(list(itertools.product([0, 1], repeat=k)), dtype=float)


def pairwise_maxent_failure(E: np.ndarray, S, iters: int = 2000, tol: float = 1e-10,
                            weights: np.ndarray | None = None) -> float:
    """P(all wrong) under the max-entropy distribution matching the empirical
    first and second moments of E[:, S] (a quadratic exponential / Ising model).

    Fitted by iterative proportional fitting over all 2^k states, so keep k <= ~14.
    This is the "what pairwise statistics alone predict" baseline for E1/E3.
    """
    X = E[:, list(S)].astype(float)
    k = X.shape[1]
    st = _states(k)  # (2^k, k)
    # Features: singletons and pairs.
    pairs = list(itertools.combinations(range(k), 2))
    feats = np.concatenate([st] + [st[:, [a]] * st[:, [b]] for a, b in pairs], axis=1)
    data_feats = np.concatenate([X] + [X[:, [a]] * X[:, [b]] for a, b in pairs], axis=1)
    target = np.average(data_feats, axis=0, weights=weights)
    p = np.full(len(st), 1.0 / len(st))
    for _ in range(iters):
        max_delta = 0.0
        for j in range(feats.shape[1]):
            f = feats[:, j]
            cur = float(p @ f)
            t = float(np.clip(target[j], 1e-12, 1 - 1e-12))
            cur = float(np.clip(cur, 1e-12, 1 - 1e-12))
            # Binary-feature IPF update: rescale mass on f=1 and f=0 to hit the target.
            p = np.where(f == 1, p * t / cur, p * (1 - t) / (1 - cur))
            max_delta = max(max_delta, abs(cur - t))
        if max_delta < tol:
            break
    return float(p[-1])  # last state = all ones = all wrong


def pattern_index(E: np.ndarray, S) -> np.ndarray:
    """(n,) index of each item's error pattern over S, in _states(k) order (all-wrong = 2^k - 1)."""
    X = E[:, list(S)].astype(np.int64)
    return X @ (1 << np.arange(X.shape[1])[::-1])


def maxent_allwrong_batch(probs: np.ndarray, k: int, iters: int = 3000, tol: float = 1e-9):
    """Batched pairwise max-ent fit. probs: (B, 2^k) empirical pattern distributions.
    Returns (P(all wrong) (B,), final max moment residual (B,), sweeps used)."""
    st = _states(k)
    pairs = list(itertools.combinations(range(k), 2))
    feats = np.concatenate([st] + [st[:, [a]] * st[:, [b]] for a, b in pairs], axis=1)
    target = np.clip(probs @ feats, 1e-12, 1 - 1e-12)  # (B, F)
    p = np.full(probs.shape, 1.0 / probs.shape[1])
    for sweep in range(1, iters + 1):
        for j in range(feats.shape[1]):
            f = feats[:, j]
            cur = np.clip(p @ f, 1e-12, 1 - 1e-12)
            t = target[:, j]
            lo = (1 - t) / (1 - cur)
            p *= lo[:, None] + np.outer(t / cur - lo, f)
        if sweep % 10 == 0 or sweep == iters:
            resid = np.abs(p @ feats - target).max(1)
            if resid.max() < tol:
                break
    resid = np.abs(p @ feats - target).max(1)
    return p[:, -1], resid, sweep


def excess_over_pairwise(E: np.ndarray, S) -> float:
    """Empirical R(S) minus the pairwise-max-ent prediction (positive = higher-order risk)."""
    return collective_failure(E, S) - pairwise_maxent_failure(E, S)
