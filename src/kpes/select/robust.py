"""Group-robust selectors.

All variants minimise  max_g U_g(S)  over |S| = k, where x_g(S) counts calibration
questions in group g on which every model in S fails and n_g is the group's size.
Ties on the max are broken by overall joint failure sum_g x_g.

  "empirical" (KPES-2)  U_g = x_g / n_g                  (groups with n_g = 0 ignored)
  "cp"                  U_g = Clopper-Pearson upper bound at level q
                        (= 1 if x_g = n_g; n_g = 0 ignored)
  "tau0"                U_g = Beta_q(x_g + 1/2, n_g - x_g + 1/2) (Jeffreys; n_g = 0 ignored)
  "shrink"              U_g = posterior mean of the shrunk Beta below
  "kpes3"               U_g = posterior mean + max(0, Beta_q(a, b) - mean)
      a = x_g + 1/2 + tau mu_-g,   b = n_g - x_g + 1/2 + tau (1 - mu_-g),
      mu_-g = (sum_{h != g} x_h + 1/2) / (sum_{h != g} n_h + 1)
  For tau > 0, groups absent from calibration (n_g = 0) keep the pooled prior.

Search: greedy build under the same objective, then best-improvement single swaps
(at most `passes` sweeps), started from greedy-under-objective, greedy coverage and
top-k accuracy; the best local optimum is returned.
"""
from __future__ import annotations

import numpy as np
from scipy.special import betaincinv

from kpes.select.baselines import Cal, greedy_coverage, topk_accuracy

MODES = ("empirical", "cp", "tau0", "shrink", "kpes3")


def group_scores(X: np.ndarray, n_g: np.ndarray, mode: str, tau: float = 2.0, q: float = 0.9) -> np.ndarray:
    """U (G, C) from failure counts X (G, C) and group sizes n_g (G,). NaN = group ignored."""
    n = n_g[:, None].astype(float)
    X = X.astype(float)
    obs = n > 0
    if mode == "empirical":
        return np.where(obs, X / np.maximum(n, 1), np.nan)
    if mode == "cp":
        with np.errstate(invalid="ignore", divide="ignore"):
            U = betaincinv(X + 1, np.maximum(n - X, 1e-300), q)
        U = np.where(X >= n, 1.0, U)
        return np.where(obs, U, np.nan)
    if mode == "tau0":
        return np.where(obs, betaincinv(X + 0.5, n - X + 0.5, q), np.nan)
    tot_x, tot_n = X.sum(0, keepdims=True), n.sum()
    mu = (tot_x - X + 0.5) / (tot_n - n + 1)
    a = X + 0.5 + tau * mu
    b = n - X + 0.5 + tau * (1 - mu)
    mean = a / (a + b)
    if mode == "shrink":
        return mean
    if mode == "kpes3":
        return mean + np.maximum(0.0, betaincinv(a, b, q) - mean)
    raise ValueError(mode)


def _key(U: np.ndarray, X: np.ndarray):
    """(primary, secondary) per candidate column."""
    prim = np.nanmax(U, axis=0) if np.isfinite(U).any() else np.zeros(U.shape[1])
    return np.nan_to_num(prim, nan=0.0), X.sum(0)


def _pick(prim, sec, exclude):
    prim = prim.copy()
    prim[list(exclude)] = np.inf
    cand = np.flatnonzero(np.isclose(prim, prim.min(), rtol=0, atol=1e-12))
    return int(cand[np.argmin(sec[cand])])


def _objective(c: Cal, S, mode, **kw):
    X = ((c.H * c.z(S)[:, None]).sum(0))[:, None]
    p, s = _key(group_scores(X, c.n_g, mode, **kw), X)
    return float(p[0]), float(s[0])


def greedy_robust(c: Cal, k: int, mode: str = "empirical", **kw):
    S = []
    while len(S) < k:
        X = c.group_fail_add(S)
        p, s = _key(group_scores(X, c.n_g, mode, **kw), X)
        S.append(_pick(p, s, S))
    return sorted(S)


