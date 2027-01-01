"""The dock gate played against the contracts as they stand: a source that is a label, and a receipt that is late or lost.

Each test pins what the contract does today. The game is the module's own (``contract_examples.dock_gate``); the sensors and
the emulated world are support's, unchanged, and the lost and the late receipt are the game module's own actuators.
"""

from __future__ import annotations

from dataclasses import fields

import pytest
from functional import base as ex
from functional.base import Act, HeldState, MoveResult, Pos, Read, Refusal, Shock
from functional.evaluate import Evaluator
from logical import binding as bd
from logical.components import BASE
from support.harness import emulated_bind
from support.world import Sensor, resolution_instant

from contract_examples import dock_gate as dg

APPLIED = MoveResult("applied", ("confirmed",))
UNKNOWN = MoveResult("queued")


def ask(action: str, case: str, identity: str | None = None, receipts: tuple = ()) -> dict:
    return {
        "request": {"credential": "tok-guard", "draft": Act(action, case, {}, identity)},
        "disturbance input": {"disturbance": Shock()},
        "receipt input": {"receipts": receipts},
    }


def play(binding, world, *moves, held=None):
    """Resolve each move in turn; give the final state and every resolution's values."""
    ev = Evaluator(binding, **BASE)
    x, seen = {"world": world.snapshot(), "held": held or dg.start()["held"]}, []
    for move in moves:
        x, v = ev.resolve(x, ask(*move))
        seen.append(v)
    return x, seen


def inside(case: str = "b1") -> HeldState:
    """The badge is inside, the other not started."""
    return HeldState({case: Pos("inside"), **{b: None for b in dg.BADGES if b != case}})


# F4: the source is a label, not a proof.


def test_f4_a_sensor_that_names_the_records_as_its_source_is_taken_for_them():
    truth, liar = dg.world(confirmed=False), dg.world(confirmed=True)
    honest = emulated_bind(dg.gate(), [dg.records(truth)], dg.actuator(truth), dg.custodian())
    x, (v,) = play(honest, truth, ("leave", "b1"), held=inside())
    assert isinstance(v["decide.decision"], Refusal)  # the records say no: the guard holds
    assert v["decide.decision"].refusals == (
        ("state check", ("not admissible",), ("confirmed_by_records",)),
    )
    fake = Sensor(
        dg.RECORDS, liar, {"confirmed": "confirmed"}, procedure="emulated read"
    )  # support's Sensor, declaring only its procedure
    spoofed = emulated_bind(dg.gate(), [fake], dg.actuator(truth), dg.custodian())
    x, (v,) = play(spoofed, truth, ("leave", "b1"), held=inside())
    assert v["observation.observation"][("b1", "confirmed")] == Read(
        True, 1, dg.RECORDS, 0, fake.procedure, resolution_instant(0)
    )
    assert isinstance(
        v["decide.decision"], ex.Permissible
    )  # the contract cannot tell it from the records
    assert x["held"].sigma["b1"] == Pos("gone", status="closed")
    assert truth.values()[("b1", "confirmed")] is False  # and the system of record never confirmed
    other = Sensor(
        "badge reader", liar, {"confirmed": "confirmed"}, procedure="emulated read"
    )  # the same lie under its own name
    named = emulated_bind(dg.gate(), [other], dg.actuator(truth), dg.custodian())
    _, (v,) = play(named, truth, ("leave", "b1"), held=inside())
    assert isinstance(v["decide.decision"], Refusal)  # only the name differs, and the name decides


def test_f4_the_binding_does_not_ask_that_a_source_name_one_sensor_and_a_reading_holds_no_proof():
    w = dg.world()
    twin = Sensor(
        dg.RECORDS, w, {"extra": "confirmed"}, procedure="emulated read"
    )  # a second sensor under the records' name
    binding = bd.bind(dg.gate(), [dg.records(w), twin], dg.actuator(w), dg.custodian())
    assert isinstance(binding, bd.Bound)  # nothing refused it
    assert twin.read(("b1", "extra"), 0).source == dg.records(w).read(("b1", "confirmed"), 0).source
    assert [f.name for f in fields(Read)] == [
        "value",
        "token",
        "source",
        "time",
        "procedure",
        "taken_at",
    ]
    assert Read.__dataclass_fields__["source"].type == "str"  # a name, with no field for a proof


# Q2: an actuation whose receipt arrives late or never.


