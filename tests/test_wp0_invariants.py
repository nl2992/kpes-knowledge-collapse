import numpy as np
import pytest

from kpes.aggregate import AccuracyWeighted, Plurality, check_candidates
from kpes.protocol import Bench, covered, covered_eligible, group_means_strict, three_stage, vote_correct


def bench(codes, gold, invalid=4):
    codes = np.asarray(codes, dtype=np.int8); gold = np.asarray(gold, dtype=np.int8)
    E = (codes != gold[:, None]).astype(np.int8)
    return Bench(E, codes, gold, np.zeros(len(codes), dtype=int), ["g"], [f"m{j}" for j in range(codes.shape[1])], invalid)


def test_all_invalid_row_abstains():
    b = bench([[4, 4, 4], [0, 4, 1]], [0, 0])
    pred = AccuracyWeighted().fit(b, [0, 1, 2]).predict(b)
    assert pred[0] == -1 and pred[1] in (0, 1)
    check_candidates(b, [0, 1, 2], pred)


def test_abstention_scores_wrong_not_crash():
    b = bench([[4, 4, 4]], [0])
    assert vote_correct(b, [0, 1, 2], np.array([.5, .4, .3])).sum() == 0


def test_eligible_coverage_excludes_unselectable_correct():
    b = bench([[0, 1], [1, 1]], [0, 0])
    b.E[1, 0] = 0   # upstream scorer says correct although the parsed code is the invalid code
    b.codes[1, 0] = 4
    assert covered(b, [0, 1]).tolist() == [1, 1] and covered_eligible(b, [0, 1]).tolist() == [1, 0]


def test_three_stage_sums_to_error():
    b = bench([[0, 1], [1, 1], [2, 3]], [0, 0, 0])
    b.E[1, 0] = 0; b.codes[1, 0] = 4
    acc = vote_correct(b, [0, 1], np.array([.6, .5]))
    d = three_stage(b, [0, 1], acc)
    assert d["unavailable"] + d["parsing_loss"] + d["suppressed"] == pytest.approx(d["error"])


def test_empty_group_is_nan():
    m = group_means_strict(np.array([1., 0.]), np.array([0, 0]), 3)
    assert m[0] == .5 and np.isnan(m[1:]).all()