def local_search(c: Cal, S0, mode: str = "empirical", passes: int = 10, **kw):
    S = list(S0)
    cur = _objective(c, S, mode, **kw)
    for _ in range(passes):
        best = (cur, None, None)
        for pos in range(len(S)):
            rest = S[:pos] + S[pos + 1:]
            X = c.group_fail_add(rest)
            p, s = _key(group_scores(X, c.n_g, mode, **kw), X)
            p[S], s[S] = np.inf, np.inf
            m = int(np.lexsort((s, p))[0])
            if (p[m], s[m]) < best[0] and not (np.isclose(p[m], best[0][0], rtol=0, atol=1e-12) and s[m] >= best[0][1]):
                best = ((float(p[m]), float(s[m])), pos, m)
        if best[1] is None:
            break
        S[best[1]] = best[2]
        cur = best[0]
    return sorted(S), cur


def robust_select(c: Cal, k: int, mode: str = "empirical", **kw):
    starts = [greedy_robust(c, k, mode, **kw), greedy_coverage(c, k), topk_accuracy(c, k)]
    results = [local_search(c, s0, mode, **kw) for s0 in starts]
    return min(results, key=lambda r: r[1])[0]


def kpes2(c: Cal, k: int):
    return robust_select(c, k, "empirical")


def kpes3(c: Cal, k: int, tau: float = 2.0, q: float = 0.9):
    return robust_select(c, k, "kpes3", tau=tau, q=q)


# --- Pooled / regularised variants (round-1 fixes for KPES-2 overfitting small groups) ---

def _regroup(c: Cal, level: str) -> Cal:
    """Same calibration data with groups replaced by coarser disciplines."""
    from kpes.aggregate import discipline_of
    from kpes.protocol import Bench

    b = c.b
    disc = discipline_of(np.array(b.group_names)[b.g])
    names, g = np.unique(disc, return_inverse=True)
    return Cal(Bench(b.E, b.codes, b.gold, g, list(names), b.models, b.invalid))


def kpes2_discipline(c: Cal, k: int):
    """KPES-2 with groups pooled into disciplines (4 on MMLU), i.e. more items per group."""
    return kpes2(_regroup(c, "discipline"), k)


def _blend_objective(c: Cal, C: np.ndarray, S, lam: float) -> float:
    z = c.z(S)
    Rg = (c.H * z[:, None]).sum(0)[c.n_g > 0] / c.n_g[c.n_g > 0]
    S = list(S)
    pc = C[np.ix_(S, S)][np.triu_indices(len(S), 1)].mean() if len(S) > 1 else 0.0
    return float(Rg.max() + lam * pc + 1e-6 * z.mean())


def kpes2_blend(c: Cal, k: int, lam: float, passes: int = 10):
    """Worst-group joint failure + lam * mean pairwise error correlation (the pooled
    statistic that generalised best in E5), minimised by swap local search from the
    pairwise-diverse and KPES-2 solutions."""
    from kpes.select.baselines import pairwise_diverse

    C = np.nan_to_num(np.corrcoef(c.E.T), nan=1.0)
    best_S, best_v = None, np.inf
    for S0 in (pairwise_diverse(c, k), kpes2(c, k)):
        S = list(S0)
        v = _blend_objective(c, C, S, lam)
        for _ in range(passes):
            improved = False
            for pos in range(len(S)):
                for m in range(c.M):
                    if m in S:
                        continue
                    T = S[:pos] + [m] + S[pos + 1:]
                    vt = _blend_objective(c, C, T, lam)
                    if vt < v - 1e-12:
                        S, v, improved = T, vt, True
            if not improved:
                break
        if v < best_v:
            best_S, best_v = sorted(S), v
    return best_S


def kpes2_blend_cv(c: Cal, k: int, grid=(0.0, 0.1, 0.25, 0.5, 1.0), seed: int = 0):
    """Choose lam on a 75/25 split *inside calibration* by validation worst-group
    coverage (ties -> smaller lam), then refit on all calibration questions."""
    from kpes.protocol import grouped_split

    tr, va = grouped_split(c.b, seed + 777, frac=0.75)
    ctr, bva = Cal(c.b.subset(tr)), c.b.subset(va)
    scores = []
    for lam in grid:
        S = kpes2_blend(ctr, k, lam)
        cov = 1 - bva.E[:, S].all(1)
        obs = np.bincount(bva.g, minlength=bva.G) > 0
        pg = np.bincount(bva.g, weights=cov, minlength=bva.G)[obs] / np.bincount(bva.g, minlength=bva.G)[obs]
        scores.append(pg.min())
    lam = grid[int(np.argmax(np.round(scores, 12)))]
    return kpes2_blend(c, k, lam), lam
