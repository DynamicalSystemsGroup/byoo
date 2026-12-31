"""The receipt input: a late receipt settles the queued move it names before the next move is checked (C-B5.16, C-B5.27).

Played on the dock gate, whose entry the system of record confirms; the actuator here answers the first actuation as a
queued move with no receipt, and the receipt arrives with a later resolution through the ``receipt input`` block.
"""

from __future__ import annotations

from contract_examples import dock_gate as dg
from functional import base as ex
from functional.base import Act, Pos, Receipt, Refusal, Shock
from functional.byoo import BLOCKS
from functional.evaluate import Evaluator
from logical import binding as bd
from logical.components import BASE
from logical.declarations import Action, Condition, GameDeclaration
from support.world import Actuator


class Once(Actuator):
    """The kit's actuator, but the first actuation's receipt is held back: that move is answered queued."""

    def __init__(self, *args: object, **kw: object) -> None:
        super().__init__(*args, **kw)
        self.calls = []  # shared with bind's copy

    def actuate(self, i):
        out = super().actuate(i)
        if out["move_result"] is not None and not self.calls:
            self.calls.append(i["decision"].move)
            out["move_result"] = ex.MoveResult("queued")
        return out


def quiet(x: ex.Belief) -> bool:
    """No case has an actuation sent and no receipt."""
    return not x.actuation


def quiet_gate() -> GameDeclaration:
    """The dock gate whose entry guard reads the status of every case."""
    enter = Action("enter", at=(None,), wr=frozenset({"confirmed"}), guards=(("MUST", "quiet"),))
    leave = dg.gate().action("leave")
    return GameDeclaration(
        "quiet gate",
        (enter, leave),
        dg.tau,
        dg.SCOPE,
        (Condition("quiet", quiet, frozenset()), *dg.gate().conditions[-1:]),
        ledger=dg.gate().ledger,
    )


def ask(action, case, identity=None, receipts=()):
    return {
        "request": {"credential": "tok-guard", "draft": Act(action, case, {}, identity)},
        "disturbance input": {"disturbance": Shock()},
        "receipt input": {"receipts": receipts},
    }


def rig(decl=None):
    w = dg.world()
    actuator = Once(dg.gate(), w, supply=dg.confirms)
    binding = bd.bind(decl or dg.gate(), [dg.records(w)], actuator, dg.custodian())
    return Evaluator(binding, **BASE), {"world": w.snapshot(), "held": dg.start()["held"]}


def test_the_receipt_input_is_a_bound_block_that_is_not_a_disturbance():
    (block,) = [b for b in BLOCKS if b.name == "receipt input"]
    assert (block.role.value, block.tier.value, block.disturbance) == (
        "BoundaryAction",
        "bound",
        False,
    )


def test_a_queued_move_is_held_with_the_position_the_declared_transition_gives_and_its_key():
    ev, x = rig()
    x, v = ev.resolve(x, ask("enter", "b1"))
    (q,) = x["held"].queue["b1"]
    assert v["reply.result"].move_result == ex.MoveResult("queued")
    assert (q.key, q.move.case, q.after) == (0, "b1", dg.tau("enter", None, {}))
    assert x["held"].sigma["b1"] is None and ex.status_of(x["held"]) == {"b1": ex.UNKNOWN}


def test_a_move_with_an_identity_is_keyed_by_it():
    ev, x = rig()
    x, _ = ev.resolve(x, ask("enter", "b1", "m1"))
    assert [q.key for q in x["held"].queue["b1"]] == ["m1"]


def test_a_done_receipt_gives_exactly_the_position_of_the_declared_transition():
    ev, x = rig()
    x, _ = ev.resolve(x, ask("enter", "b1"))
    x, v = ev.resolve(x, ask("leave", "b2", receipts=(Receipt("b1", 0, "done"),)))
    assert v["observation.positions"]["b1"] == dg.tau("enter", None, {}) == x["held"].sigma["b1"]
    assert x["held"].queue == {} and ex.status_of(x["held"]) == {}


