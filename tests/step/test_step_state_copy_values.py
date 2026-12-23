"""The step copies the state without asking any value in it to copy itself.

A trial copy is made of the state the port holds (`InMemoryTrialPort.copy`, and the step's own copy of it), and a
landing keeps a copy to undo a failed replacement. They were made by `copy.deepcopy`, which asks every value in the
records to copy itself (`__deepcopy__`, `__reduce_ex__`): a held status, or any value, whose copy raises made the
trial, the landing and `copy()` raise, before the step could refuse a status that is not a text by its kind. The
records are now copied by their kinds, and a value that is not plain data is refused at the port (the kinds the port
holds are pinned in `test_step_state_held_kinds.py`): here each such value, whose copy or reduction raises, is driven
through the port's copy, the step's trial and landing and the records of a scope, and none of its methods runs. The
copy of plain data is the copy it was (pinned below: equal, as independent, with the same kinds, order and shared
parts).
"""

from __future__ import annotations

import collections
import copy
import datetime
import decimal

import pytest
from step_kit import make, req
from step_kit import put as put_request

from byoo.process import Refusal, RefusalKind
from byoo.records.kinds import Refused
from byoo.shown import TEXT_BOUND
from byoo.step import InMemoryTrialPort

CALLS: list[str] = []


class NoDeepcopy:
    def __deepcopy__(self, memo):
        CALLS.append("deepcopy")
        raise RuntimeError("the copy of a value ran")


class NoReduce:
    def __reduce_ex__(self, protocol):
        CALLS.append("reduce_ex")
        raise RuntimeError("the reduction of a value ran")


class NoReduceText(str):
    def __reduce_ex__(self, protocol):
        CALLS.append("reduce_ex")
        raise RuntimeError("the reduction of a value ran")


VALUES = {
    "a copy that raises": NoDeepcopy,
    "a reduction that raises": NoReduce,
    "a text of a kind whose reduction raises": lambda: NoReduceText("open"),
}
PLACES = {
    "a field": lambda v: {"note": v()},
    "a list": lambda v: {"note": [1, v()]},
    "a mapping in a list": lambda v: {"note": [{"deep": {"k": v()}}]},
    "a tuple": lambda v: {"note": (v(),)},
}


@pytest.fixture(autouse=True)
def clean():
    del CALLS[:]
    yield
    del CALLS[:]


def caught(fn, *args):
    try:
        return fn(*args)
    except Exception as err:  # noqa: BLE001 (the test says what was raised)
        return err


def seeded(extra):
    book = {"type": "book", "title": "A title", "colour": "red", **extra}
    return InMemoryTrialPort(stage="", records={"b1": book})


def one_line(text):
    return isinstance(text, str) and len(text) <= TEXT_BOUND and "\n" not in text


@pytest.mark.parametrize("value", VALUES.values(), ids=VALUES)
@pytest.mark.parametrize("place", PLACES.values(), ids=PLACES)
def test_the_port_copies_a_state_that_holds_such_a_value(place, value):
    port = seeded(place(value))
    got = caught(port.copy)
    assert isinstance(got, Refused), repr(got)[:200]
    assert CALLS == []


@pytest.mark.parametrize("value", VALUES.values(), ids=VALUES)
@pytest.mark.parametrize("entry", ("trial", "land"))
@pytest.mark.parametrize("place", PLACES.values(), ids=PLACES)
def test_the_step_answers_over_a_state_that_holds_such_a_value(place, entry, value):
    step, _ = make(port=seeded(place(value)))
    got = caught(
        getattr(step, entry), put_request({"b2": {"type": "book", "title": "T", "colour": "c"}})
    )
    assert isinstance(got, Refusal), repr(got)[:200]
    assert got.kind is RefusalKind.DECLARATION_UNMET
    assert CALLS == []


@pytest.mark.parametrize("value", VALUES.values(), ids=VALUES)
@pytest.mark.parametrize("entry", ("trial", "land"))
def test_the_step_refuses_a_status_that_is_such_a_value_by_its_kind(entry, value):
    step, _ = make(port=seeded({"status": value()}))
    got = caught(getattr(step, entry), req("drop", record="b1"))
    assert isinstance(got, Refusal), repr(got)[:200]
    assert got.kind is RefusalKind.DECLARATION_UNMET
    assert all(one_line(p) for p in (got.found, got.where, got.required))
    assert CALLS == []


