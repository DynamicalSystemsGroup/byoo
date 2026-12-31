"""A move's identity (C-B5.26, C-B1.2): resolved once per case, spent by an admitted decision, no way round a token.

Expected values come from the contract's text, never from the code under test.
"""

from functional.base import BASE, Act, HeldState, MoveResult, Refusal, Shock
from functional.evaluate import Evaluator
from functional.examples.minimal import Desk

X0 = {"world": {}, "held": HeldState({"c1": None, "c2": None})}


def move(who, case, text, identity=None, shock=None):
    return {
        "request": {
            "credential": f"tok-{who}",
            "draft": Act("write", case, {"text": text}, identity),
        },
        "disturbance input": {"disturbance": shock or Shock()},
    }


def play(*asks, x=X0):
    ev, seen = Evaluator(Desk().binding(), **BASE), []
    for a in asks:
        x, v = ev.resolve(x, a)
        seen.append(v["reply.result"])
    return x, seen


def test_a_repeat_with_the_identity_actuates_nothing_and_returns_the_first_moves_state():
    x, (first, repeat) = play(move("ana", "c1", "x", "m1"), move("ana", "c1", "y", "m1"))
    assert x["world"] == {("c1", "text"): ("x", 1)}  # one write: the second value never lands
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
