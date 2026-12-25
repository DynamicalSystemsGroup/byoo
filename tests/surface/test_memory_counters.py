"""The store of the surface holds an exact counter as a counter, and a subclass of one as a plain mapping.

A counter is a standard container the author has no method in: a landing whose operation writes one keeps a counter, the
state read back and the state kept at a version hold a counter that shares nothing with what the store holds, a
replacement of the state holds it, and a kept trial holds it; a subclass of a counter is a plain mapping in all of them.
"""

from __future__ import annotations

import collections

from byoo_surface.layer import operations as ops
from byoo_surface.layer.memory import MemoryStore
from entries_kit import CRATES_OPERATIONS, crate
from surface_kit import ANA, SEED, bindings_for, crates_installed, surface

from byoo.step import TrajectoryEntry, TrialCopy

ENTRY = TrajectoryEntry("put", "Kim", "keeper", None, "2026-12-23T00:00:00Z")


class Tally(collections.Counter):
    pass


def test_a_landing_whose_operation_writes_a_counter_keeps_a_counter():
    def write(copy, params):
        body = dict(params["crate"])
        body["note"] = {"deep": [collections.Counter(a=2)], "sub": Tally(b=1)}
        copy.records[params["name"]] = body

    inst = crates_installed(operations={**CRATES_OPERATIONS, "pack": write})
    s = surface(inst, bindings=bindings_for("crates", "crates-1"))
    ops.start(s.session(ANA, "crates-1"), "crates", "first", SEED["crates"])
    got = ops.act(
        s.session(ANA, "crates-1"), "pack", "land", params={"name": "c9", "crate": crate()}
    )
    assert type(got).__name__ == "Landed", type(got).__name__
    kept = s.store.state_at("crates-1", got.version).records["c9"]["note"]
    assert type(kept["deep"][0]) is collections.Counter and kept["deep"][0] == {"a": 2}
    assert type(kept["sub"]) is dict and kept["sub"] == {"b": 1}
    read = s.store.open("crates-1").copy().records["c9"]["note"]
    assert type(read["deep"][0]) is collections.Counter
    read["deep"][0]["z"] = 1
    assert "z" not in s.store.open("crates-1").copy().records["c9"]["note"]["deep"][0]


def test_a_replacement_and_a_kept_trial_hold_a_counter():
    store = MemoryStore()
    counter = collections.Counter("aab")
    store.open("i").replace(TrialCopy("s", {"x": {"type": "book", "note": [counter]}}), (), ENTRY)
    held = store.open("i").copy().records["x"]["note"][0]
    assert type(held) is collections.Counter and held == counter and held is not counter
    store.keep_trial("i", "h", {"trial": {"v": [counter]}})
    assert type(store.kept_trial("i", "h")["trial"]["v"][0]) is collections.Counter
    assert type(store.kept_trials("i")[0][1]["trial"]["v"][0]) is collections.Counter
