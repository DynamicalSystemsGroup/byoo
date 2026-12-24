"""The budgets (`tests/support/budgets.py`): the factor is measured in the run, never below 1, a workload twice as
slow doubles a bound, a factor over `FACTOR_LIMIT` fails every budget, and a memory budget sits under the ceiling.

The calibration is driven here by a stand-in clock and workload (`budgets.CLOCK`, `budgets.reference_workload`), so
that a workload takes a known multiple of `REFERENCE_SECONDS` whatever machine runs this; the factor the session
measured is put aside for each test and given back after it.
"""

from __future__ import annotations

import pytest
from support import budgets


class Stand:
    """A clock and a workload that advances it by `times` the reference time, counting the runs; `then`, when given,
    is the multiple from the second measure on (a load that passed)."""

    def __init__(self, times: float, then: float | None = None):
        self.now, self.times, self.then, self.runs = 0.0, times, then, 0

    def clock(self) -> float:
        return self.now

    def workload(self) -> None:
        self.runs += 1
        late = self.then is not None and self.runs > budgets.RUNS
        self.now += (self.then if late else self.times) * budgets.REFERENCE_SECONDS


@pytest.fixture
def stand(monkeypatch):
    """`make(times)` sets this session's calibration to measure a stand-in `times` slower than the reference."""
    monkeypatch.setattr(budgets, "_measured", [])
    monkeypatch.delenv(budgets.FACTOR_AT_LEAST, raising=False)

    def make(times: float, then: float | None = None) -> Stand:
        s = Stand(times, then)
        monkeypatch.setattr(budgets, "CLOCK", s.clock)
        monkeypatch.setattr(budgets, "reference_workload", s.workload)
        return s

    return make


def test_the_factor_of_this_run_is_at_least_one_and_a_bound_is_never_below_its_base():
    assert 1.0 <= budgets.session_factor() <= budgets.FACTOR_LIMIT
    assert budgets.seconds(1.5) >= 1.5
    assert (
        budgets.factor_of(budgets.REFERENCE_SECONDS / 10) == 1.0
    )  # a fast machine does not tighten


def test_at_the_reference_time_every_bound_is_its_base(stand):
    stand(1.0)
    assert budgets.seconds(0.2) == 0.2 and budgets.seconds(45.0) == 45.0


def test_a_workload_twice_as_slow_doubles_the_bound(stand):
    stand(2.0)
    assert budgets.seconds(0.2) == pytest.approx(0.4) and budgets.seconds(45.0) == pytest.approx(
        90.0
    )


def test_the_factor_is_measured_in_the_run_and_the_variable_can_only_raise_it(stand, monkeypatch):
    s = stand(2.0)
    monkeypatch.setenv(budgets.FACTOR_AT_LEAST, "1")
    assert budgets.session_factor() == pytest.approx(2.0)
    assert s.runs == budgets.RUNS  # measured, best of RUNS
    budgets.session_factor()
    assert s.runs == budgets.RUNS  # once in a session
    monkeypatch.setenv(budgets.FACTOR_AT_LEAST, "3")
    assert budgets.session_factor() == pytest.approx(3.0)


def test_the_fastest_run_is_the_measure():
    times = iter([5.0, 2.0, 3.0])
    s = Stand(0.0)

    def workload():
        s.now += next(times)

    assert budgets.measure(workload, runs=3, clock=s.clock) == 2.0


def test_a_workload_more_than_four_times_slower_fails_every_budget_and_never_loosens_it(stand):
    stand(budgets.FACTOR_LIMIT + 1)
    with pytest.raises(budgets.MachineTooLoaded) as caught:
        budgets.seconds(1.0)
    assert (
        str(caught.value)
        == "machine too loaded to judge: calibration factor 5.00 over FACTOR_LIMIT 4"
    )
    assert issubclass(budgets.MachineTooLoaded, AssertionError)  # a failed test, never a skip


def test_the_variable_past_the_limit_fails_too(stand, monkeypatch):
    stand(1.0)
    monkeypatch.setenv(budgets.FACTOR_AT_LEAST, str(budgets.FACTOR_LIMIT + 1))
    with pytest.raises(budgets.MachineTooLoaded, match="machine too loaded to judge"):
        budgets.seconds(1.0)


def test_a_memory_budget_is_its_base_and_sits_under_the_one_ceiling():
    assert budgets.CHILD_CEILING == 1 << 30
    assert budgets.held_under(budgets.CHILD_CEILING // 4) == budgets.CHILD_CEILING // 4
    assert budgets.held_under(budgets.CHILD_CEILING - 1) == budgets.CHILD_CEILING - 1
    for bad in (0, budgets.CHILD_CEILING, budgets.CHILD_CEILING + 1):
        with pytest.raises(ValueError, match="not below the ceiling"):
            budgets.held_under(bad)


def test_the_reference_workload_is_about_a_tenth_of_a_second():
    assert 0.05 <= budgets.REFERENCE_SECONDS <= 0.2


def test_a_first_measure_over_the_limit_is_measured_again_once_and_the_second_factor_is_used(stand):
    s = stand(budgets.FACTOR_LIMIT + 1, then=2.0)
    assert budgets.seconds(1.0) == pytest.approx(2.0)
    assert s.runs == 2 * budgets.RUNS


def test_two_measures_over_the_limit_fail_and_there_is_no_third(stand):
    s = stand(budgets.FACTOR_LIMIT + 1)
    with pytest.raises(
        budgets.MachineTooLoaded, match="machine too loaded to judge: calibration factor 5.00"
    ):
        budgets.seconds(1.0)
    assert s.runs == 2 * budgets.RUNS


def test_a_missed_budget_says_the_factor_it_was_judged_at(stand):
    stand(2.0)
    with pytest.raises(AssertionError) as missed:
        assert 1.0 < budgets.seconds(0.2)
    assert "calibration factor 2.00" in str(missed.value)
    with pytest.raises(AssertionError) as missed:
        assert 1.0 < 0.3 + budgets.seconds(0.2)  # a bound written as a sum says it too
    assert "calibration factor 2.00" in str(missed.value)
