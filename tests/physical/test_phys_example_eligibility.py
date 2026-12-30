"""EX-2 (test design 5.2): an amendment that must change nothing it does not intend.

``logical.examples.eligibility`` carries a rule on ``amend`` (C-K4) and a guard ``within_acceptable_range`` that reads the
last measurement ``y``, so the release's permissible decision reads the measurement index. Bound over an emulated world, the rule refuses an
amendment whose forecast raises the metric, and a release whose measurement has since been replaced actuates as stale.
"""

from __future__ import annotations

import phys_kit as kit
from functional.examples import eligibility as fx
from logical.examples import eligibility as le
from support.world import Actuator, EmulatedWorld

CASE = "p1"
GOOD = {"version": 2, "min_age": 18, "max_income": 36000, "intended": ("a4",)}
BAD = {**GOOD, "min_age": 16}  # lets applicant a1 in, which it does not intend


class Catalogue(EmulatedWorld):
    """The ``changed`` of the systems of record, derived behind every change of its inputs (the game declares it, no action writes it)."""

    def put(self, key, value):
        super().put(key, value)
        case, var = key
        if var != "changed":
            have = self.values()
            now = fx.changed(*(have.get((case, k)) for k in fx.BETA))
            if have.get((case, "changed")) != now:
                super().put((case, "changed"), now)


def desk(rules=None):
    world = Catalogue({(CASE, "cases"): fx.CASES, (CASE, "released"): fx.V1, (CASE, "draft"): None})
    decl = le.eligibility(rules)
    release = lambda p, case, action, params: {"released": p.values()[(case, "draft")]}
    actuator = Actuator(decl, world, supply=release)
    return kit.Run(
        decl,
        world,
        None,
        fx.TOKENS,
        {CASE: None},
        actuator=actuator,
        measures=(fx.unexpected_changes,),
    )


@kit.covers(
    "part_domain",
    "part_process",
    "part_metric",
    "c_k2",
    "c_k3",
    "c_k4",
    "kind_write",
    "emulated_bound",
)
def test_the_rule_on_amend_refuses_a_draft_whose_forecast_raises_the_metric_and_allows_one_that_does_not():
    run = desk()
    before = run.world.snapshot()
    refused = run.resolve("ivy", "amend", CASE, {"draft": BAD})
    assert [(c, k, n) for c, k, n in kit.refusals(refused)] == [
        ("rule check", ("improvement rule broken",), ("amend",))
    ]
    assert refused["metric evaluation.estimate"].delta == (
        1.0,
    )  # the metric, read from the domain, would rise
    assert (
        run.world.snapshot() == before and kit.actuated(refused) is None
    )  # a refused draft writes nothing
    accepted = run.resolve("ivy", "amend", CASE, {"draft": GOOD})
    assert accepted["metric evaluation.estimate"].delta == (
        0.0,
    )  # the change it makes is the one it intends
    assert kit.actuated(accepted) == "actuated" and run.world.values()[(CASE, "draft")] == GOOD
    assert run.world.values()[(CASE, "changed")] == frozenset(
        {"a4"}
    )  # the systems of record derived it behind actuate
    # the metric part's reads are its metrics' own variables: the permissible decision relies on their records
    assert set(accepted["decide.decision"].reads["tokens"]) == {(CASE, v) for v in fx.BETA}


def released_after_measuring(run):
    """To release: amend, submit, review, then a measurement; returns the state in which release is permissible."""
    run.resolve("ivy", "amend", CASE, {"draft": GOOD})
    run.resolve("ivy", "submit", CASE)
    run.resolve("ivy", "review", CASE, {"verdict": "pass"})
    unmeasured = run.resolve("ivy", "release", CASE)
    run.resolve("oto", "a_y")
    return unmeasured


@kit.covers(
    "part_domain",
    "part_process",
    "part_metric",
    "c_k2",
    "c_k3",
    "c_k4",
    "kind_write",
    "emulated_bound",
)
def test_release_reads_the_measurement_and_its_permissible_decision_goes_stale_when_a_later_measurement_replaces_it():
    run = desk()
    unmeasured = released_after_measuring(run)
    # the guard reads y (C-K4's condition read): with no measurement it cannot be determined
    assert kit.refusals(unmeasured) == (
        ("state check", ("cannot be determined",), ("within_acceptable_range",)),
    )
    measured = run.x
    permissible = run.resolve("ivy", "release", CASE)
    assert kit.actuated(permissible) == "actuated" and run.position(CASE).stage == "released"
    index = permissible["decide.decision"].reads[
        "index"
    ]  # the permissible decision names the measurement it relied on
    assert index == {"y": measured["held"].y[1]}
    # the same release, its actuation meeting a state in which the measurement has been taken again
    run.x = measured
    run.world.put((CASE, "released"), fx.V1)  # the world as it stood before the release actuated
    run.resolve("oto", "a_y")
    later = run.x
    run.x = measured
    stale = run.resolve("ivy", "release", CASE, late=later)
    assert kit.permissible(stale) and kit.actuated(stale) == "stale"
    assert run.world.values()[(CASE, "released")] == fx.V1  # a stale actuation writes nothing
