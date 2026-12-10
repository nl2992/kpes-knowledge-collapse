import numpy as np, pytest
from kpes.verification import candidates, prompts, cache, cost, policy

ROW = {"question": "Q?", "option_a": "x", "option_b": "y", "option_c": "z", "option_d": "w"}


def test_labels():
    p = candidates.Pair("i", 0, 1, 0.1)
    assert candidates.labels(p, 1) == (True, False)
    assert candidates.labels(p, 0) == (False, True)
    assert candidates.labels(p, 2) == (False, False)


def test_prompts_blind_and_counterbalanced():
    t, lab = prompts.v1(ROW, 1); assert "y" in t and lab == (" Yes", " No")
    for t in (prompts.v2(ROW, 0, 1)[0], prompts.v1(ROW, 0)[0]):
        assert "plurality" not in t.lower() and "majority" not in t.lower() and "vote" not in t.lower()
    assert prompts.v3_orders(0, 1) == [(0, 1), (1, 0)]
    assert prompts.v2(ROW, 0, 1)[0] != prompts.v2(ROW, 1, 0)[0]
    assert prompts.v5(ROW)[1] == (" A", " B", " C", " D")


def test_cache_deterministic_and_loud(tmp_path):
    c = cache.VerifierCache(tmp_path / "c.json"); k = c.key("m", "r", "p", [" A"])
    n = []
    f = lambda: n.append(1) or [0.5, 1.0]
    assert c.get_or_compute(k, f) == c.get_or_compute(k, f) and len(n) == 1
    c.save(); assert cache.VerifierCache(tmp_path / "c.json").d == c.d
    with pytest.raises(AssertionError): c.get_or_compute("bad", lambda: [float("nan")])


def test_cost_and_policy():
    L = cost.Ledger(); L.add("v1", 100); L.add("v2", 80, 2)
    assert L.calls == 3 and L.prompt_tokens == 180 and L.relative(3) == 1.0
    rec = np.array([1, 0, 0, 1], bool); des = np.array([0, 1, 1, 0], bool)
    g = policy.net_gain(policy.override_threshold([2, 1, -1, -2], 0.0), rec, des, 10)
    assert g == {"R": 1, "D": 1, "net": 0.0}
