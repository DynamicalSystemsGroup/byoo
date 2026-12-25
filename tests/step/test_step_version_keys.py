"""The version of a state is a text for every state the port can hold: a key JSON cannot write, keys of kinds that
cannot be ordered together, a whole number past the interpreter's digit limit, a list that holds itself.

`state_version` writes the stage and the records as JSON. JSON writes a mapping whose keys are texts, numbers, truth
values or none, in one order, and a whole number of at most 4300 digits; any other state made the version raise
(`TypeError`, `ValueError`), and with it every entry of the step that asks for it (the port's `version`, a trial, a
landing), and a landing that wrote such a value left the port without a version for good. The state is plain data by
this port's convention, yet it takes whatever the author puts in it, so each entry is driven here with such values.
The version of every state JSON could write is the same text as ever (pinned below, expected values made by the code
before the change); a state that holds such a value has a version that is a function of the state: equal for equal
states, different for states that differ in it, and written without a method of any value in it.
"""

from __future__ import annotations

import copy

import pytest
from step_kit import make, req
from step_kit import put as put_request
from support import sizes

from byoo.process import Refusal
from byoo.step import InMemoryTrialPort, Landing, Trial
from byoo.step.state import state_version

CALLS: list[str] = []


class Raising:
    def __repr__(self):
        CALLS.append("repr")
        raise RuntimeError("the repr of a value ran")

    def __str__(self):
        CALLS.append("str")
        raise RuntimeError("the str of a value ran")


def cycle():
    out: list = [1]
    out.append(out)
    return out


VALUES = {
    "a tuple key": lambda: {("a", "b"): 1},
    "a tuple key that holds a value of an author's kind": lambda: {("a", Raising()): 1},
    "a key of an author's kind": lambda: {Raising(): 1},
    "keys of a text and a number": lambda: {1: "one", "a": "two"},
    "keys of a number and none": lambda: {None: "none", 2: "two"},
    "keys that are texts and tuples": lambda: {"a": 1, ("a",): 2, ("b", 1): 3},
    "a whole number of 5000 digits": lambda: sizes.PAST_INT_DIGITS,
    "a negative whole number of 5000 digits": lambda: -(sizes.PAST_INT_DIGITS),
    "a whole number of 5000 digits in a list": lambda: [1, sizes.PAST_INT_DIGITS],
    "a whole number of 5000 digits as a key's value": lambda: {"n": sizes.PAST_INT_DIGITS},
    "a set of numbers one of which is of 5000 digits": lambda: {1, sizes.PAST_INT_DIGITS},
    "a list that holds itself": cycle,
}
PLACES = {
    "a field": lambda v: {"note": v()},
    "the status": lambda v: {"status": v()},
    "a nested list": lambda v: {"note": [{"deep": [v()]}]},
}
ENTRIES = ("trial", "land")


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


def is_version(text):
    return isinstance(text, str) and len(text) == 64 and set(text) <= set("0123456789abcdef")


# ---- every entry that asks for the version answers over such a state


@pytest.mark.parametrize("value", VALUES.values(), ids=VALUES)
@pytest.mark.parametrize("place", PLACES.values(), ids=PLACES)
def test_the_port_writes_a_version_of_a_state_that_holds_such_a_value(place, value):
    got = caught(seeded(place(value)).version)
    assert is_version(got), repr(got)[:100]
    assert CALLS == []


def refused(name):
    """A value of the author's own kind is refused by the port that holds the state (the version is still written)."""
    return "author" in name


@pytest.mark.parametrize("name", VALUES)
@pytest.mark.parametrize("entry", ENTRIES)
def test_the_step_answers_over_a_state_that_holds_such_a_value(entry, name):
    step, _ = make(port=seeded({"note": VALUES[name]()}))
    got = caught(
        getattr(step, entry), put_request({"b2": {"type": "book", "title": "T", "colour": "c"}})
    )
    if refused(name):
        assert isinstance(got, Refusal), repr(got)[:200]
    else:
        assert isinstance(got, Trial if entry == "trial" else Landing), repr(got)[:200]
    assert CALLS == []


@pytest.mark.parametrize("name", VALUES)
def test_a_landing_that_writes_such_a_value_is_followed_by_a_trial_and_a_landing(name):
    def write(copy, params):
        copy.records["b2"] = {"type": "book", "title": "T", "colour": "c", "note": VALUES[name]()}

    step, port = make()
    step.operations["put"] = write
    first = caught(step.land, put_request({}))
    if refused(name):
        assert isinstance(first, Refusal), repr(first)[:200]
    else:
        assert isinstance(first, Landing), repr(first)[:200]
    assert is_version(caught(port.version))
    assert isinstance(caught(step.trial, req("look")), Trial | Refusal)
    assert isinstance(caught(step.land, req("drop", record="b1")), Landing)
    assert CALLS == []


# ---- the version is a function of the state


PLAIN = {k: v for k, v in VALUES.items() if "author" not in k}


