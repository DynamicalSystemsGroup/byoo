"""The in-memory store holds a subclass of a plain kind as the plain kind, as the base's own port does.

A pairing's operation may write a value of a subclass of a plain kind (a mapping, a list, a set, a text, a number, a
member of an enumeration) into the state: the store keeps the plain kind, read by the base type's own operations, so
no method of the subclass runs, the state it reads back and the state it kept at a version are plain, and the digest
of the state is that of the plain value. A value of no plain kind is still refused (`test_memory_held_kinds.py`).
"""

from __future__ import annotations

import enum

import pytest
from byoo_surface.layer import operations as ops
from entries_kit import CRATES_OPERATIONS, crate
from surface_kit import ANA, SEED, bindings_for, crates_installed, surface

from byoo.step.state import state_version

CALLS: list[str] = []


def loud(name):
    def method(self, *a, **k):
        CALLS.append(name)
        raise RuntimeError(f"{name} ran")

    return method


def subclass(base):
    return type(
        f"Loud{base.__name__}",
        (base,),
        {
            m: loud(m)
            for m in [
                "__iter__",
                "__len__",
                "__getitem__",
                "__repr__",
                "__str__",
                "__deepcopy__",
                "__reduce_ex__",
                "items",
            ]
        },
    )


class Letters(enum.StrEnum):
    RED = "red"


KINDS = {
    "a mapping": (lambda: subclass(dict)(a=1), {"a": 1}),
    "a list": (lambda: subclass(list)([1, 2]), [1, 2]),
    "a set": (lambda: subclass(set)({1, 2}), {1, 2}),
    "a text": (lambda: subclass(str)("red"), "red"),
    "a whole number": (lambda: subclass(int)(3), 3),
    "a member of an enumeration": (lambda: Letters.RED, "red"),
}


@pytest.fixture(autouse=True)
def clean():
    del CALLS[:]
    yield
    del CALLS[:]


@pytest.mark.parametrize("kind", KINDS)
def test_a_landing_whose_operation_writes_a_subclass_keeps_the_plain_kind(kind):
    make_value, plain = KINDS[kind]

    def write(copy, params):
        body = dict(params["crate"])
        body["note"] = {"deep": [make_value()]}
        copy.records[params["name"]] = body

    inst = crates_installed(operations={**CRATES_OPERATIONS, "pack": write})
    s = surface(inst, bindings=bindings_for("crates", "crates-1"))
    assert (
        type(ops.start(s.session(ANA, "crates-1"), "crates", "first", SEED["crates"])).__name__
        == "Admitted"
    )
    del CALLS[:]
    got = ops.act(
        s.session(ANA, "crates-1"), "pack", "land", params={"name": "c9", "crate": crate()}
    )
    assert type(got).__name__ == "Landed", type(got).__name__
    kept = s.store.state_at("crates-1", got.version)
    note = kept.records["c9"]["note"]["deep"][0]
    assert type(note) is type(plain) and note == plain
    read = ops.state(s.session(ANA, "crates-1"))
    assert read.digest == state_version(kept.stage, kept.records)
    assert CALLS == []
