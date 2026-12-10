import numpy as np
from pathlib import Path
NPZ = Path(__file__).resolve().parents[1] / "experiments/e31_pairs.npz"


def test_accounting_identity_on_e31_pairs():
    z = np.load(NPZ, allow_pickle=True); c = {str(n): z["pairs"][:, k] for k, n in enumerate(z["names"])}
    ok0, ok1, ov = c["ok0"], c["ok1"], c["dp"] > 0
    final = np.where(ov, ok1, ok0)
    R = int((ov & (ok1 > ok0)).sum()); D = int((ov & (ok0 > ok1)).sum())
    assert (final.sum() - ok0.sum()) == R - D == 691 - 558
    assert not ((ok0 == 1) & (ok1 == 1)).any()           # both-correct impossible with single gold


def test_value_of_information_nonnegative_jensen():
    rng = np.random.default_rng(0)
    for _ in range(200):
        d = rng.normal(size=50)                          # Delta(x,z) over z for one x
        assert np.maximum(0, d).mean() - max(0, d.mean()) >= -1e-12
