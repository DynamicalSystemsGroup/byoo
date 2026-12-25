"""What the engines took before they judged the kind of what is handed is taken again (the ACE's ruling: a legitimate
input is never narrowed). The shapes are those of the commit before the kinds were judged, each pinned here:

- the record types written (`check_writes`) are anything that iterates (an iterator, a `deque`, a `map`, a `filter`,
  a `zip`, a chain, a class with only `__iter__` or only `__getitem__`), but a text (`str`, `bytes`, `bytearray`),
  and are read once, so a one-shot iterator is not consumed twice;
- the attachments supplied are any object whose type has `items`, the name map any object whose type has `get`;
- a step's operations and record names are what `dict` takes (a mapping, an object with `keys` and `__getitem__`,
  pairs), no text;
- a name of a str kind whose truth value raises is read as its plain characters (`require_actor`).

A collaborator is simply called as the parent called it (a duck, a `Mock` and a `SimpleNamespace` work), and a value
of none of the shapes is a bounded reason (see the sibling files); the shapes of a name are judged by its type.
"""

from __future__ import annotations

import collections
import itertools

import engine_kit_a14e as kit
import pytest
from engine_kit_a14e import CALLS, ONTOLOGY, outcome

from byoo.process import (
    Permissions,
    Refusal,
    RefusalKind,
    check_attachments,
    check_writes,
    pending_attachments,
)
from byoo.step import InMemoryTrialPort, Landing, Request, Step


@pytest.fixture(autouse=True)
def _clean():
    CALLS.clear()


class OnlyIter:
    """A class with only `__iter__`."""

    def __init__(self, items):
        self._items = list(items)

    def __iter__(self):
        return iter(self._items)


class OnlyGetitem:
    """A class with only `__getitem__` (the sequence protocol: read up to its `IndexError`)."""

    def __init__(self, items):
        self._items = list(items)

    def __getitem__(self, i):
        return self._items[i]


class OnlyItems:
    """A duck mapping of attachments: only `items`."""

    def __init__(self, d):
        self._d = d

    def items(self):
        return self._d.items()


class OnlyGet:
    """A duck name map: only `get`."""

    def __init__(self, d):
        self._d = d

    def get(self, key, default=None):
        return self._d.get(key, default)


class Keyed:
    """A duck mapping: `keys` and `__getitem__`, what `dict` reads."""

    def __init__(self, d):
        self._d = d

    def keys(self):
        return self._d.keys()

    def __getitem__(self, key):
        return self._d[key]


WRITTEN = {
    "a deque": collections.deque,
    "an iterator": iter,
    "a map": lambda xs: map(str, xs),
    "a filter": lambda xs: filter(None, xs),
    "a chain": lambda xs: itertools.chain(xs, []),
    "a class with only an iterator": OnlyIter,
    "a class with only an item getter": OnlyGetitem,
    "a dict": lambda xs: dict.fromkeys(xs),
}


@pytest.mark.parametrize("make", WRITTEN.values(), ids=WRITTEN)
def test_the_record_types_written_are_anything_that_iterates(make):
    assert check_writes(ONTOLOGY, "act", make(["T"])) is None
    assert check_writes(ONTOLOGY, "act", make([])) is None
    got = check_writes(ONTOLOGY, "act", make(["T", "U"]))
    assert isinstance(got, Refusal) and got.cause == "write-undeclared" and got.detail == "U"
    assert check_writes(ONTOLOGY, "act", make(["T"]), {"T": "T"}) is None


def test_a_zip_of_names_reads_as_what_it_yields():
    got = check_writes(ONTOLOGY, "act", zip(["T"]))
    assert isinstance(got, Refusal) and got.cause == "write-undeclared"  # a tuple is no name


def test_a_one_shot_iterator_written_is_read_once():
    got = check_writes(ONTOLOGY, "act", iter(["T", "U"]))
    assert isinstance(got, Refusal) and got.cause == "write-undeclared" and got.detail == "U"
    reads = []

    def names():
        for n in ("T", "T"):
            reads.append(n)
            yield n

    assert check_writes(ONTOLOGY, "act", names()) is None
    assert reads == ["T", "T"]


