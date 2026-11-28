"""Latent-factor (IRT) models of LLM correctness, used as a baseline for joint failure.

P(correct_im) = sigmoid(theta_m . alpha_i + c_i),  theta_m in R^d (model ability),
alpha_i in R^d (item discrimination), c_i (item easiness). d = 1 is the 2PL model.
Given item and model parameters, errors are conditionally independent, so
    R_IRT(S) = mean_i prod_{m in S} (1 - p_im).

Cross-fitting: item parameters come from *other* models, so a model's own
answers never set the item parameters used to predict it.
"""
from __future__ import annotations

import numpy as np


def _sig(x):
    return 1.0 / (1.0 + np.exp(-x))


def _adam(params, grad_fn, steps, lr):
    m = [np.zeros_like(p) for p in params]
    v = [np.zeros_like(p) for p in params]
    for t in range(1, steps + 1):
        grads = grad_fn(*params)
        for j, (p, g) in enumerate(zip(params, grads)):
            m[j] = 0.9 * m[j] + 0.1 * g
            v[j] = 0.999 * v[j] + 0.001 * g * g
            p -= lr * (m[j] / (1 - 0.9 ** t)) / (np.sqrt(v[j] / (1 - 0.999 ** t)) + 1e-8)
    return params


def fit_irt(A: np.ndarray, d: int = 1, steps: int = 1500, lr: float = 0.05, l2: float = 1e-2, seed: int = 0):
    """Fit on correctness matrix A (n items x M models). Returns (alpha (n,d), c (n,), theta (M,d))."""
    rng = np.random.default_rng(seed)
    n, M = A.shape
    alpha = rng.normal(0, 0.1, (n, d)) + 1.0
    c = np.zeros(n)
    theta = rng.normal(0, 0.1, (M, d))
    nobs = A.size

    def grad(alpha, c, theta):
        P = _sig(alpha @ theta.T + c[:, None])
        R = (P - A) / nobs  # d(mean NLL)/d logit
        return (R @ theta + l2 * (alpha - 1) / n,
                R.sum(1) + l2 * c / n,
                R.T @ alpha + l2 * theta / M)

    alpha, c, theta = _adam([alpha, c, theta], grad, steps, lr)
    return alpha, c, theta


def fit_abilities(A_new: np.ndarray, alpha: np.ndarray, c: np.ndarray, steps: int = 800, lr: float = 0.05, l2: float = 1e-2):
    """Fit abilities for new models (columns of A_new) with item parameters held fixed."""
    M, d = A_new.shape[1], alpha.shape[1]
    theta = np.zeros((M, d))
    n = A_new.shape[0]

    def grad(theta):
        P = _sig(alpha @ theta.T + c[:, None])
        return ((P - A_new).T @ alpha / n + l2 * theta / M,)

    (theta,) = _adam([theta], grad, steps, lr)
    return theta


def irt_error_probs(alpha, c, theta) -> np.ndarray:
    """(n, M) predicted error probabilities."""
    return 1.0 - _sig(alpha @ theta.T + c[:, None])


def irt_collective_failure(Q: np.ndarray, S, weights=None) -> float:
    """R_IRT(S) from an (n, M) matrix of predicted error probabilities."""
    return float(np.average(np.prod(Q[:, list(S)], axis=1), weights=weights))
