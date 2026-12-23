"""The in-memory store writes the version of a landing without running a method of any value the state holds.

The store's version is a hash chain: each landing's version is a hash of the version before, the act, the records
that landed and the state made (`_next`). The state was written as JSON with the value's own `repr` for a value JSON
cannot hold, and a key JSON cannot write, keys of kinds that cannot be ordered together or a whole number of over 4300
digits made the landing raise. Through the surface's acts such a value never comes from a parameter (a parameter that
is no plain value, or has such a key or number, is refused before the step: pinned below, for a trial and a landing,
with the version read after); it comes from the pairing's own operation, which writes the state, so the landing is
driven with an operation that writes it. The landing is a `Landed`, the version is a text that tells the states
apart, the state is read after, and no method of the value ran. The version of an ordinary landing is the text it
always was (pinned: the expected values are those made by the code before the change).
"""

from __future__ import annotations

import pytest
from byoo_surface.layer import operations as ops
from byoo_surface.layer.memory import _next
from entries_kit import CRATES_OPERATIONS, crate
from surface_kit import ANA, SEED, bindings_for, crates_installed, started, surface

from byoo.step import TrajectoryEntry, TrialCopy

CALLS: list[str] = []


class Raising:
    def __repr__(self):
        CALLS.append("repr")
        raise RuntimeError("the repr of a value ran")


class Million:
    def __repr__(self):
        CALLS.append("repr")
        return "x" * 1_000_000


def cycle():
    out: list = [1]
    out.append(out)
    return out


VALUES = {
    "a repr that raises": Raising,
    "a repr of a million characters": Million,
    "a tuple key": lambda: {("a", "b"): 1},
    "keys of a text and a number": lambda: {1: "one", "a": "two"},
    "a whole number of 5000 digits": lambda: 10**5000,
    "a list that holds itself": cycle,
}
PLACES = {
    "a field": lambda c, v: c.update(note=v()),
    "the status": lambda c, v: c.update(status=v()),
    "a nested list": lambda c, v: c.update(note={"a": [v()]}),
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
    """A surface over `crates` whose `pack` writes the record with `value` in `place`, as an operation of the pairing
    does (not as a parameter)."""

    def write(copy, params):
        body = dict(params["crate"])
        place(body, value)
        copy.records[params["name"]] = body

    inst = crates_installed(operations={**CRATES_OPERATIONS, "pack": write})
    s = surface(inst, bindings=bindings_for("crates", "crates-1"))
    got = ops.start(s.session(ANA, "crates-1"), "crates", "the first state", SEED["crates"])
    assert type(got).__name__ == "Admitted", got
    return s


def pack(s, name):
    return caught(
        ops.act, s.session(ANA, "crates-1"), "pack", "land", params={"name": name, "crate": crate()}
    )


def is_version(text):
    return isinstance(text, str) and len(text) == 64 and set(text) <= set("0123456789abcdef")


# the values of the author's own kind are refused by the store (`test_memory_held_kinds.py`); the others land
LANDS = {k: v for k, v in VALUES.items() if "repr" not in k}


@pytest.mark.parametrize("value", LANDS.values(), ids=LANDS)
@pytest.mark.parametrize("place", PLACES.values(), ids=PLACES)
def test_a_landing_whose_operation_writes_such_a_value_lands_and_the_state_is_read_after(
    place, value
):
    s = writing(value, place)
    got = pack(s, "c9")
    assert type(got).__name__ == "Landed", repr(got)[:200]
    assert is_version(got.version)
    read = caught(ops.state, s.session(ANA, "crates-1"))
    assert type(read).__name__ == "StateRead", repr(read)[:200]
    assert is_version(read.digest)
    assert CALLS == []


@pytest.mark.parametrize("value", LANDS.values(), ids=LANDS)
def test_the_landings_that_follow_it_land_with_versions_that_tell_the_acts_apart(value):
    s = writing(value, PLACES["a field"])
    first, second, third = pack(s, "c9"), pack(s, "c8"), pack(s, "c7")
    assert all(type(g).__name__ == "Landed" for g in (first, second, third)), [
        repr(g)[:100] for g in (first, second, third)
    ]
    assert len({first.version, second.version, third.version}) == 3
    assert CALLS == []


@pytest.mark.parametrize("value", VALUES.values(), ids=VALUES)
def test_the_version_of_a_state_that_holds_such_a_value_is_a_text(value):
    body = crate()
    body["note"] = value()
    entry = TrajectoryEntry("pack", "Ana", "keeper", None, "2026-12-21T12:00:00Z")
    got = caught(_next, "0" * 64, TrialCopy("yard", {"c9": body}), (), entry)
    assert is_version(got), repr(got)[:100]
    assert CALLS == []


# ---- through the surface's acts a parameter never brings such a value into the state


@pytest.mark.parametrize("value", VALUES.values(), ids=VALUES)
@pytest.mark.parametrize("mode", ["trial", "land"])
def test_an_act_with_such_a_parameter_is_refused_and_the_state_is_unmoved(mode, value):
    s, instance = started("crates")
    before = ops.state(s.session(ANA, instance))
    body = crate()
    body["note"] = value()
    got = caught(
        ops.act, s.session(ANA, instance), "pack", mode, params={"name": "c9", "crate": body}
    )
    assert type(got).__name__ == "Refused", repr(got)[:200]
    after = ops.state(s.session(ANA, instance))
    assert (after.digest, after.version) == (before.digest, before.version)
    assert CALLS == []


# ---- the version of an ordinary landing is the text it always was

ENTRY = TrajectoryEntry(
    "pack", "Ana", "keeper", None, "2026-12-21T12:00:00Z", ("a",), (), '{"name": "c9"}'
)
ORDINARY = {
    "an empty state": (
        TrialCopy("", {}),
        "142252cfeee64695395dd32c7bf7d930579f47272a84ecd0eed6f3b41868fe71",
    ),
    "two crates": (
        TrialCopy("yard", {"c1": crate(), "c2": crate(colour=None)}),
        "50018691fb26aa1220e567f7445940f25e2c4006f5b9e79041a45a83275bf930",
    ),
    "number keys, a tuple, a float and none": (
        TrialCopy(
            "yard",
            {"c1": {"type": "crate", "m": {2: "b", 1: "a"}, "t": (1, "x"), "f": 1.5, "n": None}},
        ),
        "9996c7e32c348f08ad23daa933cdb252f33c2e343174799c34c909b6eb159338",
    ),
}


@pytest.mark.parametrize("name", ORDINARY)
def test_the_version_of_an_ordinary_landing_is_the_text_it_always_was(name):
    state, expected = ORDINARY[name]
    assert _next("0" * 64, state, (), ENTRY) == expected


def test_the_version_and_the_digest_after_an_ordinary_landing_are_the_texts_they_always_were():
    s, instance = started("crates")
    assert ops.state(s.session(ANA, instance)).version == (
        "cde803d492ed62d9d812a8b7075df8a060e13c56ab1d2f94a166faaf8efaca1c"
    )
    got = ops.act(s.session(ANA, instance), "pack", "land", params={"name": "c9", "crate": crate()})
    assert got.version == "cae39e9c0cd03543612cfed790a91fd7928f4f119dfe639900bc97a598fca6db"
    assert ops.state(s.session(ANA, instance)).digest == (
        "86fccaf15edf9a506bd1b6ef3cef73ed7a17cbe6b7d6ecb7d60f1925305198b4"
    )