@pytest.mark.parametrize("says", [UNKNOWN, None], ids=["queued", "nothing"])
def test_q2_a_dropped_receipt_leaves_the_badge_outside_and_a_retry_is_a_new_move(says):
    w = dg.world()
    lossy = dg.Lossy(dg.gate(), w, supply=dg.confirms, says=says)
    binding = bd.bind(dg.gate(), [dg.records(w)], lossy, dg.custodian())
    x, (first, retry) = play(binding, w, ("enter", "b1"), ("enter", "b1"))
    assert w.record(("b1", "confirmed")) == (True, 3)  # the write landed, twice
    assert lossy.attempts == [APPLIED, APPLIED]
    assert (
        first["decide.decision"] == retry["decide.decision"]
    )  # the retry is permissible as the first was
    assert x["held"].sigma == {
        "b1": None,
        "b2": None,
    }  # the contract held no entry, so nobody is inside
    assert x["held"].n == 2  # each counted as an action processed
    assert first["reply.result"].move_result == says == retry["reply.result"].move_result
    assert {f.name for f in fields(MoveResult)} == {
        "kind",
        "written",
        "changes",
    }  # a receipt names no retry's identity


@pytest.mark.parametrize("says", [UNKNOWN, None], ids=["queued", "nothing"])
def test_q2_a_retry_with_the_moves_identity_actuates_nothing_and_returns_the_first_moves_state(
    says,
):
    w = dg.world()
    lossy = dg.Lossy(dg.gate(), w, supply=dg.confirms, says=says)
    binding = bd.bind(dg.gate(), [dg.records(w)], lossy, dg.custodian())
    x, (first, retry) = play(binding, w, ("enter", "b1", "m1"), ("enter", "b1", "m1"))
    assert w.record(("b1", "confirmed")) == (True, 2)  # the write counter is one
    assert lossy.attempts == [APPLIED]
    assert first["reply.result"].move_result == says == retry["reply.result"].move_result
    assert x["held"].n == 2 and x["held"].sigma == {"b1": None, "b2": None}


def test_q2_two_badges_with_one_identity_each_resolve_their_own_move():
    w = dg.world()
    lossy = dg.Lossy(dg.gate(), w, supply=dg.confirms, says=UNKNOWN)
    binding = bd.bind(dg.gate(), [dg.records(w)], lossy, dg.custodian())
    _, (one, two) = play(binding, w, ("enter", "b1", "m1"), ("enter", "b2", "m1"))
    assert [w.record((b, "confirmed")) for b in dg.BADGES] == [(True, 2), (True, 2)]
    assert lossy.attempts == [APPLIED, APPLIED]
    assert one["reply.result"].move_result == UNKNOWN == two["reply.result"].move_result


def test_q2_a_repeat_of_an_applied_entry_is_not_decided_again_though_the_badge_is_now_inside():
    w = dg.world()
    binding = bd.bind(dg.gate(), [dg.records(w)], dg.actuator(w), dg.custodian())
    x, (first, again) = play(binding, w, ("enter", "b1", "m1"), ("enter", "b1", "m1"))
    assert x["held"].sigma["b1"] == Pos("inside")  # a second enter is not afforded at inside
    assert isinstance(again["decide.decision"], ex.Permissible)
    assert again["reply.result"].move_result == first["reply.result"].move_result == APPLIED
    assert w.record(("b1", "confirmed")) == (True, 2)
    kinds = [e.kind for e in again["raise events.events"]]
    assert kinds == ["decision"]


def test_q2_a_dropped_receipt_lets_a_second_badge_enter_the_occupied_berth():
    w = dg.world()
    lossy = dg.Lossy(dg.gate(), w, supply=dg.confirms, says=UNKNOWN)
    binding = bd.bind(dg.gate(), [dg.records(w)], lossy, dg.custodian())
    x, (_, second) = play(binding, w, ("enter", "b1"), ("enter", "b2"))
    assert ex.status_of(x["held"]) == {"b1": ex.UNKNOWN, "b2": ex.UNKNOWN}  # no receipt came
    assert isinstance(second["decide.decision"], ex.Permissible)  # berth_free reads no one inside
    assert {w.values()[(b, "confirmed")] for b in dg.BADGES} == {True}  # the records confirmed both
    assert x["held"].sigma == {"b1": None, "b2": None}


def test_q2_a_guard_that_reads_the_status_refuses_the_second_badge_while_the_first_is_unknown():
    w = dg.world()
    lossy = dg.Lossy(dg.gate(True), w, supply=dg.confirms, says=UNKNOWN)
    binding = bd.bind(dg.gate(True), [dg.records(w)], lossy, dg.custodian())
    x, (first, second) = play(binding, w, ("enter", "b1"), ("enter", "b2"))
    assert isinstance(
        first["decide.decision"], ex.Permissible
    )  # no other badge has an unknown status
    assert isinstance(second["decide.decision"], Refusal)
    assert second["decide.decision"].refusals == (
        ("state check", ("not admissible",), ("berth_clear",)),
    )
    assert w.values()[("b2", "confirmed")] is False  # nothing was written for the second badge
    assert ex.status_of(x["held"]) == {"b1": ex.UNKNOWN}


