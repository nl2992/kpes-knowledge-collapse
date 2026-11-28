import itertools

import numpy as np

from kpes.dependence import amplification, collective_failure, excess_over_pairwise, pairwise_maxent_failure


def _expand(probs, reps=8):
    """Turn a distribution over the 8 states of (E1,E2,E3) into an exact error matrix."""
    states = list(itertools.product([0, 1], repeat=3))
    rows = []
    for s, p in zip(states, probs):
        rows += [s] * int(round(p * reps))
    return np.array(rows)


def test_counterexample_same_pairwise_different_joint_failure():
    E_a = _expand([1 / 8] * 8)  # independent
    E_b = _expand([0, 0.25, 0.25, 0, 0.25, 0, 0, 0.25])  # parity-style dependence
    S = (0, 1, 2)
    for E in (E_a, E_b):
        assert np.allclose(E.mean(0), 0.5)
        assert np.allclose(np.corrcoef(E.T)[np.triu_indices(3, 1)], 0)
    assert collective_failure(E_a, S) == 0.125
    assert collective_failure(E_b, S) == 0.25
    assert np.isclose(amplification(E_b, S), 2.0)
    # Pairwise moments alone predict the independent value for both.
    assert np.isclose(pairwise_maxent_failure(E_b, S), 0.125, atol=1e-6)
    assert np.isclose(excess_over_pairwise(E_b, S), 0.125, atol=1e-6)
    assert np.isclose(excess_over_pairwise(E_a, S), 0.0, atol=1e-6)


def test_batched_maxent_matches_single_fit():
    import numpy as np

    from kpes.dependence import maxent_allwrong_batch, pairwise_maxent_failure, pattern_index

    rng = np.random.default_rng(5)
    z = rng.normal(size=(3000, 1))
    E = (z + rng.normal(size=(3000, 4)) > 0.8).astype(np.int8)
    S = (0, 1, 2, 3)
    probs = np.bincount(pattern_index(E, S), minlength=16)[None] / len(E)
    r, resid, _ = maxent_allwrong_batch(probs, 4)
    assert abs(r[0] - pairwise_maxent_failure(E, S)) < 1e-6 and resid[0] < 1e-8
