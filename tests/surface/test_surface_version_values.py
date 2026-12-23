"""The surface asks for a state's version and digest without running a method of any value the state holds.

The digest is the base's `state_version` over the stage and the records (`layer.store.digest`). A value JSON cannot
hold was written by its own `repr`; now it is not. Through the surface's acts such a value never reaches the state:
a parameter that is no plain value is refused before the step (pinned here for a trial and a landing, with the state
read after), so the digest is asked of plain records only. The digest of a copy the step built is also driven
directly with such a value: it is a text, and no method of the value ran.
"""

from __future__ import annotations

import pytest
from byoo_surface.layer import operations as ops
from byoo_surface.layer.store import digest
from entries_kit import crate
from surface_kit import ANA, started

from byoo.step import TrialCopy

CALLS: list[str] = []


class Raising:
    def __repr__(self):
        CALLS.append("repr")
        raise RuntimeError("the repr of a value ran")


class Million:
    def __repr__(self):
        CALLS.append("repr")
        return "x" * 1_000_000


VALUES = {"a repr that raises": Raising, "a repr of a million characters": Million}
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


@pytest.mark.parametrize("value", VALUES.values(), ids=VALUES)
@pytest.mark.parametrize("place", PLACES.values(), ids=PLACES)
@pytest.mark.parametrize("mode", ["trial", "land"])
def test_an_act_with_such_a_parameter_is_refused_and_the_state_is_read_after(mode, place, value):
    s, instance = started("crates")
    body = crate()
    place(body, value)
    got = ops.act(s.session(ANA, instance), "pack", mode, params={"name": "c9", "crate": body})
    assert type(got).__name__ == "Refused", repr(got)[:200]
    read = ops.state(s.session(ANA, instance))
    assert isinstance(read.digest, str) and len(read.digest) == 64
    assert CALLS == []


@pytest.mark.parametrize("value", VALUES.values(), ids=VALUES)
@pytest.mark.parametrize("place", PLACES.values(), ids=PLACES)
def test_the_digest_of_a_copy_that_holds_such_a_value_is_a_text(place, value):
    body = crate()
    place(body, value)
    try:
        got = digest(TrialCopy("", {"c9": body}))
    except Exception as err:  # noqa: BLE001 (the test says what was raised)
        got = err
    assert isinstance(got, str) and len(got) == 64, repr(got)[:100]
    assert CALLS == []
