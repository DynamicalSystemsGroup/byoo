"""SN-20 (U3-23, OP-11; F-11): the one after-write hook, and a product that is not current in the result.

A service registers observers on its surface (`Surface.observe`). After every successful write, whatever
the operation and whatever the store, each observer is called once per version written with the session and
the new version, so an exporter can read that version again through the layer. An observer answers None
when the product is current, or a `NotCurrent`; one that raises is reported as a `NotCurrent` with the
exception. Either way the operation's result carries it (`not_current`), and the landing stands: an
observer never undoes a write, and its report is never dropped. No store is wrapped: the surface's store is
the store itself, with every capability it has.

The write paths are not listed by hand. Every public operation of the package (`refusals.answers` keeps
them) is classified here as a read or a write, and an operation in neither fails a test; every write path is
run over the in-memory store and the git store (the two acts that resolve an outside change only over the
git store, the one store with an outside), and between them they reach every write entry of the store
protocol.
"""

from __future__ import annotations

import dataclasses
import importlib
import pkgutil
from pathlib import Path

import byoo_surface
import pytest
from byoo_surface.layer import bulk, flags, promote, refusals
from byoo_surface.layer import operations as ops
from byoo_surface.layer import snapshot as snap
from byoo_surface.layer.memory import MemoryStore, MemoryView
from byoo_surface.layer.migrate import Revised, migrate
from byoo_surface.layer.refusals import NotCurrent
from byoo_surface.layer.session import OBSERVER_DEPTH
from byoo_surface.layer.store import View
from byoo_surface.stores import outside
from byoo_surface.stores.git import GitStore, GitView
from entries_kit import waiver_params
from sets_kit import started as sets_started
from surface_kit import ANA, BO, BOT, SEED, bindings_for, crate, crates_installed, surface

from byoo.step import TrialPort

STORES = ("memory", "git")


def _store(kind: str, tmp: Path):
    return MemoryStore() if kind == "memory" else GitStore(tmp / "repos")


def _crates(kind, tmp, *extra, instance="hook-1", start=True, **grants):
    s = surface(
        crates_installed(),
        *extra,
        bindings=bindings_for("crates", instance, **grants),
        store=_store(kind, tmp),
    )
    if start:
        got = ops.start(s.session(ANA, instance), "crates", "the first state", SEED["crates"])
        assert isinstance(got, ops.Admitted), got
    return s, instance


# ---- every write path, as (surface, instance, run) --------------------------------------------------


def _start(kind, tmp):
    s, instance = _crates(kind, tmp, start=False)
    return s, instance, lambda: ops.start(s.session(ANA, instance), "crates", "first", "two")


def _land(kind, tmp):
    s, instance = _crates(kind, tmp)
    params = {"name": "c5", "crate": crate()}
    return s, instance, lambda: ops.act(s.session(ANA, instance), "pack", "land", params=params)


def _land_a_trial(kind, tmp):
    s, instance = _crates(kind, tmp)
    tried = ops.act(
        s.session(ANA, instance), "load_all", "trial", params={"crates": {"c3": crate()}}
    )
    assert isinstance(tried, ops.Tried), tried
    stamp = {"stamp": "Ana stamps c3"}
    return (
        s,
        instance,
        lambda: ops.act(s.session(ANA, instance), "load_all", "land", tried.handle, stamp),
    )


def _waive(kind, tmp):
    s, instance = _crates(kind, tmp)
    words = {"words": "paint ordered"}
    params = waiver_params("crate-colour", "c2")
    return (
        s,
        instance,
        lambda: ops.act(s.session(BO, instance), "excuse", "land", None, words, params),
    )


def _snapshot(kind, tmp):
    s, instance = _crates(kind, tmp)
    return s, instance, lambda: snap.snapshot(s.session(ANA, instance), "one", "kept")


def _return(kind, tmp):
    s, instance = _crates(kind, tmp)
    assert isinstance(snap.snapshot(s.session(ANA, instance), "one", "kept"), ops.Admitted)
    params = {"name": "c5", "crate": crate()}
    assert isinstance(ops.act(s.session(ANA, instance), "pack", "land", params=params), ops.Landed)
    return s, instance, lambda: snap.return_to(s.session(ANA, instance), "one", "back")


def _migrate(kind, tmp):
    revision = Revised.of(crates_installed(), name="crates-2", versions={"process": "2"})
    s, instance = _crates(kind, tmp, revision)
    return s, instance, lambda: migrate(s.session(ANA, instance), "crates-2", "move on")


def _sets(kind, tmp):
    return sets_started(store=_store(kind, tmp))


