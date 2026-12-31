"""A move's identity (C-B5.26, C-B1.2): resolved once per case, spent by an admitted decision, no way round a token.

Expected values come from the contract's text, never from the code under test.
"""

from dataclasses import replace

import pytest
from functional.base import (
    BASE,
    Act,
    HeldState,
    MoveResult,
    Permissible,
    Refusal,
    Shock,
    decide,
    reply,
)
from functional.evaluate import Evaluator, run
from functional.examples.minimal import Desk
from functional.model import Binding, WrongTierError

X0 = {"world": {}, "held": HeldState({"c1": None, "c2": None})}


def move(who, case, text, identity=None, shock=None, **params):
    return {
        "request": {
            "credential": f"tok-{who}",
            "draft": Act("write", case, {"text": text, **params}, identity),
        },
        "disturbance input": {"disturbance": shock or Shock()},
        "receipt input": {"receipts": ()},
    }


def play(*asks, x=X0):
    ev, seen = Evaluator(Desk().binding(), **BASE), []
    for a in asks:
        x, v = ev.resolve(x, a)
        seen.append(v["reply.result"])
    return x, seen


def test_a_repeat_with_the_identity_actuates_nothing_and_returns_the_first_moves_state():
    x, (first, repeat) = play(move("ana", "c1", "x", "m1"), move("ana", "c1", "y", "m1"))
    assert x["world"] == {("c1", "text"): ("x", 1)}  # one write: the second value is never applied
    assert first.move_result == MoveResult("applied", ("text",)) == repeat.move_result
    assert x["held"].n == 2


def test_a_repeat_with_none_is_a_new_move_and_writes_again():
    x, (_, again) = play(move("ana", "c1", "x"), move("ana", "c1", "y"))
    assert x["world"] == {("c1", "text"): ("y", 2)}
    assert again.move_state == "applied"


def test_a_refused_decision_spends_no_identity_and_a_later_call_is_decided_afresh():
    x, (refused, later) = play(move("zed", "c1", "x", "m1"), move("ana", "c1", "x", "m1"))
    assert isinstance(refused.decision, Refusal) and refused.move_result is None
    assert later.move_state == "applied" and x["world"] == {("c1", "text"): ("x", 1)}


def test_two_cases_use_one_identity_independently():
    x, (one, two) = play(move("ana", "c1", "x", "m1"), move("ana", "c2", "y", "m1"))
    assert one.move_state == two.move_state == "applied"
    assert x["world"] == {("c1", "text"): ("x", 1), ("c2", "text"): ("y", 1)}


def test_an_identity_with_an_old_token_is_a_mismatch_all_the_same():
    outside = Shock({("c1", "text"): "Made outside"})
    x, (first,) = play(move("ana", "c1", "x", "m1", outside))
    assert first.move_result == MoveResult("stale")
    assert x["world"] == {("c1", "text"): ("Made outside", 1)}  # nothing written over it


def submit_then_repeat():
    """A draft, then a submit with identity m1 that moves c1 to review, where a write is not afforded, then its repeat."""
    ev = Evaluator(Desk().binding(), **BASE)
    x, _ = ev.resolve(X0, move("ana", "c1", "x"))
    x, first = ev.resolve(x, move("ana", "c1", "x", "m1", submit=True))
    after = x
    x, again = ev.resolve(x, move("ana", "c1", "z", "m1"))
    return after, x, first, again


def test_a_repeat_is_not_decided_again_where_the_checks_would_now_refuse_it():
    after, x, first, again = submit_then_repeat()
    assert after["held"].sigma["c1"].stage == "review"  # the first move moved the position
    reply, repeat = first["reply.result"], again["reply.result"]
    assert isinstance(
        repeat.decision, Permissible
    )  # a write at review is not afforded: it is not decided
    assert repeat.decision.move == reply.decision.move and repeat.move_result == reply.move_result
    assert (
        repeat.decision.move.params == reply.decision.move.params == {"text": "x", "submit": True}
    )
    assert x["held"].sigma == after["held"].sigma and x["world"] == after["world"]


def test_a_repeat_raises_one_decision_event_marked_a_repeat_and_no_actuation_event():
    _, _, first, again = submit_then_repeat()
    both = [*first["raise events.events"], *again["raise events.events"]]
    assert [e.kind for e in both].count("actuation") == 1
    events = again["raise events.events"]
    assert [e.kind for e in events] == ["decision"]
    assert events[0].payload["repeat"] is True
    assert events[0].payload["move_result"] == first["reply.result"].move_result


def spent_by_ana():
    ev = Evaluator(Desk().binding(), **BASE)
    x, first = ev.resolve(X0, move("ana", "c1", "x", "m1"))
    return ev, x, first


def test_an_unverified_credential_naming_a_spent_identity_is_refused_at_identification():
    ev, x, _ = spent_by_ana()
    _, v = ev.resolve(x, move("zed", "c1", "y", "m1"))
    reply = v["reply.result"]
    assert isinstance(reply.decision, Refusal) and reply.move_result is None
    assert [r[0] for r in reply.decision.refusals] == ["identify"]
    assert reply.decision.refusals[0][1] == ("credential not verified",)


