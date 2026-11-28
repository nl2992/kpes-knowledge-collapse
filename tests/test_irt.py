import numpy as np

from kpes.dependence import collective_failure, pairwise_maxent_failure
from kpes.irt import fit_abilities, fit_irt, irt_collective_failure, irt_error_probs


def test_irt_recovers_joint_failure_on_synthetic_1pl_data():
    rng = np.random.default_rng(0)
    n, M = 4000, 72  # ~63 training models, as in the 5-fold cross-fit on HELM
    b = rng.normal(0, 1.5, n)
    th = rng.normal(0, 1, M)
    P = 1 / (1 + np.exp(-(th[None, :] + b[:, None])))
    A = (rng.random((n, M)) < P).astype(float)
    E = 1 - A
    tr, te = np.arange(64), np.arange(64, 72)
    alpha, c, _ = fit_irt(A[:, tr], d=1)
    Q = np.zeros_like(E)
    Q[:, te] = irt_error_probs(alpha, c, fit_abilities(A[:, te], alpha, c))
    S = tuple(te[:5])
    r_emp, r_irt = collective_failure(E, S), irt_collective_failure(Q, S)
    assert abs(r_irt / r_emp - 1) < 0.08, (r_emp, r_irt)
    # The pattern seen on MMLU: under a latent-difficulty model, pairwise max-ent over-predicts.
    assert pairwise_maxent_failure(E, S, iters=500, tol=1e-9) > r_emp