def _bulk_land(kind, tmp):
    s, instance = _sets(kind, tmp)
    c = {"type": "crate", "status": "open", "weight": 3, "colour": "red"}
    tried = bulk.trial(
        s.session(BOT, instance), (bulk.Candidate("stow", {"record": "c7", "crate": c}),)
    )
    assert tried.lands, tried
    return s, instance, lambda: bulk.land(s.session(BOT, instance), tried.handles)


def _signoff(kind, tmp):
    s, instance = _sets(kind, tmp)
    return s, instance, lambda: flags.signoff(s.session(ANA, instance), "endorse", {"sign": "Ana"})


def _promote(kind, tmp):
    s, instance = _sets(kind, tmp)
    tried = promote.trial(s.session(BOT, instance), "lift", ["s1"])
    assert tried.handle, tried
    return s, instance, lambda: promote.land(s.session(ANA, instance), tried.handle, {"stamp": "A"})


def _outside(kind, tmp):
    from test_outside_change import GRANTS, INSTANCE, _outsider, _set_crate

    s, instance = _crates(kind, tmp, instance=INSTANCE, ana=GRANTS)
    _outsider(s, tmp, _set_crate("c1", crate(weight=9)))
    return s, instance


def _admit_outside(kind, tmp):
    s, instance = _outside(kind, tmp)
    return s, instance, lambda: outside.admit_outside(s.session(ANA, instance), "corrected")


def _return_to_written(kind, tmp):
    s, instance = _outside(kind, tmp)
    return s, instance, lambda: outside.return_to_written(s.session(ANA, instance), "undone")


WRITES = {
    "byoo_surface.layer.operations.start": (_start,),
    "byoo_surface.layer.operations.act": (_land, _land_a_trial, _waive),
    "byoo_surface.layer.snapshot.snapshot": (_snapshot,),
    "byoo_surface.layer.snapshot.return_to": (_return,),
    "byoo_surface.layer.migrate.migrate": (_migrate,),
    "byoo_surface.layer.bulk.land": (_bulk_land,),
    "byoo_surface.layer.flags.signoff": (_signoff,),
    "byoo_surface.layer.promote.land": (_promote,),
    "byoo_surface.stores.outside.admit_outside": (_admit_outside,),
    "byoo_surface.stores.outside.return_to_written": (_return_to_written,),
}
"""Every public operation that writes, and the ways it writes."""

GIT_ONLY = {_admit_outside, _return_to_written}

READS = {
    f"byoo_surface.layer.{name}"
    for name in (
        "operations.entries",
        "operations.attributes",
        "operations.describe",
        "operations.state",
        "operations.findings",
        "operations.outstanding",
        "operations.trajectory",
        "operations.pairing_version",
        "operations.whoami",
        "operations.read",
        "snapshot.snapshots",
        "snapshot.snapshot_read",
        "migrate.migrate_look",
        "bulk.trial",
        "flags.listed",
        "promote.trial",
        "promote.deliverable",
        "product.export",
        "product.product",
        "staleness.stale",
    )
}
"""Every public operation that writes no state (a trial keeps side data only)."""

PATHS = [
    pytest.param(kind, drive, id=f"{drive.__name__.strip('_')}-{kind}")
    for drives in WRITES.values()
    for drive in drives
    for kind in STORES
    if kind == "git" or drive not in GIT_ONLY
]


def _library_modules() -> list[str]:
    """The package's importable library modules: every module but an entry point (`__main__`), which runs
    a program when imported."""
    found = pkgutil.walk_packages(byoo_surface.__path__, byoo_surface.__name__ + ".")
    return [m.name for m in found if m.name.rsplit(".", 1)[-1] != "__main__"]


def _public_operations() -> set[str]:
    for name in _library_modules():
        importlib.import_module(name)
    return {f"{f.__module__}.{f.__qualname__}" for f in refusals.ANSWERED}


def test_SN20_the_walk_takes_every_library_module_and_no_entry_point():
    names = _library_modules()
    every = [m.name for m in pkgutil.walk_packages(byoo_surface.__path__, "byoo_surface.")]
    entry_points = [n for n in every if n.endswith(".__main__")]
    assert entry_points  # the package has entry points, and the walk leaves each out
    assert sorted(names) == sorted(n for n in every if n not in entry_points)
    assert "byoo_surface.layer.operations" in names and "byoo_surface.stores.outside" in names


def test_SN20_every_public_operation_is_classified_as_a_read_or_a_write():
    found = _public_operations()
    assert not set(WRITES) & READS
    assert found == set(WRITES) | READS, (found - set(WRITES) - READS, set(WRITES) | READS - found)


