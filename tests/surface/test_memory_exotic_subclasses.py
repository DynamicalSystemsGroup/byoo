"""The store of the surface refuses a subclass of a standard kind that is not a plain kind, and holds an exact one.

A fraction, a decimal, a complex number, a date, a time, a duration, an identifier, an address, an interface, a block
of addresses or a path is held as it is when its type is exactly that kind, and a value of a subclass of one (here with a
`__getattribute__` that raises as a trap) is refused with a bounded reason, whether a pairing's operation writes it (a
landing through the surface) or a copy to replace the state holds it: the instance is left at its version, stage, state,
history and trajectory, and no method of the value runs.
"""

from __future__ import annotations

import datetime
import decimal
import fractions
import ipaddress
import pathlib
import uuid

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


def trap(base):
    return type(f"Trap{base.__name__}", (base,), {"__getattribute__": trapped})


KINDS = {
    "a fraction": (lambda: fractions.Fraction(1, 3), lambda: trap(fractions.Fraction)(1, 3)),
    "a decimal": (lambda: decimal.Decimal("1.5"), lambda: trap(decimal.Decimal)("1.5")),
    "a complex number": (lambda: complex(1, 2), lambda: trap(complex)(1, 2)),
    "a time": (
        lambda: datetime.datetime(2026, 12, 23, tzinfo=datetime.UTC),
        lambda: trap(datetime.datetime)(2026, 12, 23, tzinfo=datetime.UTC),
    ),
    "a duration": (lambda: datetime.timedelta(1, 2, 3), lambda: trap(datetime.timedelta)(1, 2, 3)),
    "an identifier": (lambda: uuid.UUID(int=5), lambda: trap(uuid.UUID)(int=5)),
    "a block of addresses": (
        lambda: ipaddress.IPv4Network("10.1.0.0/16"),
        lambda: trap(ipaddress.IPv4Network)("10.1.0.0/16"),
    ),
    "an interface": (
        lambda: ipaddress.IPv6Interface("fe80::5%eth0/64"),
        lambda: trap(ipaddress.IPv6Interface)("fe80::5%eth0/64"),
    ),
    "a path": (lambda: pathlib.PurePosixPath("a/b"), lambda: trap(pathlib.PurePosixPath)("a/b")),
}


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


def writing(make_value):
    def write(copy, params):
        body = dict(params["crate"])
        body["note"] = {"deep": [make_value()]}
        copy.records[params["name"]] = body

    inst = crates_installed(operations={**CRATES_OPERATIONS, "pack": write})
    s = surface(inst, bindings=bindings_for("crates", "crates-1"))
    got = ops.start(s.session(ANA, "crates-1"), "crates", "the first state", SEED["crates"])
    assert type(got).__name__ == "Admitted", got
    return s


@pytest.mark.parametrize("kind", KINDS)
def test_a_landing_whose_operation_writes_a_subclass_of_an_other_standard_kind_is_refused(kind):
    value = KINDS[kind][1]()
    s = writing(lambda: value)
    before = ops.state(s.session(ANA, "crates-1"))
    history = s.store.history("crates-1")
    ARMED[0] = True
    got = caught(
        ops.act, s.session(ANA, "crates-1"), "pack", "land", params={"name": "c9", "crate": crate()}
    )
    ARMED[0] = False
    assert type(got).__name__ == "Refused", type(got).__name__
    r = got.refusal
    assert "not plain data" in r.found
    assert all(0 < len(p) <= TEXT_BOUND and "\n" not in p for p in (r.found, r.where, r.required))
    after = ops.state(s.session(ANA, "crates-1"))
    assert (after.version, after.digest) == (before.version, before.digest)
    assert s.store.history("crates-1") == history
    assert CALLS == []


@pytest.mark.parametrize("kind", KINDS)
def test_a_landing_whose_operation_writes_an_exact_other_standard_kind_keeps_it(kind):
    value = KINDS[kind][0]()
    s = writing(lambda: value)
    got = ops.act(
        s.session(ANA, "crates-1"), "pack", "land", params={"name": "c9", "crate": crate()}
    )
    assert type(got).__name__ == "Landed", type(got).__name__
    kept = s.store.state_at("crates-1", got.version)
    assert kept.records["c9"]["note"]["deep"][0] is value


@pytest.mark.parametrize("kind", KINDS)
def test_a_replacement_whose_copy_holds_a_subclass_of_an_other_standard_kind_changes_nothing(kind):
    store = MemoryStore()
    store.open("i").replace(TrialCopy("s1", {"x": {"type": "book", "note": 1}}), (), ENTRY)
    view = store.open("i")
    version, history = view.version(), store.history("i")
    bad = TrialCopy("moved", {"x": {"type": "book", "note": [KINDS[kind][1]()]}})
    ARMED[0] = True
    err = caught(store.open("i").replace, bad, (), ENTRY)
    ARMED[0] = False
    assert isinstance(err, Refused), type(err).__name__
    assert "not plain data" in err.found
    after = store.open("i")
    assert after.version() == version and after.copy().stage == "s1"
    assert after.copy().records == {"x": {"type": "book", "note": 1}}
    assert store.history("i") == history and len(after.trajectory()) == 1
    assert CALLS == []
