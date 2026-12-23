"""A kept trial is copied leniently: a value of no plain kind is left as it is, a key of none is not hashed.

A trial the surface keeps is data made of the trial's records, and the store copies it by kind without refusing: a value
of no plain kind (a rarity, as `data` makes text of nearly everything) is left in the copy as it was, and no method of it
runs. As a key of a mapping or a member of a set it would be asked for its hash by the copy: it is not, the copy holds
its kind and identity as text in its place. The same is true of the version of a state that holds one next to a subclass
of a plain kind.
"""

from __future__ import annotations

import fractions

import pytest
from byoo_surface.layer.memory import MemoryStore

from byoo.step import InMemoryTrialPort

CALLS: list[str] = []
ARMED = [False]


class Author:
    def __eq__(self, other):
        if ARMED[0]:
            CALLS.append("eq")
            raise RuntimeError("eq ran")
        return self is other

    def __hash__(self):
        if ARMED[0]:
            CALLS.append("hash")
            raise RuntimeError("hash ran")
        return id(self)

    def __deepcopy__(self, memo):
        CALLS.append("deepcopy")
        raise RuntimeError("deepcopy ran")

    def __reduce_ex__(self, protocol):
        CALLS.append("reduce_ex")
        raise RuntimeError("reduce_ex ran")


class HostileFraction(fractions.Fraction):
    def __hash__(self):
        if ARMED[0]:
            CALLS.append("hash")
            raise RuntimeError("hash ran")
        return 3

    def __eq__(self, other):
        if ARMED[0]:
            CALLS.append("eq")
            raise RuntimeError("eq ran")
        return self is other


class Text(str):
    def __eq__(self, other):
        if ARMED[0]:
            CALLS.append("eq")
            raise RuntimeError("eq ran")
        return str.__eq__(self, other)

    __hash__ = str.__hash__


@pytest.fixture(autouse=True)
def clean():
    ARMED[0] = False
    del CALLS[:]
    yield
    ARMED[0] = False
    del CALLS[:]


def caught(fn, *args):
    try:
        return fn(*args)
    except Exception as err:  # noqa: BLE001 (the test says what was raised)
        return err


def test_keeping_a_trial_leaves_a_value_of_no_plain_kind_as_it_is():
    value = Author()
    store = MemoryStore()
    assert caught(store.keep_trial, "i", "h", {"trial": {"v": [value]}}) is None
    assert store._get("i").trials["h"]["trial"]["v"][0] is value
    assert CALLS == []


def test_reading_a_kept_trial_leaves_a_value_of_no_plain_kind_as_it_is():
    value = Author()
    store = MemoryStore()
    store._get("i").trials["h"] = {"trial": {"v": [value]}}
    got = caught(store.kept_trial, "i", "h")
    assert isinstance(got, dict), type(got).__name__
    assert got["trial"]["v"][0] is value and CALLS == []


def test_reading_every_kept_trial_leaves_a_value_of_no_plain_kind_as_it_is():
    value = Author()
    store = MemoryStore()
    store._get("i").trials["h"] = {"trial": {"v": [value]}}
    got = caught(store.kept_trials, "i")
    assert isinstance(got, tuple), type(got).__name__
    assert got[0][1]["trial"]["v"][0] is value and CALLS == []


KEYS = {
    "an object of the author's class": Author,
    "a subclass of another standard kind": lambda: HostileFraction(1, 3),
    "a tuple that holds one": lambda: (1, Author()),
}


@pytest.mark.parametrize("make_key", KEYS.values(), ids=KEYS)
def test_a_key_of_no_plain_kind_in_a_kept_trial_is_not_hashed(make_key):
    store = MemoryStore()
    data = {"trial": {make_key(): 1}}
    ARMED[0] = True
    got = caught(store.keep_trial, "i", "h", data)
    assert got is None, f"{type(got).__name__}: {got}"
    kept = caught(store.kept_trial, "i", "h")
    ARMED[0] = False
    assert isinstance(kept, dict), type(kept).__name__
    (key,) = kept["trial"]
    assert isinstance(key, str) and key.startswith("<") and CALLS == []


@pytest.mark.parametrize("make_key", KEYS.values(), ids=KEYS)
def test_the_version_of_a_state_with_such_a_key_beside_a_subclass_is_read_with_no_method_run(
    make_key,
):
    key = make_key()
    port = InMemoryTrialPort(
        stage="", records={"b1": {"type": "book", "note": {key: 1, "t": Text("x")}}}
    )
    del CALLS[:]
    ARMED[0] = True
    got = caught(port.version)
    ARMED[0] = False
    assert isinstance(got, str) and len(got) == 64, f"{type(got).__name__}: {got}"
    assert CALLS == []