@pytest.mark.parametrize("text", ["T", b"T", bytearray(b"T")], ids=["str", "bytes", "bytearray"])
def test_a_text_is_no_collection_of_names(text):
    got = check_writes(ONTOLOGY, "act", text)
    assert isinstance(got, Refusal) and got.kind is RefusalKind.DECLARATION_UNMET


def test_the_attachments_supplied_are_any_object_with_items():
    supplied = OnlyItems({"n": 1})
    assert check_attachments(ONTOLOGY, "act", supplied, "R") is None
    assert pending_attachments(ONTOLOGY.action("act"), supplied) == ()
    assert pending_attachments(ONTOLOGY.action("act"), OnlyItems({})) == ("n",)
    got = check_attachments(ONTOLOGY, "act", OnlyItems({"n": 1, "z": 1}), "R")
    assert got is not None and got.cause == "attachment-undeclared"


def test_a_name_map_is_any_object_with_get():
    assert check_writes(ONTOLOGY, "act", ["U"], OnlyGet({"U": "T"})) is None
    got = check_writes(ONTOLOGY, "act", ["U"], OnlyGet({}))
    assert isinstance(got, Refusal) and got.cause == "write-undeclared"


def _operation():
    def act(copy, params):
        copy.records["r1"] = {"type": "T"}

    return act


def _landed(**over):
    """Make the step of what is handed and land a request on it: its landing, or what it raised."""

    def land():
        step = Step(ONTOLOGY, InMemoryTrialPort("A", {}), **over)
        return step.land(
            Request(action="act", actor="p", role="R", attachments={"n": 1}, params={})
        )

    return outcome(land)


MAPS = {
    "an object with keys and an item getter": Keyed,
    "a list of pairs": lambda d: list(d.items()),
    "a tuple of pairs": lambda d: tuple(d.items()),
    "a generator of pairs": lambda d: (kv for kv in d.items()),
    "an iterator of pairs": lambda d: iter(list(d.items())),
}


@pytest.mark.parametrize("make", MAPS.values(), ids=MAPS)
def test_a_step_takes_its_operations_and_its_record_names_as_what_dict_takes(make):
    got, exc = _landed(operations=make({"act": _operation()}), record_names=make({"T": "T"}))
    assert exc is None and isinstance(got, Landing), kit.brief(got, exc)


@pytest.mark.parametrize("empty", [[], (), None, {}], ids=["a list", "a tuple", "none", "a dict"])
def test_a_step_takes_no_operations_and_no_record_names(empty):
    got, exc = outcome(
        lambda: Step(ONTOLOGY, InMemoryTrialPort("A", {}), operations=empty, record_names=empty)
    )
    assert exc is None, kit.brief(got, exc)
    assert got.operations == {} and got.record_names == {}


class LoudActor(str):
    """A name of a str kind whose truth value (and length) raise."""

    def __bool__(self):
        CALLS.append("__bool__")
        raise RuntimeError("the truth value of the actor ran")

    def __len__(self):
        CALLS.append("__len__")
        raise RuntimeError("the length of the actor ran")


def test_an_actor_of_a_str_kind_is_read_as_its_characters_and_its_truth_value_never_runs():
    permissions = Permissions(ONTOLOGY)
    got, exc = outcome(lambda: permissions.require_actor("sign", LoudActor("p")))
    assert exc is None and got is None and not CALLS, kit.brief(got, exc)
    got, exc = outcome(lambda: permissions.require_actor("sign", LoudActor("")))
    assert exc is None and not CALLS, kit.brief(got, exc)
    assert isinstance(got, Refusal) and got.kind is RefusalKind.ACTOR_MISSING


@pytest.mark.parametrize(
    "text", ["ab", "T" * 1000, b"T", bytearray(b"T")], ids=["str", "long", "bytes", "bytearray"]
)
@pytest.mark.parametrize("part", ["operations", "record_names"])
def test_a_text_is_no_map_of_a_step_and_the_reason_is_the_standard_one(part, text):
    got, exc = outcome(lambda: Step(ONTOLOGY, InMemoryTrialPort("A", {}), **{part: text}))
    assert isinstance(exc, ValueError | TypeError) and "which is not a mapping, or pairs" in str(
        exc
    ), kit.brief(got, exc)
    assert len(str(exc)) < kit.BOUND