def _version(s, instance):
    return s.store.open(instance).version() if kind_of(s) == "memory" else s.store.head(instance)


def kind_of(s):
    return "memory" if isinstance(s.store, MemoryStore) else "git"


def _carried(got) -> tuple[NotCurrent, ...]:
    return got.not_current


@pytest.mark.parametrize("kind, drive", PATHS)
def test_SN20_every_write_path_calls_the_hook_with_the_new_version_and_reports_it(
    kind, drive, tmp_path
):
    s, instance, run = drive(kind, tmp_path)
    seen = []

    def observer(session, version):
        seen.append((session.instance, version, session.surface is s))
        return NotCurrent(version, "probe", "the probe's product is behind")

    s.observe(observer)
    before = _version(s, instance)
    got = run()
    after = _version(s, instance)
    assert after != before, got  # the operation wrote
    assert seen and seen[-1] == (instance, after, True), (seen, after)
    assert len({v for _, v, _ in seen}) == len(seen)  # once per version written
    carried = _carried(got)
    assert [n.version for n in carried] == [v for _, v, _ in seen]
    assert all(n.reason == "the probe's product is behind" for n in carried)


@pytest.mark.parametrize("kind, drive", PATHS)
def test_SN20_an_observer_that_raises_is_reported_and_never_undoes_the_landing(
    kind, drive, tmp_path
):
    s, instance, run = drive(kind, tmp_path)

    def failing(session, version):
        raise RuntimeError("the build ran out of room")

    s.observe(failing)
    s.observe(lambda session, version: None)  # a current product reports nothing
    before = _version(s, instance)
    got = run()
    after = _version(s, instance)
    assert after != before  # the landing stands
    carried = _carried(got)
    assert carried and carried[-1].version == after
    assert all("the build ran out of room" in n.reason for n in carried)
    assert all("RuntimeError" in n.reason for n in carried)
    encoded = refusals.encode(got)
    assert encoded["outcome"] == refusals.RESULT
    assert encoded["value"]["not_current"][-1]["version"] == after


def test_SN20_with_no_observer_the_result_reports_nothing(tmp_path):
    _s, _instance, run = _land("memory", tmp_path)
    assert run().not_current == ()


def test_SN20_a_read_calls_no_observer(tmp_path):
    s, instance = _crates("git", tmp_path)
    seen = []
    s.observe(lambda session, version: seen.append(version))
    for read in (ops.state, ops.findings, ops.trajectory, ops.outstanding, snap.snapshots):
        read(s.session(ANA, instance))
    assert seen == []


def test_SN20_no_store_is_wrapped_and_every_capability_stays_visible(tmp_path):
    store = GitStore(tmp_path / "repos")
    s = surface(crates_installed(), bindings=bindings_for("crates", "x"), store=store)
    s.observe(lambda session, version: None)
    assert s.store is store
    assert type(s.session(ANA, "x").view()) is GitView
    for name in ("state_at", "records_at", "settings_at", "known", "snapshots", "head"):
        assert callable(getattr(s.store, name)), name


def test_SN20_the_write_paths_reach_every_write_entry_of_the_store_protocol(monkeypatch, tmp_path):
    entries = {"replace"} | {
        n
        for n, v in vars(View).items()
        if callable(v) and not n.startswith("_") and n not in vars(TrialPort)
    }
    assert entries == {"replace", "replace_whole"}
    reached = set()
    for cls in (MemoryView, GitView):
        for name in entries:
            original = getattr(cls, name)

            def spy(view, *args, _name=name, _original=original):
                reached.add((view.__class__.__name__, _name))
                return _original(view, *args)

            monkeypatch.setattr(cls, name, spy)
    for i, (kind, drive) in enumerate(p.values for p in PATHS):
        (tmp_path / str(i)).mkdir()
        _s, _, run = drive(kind, tmp_path / str(i))
        run()
    assert {n for _, n in reached} == entries
    assert {c for c, _ in reached} >= {"MemoryView", "GitView"}


def test_SN20_a_migration_reports_both_its_writes(tmp_path):
    s, _instance, run = _migrate("memory", tmp_path)
    s.observe(lambda session, version: NotCurrent(version, "probe", "behind"))
    got = run()
    assert len(got.not_current) == 2  # the snapshot taken first, then the migration
    assert got.not_current[-1].version == got.admitted.version
    assert got.not_current[0].version == got.taken.version
    assert dataclasses.is_dataclass(got)


