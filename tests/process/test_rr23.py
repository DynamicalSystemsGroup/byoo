"""RR-23 (BI-24), plan mode: an action marked plan-mode-by-default must be declared to support plan mode.

The code names the two declarations `supports_trial` and `trial_default` (the base's words for a trial that
applies nothing), and the reason's message says so. Each test asserts that the reason named is the only one
raised and that it has the three parts, in order, through `rejected_only` of the assembly tests.
"""

import dataclasses

from test_assembly_process import (
    GOOD,
    READERS,
    broken,
    check_process,
    codes,
    rejected_only,
    replace_at,
)

from byoo.process import Action, Effect

A2 = 1  # the index of action a2 in GOOD


def test_rr23_plan_mode_default_without_plan_mode_support():
    """BI-24: action a2 marked plan-mode-by-default and declared not to support plan mode."""
    got = rejected_only("RR-23", broken(actions=replace_at(GOOD.actions, A2, trial_default=True)))
    assert len(got) == 1
    assert "a2" in got[0].found and "action a2" in got[0].where


def test_rr23_every_such_action_is_reported():
    acts = (
        *GOOD.actions,
        Action("a4", Effect.RECORD, writes=("T1",), trial_default=True),
        Action("a5", Effect.RECORD, writes=("T1",), trial_default=True),
    )
    assert codes(broken(actions=acts)) == ["RR-23", "RR-23"]


def test_rr23_support_with_or_without_a_default_is_accepted():
    """The same action with support, marked by default or not, and support alone, is well formed."""
    for supports, default in ((True, True), (True, False), (False, False)):
        acts = replace_at(GOOD.actions, A2, supports_trial=supports, trial_default=default)
        assert check_process(broken(actions=acts), READERS) == ()


def test_rr23_does_not_read_the_default_of_another_action():
    """Support on one action does not stand for another's default (BI-24 names the action)."""
    acts = replace_at(GOOD.actions, 0, supports_trial=True)
    acts = replace_at(acts, A2, trial_default=True)
    assert codes(broken(actions=acts)) == ["RR-23"]
    assert dataclasses.replace(GOOD.actions[0], supports_trial=True).supports_trial
