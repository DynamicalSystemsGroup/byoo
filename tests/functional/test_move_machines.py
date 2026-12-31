"""The decision and the move as two state machines (C-B5.25): the table, the settling and the refusal's no move.

The expected transitions are written here from the contract's table, never read from the code under test.
"""

import itertools
import subprocess
from pathlib import Path

import pytest
from functional import base
from functional.base import (
    BASE,
    Act,
    HeldState,
    MoveResult,
    Permissible,
    Refusal,
    Reply,
    Shock,
)
from functional.evaluate import Evaluator
from functional.examples.minimal import Desk

REACHED = "reached the decision"
ADMITTED, WARNED, REFUSED = "admitted", "admitted with a warning", "refused"
APPLIED, QUEUED, STALE = "applied", "queued", "stale"
ALLOWS = "every check allows"
DEPARTS = "every check allows, and a SHOULD or SHOULD NOT departed"
REFUSES = "a check refuses"
NOTHING, WRITE = "the move has nothing to write", "the move has a write"
DONE, FAILS, MISMATCH = (
    "the receipt is done",
    "the stale test fails at actuation",
    "the receipt is mismatch",
)
COMPENSATED = "the receipt is declined as compensated"
DEFERRED, STAGED = "the receipt is declined as deferred", "the receipt is declined as staged"
UNREACHABLE, NONE = "the system of record is unreachable", "no receipt arrives"

DECISION_EVENTS = (ALLOWS, DEPARTS, REFUSES)
MOVE_EVENTS = (
    NOTHING,
    WRITE,
    DONE,
    FAILS,
    MISMATCH,
    COMPENSATED,
    DEFERRED,
    STAGED,
    UNREACHABLE,
    NONE,
)
STATES = {
    "Decision": (REACHED, ADMITTED, WARNED, REFUSED),
    "Move": (ADMITTED, WARNED, QUEUED, APPLIED, STALE),
}
EVENTS = {"Decision": DECISION_EVENTS, "Move": MOVE_EVENTS}

EXPECTED = {("Decision", REACHED, ALLOWS): ADMITTED}
EXPECTED |= {("Decision", REACHED, DEPARTS): WARNED, ("Decision", REACHED, REFUSES): REFUSED}
for admitted in (ADMITTED, WARNED):
    EXPECTED[("Move", admitted, NOTHING)] = APPLIED
    EXPECTED[("Move", admitted, WRITE)] = QUEUED
EXPECTED[("Move", QUEUED, DONE)] = APPLIED
for event in (FAILS, MISMATCH, COMPENSATED):
    EXPECTED[("Move", QUEUED, event)] = STALE
for event in (DEFERRED, STAGED, UNREACHABLE, NONE):
    EXPECTED[("Move", QUEUED, event)] = QUEUED
for final, event in itertools.product((APPLIED, STALE), MOVE_EVENTS):
    EXPECTED[("Move", final, event)] = final


@pytest.mark.parametrize("machine", ["Decision", "Move"])
def test_every_state_and_event_pair_finds_exactly_the_tables_transitions(machine):
    found = {
        (machine, s, e): base.next_state(machine, s, e)
        for s, e in itertools.product(STATES[machine], EVENTS[machine])
    }
    found = {k: v for k, v in found.items() if v is not None}
    assert found == {k: v for k, v in EXPECTED.items() if k[0] == machine}
    assert set(base.MOVE_STATES) == {APPLIED, QUEUED, STALE}
    assert set(base.DECISION_STATES) == {ADMITTED, WARNED, REFUSED}


@pytest.mark.parametrize("final", [APPLIED, STALE])
def test_an_applied_or_a_stale_move_meets_every_event_unchanged(final):
    assert {base.next_state("Move", final, e) for e in MOVE_EVENTS} == {final}


def test_stale_is_reached_only_from_queued():
    to_stale = {k[1] for k, v in EXPECTED.items() if v == STALE and k[1] != STALE}
    assert to_stale == {QUEUED}
    assert {s for (m, s, e) in EXPECTED if m == "Move" and base.next_state(m, s, e) == STALE} == {
        QUEUED,
        STALE,
    }


@pytest.mark.parametrize(
    ("writes", "event", "ends"),
    [
        (False, None, APPLIED),
        (False, FAILS, APPLIED),
        (True, None, QUEUED),
        (True, DONE, APPLIED),
        (True, FAILS, STALE),
        (True, MISMATCH, STALE),
        (True, COMPENSATED, STALE),
        (True, DEFERRED, QUEUED),
        (True, STAGED, QUEUED),
        (True, UNREACHABLE, QUEUED),
        (True, NONE, QUEUED),
    ],
)
def test_a_move_is_settled_in_its_resolution_where_the_receipt_or_the_stale_test_settles_it(
    writes, event, ends
):
    assert base.settled(writes, event) == ends


