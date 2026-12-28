"""CT-CM-1 (test design 3.1): the command boundary, C-3, C-6 and K-5.

An entry made under the declarations' versions ``{class: 1}`` keeps them, and stays ``intact``, after a later entry is
made under ``{class: 2}``. A redeclaration changes the versions in force for what is made after it, and no
declaration applied between the two edits the earlier entry: the entries are values, and the log is append-only.
"""

from __future__ import annotations

from dataclasses import replace

import phys_kit as kit
import pytest
from functional import base as ex
from functional.base import Who
from logical.examples import minimal
from support.world import EmulatedWorld

CLASS = "document review"
CASE = "d1"
ANA = {"tok-ana": Who("ana", ())}


@pytest.fixture
def versioned(monkeypatch):
    monkeypatch.setattr(kit, "Store", kit.VersionedStore)


def desk(decl, version: str) -> kit.Run:
    run = kit.Run(
        decl, EmulatedWorld({(CASE, "text"): "", (CASE, "note"): ""}), None, ANA, {CASE: None}
    )
    run.store.versions[CLASS] = version
    return run


def test_an_entry_keeps_the_versions_it_was_made_under_and_stays_intact_after_a_later_one_under_the_next(
    versioned,
):
    run = desk(minimal.review(), "1")
    run.resolve("ana", "write", CASE, {"text": "one"})
    earlier = tuple(run.store.entries)
    snapshot = [(z.env, dict(z.payload)) for z in earlier]
    assert earlier and {tuple(z.env.versions.items()) for z in earlier} == {((CLASS, "1"),)}
    run.store.versions[CLASS] = "2"  # the declarations are applied again, in place
    run.resolve("ana", "write", CASE, {"text": "two"})
    later = run.store.entries[len(earlier) :]
    assert later and {tuple(z.env.versions.items()) for z in later} == {((CLASS, "2"),)}
    assert tuple(run.store.entries[: len(earlier)]) == earlier  # nothing was edited or reordered
    assert [(z.env, dict(z.payload)) for z in earlier] == snapshot
    assert {z.env.versions[CLASS] for z in earlier} == {"1"}
    assert all(ex.intact(z) for z in run.store.entries)


def test_a_class_redeclared_between_two_runs_leaves_the_earlier_entries_as_they_were(versioned):
    first = desk(minimal.review(), "1")
    first.resolve("ana", "write", CASE, {"text": "one"})
    kept = tuple(first.store.entries)
    snapshot = [(z.env.id, z.env.hash, dict(z.env.versions)) for z in kept]
    redeclared = replace(
        minimal.review(coupled=False), name=CLASS
    )  # another declaration of the class
    second = desk(redeclared, "2")
    second.resolve("ana", "write", CASE, {"text": "one"})
    assert [(z.env.id, z.env.hash, dict(z.env.versions)) for z in kept] == snapshot
    assert all(ex.intact(z) and z.env.versions == {CLASS: "1"} for z in kept)
    assert all(ex.intact(z) and z.env.versions == {CLASS: "2"} for z in second.store.entries)


def test_the_versions_are_covered_by_the_hash_so_the_same_event_under_the_next_version_is_another_entry():
    event = ex.Event("actuation", CASE, 0, Who("ana", ()), None, {"x": 1})
    one, two = ex.entry(event, versions={CLASS: "1"}), ex.entry(event, versions={CLASS: "2"})
    assert one.env.hash != two.env.hash and one.env.id != two.env.id
    assert not ex.intact(
        replace(one, env=replace(one.env, versions={CLASS: "2"}))
    )  # relabelled: not intact


def test_an_entry_does_not_share_the_mapping_of_the_versions_in_force():
    in_force = {CLASS: "1"}
    z = ex.entry(ex.Event("actuation", CASE, 0, None, None, {}), versions=in_force)
    in_force[CLASS] = "2"
    assert z.env.versions == {CLASS: "1"} and ex.intact(z)
