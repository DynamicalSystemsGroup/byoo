"""EX-3 (test design 5.2): the work queue, two roles, several cases at once.

``logical.examples.game`` grants ``worker`` and ``reviewer`` different actions (C-K1): each role's listing shows
exactly the live actions of its role at each stage, and the other's actions are refused it. Three cases at three stages run in
one run bound over an emulated world and each moves alone (R-3). The directional rule with its weights refuses a write that raises
the weighted metric.
"""

from __future__ import annotations

import phys_kit as kit
from functional.base import Pos
from functional.examples import game as fx
from logical.examples import game as lg
from support import listings
from support.world import EmulatedWorld

HELD = {"c1": Pos("queued"), "c2": Pos("doing"), "c3": Pos("review")}
DEFECTS = {("c1", "defects"): 1, ("c2", "defects"): 1, ("c3", "defects"): 0}
ROLE_OF_ACTOR = {"ana": "worker", "cy": "reviewer"}  # actors by the role their claim gives


def floor():
    return kit.Run(
        lg.work_queue(), EmulatedWorld(DEFECTS), None, fx.TOKENS, HELD, measures=lg.MEASURES
    )


@kit.covers(
    "part_domain",
    "part_process",
    "part_metric",
    "part_role",
    "c_k1",
    "c_k2",
    "kind_write",
    "emulated_bound",
)
def test_each_role_sees_the_actions_of_its_listing_and_the_other_roles_action_is_refused_it():
    run = floor()
    view = listings.game_listings(run.decl)
    for who, role in ROLE_OF_ACTOR.items():
        shown = {(r.action, r.case) for r in run.rows(who).rows if r.case}
        live = {(a, c) for c, at in HELD.items() if (s := view.of(role, at.stage)) for a in s.live}
        assert shown == live, who  # the listing is the role-at-a-stage table's live actions
    assert {a for a, _ in live_of(run, "ana")} == {"take", "fix", "submit"}
    assert {a for a, _ in live_of(run, "cy")} == {"approve"}
    refused = run.resolve(
        "ana", "approve", "c3"
    )  # a worker is not granted approve, though c3 is at review
    assert kit.refusals(refused)[0][:2] == ("role check", ("not permissible to the role",))
    assert run.position("c3") == Pos("review")
    approved = run.resolve("cy", "approve", "c3")
    assert kit.permissible(approved) and run.position("c3") == Pos("done", status="closed")


def live_of(run, who):
    return {(r.action, r.case) for r in run.rows(who).rows if r.case}


@kit.covers("part_domain", "part_process", "c_k1", "c_k2", "kind_write", "emulated_bound")
def test_three_cases_at_three_stages_move_one_at_a_time_in_one_run():
    run = floor()
    run.resolve("ana", "take", "c1")
    assert {c: p.stage for c, p in run.held.sigma.items()} == {
        "c1": "doing",
        "c2": "doing",
        "c3": "review",
    }
    run.resolve("ana", "fix", "c2", {"defects": 0})
    assert run.world.values() == {
        **DEFECTS,
        ("c2", "defects"): 0,
    }  # the write reached its own case's record
    run.resolve("ana", "submit", "c2")
    run.resolve("cy", "approve", "c3")
    assert {c: p.stage for c, p in run.held.sigma.items()} == {
        "c1": "doing",
        "c2": "review",
        "c3": "done",
    }
    assert run.held.n == 4  # four actions processed; each was one case's alone


@kit.covers("part_metric", "c_k3", "c_k4", "kind_write", "emulated_bound")
def test_the_directional_rule_refuses_a_write_that_raises_the_weighted_metric_and_allows_one_that_lowers_it():
    run = floor()
    before = run.world.snapshot()
    worse = run.resolve(
        "ana", "fix", "c2", {"defects": 5}
    )  # c2 has one: five defects raise the metric
    assert kit.refusals(worse) == (("rule check", ("improvement rule broken",), ("fix",)),)
    nu = lg.LAMBDA
    delta = worse["metric evaluation.estimate"].delta
    assert (
        sum(n * d for n, d in zip(nu, delta, strict=True)) > 0
    )  # the weighted metric the rule read
    assert run.world.snapshot() == before and kit.actuated(worse) is None
    better = run.resolve("ana", "fix", "c2", {"defects": 0})  # none lowers it
    assert (
        sum(n * d for n, d in zip(nu, better["metric evaluation.estimate"].delta, strict=True)) < 0
    )
    assert kit.actuated(better) == "actuated" and run.world.values()[("c2", "defects")] == 0
