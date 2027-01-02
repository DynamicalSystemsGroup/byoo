"""A receipt settles the queued move it names, by the move machine (C-B5.15, C-B5.25, C-B5.27)."""

from __future__ import annotations

import pytest
from functional import base as ex
from functional.base import Act, HeldState, Pos, Queued, Receipt

INSIDE = Pos("inside")
MOVE = Act("enter", "c1", {}, None)


def queued(key: object = 3, *, after: Pos | None = INSIDE, y: object = None) -> HeldState:
    return HeldState({"c1": None, "c2": None}, n=4, queue={"c1": (Queued(key, MOVE, after, y),)})


@pytest.mark.parametrize(
    ("receipt", "position", "waits"),
    [
        (Receipt("c1", 3, "done"), INSIDE, False),
        (Receipt("c1", 3, "mismatch"), None, False),
        (Receipt("c1", 3, "declined", "compensated"), None, False),
        (Receipt("c1", 3, "declined", "deferred"), None, True),
        (Receipt("c1", 3, "declined", "staged"), None, True),
    ],
    ids=["done", "mismatch", "compensated", "deferred", "staged"],
)
def test_a_receipt_settles_the_queued_move_as_the_machine_says(receipt, position, waits):
    after, stray = ex.settle(queued(), (receipt,))
    assert after.sigma["c1"] == position
    assert bool(after.queue.get("c1")) is waits and ex.status_of(after) == (
        {"c1": ex.UNKNOWN} if waits else {}
    )
    assert stray == ()


def test_a_done_receipt_gives_the_assessment_its_y_and_leaves_the_other_case_alone():
    after, _ = ex.settle(queued(after=None, y=((1.0,), 3)), (Receipt("c1", 3, "done"),))
    assert after.y == ((1.0,), 3) and after.sigma == {"c1": None, "c2": None}


@pytest.mark.parametrize(
    "receipt",
    [Receipt("c1", 9, "done"), Receipt("c2", 3, "done"), Receipt("c3", 3, "done")],
    ids=["key unknown", "other case", "case not held"],
)
def test_a_receipt_that_names_no_queued_move_changes_nothing_and_is_listed(receipt):
    before = queued()
    after, stray = ex.settle(before, (receipt,))
    assert (after.sigma, after.queue, after.y) == (before.sigma, before.queue, before.y)
    assert stray == (receipt,)


@pytest.mark.parametrize("kind", ["done", "mismatch"])
def test_a_receipt_for_a_move_already_applied_or_stale_changes_nothing_and_is_listed(kind):
    receipt = Receipt("c1", 3, kind)
    once, _ = ex.settle(queued(), (receipt,))
    twice, stray = ex.settle(once, (receipt,))
    assert (twice.sigma, twice.queue) == (once.sigma, once.queue)
    assert stray == (receipt,)


def test_a_receipt_is_matched_to_the_move_by_its_key_among_several():
    held = HeldState(
        {"c1": None}, queue={"c1": (Queued(1, MOVE, Pos("a")), Queued("m2", MOVE, Pos("b")))}
    )
    after, _ = ex.settle(held, (Receipt("c1", "m2", "done"),))
    assert after.sigma["c1"] == Pos("b") and [q.key for q in after.queue["c1"]] == [1]


def test_the_key_is_the_identity_or_the_index_of_the_sending_resolution():
    assert ex.key_of(Act("enter", "c1", {}, "m1"), 7) == "m1"
    assert ex.key_of(Act("enter", "c1", {}, None), 7) == 7


@pytest.mark.parametrize(
    "args", [("c1", 1, "lost"), ("c1", 1, "declined"), ("c1", 1, "done", "deferred")]
)
def test_a_receipt_names_a_kind_and_a_declined_one_what_it_declared(args):
    with pytest.raises(ValueError, match="receipt"):
        Receipt(*args)


def test_settle_leaves_its_input_as_it_was():
    held = queued()
    ex.settle(held, (Receipt("c1", 3, "done"),))
    assert held == queued()


def test_a_done_receipt_for_a_move_with_no_position_leaves_the_position_as_it_was():
    held = HeldState({"c1": Pos("open")}, queue={"c1": (Queued(3, MOVE, None, None),)})
    after, _ = ex.settle(held, (Receipt("c1", 3, "done"),))
    assert after.sigma == {"c1": Pos("open")} and after.queue == {}


@pytest.mark.parametrize(("kind", "state"), [("done", "applied"), ("mismatch", "stale")])
def test_a_receipt_settles_the_state_the_first_move_spent_its_identity_with(kind, state):
    move, first = Act("enter", "c1", {}, "m1"), ex.MoveResult("queued", ("confirmed",))
    spent = {("c1", "m1"): (ex.Permissible(move, {}), first)}
    held = HeldState({"c1": None}, spent=spent, queue={"c1": (Queued("m1", move, INSIDE),)})
    after, _ = ex.settle(held, (Receipt("c1", "m1", kind),))
    assert ex.first_move(after, move) == ex.MoveResult(state, ("confirmed",))
    assert ex.first_move(held, move) == first  # its input as it was