@pytest.mark.parametrize("kind", ["cannot be determined", "actuated", "no write", ""])
def test_a_move_result_takes_only_a_moves_three_kinds(kind):
    with pytest.raises(ValueError, match="move"):
        MoveResult(kind)
    assert [MoveResult(k).kind for k in (APPLIED, QUEUED, STALE)] == [APPLIED, QUEUED, STALE]


def test_a_refusal_has_no_move_result_in_its_reply():
    refusal = Refusal(Act("write", "c1"), (("role check", ("not permissible",), ("write",)),))
    with pytest.raises(ValueError, match="refus"):
        Reply(refusal, MoveResult(QUEUED))
    assert Reply(refusal, None).move_state is None


def test_a_reply_carries_the_decision_and_where_there_is_a_move_its_state():
    ok = Permissible(Act("write", "c1"), {})
    assert Reply(ok, MoveResult(QUEUED)).move_state == QUEUED
    assert Reply(ok, MoveResult(APPLIED)).move_state == APPLIED
    assert Reply(ok, None).decision_state == ADMITTED
    warned = Permissible(Act("write", "c1"), {}, warnings=(("not met", "g"),))
    assert Reply(warned, None).decision_state == WARNED
    assert Reply(Refusal(None, ()), None).decision_state == REFUSED


X0 = {"world": {}, "held": HeldState({"c1": None, "c2": None})}


def ask(who, action, case, params=None, shock=None):
    return {
        "request": {"credential": f"tok-{who}", "draft": Act(action, case, params or {})},
        "disturbance input": {"disturbance": shock or Shock()},
        "receipt input": {"receipts": ()},
    }


def once(shock=None, who="ana"):
    """The state after one resolution of a write, and its reply."""
    ev = Evaluator(Desk().binding(), **BASE)
    x, values = ev.resolve(X0, ask(who, "write", "c1", {"text": "x"}, shock))
    return x, values["reply.result"]


def test_a_refusal_makes_no_move_no_write_and_leaves_position_and_world_as_they_were():
    x, reply = once(who="zed")
    assert isinstance(reply.decision, Refusal) and reply.move_result is None
    assert x["world"] == X0["world"] and x["held"].sigma == X0["held"].sigma


def test_an_unreachable_actuator_queues_the_move_and_writes_nothing():
    x, reply = once(Shock(disposition="no receipt"))
    assert reply.move_result == MoveResult(QUEUED) and reply.move_state == QUEUED
    assert x["world"] == X0["world"] and x["held"].sigma == X0["held"].sigma


def test_a_mismatch_at_actuation_is_stale_and_a_move_with_a_write_is_applied():
    assert once(Shock({("c1", "text"): "Made outside"}))[1].move_state == STALE
    assert once()[1].move_state == APPLIED


def test_no_move_result_is_built_with_a_retired_kind_in_spec_or_tests():
    root = Path(__file__).resolve().parents[2]
    pattern = r'MoveResult\("(actuated|no write|cannot be determined)"'
    out = subprocess.run(
        ["git", "grep", "-nE", pattern, "--", "spec", "tests"],
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
    )
    assert out.stdout == ""


def test_a_move_whose_only_change_is_the_cases_position_is_queued_or_stale_like_a_write():
    only_position = {"submit": True}  # declares no variable; the case enters drafting
    for shock, ends in (
        (None, APPLIED),
        (Shock(disposition="no receipt"), QUEUED),
        (Shock({("c1", "text"): "Made outside"}), STALE),
    ):
        ev = Evaluator(Desk().binding(), **BASE)
        _, values = ev.resolve(X0, ask("ana", "write", "c1", only_position, shock))
        assert values["reply.result"].move_result == MoveResult(ends)


def test_an_admitted_move_that_ends_stale_gives_no_refusal_event_and_its_decision_carries_the_result():
    ev = Evaluator(Desk().binding(), **BASE)
    shock = Shock({("c1", "text"): "Made outside"})
    _, values = ev.resolve(X0, ask("ana", "write", "c1", {"text": "x"}, shock))
    events = values["raise events.events"]
    assert "refusal" not in [e.kind for e in events]
    decision = next(e for e in events if e.kind == "decision")
    assert decision.payload["move_result"] == MoveResult(STALE)


def test_a_refusal_gives_a_refusal_event_and_its_decision_event_has_no_move_result():
    _, values = Evaluator(Desk().binding(), **BASE).resolve(X0, ask("zed", "write", "c1", {}))
    events = values["raise events.events"]
    assert [e.kind for e in events][:2] == ["decision", "refusal"]
    assert "move_result" not in events[0].payload


def test_next_state_takes_only_the_tables_events():
    with pytest.raises(ValueError, match="event"):
        base.next_state("Move", APPLIED, "an event the table does not name")
    with pytest.raises(ValueError, match="event"):
        base.next_state("Move", QUEUED, "an event the table does not name")
    assert base.next_state("Move", REFUSED, DONE) is None
