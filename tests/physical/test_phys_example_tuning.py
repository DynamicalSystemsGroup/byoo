"""EX-5 (test design 5.2): the tuning rig, read, write, consider.

``logical.examples.tuning`` has one tuner role holding a read (``inspect``), a write (``adjust``) and an execute
(``consider``). The read writes nothing and moves no case; the execute returns each candidate's expected-metric result
and writes nothing to the domain; the rule on ``adjust`` is inform only, so it refuses nothing on the forecast, where
the same rule declared directional refuses the worse candidate.
"""

from __future__ import annotations

import phys_kit as kit
from functional.base import Act, Pos, Who
from logical.declarations import SIGMA
from logical.examples import tuning as tu
from support.world import EmulatedWorld

CASE = tu.CASE
TOKENS = {"tok-tuner": Who("tuner-1", (tu.ROLE,)), "tok-guest": Who("guest")}
START = {(CASE, "setting"): 2.0}


def rig(gated=False):
    return kit.Run(
        tu.tuning(gated=gated),
        EmulatedWorld(START),
        None,
        TOKENS,
        {CASE: Pos("holding")},
        measures=tu.MEASURES,
    )


def candidates(*settings):
    return tuple(Act("adjust", CASE, {"setting": s}) for s in settings)


@kit.covers(
    "part_domain", "part_process", "part_role", "c_k1", "c_k2", "kind_read", "emulated_bound"
)
def test_a_read_returns_what_is_held_and_writes_nothing_and_moves_no_case():
    run = rig()
    world_state, held = run.world.snapshot(), run.held
    read = run.resolve("tuner", "inspect", CASE)
    assert kit.permissible(read) and kit.actuated(read) == "applied"
    assert read["actuate.move_result"].written == ()
    assert run.world.snapshot() == world_state  # not a record, not a token moved
    assert run.held.sigma == held.sigma and run.held.y is None
    (row,) = [r for r in run.rows("tuner").rows if r.action == "inspect"]
    assert row.rel[SIGMA] == Pos("holding")
    assert row.rel["setting"].value == 2.0  # the listed variables the role sees are what is held
    guest = run.resolve("guest", "inspect", CASE)  # the grant is the tuner's: C-K1
    assert kit.refusals(guest)[0][:2] == ("role check", ("not permissible to the role",))


@kit.covers(
    "part_domain",
    "part_process",
    "part_metric",
    "part_role",
    "c_k1",
    "c_k3",
    "kind_execute",
    "kind_considering",
    "emulated_bound",
)
def test_consider_returns_each_candidates_expected_metric_and_writes_nothing_to_the_domain():
    run = rig()
    world_state, held = run.world.snapshot(), run.held
    asked = candidates(5.0, 9.0)
    considered = run.resolve("tuner", "consider", None, {"candidates": asked})
    assert kit.permissible(considered) and kit.actuated(considered) == "applied"
    assert considered["actuate.move_result"].written == ()
    answers = considered["reply.result"].processed.answers
    assert [answer.act for answer in answers] == list(asked)  # one answer per candidate, in order
    # the metric responds to the written value (C-K3): speed shortfall and wear, as the setting moves from 2
    assert [answer.value.l_hat for answer in answers] == [(5.0, 2.5), (1.0, 8.1)]
    assert answers[0].value.delta == (-3.0, 2.1)
    assert (
        run.world.snapshot() == world_state and run.held.sigma == held.sigma
    )  # nothing written, no case moved
    assert run.held.y is None  # a considered result is not an assessment (I-1)


@kit.covers("part_metric", "c_k3", "c_k4", "kind_write", "kind_considering", "emulated_bound")
def test_the_inform_only_rule_refuses_nothing_on_the_forecast_and_the_directional_form_would():
    worse = 9.0  # forecast: the speed shortfall falls by 7 and the wear rises by 7.7, so nu^T delta is positive
    run = rig()
    considered = run.resolve("tuner", "consider", None, {"candidates": candidates(worse)})
    (answer,) = considered["reply.result"].processed.answers
    assert sum(n * d for n, d in zip(tu.NU, answer.value.delta, strict=True)) > 0
    assert answer.ruling.status == "allowed"  # inform only: the ruling on the forecast is allowed
    actuated = run.resolve("tuner", "adjust", CASE, {"setting": worse})
    assert kit.permissible(actuated) and kit.actuated(actuated) == "applied"
    assert actuated["actuate.move_result"].written
    assert run.world.values()[(CASE, "setting")] == worse
    gated = rig(gated=True)
    refused = gated.resolve("tuner", "adjust", CASE, {"setting": worse})
    assert kit.refusals(refused) == (("rule check", ("improvement rule broken",), ("adjust",)),)
    assert gated.world.values()[(CASE, "setting")] == 2.0