@pytest.mark.parametrize("value", VALUES.values(), ids=VALUES)
def test_a_landing_next_to_such_a_value_is_refused_and_leaves_the_state_as_it_was(value):
    port = seeded({"note": value()})
    step, _ = make(port=port)
    held = port.records["b1"]["note"]
    got = caught(step.land, put_request({"b2": {"type": "book", "title": "T", "colour": "c"}}))
    assert isinstance(got, Refusal), repr(got)[:200]
    assert set(port.records) == {"b1"}
    assert port.records["b1"]["note"] is held
    assert CALLS == []


@pytest.mark.parametrize("value", VALUES.values(), ids=VALUES)
def test_the_records_of_a_scope_are_refused_from_a_state_that_holds_such_a_value(value):
    got = caught(seeded({"note": value()}).records_in, {})
    assert isinstance(got, Refused), repr(got)[:200]
    assert CALLS == []


# ---- the copy of plain data is the copy it was


def plain():
    shared = {"x": [1, 2]}
    loop: list = [1]
    loop.append(loop)
    return {
        "a": {
            "type": "book",
            "title": "T",
            "n": [1, 2.5, None, True, "é"],
            "pair": (1, [2, 3]),
            "tags": {"b", "a"},
            "frozen": frozenset({1, 2}),
            "raw": bytearray(b"ab"),
            "bytes": b"ab",
            "day": datetime.date(2026, 12, 23),
            "money": decimal.Decimal("1.50"),
            "ordered": collections.OrderedDict([("z", 1), ("a", 2)]),
            "counts": collections.defaultdict(list, {"k": [1]}),
            "queue": collections.deque([1, [2]], maxlen=5),
            "shared": shared,
            "loop": loop,
        },
        "b": {"type": "book", "shared": shared, "z": 1, "y": 2},
    }


def test_the_copy_of_plain_data_equals_it_and_keeps_the_kinds_and_the_order():
    held = plain()
    got = InMemoryTrialPort("s", held).copy()
    assert got.stage == "s"
    assert list(got.records) == list(held) and list(got.records["b"]) == list(held["b"])
    a, b = got.records["a"], held["a"]
    assert {k: v for k, v in a.items() if k != "loop"} == {
        k: v for k, v in b.items() if k != "loop"
    }
    for key in b:
        assert type(a[key]) is type(b[key]), key
    assert list(a["ordered"]) == ["z", "a"] and a["counts"].default_factory is list
    assert a["queue"].maxlen == 5 and type(a["pair"][1]) is list


def test_the_copy_of_plain_data_shares_no_part_with_the_state_it_was_made_from():
    held = plain()
    got = InMemoryTrialPort("", held).copy()
    a, b = got.records["a"], held["a"]
    for key in ("n", "tags", "frozen", "raw", "ordered", "counts", "queue", "shared", "loop"):
        assert a[key] is not b[key], key
    assert a["pair"][1] is not b["pair"][1]
    a["n"].append(9)
    a["shared"]["x"].append(3)
    a["tags"].add("c")
    a["raw"].append(0)
    a["ordered"]["q"] = 3
    a["queue"].append(4)
    assert b["n"] == [1, 2.5, None, True, "é"] and b["shared"] == {"x": [1, 2]}
    assert b["tags"] == {"a", "b"} and b["raw"] == bytearray(b"ab")
    assert list(b["ordered"]) == ["z", "a"] and list(b["queue"]) == [1, [2]]


def test_the_copy_of_plain_data_keeps_the_parts_two_records_share_and_the_list_that_holds_itself():
    got = InMemoryTrialPort("", plain()).copy()
    assert got.records["a"]["shared"] is got.records["b"]["shared"]
    loop = got.records["a"]["loop"]
    assert loop[1] is loop and loop[0] == 1


def test_a_copy_made_by_the_port_is_as_one_made_by_deepcopy():
    held = plain()
    got = InMemoryTrialPort("", held).copy().records
    want = copy.deepcopy(held)
    for name in held:
        assert got[name].keys() == want[name].keys()
        for key in held[name]:
            if key != "loop":
                assert got[name][key] == want[name][key], key


def test_the_state_a_failed_replacement_leaves_is_the_state_it_found():
    port = seeded({"note": [1, {"k": 2}]})
    step, _ = make(port=port)

    def broken(name, record):
        raise OSError("the write failed")

    port.write_record = broken
    before = copy.deepcopy(port.records)
    got = caught(step.land, put_request({"b2": {"type": "book", "title": "T", "colour": "c"}}))
    assert isinstance(got, OSError)
    assert port.records == before