def test_a_receipt_settles_before_the_checks_so_a_guard_reads_the_settled_position():
    ev, x = rig()
    x, _ = ev.resolve(x, ask("enter", "b1"))
    x, v = ev.resolve(x, ask("enter", "b2", receipts=(Receipt("b1", 0, "done"),)))
    assert isinstance(v["decide.decision"], Refusal)
    assert v["decide.decision"].refusals == (("state check", ("not admissible",), ("berth_free",)),)


def test_the_stale_test_reads_the_settled_position_so_the_move_after_the_receipt_is_not_stale():
    ev, x = rig()
    x, _ = ev.resolve(x, ask("enter", "b1"))
    x, v = ev.resolve(x, ask("leave", "b1", receipts=(Receipt("b1", 0, "done"),)))
    assert v["reply.result"].move_result.kind == "applied"
    assert x["held"].sigma["b1"] == Pos("gone", status="closed")


def test_a_deferred_receipt_leaves_the_move_queued_and_the_status_unknown():
    ev, x = rig()
    x, _ = ev.resolve(x, ask("enter", "b1"))
    x, v = ev.resolve(x, ask("enter", "b2", receipts=(Receipt("b1", 0, "declined", "deferred"),)))
    assert ex.status_of(x["held"]) == {"b1": ex.UNKNOWN} and v["decide.decision"].move.case == "b2"
    x, _ = ev.resolve(
        x, ask("leave", "b2", receipts=(Receipt("b1", 0, "declined", "compensated"),))
    )
    assert x["held"].queue.get("b1") is None and x["held"].sigma["b1"] is None


def test_a_guard_reads_the_status_of_every_case_as_it_reads_the_positions():
    ev, x = rig(quiet_gate())
    x, _ = ev.resolve(x, ask("enter", "b1"))
    x, v = ev.resolve(x, ask("enter", "b2"))
    assert v["observation.status"] == {"b1": ex.UNKNOWN}
    assert v["decide.decision"].refusals == (("state check", ("not admissible",), ("quiet",)),)
    x, v = ev.resolve(x, ask("enter", "b2", receipts=(Receipt("b1", 0, "done"),)))
    assert v["observation.status"] == {}
    assert isinstance(v["decide.decision"], ex.Permissible)  # quiet reads the status alone


def test_a_receipt_that_names_no_queued_move_is_raised_as_an_event_and_changes_nothing():
    ev, x = rig()
    x, _ = ev.resolve(x, ask("enter", "b1"))
    stray = Receipt("b1", 9, "done")
    x, v = ev.resolve(x, ask("leave", "b2", receipts=(stray,)))  # the move itself is refused
    (event,) = [e for e in v["raise events.events"] if e.kind == ex.UNMATCHED]
    assert event.payload["receipt"] == stray and event.reported and event.case == "b1"
    assert x["held"].sigma["b1"] is None and ex.status_of(x["held"]) == {"b1": ex.UNKNOWN}
    assert not hasattr(x["held"], "unmatched")  # the held state keeps no list of them
    done = Receipt("b1", 0, "done")
    x, _ = ev.resolve(x, ask("leave", "b2", receipts=(done,)))
    x, v = ev.resolve(x, ask("leave", "b2", receipts=(done,)))  # already settled: nothing to settle
    assert [e.payload["receipt"] for e in v["raise events.events"] if e.kind == ex.UNMATCHED] == [
        done
    ]
    assert x["held"].sigma["b1"] == Pos("inside")


def test_an_unmatched_receipt_is_raised_when_the_draft_is_refused_at_intake():
    ev, x = rig()
    x, _ = ev.resolve(x, ask("enter", "b1"))
    stray = Receipt("b1", 9, "done")
    x, v = ev.resolve(x, ask("bogus", "b2", receipts=(stray,)))
    assert isinstance(v["decide.decision"], Refusal)
    raised = [e.payload["receipt"] for e in v["raise events.events"] if e.kind == ex.UNMATCHED]
    assert raised == [stray]
    assert ex.status_of(x["held"]) == {"b1": ex.UNKNOWN}
