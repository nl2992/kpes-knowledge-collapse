import itertools

import numpy as np
import pytest

from kpes.protocol import Bench, evaluate, paired_bootstrap_gap, vote_correct
from kpes.select.baselines import (Cal, exact_coverage, exact_worst_group, greedy_coverage,
                                   pairwise_diverse, topk_accuracy)
from kpes.select.competitors import cmoa_truth_prediction, cvar_groups_greedy, saturate, turkmen_greedy_mi
from kpes.select.robust import group_scores, kpes2, kpes3, robust_select


def make_bench(E, g, gold=None, codes=None):
    E = np.asarray(E, dtype=np.int8)
    n, M = E.shape
    gold = np.zeros(n, dtype=np.int8) if gold is None else np.asarray(gold, dtype=np.int8)
    if codes is None:  # correct -> gold; wrong -> (gold + 1 + m) % 4 unless all wrong models agree
        codes = np.where(E == 0, gold[:, None], (gold[:, None] + 1) % 4).astype(np.int8)
    g = np.asarray(g)
    return Bench(E, codes, gold, g, [f"g{i}" for i in range(g.max() + 1)], [f"m{j}" for j in range(M)])


def specialist_bench():
    """Two groups of 10 questions. m0, m1 are strong generalists that fail the same 4 group-1
    items; m2 is weak overall but covers exactly those 4 items."""
    E = np.zeros((20, 3), dtype=np.int8)
    E[10:14, 0] = E[10:14, 1] = 1          # shared blind spot in group 1
    E[[0, 1, 2], 0] = 1                     # m0 small extra errors
    E[[3, 4], 1] = 1
    E[:10, 2] = 1                           # m2 wrong on all of group 0
    E[14:, 2] = 1                           # and on the rest of group 1
    g = np.array([0] * 10 + [1] * 10)
    return make_bench(E, g)


def test_topk_vs_coverage_on_specialist():
    c = Cal(specialist_bench())
    assert topk_accuracy(c, 2) == [0, 1]
    assert greedy_coverage(c, 2) in ([0, 2], [1, 2])
    assert exact_coverage(c, 2) in ([0, 2], [1, 2])
    for sel in (kpes2, saturate, cvar_groups_greedy):
        assert 2 in sel(c, 2), sel.__name__


def test_exact_coverage_matches_brute_force():
    rng = np.random.default_rng(1)
    E = (rng.random((200, 9)) < 0.4).astype(np.int8)
    c = Cal(make_bench(E, rng.integers(0, 3, 200)))
    for k in (2, 3, 4):
        brute = min(itertools.combinations(range(9), k), key=lambda S: (E[:, S].all(1).sum(), S))
        assert E[:, exact_coverage(c, k)].all(1).sum() == E[:, list(brute)].all(1).sum()


def test_exact_worst_group_and_local_search_agree_with_brute_force():
    rng = np.random.default_rng(2)
    E = (rng.random((150, 8)) < 0.45).astype(np.int8)
    g = rng.integers(0, 4, 150)
    c = Cal(make_bench(E, g))

    def worst(S):
        z = E[:, list(S)].all(1)
        return max(z[g == gi].mean() for gi in range(4))

    for k in (2, 3):
        best = min(worst(S) for S in itertools.combinations(range(8), k))
        assert worst(exact_worst_group(c, k)) == pytest.approx(best)
        assert worst(kpes2(c, k)) == pytest.approx(best)


def test_vote_tie_breaks_to_most_accurate_member():
    E = np.array([[0, 1], [1, 0]])
    b = make_bench(E, [0, 0])
    acc = np.array([0.9, 0.1])
    assert vote_correct(b, [0, 1], acc).tolist() == [1.0, 0.0]


def test_cmoa_adds_model_that_fixes_the_vote():
    # m0 best; m1 is a near-copy of m0; m2, m3 are right where m0 is wrong. Vote of {m0, m2, m3}
    # fixes m0's errors, {m0, m1, x} cannot.
    E = np.zeros((10, 4), dtype=np.int8)
    E[:3, 0] = 1
    E[:4, 1] = 1                            # near-duplicate of m0, slightly worse
    E[5:8, 2] = 1
    E[7:10, 3] = 1
    c = Cal(make_bench(E, np.zeros(10, int)))
    assert sorted(cmoa_truth_prediction(c, 3)) == [0, 2, 3]


def test_turkmen_prefers_complementary_over_duplicate():
    rng = np.random.default_rng(3)
    n = 2000
    gold = rng.integers(0, 4, n)
    E = np.zeros((n, 3), dtype=np.int8)
    E[:, 0] = rng.random(n) < 0.2
    E[:, 1] = E[:, 0]                       # exact duplicate of m0
    E[:, 2] = rng.random(n) < 0.25          # independent, slightly weaker
    codes = np.where(E == 0, gold[:, None], (gold[:, None] + 1 + rng.integers(0, 3, (n, 1))) % 4)
    c = Cal(make_bench(E, np.zeros(n, int), gold, codes))
    S = turkmen_greedy_mi(c, 2)
    assert 2 in S


def test_group_scores_kpes3_properties():
    n_g = np.array([5, 100, 0])
    X = np.array([[0, 0], [10, 10], [0, 0]])
    U = group_scores(X, n_g, "kpes3")
    assert np.all(U[0] > 0)                       # zero observed failures still scores > 0
    assert np.all(np.isfinite(U[2]))              # absent group keeps the pooled prior
    E_ = group_scores(X, n_g, "empirical")
    assert np.isnan(E_[2]).all() and E_[0, 0] == 0
    cp = group_scores(np.array([[0], [5]]), np.array([10, 5]), "cp")
    assert cp[0, 0] == pytest.approx(1 - 0.1 ** (1 / 10)) and cp[1, 0] == 1.0


