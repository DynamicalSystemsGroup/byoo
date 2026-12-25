"""The in-memory store holds plain data and nothing else: a landing that would put any other value in the state is refused.

The store is a port of the step (`TrialPort`): what it holds is copied on every read and kept at every landing. It
copied with `copy.deepcopy`, which asks each value to copy itself and so runs methods the author wrote, and it took any
value a pairing's operation wrote into the state. The kinds a state holds are those of the base's own port (a mapping,
a list, a tuple, a set, a frozen set, a deque, a byte array, and the immutable standard kinds): through the surface
a value of any other kind, which only an operation of the pairing can write (a parameter that is no plain value is
refused before the step), is refused at the landing as the step refuses it, with a bounded reason; the instance is left
at its version, its state, its history and its trajectory, and no method of the value ran.
"""

from __future__ import annotations

import datetime
import enum

import pytest
from byoo_surface.layer import memory
from byoo_surface.layer import operations as ops
from entries_kit import CRATES_OPERATIONS, crate
from surface_kit import ANA, SEED, bindings_for, crates_installed, surface

from byoo.shown import TEXT_BOUND
from byoo.step.state import Refused

CALLS: list[str] = []


def loud(name):
    def method(self, *a, **k):
        CALLS.append(name)
        raise RuntimeError(f"{name} ran")

    return method


class Loud:
    __deepcopy__ = loud("deepcopy")
    __reduce_ex__ = loud("reduce_ex")
    __eq__ = loud("eq")
    __repr__ = loud("repr")
    __str__ = loud("str")

    def __hash__(self):
        CALLS.append("hash")
        return 7


class LoudText(str):
    __reduce_ex__ = loud("reduce_ex")
    __repr__ = loud("repr")


class LoudDict(dict):
    items = loud("items")
    __reduce_ex__ = loud("reduce_ex")


class Colour(enum.StrEnum):
    RED = "red"


class Zone(datetime.tzinfo):
    def utcoffset(self, when):
        CALLS.append("utcoffset")
        return datetime.timedelta(0)


HOSTILE = {
    "an object of the author's class": Loud,
    "a time with a zone of the author's kind": lambda: datetime.datetime(
        2026, 12, 23, tzinfo=Zone()
    ),
}
PLACES = {
    "a field": lambda c, v: c.update(note=v()),
    "a nested list": lambda c, v: c.update(note={"a": [v()]}),
    "a tuple": lambda c, v: c.update(note=(v(),)),
}


@pytest.fixture(autouse=True)
def clean():
    del CALLS[:]
    yield
    del CALLS[:]


def caught(fn, *args, **kw):
    try:
        return fn(*args, **kw)
    except Exception as err:  # noqa: BLE001 (the test says what was raised)
        return err


def writing(value, place):
    def write(copy, params):
        body = dict(params["crate"])
        place(body, value)
        copy.records[params["name"]] = body

    inst = crates_installed(operations={**CRATES_OPERATIONS, "pack": write})
    s = surface(inst, bindings=bindings_for("crates", "crates-1"))
    got = ops.start(s.session(ANA, "crates-1"), "crates", "the first state", SEED["crates"])
    assert type(got).__name__ == "Admitted", got
    return s


@pytest.mark.parametrize("value", HOSTILE.values(), ids=HOSTILE)
@pytest.mark.parametrize("place", PLACES.values(), ids=PLACES)
def test_a_landing_whose_operation_writes_such_a_value_is_refused_and_the_instance_is_unmoved(
    place, value
):
    s = writing(value, place)
    before = ops.state(s.session(ANA, "crates-1"))
    history = s.store.history("crates-1")
    got = caught(
        ops.act, s.session(ANA, "crates-1"), "pack", "land", params={"name": "c9", "crate": crate()}
    )
    assert type(got).__name__ == "Refused", f"{type(got).__name__}"
    r = got.refusal
    assert all(0 < len(p) <= TEXT_BOUND and "\n" not in p for p in (r.found, r.where, r.required))
    after = ops.state(s.session(ANA, "crates-1"))
    assert (after.version, after.digest) == (before.version, before.digest)
    assert s.store.history("crates-1") == history
    assert CALLS == []


def test_the_store_hands_a_landing_s_records_to_the_step_s_plain_copy(monkeypatch):
    copy, refused = memory.plain_records, []

    def spy(*a, **k):
        try:
            return copy(*a, **k)
        except Refused:
            refused.append(a[0])
            raise

    monkeypatch.setattr(memory, "plain_records", spy)
    for label, value in HOSTILE.items():
        s = writing(value, PLACES["a field"])
        refused.clear()
        caught(
            ops.act,
            s.session(ANA, "crates-1"),
            "pack",
            "land",
            params={"name": "c9", "crate": crate()},
        )
        assert refused, f"{label}: the landing is not refused by `plain_records`"


@pytest.mark.parametrize("value", HOSTILE.values(), ids=HOSTILE)
def test_a_trial_whose_operation_writes_such_a_value_is_followed_by_a_state_that_reads_whole(value):
    s = writing(value, PLACES["a field"])
    caught(
        ops.act, s.session(ANA, "crates-1"), "pack", "land", params={"name": "c9", "crate": crate()}
    )
    read = caught(ops.state, s.session(ANA, "crates-1"))
    assert type(read).__name__ == "StateRead", f"{type(read).__name__}"
    assert CALLS == []
