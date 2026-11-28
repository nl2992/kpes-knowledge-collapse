"""E2 baselines. Every selector takes a calibration `Bench` and a size k and returns a
sorted list of model indices. Ties are broken towards higher calibration accuracy."""
from __future__ import annotations

import itertools

import numpy as np

from kpes.protocol import Bench


class Cal:
    """Calibration-set views shared by all selectors."""

    def __init__(self, b: Bench):
        self.b = b
        self.E = b.E.astype(np.float32)
        self.acc = 1.0 - self.E.mean(0)
        self.H = np.zeros((b.n, b.G), dtype=np.float32)
        self.H[np.arange(b.n), b.g] = 1
        self.n_g = self.H.sum(0)
        self.M = self.E.shape[1]
        self.order = np.argsort(-self.acc, kind="stable")  # best first

    def z(self, S):
        """(n,) indicator that every model in S is wrong (all ones for S = [])."""
        return self.E[:, list(S)].prod(1) if len(S) else np.ones(self.b.n, dtype=np.float32)

    def group_fail_add(self, S):
        """(G, M) joint-failure counts per group for S + {m}, for every candidate m."""
        return (self.H * self.z(S)[:, None]).T @ self.E


def _argbest(score, acc, exclude):
    """argmax of score, ties -> higher accuracy, never in `exclude`."""
    s = np.where(np.isin(np.arange(len(score)), list(exclude)), -np.inf, score)
    best = np.flatnonzero(np.isclose(s, s.max(), rtol=0, atol=1e-12))
    return int(best[np.argmax(acc[best])])


def best_single(c: Cal, k: int = 1):
    return [int(c.order[0])]


def topk_accuracy(c: Cal, k: int):
    return sorted(int(m) for m in c.order[:k])


def random_k(c: Cal, k: int, rng: np.random.Generator):
    return sorted(int(m) for m in rng.choice(c.M, k, replace=False))


def pairwise_diverse(c: Cal, k: int):
    """Start from the most accurate model; add the model with the lowest mean pairwise
    error correlation to the current set."""
    C = np.corrcoef(c.E.T)
    C = np.nan_to_num(C, nan=1.0)
    S = [int(c.order[0])]
    while len(S) < k:
        S.append(_argbest(-C[:, S].mean(1), c.acc, S))
    return sorted(S)


def greedy_coverage(c: Cal, k: int):
    """Greedy max oracle coverage = greedily minimise overall joint failure R(S)."""
    S = []
    while len(S) < k:
        fail = c.z(S) @ c.E  # (M,) joint failures of S + {m}
        S.append(_argbest(-fail, c.acc, S))
    return sorted(S)


_POP = np.array([bin(i).count("1") for i in range(256)], dtype=np.uint16)


def exact_coverage(c: Cal, k: int, pool: int | None = None, chunk: int = 20000):
    """Exact min overall R(S) over all k-subsets of the `pool` most accurate models
    (all models if pool is None). Bit-packed enumeration."""
    cand = np.sort(c.order[:pool]) if pool else np.arange(c.M)
    bits = np.packbits(c.b.E[:, cand].astype(bool), axis=0).T  # (|cand|, nbytes)
    best, best_S = np.inf, None
    combos = itertools.combinations(range(len(cand)), k)
    while True:
        block = np.array(list(itertools.islice(combos, chunk)), dtype=np.int32)
        if len(block) == 0:
            break
        acc_bits = bits[block[:, 0]].copy()
        for j in range(1, k):
            acc_bits &= bits[block[:, j]]
        fails = _POP[acc_bits].sum(1)
        i = int(np.argmin(fails))
        if fails[i] < best:
            best, best_S = fails[i], block[i]
    return sorted(int(cand[j]) for j in best_S)


def exact_worst_group(c: Cal, k: int):
    """Exact min over |S| = k of max_g R_g(S) (ties -> overall R). Only k <= 3."""
    assert k in (2, 3)
    Rg_den = np.maximum(c.n_g, 1)[:, None]
    best_key, best_S = (np.inf, np.inf), None
    if k == 2:
        for a in range(c.M):
            X = c.group_fail_add([a]) / Rg_den  # (G, M)
            X[:, : a + 1] = np.inf
            prim, sec = X.max(0), (c.z([a]) @ c.E)
            for m in np.flatnonzero(prim <= best_key[0] + 1e-12):
                key = (prim[m], sec[m])
                if key < best_key:
                    best_key, best_S = key, [a, int(m)]
        return sorted(best_S)
    for a, b2 in itertools.combinations(range(c.M), 2):
        X = c.group_fail_add([a, b2]) / Rg_den
        X[:, : b2 + 1] = np.inf
        prim = X.max(0)
        cand = np.flatnonzero(prim <= best_key[0] + 1e-12)
        if len(cand):
            sec = c.z([a, b2]) @ c.E[:, cand]
            for m, s in zip(cand, sec):
                key = (prim[m], s)
                if key < best_key:
                    best_key, best_S = key, [a, b2, int(m)]
    return sorted(best_S)
