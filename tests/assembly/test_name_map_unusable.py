"""A name map whose keys or values cannot be used as names is refused at assembly with a clear error (RR-83), never
a raw `TypeError` or a method of the value running.

A map value that is unhashable (a list, a dict), a text whose hash or equality raises, and a key whose hash raises
are each an entry that is no name of its kind on the domain side, so assembly reports the entry under RR-83 (found:
the entry as the formatter shows it, which runs no method of the value) and goes on to judge the rest of the map.
`check_pair` and `check` return the reason; `assemble` raises the `AssemblyError` that holds it. The refusal text
names the entry and says why, in one bounded line, for every part of the map.
"""

from __future__ import annotations

from dataclasses import replace

import pytest
from test_attributes_check import proc
from test_check3 import TIERS, domain, pair
from test_written_types import base_process

from byoo.assembly import AssemblyError, Pairing, assemble
from byoo.assembly.pair import NameMap, check_pair
from byoo.shown import quoted

PARTS = ("record_types", "checks", "tiers")
KNOWN = {"record_types": "T1", "checks": "c1", "tiers": "t2"}  # a target each part declares


class Hostile(str):
    """A text whose hash, or whose equality, raises while `armed`: built disarmed, used armed."""

    armed = False
    on = "hash"

    def __hash__(self) -> int:
        if Hostile.armed and Hostile.on == "hash":
            raise RuntimeError("the hash of a name was run")
        return str.__hash__(self)

    def __eq__(self, other: object) -> bool:
        if Hostile.armed and Hostile.on == "eq":
            raise RuntimeError("the equality of a name was run")
        return str.__eq__(self, other)

    def __ne__(self, other: object) -> bool:
        return not self.__eq__(other)


@pytest.fixture
def armed():
    def arm(on: str) -> None:
        Hostile.armed, Hostile.on = True, on

    yield arm
    Hostile.armed, Hostile.on = False, "hash"


def with_map(part: str, mapping) -> Pairing:
    pr = replace(pair(), names=NameMap(**{part: mapping}))
    return Pairing(proc(), domain(), TIERS, pr)


def as_check3(part: str, mapping):
    """What `check_pair` returns for the pair with `mapping` as the part, and whether it raised."""
    pr = replace(pair(), names=NameMap(**{part: mapping}))
    try:
        return check_pair(base_process(), domain(), TIERS, pr), None
    except Exception as e:  # noqa: BLE001 (the test says what was raised)
        return (), e


def rr83(got):
    return [r for r in got if r.id == "RR-83"]


@pytest.mark.parametrize("part", PARTS)
@pytest.mark.parametrize(
    "bad", [["T1"], {"T1": 1}, {"T1"}, [[]]], ids=["list", "dict", "set", "nested"]
)
def test_an_unhashable_value_is_refused_not_raised(part, bad):
    got, raised = as_check3(part, {"x": bad})
    assert raised is None, f"check 3 raised {type(raised).__name__}: {raised}"
    (r,) = rr83(got)
    assert "`x`" in r.found and quoted(bad) in r.found
    assert str(r).isprintable() and len(r.found) <= 4000


@pytest.mark.parametrize("part", PARTS)
@pytest.mark.parametrize("on", ["hash", "eq"])
def test_a_value_whose_hash_or_equality_raises_is_refused_not_raised(part, on, armed):
    mapping = {"x": Hostile(KNOWN[part])}
    armed(on)
    got, raised = as_check3(part, mapping)
    assert raised is None, f"check 3 raised {type(raised).__name__}: {raised}"
    assert len(rr83(got)) == 1 and "`x`" in rr83(got)[0].found


@pytest.mark.parametrize("part", PARTS)
@pytest.mark.parametrize("on", ["hash", "eq"])
def test_a_key_whose_hash_or_equality_raises_is_refused_not_raised(part, on, armed):
    mapping = {Hostile("x"): KNOWN[part]}
    armed(on)
    got, raised = as_check3(part, mapping)
    assert raised is None, f"check 3 raised {type(raised).__name__}: {raised}"
    assert len(rr83(got)) == 1 and "Hostile" in rr83(got)[0].found


@pytest.mark.parametrize("part", PARTS)
def test_the_rest_of_the_map_is_still_judged(part):
    """An unusable entry is one reason, and the entries beside it are read as they always were."""
    mapping = {"x": ["T1"], "y": "nowhere", "z": KNOWN[part]}
    got, raised = as_check3(part, mapping)
    assert raised is None
    assert [("`y`" in r.found) for r in rr83(got)] == [False, True]  # the list entry, then `y`


def assembled(p: Pairing) -> BaseException | None:
    """What `assemble` raises for `p` (None when it raises nothing)."""
    try:
        assemble(p)
    except Exception as e:  # noqa: BLE001 (the test says what was raised)
        return e
    return None


@pytest.mark.parametrize("part", PARTS)
def test_assembly_raises_a_clear_error_for_an_unhashable_value(part):
    error = assembled(with_map(part, {"x": ["T1"]}))
    assert isinstance(error, AssemblyError), f"assembly raised {error!r}"
    reasons = [r for r in error.rejections if r.id == "RR-83"]
    assert len(reasons) == 1 and "`x`" in reasons[0].found and "['T1']" in reasons[0].found
    assert reasons[0].required == (
        "every target a name of its kind on the domain side; one process tier per domain tier"
    )


@pytest.mark.parametrize("part", PARTS)
def test_assembly_raises_a_clear_error_for_a_raising_hash(part, armed):
    p = with_map(part, {"x": Hostile(KNOWN[part])})
    armed("hash")
    error = assembled(p)
    armed("none")
    assert isinstance(error, AssemblyError), f"assembly raised {error!r}"
    assert [r.id for r in error.rejections] == ["RR-83"]
    assert "Hostile" in error.rejections[0].found
