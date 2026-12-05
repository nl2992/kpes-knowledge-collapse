import importlib.util, sys
from pathlib import Path
import numpy as np
import pytest

from kpes.protocol import Bench, grouped_split, group_means, group_means_strict, summarize, covered

ROOT = Path(__file__).resolve().parents[1]


def mk(n_per_group=(10, 7, 1)):
    g = np.concatenate([np.full(c, i) for i, c in enumerate(n_per_group)])
    n = len(g)
    codes = np.zeros((n, 2), dtype=np.int8); gold = np.zeros(n, dtype=np.int8)
    return Bench((codes != gold[:, None]).astype(np.int8), codes, gold, g, [f"g{i}" for i in range(len(n_per_group))], ["a", "b"], 4)


def test_group_means_equal_weight_per_group_not_per_question():
    x = np.array([1., 1., 1., 1., 0.]); g = np.array([0, 0, 0, 0, 1])
    pm = group_means(x, g, 2)
    assert pm.tolist() == [1.0, 0.0] and summarize(x, g, 2)["worst"] == 0.0 and summarize(x, g, 2)["overall"] == pytest.approx(0.8)


def test_strict_group_means_nan_for_empty_group():
    pm = group_means_strict(np.array([1., 0.]), np.array([0, 0]), 3)
    assert pm[0] == 0.5 and np.isnan(pm[1]) and np.isnan(pm[2])


@pytest.mark.parametrize("seed", range(5))
def test_split_is_disjoint_complete_and_stratified(seed):
    b = mk((10, 7, 1))
    cal, test = grouped_split(b, seed)
    assert len(set(cal) & set(test)) == 0 and sorted(np.concatenate([cal, test]).tolist()) == list(range(b.n))
    for gi in range(b.G):          # every non-singleton group appears on both sides in the stated 80/20 proportion
        n = (b.g == gi).sum(); c = (b.g[cal] == gi).sum()
        assert c == int(round(0.8 * n))


def test_selectors_depend_only_on_calibration_rows():
    """Real selection path: fit greedy and top-k on the calibration slice; perturbing test outcomes must not change the fitted choice."""
    from kpes.select.baselines import Cal, greedy_coverage, topk_accuracy
    rng = np.random.default_rng(3)
    n, M = 120, 5
    E = (rng.random((n, M)) < np.array([.2, .3, .4, .5, .6])).astype(np.int8)
    g = np.repeat([0, 1], n // 2); codes = np.zeros((n, M), dtype=np.int8); gold = np.zeros(n, dtype=np.int8)
    b = Bench(E, codes, gold, g, ["g0", "g1"], [f"m{j}" for j in range(M)], 4)
    cal, test = grouped_split(b, 1)
    pick = lambda bb: (topk_accuracy(Cal(bb.subset(cal)), 3), greedy_coverage(Cal(bb.subset(cal)), 3))
    before = pick(b)
    b.E[test] = 1 - b.E[test]                      # flip every test outcome, reversing the test-set ranking of models
    assert pick(b) == before


def test_e14_plurality_tie_break_follows_calibration_rank():
    spec = importlib.util.spec_from_file_location("e14a", ROOT / "experiments" / "e14_analysis.py")
    m = importlib.util.module_from_spec(spec); sys.path.insert(0, str(ROOT / "src")); spec.loader.exec_module(m)
    P = np.zeros((len(m.POOL), 1, 4, 3), dtype=int)
    members = m.POOL[:3]; rank = {i: i for i in range(len(m.POOL))}          # member 0 is best ranked
    P[0], P[1], P[2] = 1, 2, 3                                               # three-way tie -> best-ranked member's option
    assert (m.plurality(P, members, rank) == 1).all()
    P[1], P[2] = 3, 3                                                        # a 2-vote majority beats the best-ranked singleton
    assert (m.plurality(P, members, rank) == 3).all()


@pytest.mark.skipif(not Path.home().joinpath(".cache/huggingface/hub").exists(), reason="no HF cache")
def test_trailing_space_prefix_merges_letter_token():
    """Documents deviation D1: for the cached tokenizers 'Answer: A' is not 'Answer: ' + bare 'A'."""
    from transformers import AutoTokenizer
    try:
        t = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-1.5B-Instruct", local_files_only=True)
    except Exception:
        pytest.skip("tokenizer not cached")
    base = t("Answer: ", add_special_tokens=False).input_ids
    full = t("Answer: A", add_special_tokens=False).input_ids
    bare = t.encode("A", add_special_tokens=False)
    assert full != base + bare and full[:-1] == base[:-1]