def test_SN20_an_outcome_with_no_place_for_the_reports_carries_them_beside_it(tmp_path):
    s, instance = _crates("memory", tmp_path)
    s.observe(lambda session, version: NotCurrent(version, "probe", "behind"))
    session = s.session(ANA, instance)
    with session.answering():
        view = session.view()
        view.version()
        last = ops.trajectory(s.session(ANA, instance)).entries[-1]
        view.replace(view.copy(), (), last)
        got = session.settle("an outcome with no field for them")
    assert isinstance(got, refusals.Answered)
    assert got.outcome == "an outcome with no field for them"
    assert [n.version for n in got.not_current] == [view.written]
    encoded = refusals.encode(got)
    assert encoded["value"] == got.outcome and encoded["not_current"][0]["version"] == view.written


# ---- the hook's limits and the reports that must not be lost ---------------------------------------


def test_SN20_every_observer_s_report_appears(tmp_path):
    s, _instance, run = _land("memory", tmp_path)
    s.observe(lambda session, version: NotCurrent(version, "first", "the first is behind"))
    s.observe(lambda session, version: NotCurrent(version, "second", "the second is behind"))
    got = run()
    assert [n.reason for n in got.not_current] == ["the first is behind", "the second is behind"]


def test_SN20_a_session_used_for_two_landings_reports_each_only_its_own_version(tmp_path):
    s, instance = _crates("memory", tmp_path)
    s.observe(lambda session, version: NotCurrent(version, "probe", "behind"))
    session = s.session(ANA, instance)
    first = ops.act(session, "pack", "land", params={"name": "c5", "crate": crate()})
    second = ops.act(session, "pack", "land", params={"name": "c6", "crate": crate()})
    assert [n.version for n in first.not_current] == [first.version]
    assert [n.version for n in second.not_current] == [second.version]


def test_SN20_a_migration_refused_after_its_snapshot_still_reports_the_snapshot(
    monkeypatch, tmp_path
):
    from byoo_surface.layer import migrate as migrating
    from byoo_surface.layer.refusals import VERSION_MOVED, stop

    s, instance, run = _migrate("memory", tmp_path)
    s.observe(lambda session, version: NotCurrent(version, "probe", "behind"))

    def moved(*args, **kwargs):
        raise stop(VERSION_MOVED, "moved under the migration", "here", "a new look")

    monkeypatch.setattr(migrating, "admit", moved)
    before = _version(s, instance)
    got = run()
    after = _version(s, instance)
    assert after != before  # the snapshot was written
    assert isinstance(got, refusals.Answered), got
    assert isinstance(got.outcome, refusals.SurfaceError) and got.outcome.kind == VERSION_MOVED
    assert [n.version for n in got.not_current] == [after]


def test_SN20_an_observer_writing_in_the_same_session_is_reported_at_its_next_operation(tmp_path):
    s, instance = _crates("memory", tmp_path)
    session = s.session(ANA, instance)
    made = []

    def writer(sess, version):
        if not made:
            got = ops.act(sess, "pack", "land", params={"name": "c8", "crate": crate()})
            made.append(got.version)
        return NotCurrent(version, "writer", "behind")

    s.observe(writer)
    first = ops.act(session, "pack", "land", params={"name": "c5", "crate": crate()})
    assert [n.version for n in first.not_current] == [first.version]
    second = ops.state(session)
    assert isinstance(second, refusals.Answered)
    assert [n.version for n in second.not_current] == made


def test_SN20_an_observer_writing_through_new_sessions_does_not_recurse_without_bound(tmp_path):
    s, instance = _crates("memory", tmp_path)
    writes = []

    def writer(session, version):
        got = ops.act(
            s.session(ANA, instance),
            "pack",
            "land",
            params={"name": f"w{len(writes)}", "crate": crate()},
        )
        writes.append(got)

    s.observe(writer)
    got = ops.act(s.session(ANA, instance), "pack", "land", params={"name": "c5", "crate": crate()})
    assert isinstance(got, ops.Landed)
    assert len(writes) == OBSERVER_DEPTH  # one write at each depth the hook calls observers
    deepest = [n for w in writes for n in w.not_current if n.observer == "observer-recursion"]
    deepest += [n for n in got.not_current if n.observer == "observer-recursion"]
    assert deepest and all("recursion" in n.reason for n in deepest)
    # the depth is restored: a fresh landing after the capped one calls the observers as fully again
    writes.clear()
    again = ops.act(
        s.session(ANA, instance), "pack", "land", params={"name": "c6", "crate": crate()}
    )
    assert isinstance(again, ops.Landed)
    assert len(writes) == OBSERVER_DEPTH