def test_kpes3_matches_kpes2_with_large_groups_and_differs_with_tiny_ones():
    # Large groups: the bonus is small and order-preserving, so both pick the same set.
    rng = np.random.default_rng(4)
    E = (rng.random((4000, 10)) < rng.uniform(0.2, 0.5, 10)).astype(np.int8)
    c = Cal(make_bench(E, rng.integers(0, 2, 4000)))
    assert kpes3(c, 3) == kpes2(c, 3)
    # Tiny group: m1 has 1/2 failures there (empirical 0.5) and 0/40 elsewhere; m0 has
    # 0/2 there and 18/40 elsewhere. KPES-2 takes m0 (0.45 < 0.5); with tau = 0 the
    # n = 2 posterior keeps m1's tiny-group failure rate uncertain, not settled at 0.5.
    E = np.zeros((42, 2), dtype=np.int8)
    g = np.array([0] * 40 + [1] * 2)
    E[:18, 0] = 1
    E[40, 1] = 1
    c = Cal(make_bench(E, g))
    assert kpes2(c, 1) == [0]
    U = group_scores(np.array([[18, 0], [0, 1]]), np.array([40, 2]), "tau0")
    assert U[1, 1] > U[0, 0]  # tiny-group uncertainty dominates under the upper bound


def test_bootstrap_gap_sign():
    rng = np.random.default_rng(0)
    g = np.repeat(np.arange(5), 40)
    a = (rng.random(200) < 0.9).astype(float)
    b = a.copy()
    b[g == 0] = 0
    r = paired_bootstrap_gap([a], [b], [g], 5, "worst", n_boot=200)
    assert r["gap"] > 0.5 and r["lo"] > 0


def test_evaluate_keys():
    b = specialist_bench()
    r = evaluate(b, [0, 1, 2], np.array([0.8, 0.7, 0.2]))
    assert r["cov_overall"] == 1.0 and r["cov_worst"] == 1.0
    assert set(r) == {f"{m}_{s}" for m in ("cov", "vote") for s in ("overall", "worst", "worst5")}


def test_aggregators_and_decomposition():
    from kpes.aggregate import (AccuracyWeighted, DawidSkene, DependenceAdjusted, GroupCompetence, Plurality,
                                Stacked, correct_of)
    from kpes.decompose import decompose, suppression_recovery

    rng = np.random.default_rng(7)
    n = 3000
    gold = rng.integers(0, 4, n)
    g = rng.integers(0, 3, n)
    # m0 strong; m1, m2 weak duplicates that agree on the same wrong answer
    E = np.zeros((n, 3), dtype=np.int8)
    E[:, 0] = rng.random(n) < 0.15
    E[:, 1] = rng.random(n) < 0.45
    E[:, 2] = E[:, 1]
    wrong = (gold + 1) % 4
    codes = np.where(E == 0, gold[:, None], wrong[:, None]).astype(np.int8)
    b = Bench(E, codes, gold.astype(np.int8), g, ["a", "b", "c"], ["m0", "m1", "m2"])
    S = [0, 1, 2]
    plur = correct_of(b, Plurality().fit(b, S).predict(b))
    d = decompose(b, S, plur)
    assert d["unavailable"] + d["suppressed"] == pytest.approx(1 - d["acc"])
    for agg in (DependenceAdjusted(), Stacked(), DawidSkene()):
        x = correct_of(b, agg.fit(b, S).predict(b))
        assert x.mean() > plur.mean() + 0.1, agg.name  # duplicates no longer outvote m0
        assert suppression_recovery(b, S, x, plur)["recovered"] > 0.5
    for agg in (AccuracyWeighted(), GroupCompetence("group")):
        agg.fit(b, S).predict(b)


def test_bootstrap_overall_gap_equals_mean_difference_with_unequal_groups():
    rng = np.random.default_rng(1)
    g = np.repeat(np.arange(4), [10, 50, 200, 40])
    a = (rng.random(300) < 0.8).astype(float)
    b = (rng.random(300) < 0.5).astype(float)
    r = paired_bootstrap_gap([a], [b], [g], 4, "overall", n_boot=300)
    assert r["gap"] == pytest.approx(a.mean() - b.mean())
    assert r["lo"] < a.mean() - b.mean() < r["hi"]
    rb = paired_bootstrap_gap([a], [b], [g], 4, "worst", n_boot=300, ci="bca")
    assert rb["lo"] <= rb["hi"]


def test_shared_bootstrap_matches_point_and_widens_with_repeats():
    from kpes.protocol import paired_bootstrap_shared
    rng = np.random.default_rng(3)
    g = np.repeat(np.arange(3), [30, 60, 110])
    q = np.arange(200)
    a = (rng.random(200) < 0.7).astype(float); b = (rng.random(200) < 0.6).astype(float)
    one = paired_bootstrap_shared([a], [b], [q], [g], 3, "overall", 500)
    assert one["gap"] == pytest.approx(a.mean() - b.mean())
    rep = paired_bootstrap_shared([a] * 5, [b] * 5, [q] * 5, [g] * 5, 3, "overall", 500)
    naive = paired_bootstrap_gap([a] * 5, [b] * 5, [g] * 5, 3, "overall", 500)
    assert (rep["hi"] - rep["lo"]) > 1.5 * (naive["hi"] - naive["lo"])  # repeats are not independent