@pytest.mark.parametrize("value", VALUES.values(), ids=VALUES)
def test_the_version_of_the_same_state_is_the_same_text_each_time(value):
    records = {"a": {"type": "book", "note": value()}}
    first = caught(state_version, "", records)
    assert is_version(first), repr(first)[:100]
    assert caught(state_version, "", records) == first


@pytest.mark.parametrize("value", PLAIN.values(), ids=PLAIN)
def test_a_copy_of_a_state_that_holds_such_a_value_has_the_version_of_the_state(value):
    records = {"a": {"type": "book", "note": value()}}
    first = caught(state_version, "", records)
    assert is_version(first), repr(first)[:100]
    assert caught(state_version, "", copy.deepcopy(records)) == first


DIFFERENT = {
    "tuple keys": (
        lambda: {("a", "b"): 1},
        lambda: {("a", "c"): 1},
    ),
    "a key and its value": (
        lambda: {("a",): 1},
        lambda: {("a",): 2},
    ),
    "mixed keys": (
        lambda: {1: "one", "a": "two"},
        lambda: {1: "one", "a": "three"},
    ),
    "keys of a number and of its text": (
        lambda: {1: "x", "a": "y"},
        lambda: {"1": "x", "a": "y"},
    ),
    "whole numbers of 5000 digits": (
        lambda: sizes.PAST_INT_DIGITS,
        lambda: sizes.PAST_INT_DIGITS + 1,
    ),
    "the sign of a whole number of 5000 digits": (
        lambda: sizes.PAST_INT_DIGITS,
        lambda: -(sizes.PAST_INT_DIGITS),
    ),
    "a whole number of 5000 digits and of 5001": (
        lambda: sizes.PAST_INT_DIGITS,
        lambda: sizes.PAST_INT_DIGITS * 10,
    ),
    "a whole number of 5000 digits and its text": (
        lambda: sizes.PAST_INT_DIGITS,
        lambda: "1" + "0" * 5000,
    ),
    "a list that holds itself and one that does not": (
        cycle,
        lambda: [1, [1]],
    ),
}


@pytest.mark.parametrize("name", DIFFERENT)
def test_states_that_differ_in_such_a_value_have_different_versions(name):
    one, two = DIFFERENT[name]
    a = caught(state_version, "", {"r": {"v": one()}})
    b = caught(state_version, "", {"r": {"v": two()}})
    assert is_version(a) and is_version(b), (repr(a)[:80], repr(b)[:80])
    assert a != b


def test_a_state_where_two_keys_write_the_same_text_is_told_from_a_state_where_one_does():
    one = {"r": {"v": {1: "a", "1": "b", ("x",): "c"}}}
    two = {"r": {"v": {1: "a", ("x",): "c"}}}
    three = {"r": {"v": {1: "a", "1": "z", ("x",): "c"}}}
    texts = [caught(state_version, "", s) for s in (one, two, three)]
    assert all(is_version(t) for t in texts), [repr(t)[:80] for t in texts]
    assert len(set(texts)) == 3


def test_the_version_does_not_depend_on_the_order_the_keys_were_put_in():
    one = {"r": {"v": {("a",): 1, 2: 2, "k": 3}}}
    two = {"r": {"v": {"k": 3, 2: 2, ("a",): 1}}}
    a, b = caught(state_version, "", one), caught(state_version, "", two)
    assert is_version(a) and a == b


# ---- the version of every state JSON could write is the text it always was

PINNED = {
    "int keys": (
        ("", {"a": {"v": {2: "b", 1: "a", 10: "c"}}}),
        "49f34ee583086319f1acaf8609eb124f23384050fed84a8a9c47db3979f897cd",
    ),
    "float and truth value keys": (
        ("", {"a": {"v": {1.5: "x", 2.5: "y"}, "w": {True: 1, False: 0}}}),
        "6634f262cbdfa0d0a2a5c200e1314423b79cf00799c1117f865744942c558758",
    ),
    "a none key": (
        ("", {"a": {"v": {None: 1}}}),
        "b5bcb8d561d7302ffe5e5da84b827435223aa3514f38f9b8d3578b8cf1764c0c",
    ),
    "a tuple value": (
        ("s", {"a": {"v": (1, "x", None)}}),
        "1f40d4ead1e531870a366c1deab6401bcd9100650c196f5426412c04719858e1",
    ),
    "a whole number of 4000 digits": (
        ("", {"a": {"v": 10**4000}}),
        "c70a00191302f2351642ce96fe05bd53ce485b56dd66b11876d60428a373fb67",
    ),
    "a negative whole number of 4000 digits": (
        ("", {"a": {"v": -(10**4000)}}),
        "6fff5bbdaa63ef8694964d51f5a97c48889a7555cb085ab887ca50de171440ba",
    ),
}


@pytest.mark.parametrize("name", PINNED)
def test_the_version_of_a_state_json_could_write_is_the_text_it_always_was(name):
    (stage, records), expected = PINNED[name]
    assert state_version(stage, records) == expected
