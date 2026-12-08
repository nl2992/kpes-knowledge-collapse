import numpy as np
from kpes.protocol import Bench
from kpes.retention import FamilyBalanced, SpecialistStacker, GatedOverride, family_of
from kpes.aggregate import check_candidates, correct_of


def toy(n=400, seed=0):
    rng = np.random.default_rng(seed)
    gold = rng.integers(0, 4, n); g = rng.integers(0, 2, n)
    acc = np.array([0.8, 0.6, 0.6, 0.5])
    codes = np.where(rng.random((n, 4)) < acc, gold[:, None], rng.integers(0, 4, (n, 4))).astype(np.int8)
    return Bench(E=(codes != gold[:, None]).astype(np.int8), codes=codes, gold=gold.astype(np.int8), g=g, group_names=["a", "b"],
                 models=["qwen-a", "qwen-b", "gpt-x", "gemini-y"], invalid=-1)


def test_family_balanced_weights():
    b = toy(); a = FamilyBalanced().fit(b, [0, 1, 2])
    assert np.allclose(a.w, [0.5, 0.5, 1.0]) and family_of("deepseek-r1-0528") == "deepseek"


def test_stacker_and_gate_return_member_answers():
    b = toy(); S = [0, 1, 2, 3]
    for A in (SpecialistStacker, GatedOverride):
        a = A().fit(b, S); p = a.predict(b); check_candidates(b, S, p)
        assert correct_of(b, p, S, a.acc).mean() > 0.6


def test_gate_never_negative_threshold():
    b = toy(); a = GatedOverride().fit(b, [0, 1, 2, 3]); assert a.tau >= 0