def test_another_verified_actor_naming_a_spent_identity_is_refused_and_sees_nothing_of_it():
    ev, x, _ = spent_by_ana()
    x2, v = ev.resolve(x, move("ben", "c1", "y", "m1"))
    reply = v["reply.result"]
    assert isinstance(reply.decision, Refusal) and reply.move_result is None
    assert reply.decision.refusals == (
        ("role check", ("not permissible to the role",), ("write",)),
    )
    assert reply.decision.move is None  # not the first move's
    events = v["raise events.events"]
    assert "repeat" not in repr(events) and "actuation" not in [e.kind for e in events]
    assert all("move_result" not in e.payload or e.payload["move_result"] is None for e in events)
    assert "tokens" not in repr(reply) and x2["world"] == x["world"]


def test_a_repeat_whose_authority_gives_no_actor_is_refused_and_not_replayed():
    desk = Desk()
    unwrapped = Binding(
        desk.review.filling(), "desk", {**desk.binding().binds, "identify": desk.identify}
    )
    ev = Evaluator(unwrapped, **BASE)
    x, _ = ev.resolve(X0, move("ana", "c1", "x", "m1"))
    x2, v = ev.resolve(x, move("ana", "c1", "y", "m1"))
    reply = v["reply.result"]
    assert reply.decision == Refusal(
        None, (("role check", ("not permissible to the role",), ("write",)),)
    )
    assert reply.move_result is None and x2["world"] == x["world"]


class Unguarded:
    """An actuator written without any repeat guard: it records each decision it is given and writes every admitted move."""

    def __init__(self):
        self.seen = []

    def actuate(self, i):
        d, world = i["decision"], dict(i["world"])
        self.seen.append(d)
        for key, value in i["disturbance"].change.items():
            world[key] = (value, 0)
        if not isinstance(d, Permissible):
            return {"move_result": None, "world": world}
        world[(d.move.case, "text")] = (d.move.params["text"], len(self.seen))
        return {"move_result": MoveResult("applied", ("text",)), "world": world}


def unguarded_desk():
    desk, rig = Desk(), Unguarded()
    binds = {**desk.binding().binds, "actuate": rig.actuate}
    return Evaluator(Binding(desk.review.filling(), "desk", binds), **BASE), rig


def test_the_base_hands_a_repeat_to_no_actuator_so_an_unguarded_one_writes_nothing_on_a_replay():
    ev, rig = unguarded_desk()
    x, first = ev.resolve(X0, move("ana", "c1", "x", "m1"))
    x2, again = ev.resolve(x, move("ana", "c1", "y", "m1"))
    assert [isinstance(d, Permissible) for d in rig.seen] == [True, False]  # the replay got no move
    assert x2["world"] == x["world"] == {("c1", "text"): ("x", 1)}
    assert again["reply.result"].move_result == first["reply.result"].move_result
    assert again["reply.result"].move_result == MoveResult("applied", ("text",))
    assert again["reply.result"].decision.repeat is True


def test_an_outside_change_arriving_with_a_replay_is_applied_and_the_move_is_not_written_again():
    ev, _ = unguarded_desk()
    x, _ = ev.resolve(X0, move("ana", "c1", "x", "m1"))
    outside = Shock({("c1", "note"): "outside"})
    x2, again = ev.resolve(x, move("ana", "c1", "y", "m1", outside))
    assert x2["world"] == {("c1", "text"): ("x", 1), ("c1", "note"): ("outside", 0)}
    assert again["reply.result"].move_result == MoveResult("applied", ("text",))


def replayed(ev):
    x, first = ev.resolve(X0, move("ana", "c1", "x", "m1"))
    x2, again = ev.resolve(x, move("ana", "c1", "y", "m1"))
    return x, x2, first, again


def check_nothing_written(x, x2, first, again):
    assert x2["world"] == x["world"] == {("c1", "text"): ("x", 1)}
    assert again["reply.result"].move_result == first["reply.result"].move_result


def rig_binding():
    desk, rig = Desk(), Unguarded()
    binds = {**desk.binding().binds, "actuate": rig.actuate}
    return Binding(desk.review.filling(), "desk", binds), rig


BASES = {
    "plain literal": lambda: {"decide": decide, "reply": reply},
    "unpacked": lambda: {**BASE["base"]},
    "dict copy": lambda: dict(BASE["base"]),
    "the base itself": lambda: BASE["base"],
}


@pytest.mark.parametrize("make", BASES.values(), ids=BASES)
def test_the_guard_holds_through_run_whatever_base_the_caller_passes(make):
    binding, rig = rig_binding()
    inputs = [move("ana", "c1", "x", "m1"), move("ana", "c1", "y", "m1")]
    kw = {"constants": BASE["constants"], "conforms": BASE["conforms"]}
    got = run(binding, X0, inputs, base=make(), **kw)
    assert [isinstance(d, Permissible) for d in rig.seen] == [True, False]
    assert got.outputs[1]["reply.result"].move_result == got.outputs[0]["reply.result"].move_result


@pytest.mark.parametrize("make", BASES.values(), ids=BASES)
def test_the_guard_holds_for_an_evaluator_given_any_base_mapping(make):
    binding, rig = rig_binding()
    ev = Evaluator(binding, base=make(), constants=BASE["constants"], conforms=BASE["conforms"])
    check_nothing_written(*replayed(ev))
    assert [isinstance(d, Permissible) for d in rig.seen] == [True, False]


def test_a_games_filling_cannot_give_an_actuator_that_would_escape_the_guard():
    desk, rig = Desk(), Unguarded()
    filling = desk.review.filling()
    # a game cannot fill a bound slot, so no actuator comes that way
    with pytest.raises(WrongTierError):
        replace(filling, fills={**filling.fills, "actuate": rig.actuate})
