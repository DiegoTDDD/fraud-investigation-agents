"""The uncertainty numbers reported with every evaluation run."""

import pytest

from fraud_agents.evalstats import mcnemar, wilson


def test_wilson_matches_known_values():
    low, high = wilson(25, 30)
    assert round(low, 3) == 0.664 and round(high, 3) == 0.927
    assert wilson(0, 10)[0] == pytest.approx(0.0, abs=1e-12)
    assert wilson(10, 10)[1] == pytest.approx(1.0, abs=1e-12)


def test_wilson_narrows_as_cases_grow():
    small = wilson(25, 30)
    large = wilson(125, 150)
    assert large[1] - large[0] < small[1] - small[0]


@pytest.mark.parametrize(("k", "n"), [(-1, 5), (6, 5), (0, 0)])
def test_wilson_rejects_impossible_counts(k, n):
    with pytest.raises(ValueError):
        wilson(k, n)


def test_mcnemar_counts_only_disagreements():
    a = [True, True, True, False, True, False]
    b = [True, False, False, False, True, True]
    out = mcnemar(a, b)
    assert out["only_first_right"] == 2 and out["only_second_right"] == 1
    # 3 disagreements, split 2-1: P = 2 * P(X <= 1 | n=3, p=0.5) = 2 * 4/8 = 1
    assert out["p_value"] == 1.0


def test_mcnemar_detects_a_clear_difference():
    a = [True] * 12 + [False] * 3
    b = [False] * 12 + [True] * 0 + [False] * 3
    assert mcnemar(a, b)["p_value"] == round(2 / 2**12, 4)


def test_mcnemar_with_no_disagreement_is_one():
    assert mcnemar([True, False], [True, False])["p_value"] == 1.0


def test_mcnemar_needs_paired_lists():
    with pytest.raises(ValueError):
        mcnemar([True], [True, False])


def test_describe_names_the_exception_inside_a_task_group():
    from fraud_agents.evalstats import describe

    inner = TimeoutError("ollama did not answer in 300 s")
    group = ExceptionGroup("unhandled errors in a TaskGroup", [ExceptionGroup("x", [inner])])
    assert describe(group) == "TimeoutError: ollama did not answer in 300 s"
    assert describe(ValueError("bad")) == "ValueError: bad"
