import numpy as np
import pytest

from kpes.aggregate import DawidSkene, check_candidates, all_aggregators
from kpes.protocol import Bench


def bench(codes, gold):
    codes = np.asarray(codes, dtype=np.int8)
    n, M = codes.shape
    gold = np.asarray(gold, dtype=np.int8)
    E = (codes != gold[:, None]).astype(np.int8)
    return Bench(E, codes, gold, np.zeros(n, dtype=int), ["g0"], [f"m{j}" for j in range(M)])  # invalid = 4 (MMLU-style)


def test_check_accepts_member_answers():
    b = bench([[0, 0, 1], [2, 3, 3]], [0, 3])
    check_candidates(b, [0, 1, 2], np.array([0, 3]))


def test_check_rejects_unproposed_answer():
    b = bench([[0, 0, 1], [2, 3, 3]], [0, 3])
    with pytest.raises(AssertionError):
        check_candidates(b, [0, 1, 2], np.array([0, 1]))  # letter 1 given by no member on question 2


def test_check_ignores_questions_without_valid_member_answer():
    b = bench([[4, 4, 4]], [0])  # all unparseable
    check_candidates(b, [0, 1, 2], np.array([0]))


def test_all_aggregators_predict_member_answers():
    rng = np.random.default_rng(0)
    gold = rng.integers(0, 4, 200)
    codes = np.where(rng.random((200, 5)) < 0.55, gold[:, None], rng.integers(0, 4, (200, 5)))
    b = bench(codes, gold)
    cal, test = b.subset(np.arange(100)), b.subset(np.arange(100, 200))
    for agg in all_aggregators():
        check_candidates(test, [0, 1, 2, 3, 4], agg.fit(cal, [0, 1, 2, 3, 4]).predict(test))