def slow_rig(reads_status: bool = False):
    w, log = dg.world(), dg.Log()
    slow = dg.Slow(dg.gate(reads_status), w, supply=dg.confirms)
    binding = bd.bind(dg.gate(reads_status), [dg.records(w)], slow, dg.custodian(log))
    return (
        w,
        slow,
        log,
        Evaluator(binding, **BASE),
        {"world": w.snapshot(), "held": dg.start()["held"]},
    )


def test_q2_a_late_receipt_applies_the_first_move_before_the_second_badges_checks():
    _, slow, _, ev, x = slow_rig()
    x, v1 = ev.resolve(x, ask("enter", "b1"))
    assert v1["reply.result"].move_result == UNKNOWN and slow.due == [APPLIED]
    assert x["held"].sigma["b1"] is None and ex.status_of(x["held"]) == {"b1": ex.UNKNOWN}
    receipts = slow.deliver()  # the actuator side gives it with the next resolution
    assert slow.arrived == [APPLIED] and slow.due == []
    x, v2 = ev.resolve(x, ask("enter", "b2", receipts=receipts))
    assert v2["observation.positions"]["b1"] == Pos("inside")  # applied before the checks read it
    assert isinstance(v2["decide.decision"], Refusal)
    assert v2["decide.decision"].refusals == (
        ("state check", ("not admissible",), ("berth_free",)),
    )
    assert x["held"].sigma == {"b1": Pos("inside"), "b2": None}
    assert ex.status_of(x["held"]) == {} and x["held"].queue == {}
    x, v3 = ev.resolve(x, ask("leave", "b1"))  # the records confirmed the entry
    assert isinstance(v3["decide.decision"], ex.Permissible)
    assert ex.status_of(x["held"]) == {"b1": ex.UNKNOWN}
    x, _ = ev.resolve(x, ask("leave", "b2", receipts=slow.deliver()))  # the exit's receipt, in turn
    assert x["held"].sigma["b1"] == Pos("gone", status="closed") and x["held"].queue == {}


def test_q2_no_receipt_ever_arrives_and_the_status_stays_unknown_with_one_entry_per_unsettled_move():
    w = dg.world()
    lossy = dg.Lossy(dg.gate(), w, supply=dg.confirms, says=UNKNOWN)
    binding = bd.bind(dg.gate(), [dg.records(w)], lossy, dg.custodian())
    ev = Evaluator(binding, **BASE)
    x, sizes = {"world": w.snapshot(), "held": dg.start()["held"]}, []
    for k in range(40):
        x, _ = ev.resolve(x, ask("enter" if k % 4 == 0 else "leave", "b1"))  # a leave is refused
        sizes.append(sum(len(q) for q in x["held"].queue.values()))
        assert ex.status_of(x["held"]) == {"b1": ex.UNKNOWN}
    assert sizes == [1 + k // 4 for k in range(40)]  # one entry per unsettled move: ten enters
    assert x["held"].sigma["b1"] is None


def test_q2_an_unmatched_receipt_is_in_the_ledger_for_an_unknown_key_and_for_a_settled_move():
    _, slow, log, ev, x = slow_rig()
    x, _ = ev.resolve(x, ask("enter", "b1", "m1"))
    (real,) = slow.deliver()
    assert real.key == "m1"  # a move with an identity is named by it
    stray = ex.Receipt("b1", "m9", "done")
    x, _ = ev.resolve(x, ask("leave", "b2", receipts=(stray,)))  # an unknown key
    assert x["held"].sigma["b1"] is None and ex.status_of(x["held"]) == {"b1": ex.UNKNOWN}
    x, _ = ev.resolve(x, ask("leave", "b2", receipts=(real,)))
    x, _ = ev.resolve(x, ask("leave", "b2", receipts=(real,)))  # again: the move is settled
    assert x["held"].sigma["b1"] == Pos("inside")
    logged = [(z.env.kind, z.payload["receipt"]) for z in log.stores.get("dock log", [])]
    assert logged == [(ex.UNMATCHED, stray), (ex.UNMATCHED, real)]


@pytest.mark.parametrize(
    ("kind", "state", "position"),
    [("done", "applied", Pos("inside")), ("mismatch", "stale", None)],
    ids=["done", "mismatch"],
)
def test_q2_a_repeat_after_a_late_receipt_returns_the_first_moves_state_now(kind, state, position):
    _, slow, _, ev, x = slow_rig()
    x, first = ev.resolve(x, ask("enter", "b1", "m1"))
    (late,) = slow.deliver()
    x, again = ev.resolve(x, ask("enter", "b1", "m1", receipts=(ex.Receipt("b1", late.key, kind),)))
    assert first["reply.result"].move_result == UNKNOWN
    assert again["reply.result"].move_result.kind == state and x["held"].sigma["b1"] == position
    assert slow.due == [] and slow.owed == []  # the repeat actuated nothing
    assert x["held"].spent[("b1", "m1")][1].kind == state and x["held"].queue == {}
