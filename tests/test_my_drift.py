"""B2: PSI uses both category sets and smooths zero proportions."""

import math

import pytest

from lab.drift import drift_level, psi


def test_identical_distributions_have_zero_psi():
    distribution = {"giao_tre": 0.8, "khac": 0.2, "hang_hong": 0.0}
    assert psi(distribution, distribution) == 0
    assert psi({}, {}) == 0


def test_known_shift_matches_formula_and_is_symmetric():
    expected, actual = {"a": 0.5, "b": 0.5}, {"a": 0.8, "b": 0.2}
    value = 0.3 * math.log(0.8 / 0.5) - 0.3 * math.log(0.2 / 0.5)
    assert psi(expected, actual) == pytest.approx(value)
    assert psi(actual, expected) == pytest.approx(value)
    assert drift_level(psi(expected, actual)) == "drift"


def test_missing_categories_are_smoothed_on_both_sides():
    value = psi({"old": 1.0}, {"new": 1.0}, eps=0.01)
    assert value == pytest.approx(2 * 0.99 * math.log(100))
    assert math.isfinite(value)
    assert psi({"old": 1.0}, {"new": 1.0, "old": 0.0}, eps=0.01) == value


@pytest.mark.parametrize("value,level", [(0.0, "stable"), (0.09999, "stable"),
    (0.1, "watch"), (0.2, "watch"), (0.20001, "drift")])
def test_drift_level_thresholds(value, level):
    assert drift_level(value) == level
