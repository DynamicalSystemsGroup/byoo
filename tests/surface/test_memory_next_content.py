"""The version the in-memory store writes at a landing is a function of the content landed, whatever kinds it holds.

`MemoryStore` writes the version of a landing as the hash of the text of (the version before, the entry, the records, the
stage and the records of the copy) (`_next`, which shares its text with the port's version). A deque, a set of tuples
or a frozen set in the copy was written by the identity of the object, so two stores that landed equal states, or one
store that landed a state and its copy, had other versions, and a landing pinned at a version the store had written
could be refused as moved (the review of A18b: `_next` writes by the same text as the port). The text of a value is
its content through its base kind, so the version of a landing is the same for equal content, and a subclass lands as the plain kind.
"""

from __future__ import annotations

from collections import OrderedDict, defaultdict, deque

import pytest
from byoo_surface.layer.memory import MemoryStore

from byoo.step import TrajectoryEntry, TrialCopy

ENTRY = TrajectoryEntry("put", "Kim", "keeper", None, "2026-12-23T00:00:00Z")


class LoudDeque(deque):
    def __iter__(self):
        raise RuntimeError("the iteration of a subclass ran")


class LoudSet(set):
    def __iter__(self):
        raise RuntimeError("the iteration of a subclass ran")


NOTES = {
    "a deque": (lambda: deque([1, "a", (2, 3)]), lambda: deque([1, "a", (2, 3)])),
    "a deque with a bound": (lambda: deque([1, 2], maxlen=3), lambda: deque([1, 2], maxlen=3)),
    "a set of tuples": (lambda: {(1, 2), (3, 4)}, lambda: {(3, 4), (1, 2)}),
    "a frozen set of tuples": (
        lambda: frozenset({(1, 2), (3, 4)}),
        lambda: frozenset({(3, 4), (1, 2)}),
    ),
    "a set of whole numbers that collide": (lambda: {1, 9, 17, 25}, lambda: {25, 17, 9, 1}),
    "a byte array": (lambda: bytearray(b"ab"), lambda: bytearray(b"ab")),
    "an ordered mapping": (
        lambda: OrderedDict([("b", 1), ("a", 2)]),
        lambda: OrderedDict([("b", 1), ("a", 2)]),
    ),
    "a default mapping": (lambda: defaultdict(list, k=[1]), lambda: defaultdict(list, k=[1])),
    "a tuple key": (lambda: {("a", "b"): 1, ("c",): 2}, lambda: {("c",): 2, ("a", "b"): 1}),
    "a subclass of a deque": (lambda: LoudDeque([1, 2]), lambda: deque([1, 2])),
    "a subclass of a set of tuples": (lambda: LoudSet({(1, 2)}), lambda: {(1, 2)}),
}


def landed(note, entries=1, whole=False):
    store = MemoryStore()
    view = store.open("i")
    copy = TrialCopy("t", {"b1": {"type": "book", "title": "x", "note": note}})
    if whole:
        view.replace_whole(copy, (), [ENTRY] * entries)
    else:
        view.replace(copy, (), ENTRY)
    return view.written, store


@pytest.mark.parametrize("name", NOTES)
def test_two_stores_that_landed_equal_content_are_at_one_version(name):
    one, other = NOTES[name]
    held = (
        one(),
        other(),
    )  # both alive at once: an identity is never the one of a value freed before
    first, _ = landed(held[0])
    second, _ = landed(held[1])
    assert first is not None and first == second


@pytest.mark.parametrize("name", NOTES)
def test_two_stores_that_landed_equal_content_in_a_whole_landing_are_at_one_version(name):
    one, other = NOTES[name]
    held = (one(), other())
    first, _ = landed(held[0], entries=2, whole=True)
    second, _ = landed(held[1], entries=2, whole=True)
    assert first is not None and first == second


@pytest.mark.parametrize("name", NOTES)
def test_a_landing_of_content_is_told_from_a_landing_of_other_content(name):
    one, _ = NOTES[name]
    assert landed(one())[0] != landed("another")[0]


@pytest.mark.parametrize("name", NOTES)
def test_the_state_a_store_kept_at_the_version_it_wrote_has_the_version_of_a_landing_of_it(name):
    one, _ = NOTES[name]
    version, store = landed(one())
    kept = store.state_at("i", version)
    assert kept is not None
    again = MemoryStore()
    view = again.open("i")
    view.replace(kept, (), ENTRY)
    assert view.written == version
