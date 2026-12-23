"""The store of the surface holds a date and time with a zone that is none, `timezone` or `ZoneInfo`, and refuses any other.

A pairing's operation may write a date and time (or a time of day) whose zone is exactly `datetime.timezone` or exactly
`zoneinfo.ZoneInfo`: a landing keeps it as it is, the state read back holds the same value, a replacement of the state
and a kept trial hold it too. A zone of any other kind (a subclass of `ZoneInfo`, one of the author's) is refused for the
ZONE, with a bounded reason, and no method of the zone runs: the instance is left as it was; a kept trial, which is
copied leniently, leaves it as it is.
"""

from __future__ import annotations

import datetime
import zoneinfo

import pytest
from byoo_surface.layer import operations as ops
from byoo_surface.layer.memory import MemoryStore
from entries_kit import CRATES_OPERATIONS, crate
from surface_kit import ANA, SEED, bindings_for, crates_installed, surface

from byoo.records.kinds import Refused
from byoo.shown import TEXT_BOUND
from byoo.step import TrajectoryEntry, TrialCopy

CALLS: list[str] = []
ARMED = [False]
ENTRY = TrajectoryEntry("put", "Kim", "keeper", None, "2026-12-23T00:00:00Z")


def trapped(self, name):
    if ARMED[0]:
        CALLS.append(name)
        raise RuntimeError(f"attribute {name} read")
    return object.__getattribute__(self, name)


class Hostile(zoneinfo.ZoneInfo):
    __getattribute__ = trapped


class Author(datetime.tzinfo):
    __getattribute__ = trapped


ACCEPTED = {
    "a fixed offset": datetime.timezone(datetime.timedelta(hours=2)),
    "a named zone": zoneinfo.ZoneInfo("Europe/Paris"),
}
REFUSED = {"a subclass of a named zone": lambda: Hostile("UTC"), "a zone of the author's": Author}


@pytest.fixture(autouse=True)
def clean():
    ARMED[0] = False
    del CALLS[:]
    yield
    ARMED[0] = False
    del CALLS[:]


def caught(fn, *args, **kw):
    try:
        return fn(*args, **kw)
    except Exception as err:  # noqa: BLE001 (the test says what was raised)
        return err


def writing(value):
    def write(copy, params):
        body = dict(params["crate"])
        body["note"] = {"deep": [value]}
        copy.records[params["name"]] = body

    inst = crates_installed(operations={**CRATES_OPERATIONS, "pack": write})
    s = surface(inst, bindings=bindings_for("crates", "crates-1"))
    got = ops.start(s.session(ANA, "crates-1"), "crates", "the first state", SEED["crates"])
    assert type(got).__name__ == "Admitted", got
    return s


@pytest.mark.parametrize("zone", ACCEPTED.values(), ids=ACCEPTED)
def test_a_landing_that_writes_a_value_with_such_a_zone_keeps_it(zone):
    value = datetime.datetime(2026, 1, 1, 7, 5, fold=1, tzinfo=zone)
    s = writing(value)
    got = ops.act(
        s.session(ANA, "crates-1"), "pack", "land", params={"name": "c9", "crate": crate()}
    )
    assert type(got).__name__ == "Landed", type(got).__name__
    kept = s.store.state_at("crates-1", got.version).records["c9"]["note"]["deep"][0]
    assert kept == value and kept.tzinfo is zone and kept.fold == 1
    read = s.store.open("crates-1").copy().records["c9"]["note"]["deep"][0]
    assert read == value and read.tzinfo is zone


@pytest.mark.parametrize("zone", ACCEPTED.values(), ids=ACCEPTED)
def test_a_replacement_and_a_kept_trial_hold_a_value_with_such_a_zone(zone):
    value = datetime.time(7, 5, tzinfo=zone)
    store = MemoryStore()
    store.open("i").replace(TrialCopy("s", {"x": {"type": "book", "note": [value]}}), (), ENTRY)
    assert store.open("i").copy().records["x"]["note"][0].tzinfo is zone
    store.keep_trial("i", "h", {"trial": {"v": [value]}})
    assert store.kept_trial("i", "h")["trial"]["v"][0].tzinfo is zone
    assert store.kept_trials("i")[0][1]["trial"]["v"][0].tzinfo is zone


@pytest.mark.parametrize("make_zone", REFUSED.values(), ids=REFUSED)
def test_a_landing_that_writes_a_value_with_any_other_zone_is_refused_for_the_zone(make_zone):
    zone = make_zone()
    s = writing(datetime.datetime(2026, 1, 1, tzinfo=zone))
    before = ops.state(s.session(ANA, "crates-1"))
    history = s.store.history("crates-1")
    ARMED[0] = True
    got = caught(
        ops.act, s.session(ANA, "crates-1"), "pack", "land", params={"name": "c9", "crate": crate()}
    )
    ARMED[0] = False
    assert type(got).__name__ == "Refused", type(got).__name__
    r = got.refusal
    assert "a time zone of kind" in r.found and "`datetime`" not in r.found
    assert all(0 < len(p) <= TEXT_BOUND and "\n" not in p for p in (r.found, r.where, r.required))
    after = ops.state(s.session(ANA, "crates-1"))
    assert (after.version, after.digest) == (before.version, before.digest)
    assert s.store.history("crates-1") == history and CALLS == []


@pytest.mark.parametrize("make_zone", REFUSED.values(), ids=REFUSED)
def test_a_replacement_with_any_other_zone_changes_nothing_and_a_kept_trial_leaves_it_as_it_is(
    make_zone,
):
    zone = make_zone()
    value = datetime.time(7, 5, tzinfo=zone)
    store = MemoryStore()
    store.open("i").replace(TrialCopy("s", {"x": {"type": "book", "note": 1}}), (), ENTRY)
    ARMED[0] = True
    err = caught(
        store.open("i").replace,
        TrialCopy("t", {"x": {"type": "book", "note": [value]}}),
        (),
        ENTRY,
    )
    ARMED[0] = False
    assert isinstance(err, Refused) and "a time zone of kind" in err.found
    assert store.open("i").copy().stage == "s"
    ARMED[0] = True
    caught(store.keep_trial, "i", "h", {"trial": {"v": [value]}})
    got = caught(store.kept_trial, "i", "h")
    ARMED[0] = False
    assert got["trial"]["v"][0] is value and CALLS == []
