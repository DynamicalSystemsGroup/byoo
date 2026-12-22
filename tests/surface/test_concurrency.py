"""R-10 (F-4, UC-3 (ii) to (iv)): concurrent writers over the shared store.

Two writers trial from the same state version, each through its own client: a client is a separate surface
(its own layer, its own sessions and its own store object over the same stored content). The first lands. The
second is refused as the base's `STATE_CHANGED`, the state is unchanged (hashed before and after the refusal),
and the refusal says what changed (the acts landed since its trial, beside it) and that a new trial is
required. The second then trials again and lands. Both landings, and every earlier signature and waiver, are
intact and in order.

Run on the local store (the in-memory store, two surfaces over one store object) and on the shared store (the
git store: a repository in a temporary directory, which is the disposable environment: no account, no
charge). On the git store the race is also run between two real operating-system processes, each with its
own surface and store object over one repository, many rounds over, so that the conditional move of the
version ref (and not luck of timing) decides who lands; and single-process interleavings pin the view: a view
reads the version it first read, and its write lands only if the instance is still there.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path

import pytest
from byoo_surface.layer import admission
from byoo_surface.layer import operations as ops
from byoo_surface.layer.memory import MemoryStore
from byoo_surface.layer.refusals import BAD_ARGUMENTS, Refused, SurfaceError, data
from byoo_surface.layer.store import Intent, VersionMoved, digest
from byoo_surface.stores import git as gitstore
from byoo_surface.stores.git import GitStore
from entries_kit import waiver_params, words_of
from surface_kit import ANA, BO, SEED, bindings_for, crate, kind_installed, surface

from byoo.step import StepRefusalKind, TrialCopy

HERE = Path(__file__).resolve().parent
INSTANCE = "crates-shared"


# ---- clients over one store -------------------------------------------------------------------------


def _stores(kind: str, root: Path):
    """Two store objects over the same stored content: one for each client."""
    if kind == "memory":
        one = MemoryStore()
        return one, one
    return GitStore(root), GitStore(root)


def _client(store):
    return surface(kind_installed("crates"), bindings=bindings_for("crates", INSTANCE), store=store)


def _pair(kind: str, root: Path):
    """Two clients (each its own surface) on one instance, started by Ana from the crates seed."""
    one, two = _stores(kind, root)
    a, b = _client(one), _client(two)
    got = ops.start(a.session(ANA, INSTANCE), "crates", "the first state", SEED["crates"])
    assert isinstance(got, ops.Admitted), got
    return a, b


def _hash(s) -> str:
    """The whole held state: stage, X_D, version, X_P and the trajectory."""
    session = s.session(ANA, INSTANCE)
    st = ops.state(session)
    t = ops.trajectory(session)
    blob = json.dumps(data([st, t.entries, t.process_records]), sort_keys=True)
    return hashlib.sha256(blob.encode()).hexdigest()


def _earlier(a):
    """An earlier signature and an earlier waiver, landed by Ana."""
    session = a.session(ANA, INSTANCE)
    tried = ops.act(session, "load_all", "trial", None, {}, {"crates": {"c3": crate()}})
    assert isinstance(tried, ops.Tried), tried
    signed = ops.act(session, "load_all", "land", tried.handle, {"stamp": "Ana stamps c3"}, None)
    assert isinstance(signed, ops.Landed), signed
    words = words_of("crate-colour", "c2", "the paint is coming")
    params = waiver_params("crate-colour", "c2")
    waived = ops.act(session, "excuse", "land", None, {"words": words}, params)
    assert isinstance(waived, ops.Landed), waived
    return words


STORES = ("memory", "git")


@pytest.mark.parametrize("kind", STORES)
def test_R10_two_writers_from_one_version_the_second_is_refused_then_trials_again_and_lands(
    kind, tmp_path
):
    a, b = _pair(kind, tmp_path)
    words = _earlier(a)
    ana, bo = a.session(ANA, INSTANCE), b.session(BO, INSTANCE)
    t_ana = ops.act(ana, "pack", "trial", None, {}, {"name": "c5", "crate": crate()})
    t_bo = ops.act(bo, "pack", "trial", None, {}, {"name": "c6", "crate": crate()})
    assert t_ana.trial.version == t_bo.trial.version  # one state version

    first = ops.act(ana, "pack", "land", t_ana.handle, {}, None)
    assert isinstance(first, ops.Landed), first

    before = _hash(b)
    second = ops.act(bo, "pack", "land", t_bo.handle, {}, None)
    assert _hash(b) == before == _hash(a)  # the refusal changed nothing, seen by either client
    assert isinstance(second, Refused), second
    assert second.refusal.kind is StepRefusalKind.STATE_CHANGED
    assert "new trial" in second.refusal.required
    assert [(x.action, x.actor) for x in second.since] == [("pack", "Ana")]  # what changed
    assert "c6" not in ops.state(bo).records

    again = ops.act(bo, "pack", "trial", None, {}, {"name": "c6", "crate": crate()})
    landed = ops.act(bo, "pack", "land", again.handle, {}, None)
    assert isinstance(landed, ops.Landed), landed

    for s, who in ((a, ANA), (b, BO)):
        t = ops.trajectory(s.session(who, INSTANCE))
        assert [(e.action, e.actor) for e in t.entries] == [
            ("@start", "Ana"),
            ("load_all", "Ana"),
            ("excuse", "Ana"),
            ("pack", "Ana"),
            ("pack", "Bo"),
        ]
        signed = [p for p in t.process_records if p.attests]
        assert [(p.name, p.content, p.actor) for p in signed] == [("stamp", "Ana stamps c3", "Ana")]
        assert [p.content for p in t.process_records if p.action == "excuse"] == [words]
        reported = {
            (r.finding.id, r.finding.record): r
            for r in ops.findings(s.session(who, INSTANCE)).findings
        }
        assert reported[("crate-colour", "c2")].waived
        assert {"c1", "c2", "c3", "c5", "c6"} <= set(ops.state(s.session(who, INSTANCE)).records)


# ---- single-process interleavings: the pinned view ---------------------------------------------------


def _between(s, act):
    """Make the next view `s` opens run `act` between its reads and its write."""
    original = s.store.open

    def open_(name):
        view = original(name)
        s.store.open = original
        real = view.replace

        def replace(copy, records, entry):
            act()
            return real(copy, records, entry)

        view.replace = replace
        return view

    s.store.open = open_


@pytest.mark.parametrize("kind", STORES)
def test_R10_a_writer_overtaken_between_read_and_write_is_refused_by_the_step_and_writes_nothing(
    kind, tmp_path
):
    a, b = _pair(kind, tmp_path)
    ana, bo = a.session(ANA, INSTANCE), b.session(BO, INSTANCE)
    t_ana = ops.act(ana, "pack", "trial", None, {}, {"name": "c5", "crate": crate()})
    t_bo = ops.act(bo, "pack", "trial", None, {}, {"name": "c6", "crate": crate()})
    landed_by_bo = []
    _between(a, lambda: landed_by_bo.append(ops.act(bo, "pack", "land", t_bo.handle, {}, None)))
    got = ops.act(ana, "pack", "land", t_ana.handle, {}, None)
    assert isinstance(landed_by_bo[0], ops.Landed)
    assert isinstance(got, Refused) and got.refusal.kind is StepRefusalKind.STATE_CHANGED
    assert [(x.action, x.actor) for x in got.since] == [("pack", "Bo")]
    records = ops.state(ana).records
    assert "c6" in records and "c5" not in records  # Bo's landing kept, Ana's not written
    entries = ops.trajectory(ana).entries
    assert [(e.action, e.actor) for e in entries] == [("@start", "Ana"), ("pack", "Bo")]


@pytest.mark.parametrize("kind", STORES)
def test_R10_a_view_reads_the_version_it_first_read_and_its_stale_write_raises_and_writes_nothing(
    kind, tmp_path
):
    a, b = _pair(kind, tmp_path)
    view = a.store.open(INSTANCE)
    pinned = view.version()
    held = view.copy()
    entries = view.trajectory()
    landed = ops.act(
        b.session(BO, INSTANCE), "pack", "land", None, {}, {"name": "c6", "crate": crate()}
    )
    assert isinstance(landed, ops.Landed)
    assert view.version() == pinned  # pinned, not the live version
    assert view.copy() == held and "c6" not in view.copy().records
    assert view.trajectory() == entries
    after = _hash(b)
    from byoo.step import TrajectoryEntry

    entry = TrajectoryEntry("pack", "Ana", "keeper", None, "2026-12-21T12:00:00+00:00")
    with pytest.raises(VersionMoved):
        view.replace(held, (), entry)
    assert _hash(b) == after
    assert view.written is None


def _reflog(store: GitStore) -> list[str]:
    repo = store.repository(INSTANCE)
    out = repo.run("reflog", "show", "--format=%H", gitstore.STATE_REF).stdout.split()
    return out


def test_R10_each_landing_moves_the_version_ref_once_and_a_refusal_moves_nothing(tmp_path):
    a, b = _pair("git", tmp_path)
    ana, bo = a.session(ANA, INSTANCE), b.session(BO, INSTANCE)
    assert len(_reflog(a.store)) == 1  # the start
    t_ana = ops.act(ana, "pack", "trial", None, {}, {"name": "c5", "crate": crate()})
    t_bo = ops.act(bo, "pack", "trial", None, {}, {"name": "c6", "crate": crate()})
    assert len(_reflog(a.store)) == 1  # a trial is not a step of the trajectory
    ops.act(ana, "pack", "land", t_ana.handle, {}, None)
    assert len(_reflog(a.store)) == 2
    refused = ops.act(bo, "pack", "land", t_bo.handle, {}, None)
    assert isinstance(refused, Refused)
    assert len(_reflog(a.store)) == 2
    assert _reflog(a.store)[0] == ops.state(ana).version


def test_R10_a_held_ref_lock_is_a_safe_refusal_and_the_layer_s_re_run_lands(tmp_path):
    """TS-F2's "File exists" case: another writer holds the version ref's lock. The write raises
    `VersionMoved` and writes nothing; the layer's re-run, finding the same version, lands."""
    a, _ = _pair("git", tmp_path)
    ana = a.session(ANA, INSTANCE)
    lock = a.store.repository(INSTANCE).path / (gitstore.STATE_REF + ".lock")
    before = _hash(a)
    view = a.store.open(INSTANCE)
    copy = view.copy()
    copy.records["c7"] = crate()
    from byoo.step import TrajectoryEntry

    lock.write_text("held by another writer\n")
    try:
        with pytest.raises(VersionMoved):
            view.replace(
                copy,
                (),
                TrajectoryEntry("pack", "Ana", "keeper", None, "2026-12-21T12:00:00+00:00"),
            )
    finally:
        lock.unlink()
    assert _hash(a) == before

    def hold_once():
        lock.write_text("held by another writer\n")

    original = a.store.open
    attempts = []

    def open_(name):
        view = original(name)
        real = view.replace

        def replace(c, r, e):
            attempts.append(1)
            if len(attempts) == 1:
                hold_once()
                try:
                    return real(c, r, e)
                finally:
                    lock.unlink()
            return real(c, r, e)

        view.replace = replace
        return view

    a.store.open = open_
    got = ops.act(ana, "pack", "land", None, {}, {"name": "c8", "crate": crate()})
    a.store.open = original
    assert isinstance(got, ops.Landed), got
    assert len(attempts) == 2
    assert "c8" in ops.state(ana).records


def test_R10_a_landing_is_built_off_any_directory_another_writer_uses(tmp_path, monkeypatch):
    """TS-F2's design constraint: Bo lands after Ana's records are made and before her tree is built. Had
    the two writers shared a working directory, Bo's commit would carry Ana's unlanded records."""
    a, b = _pair("git", tmp_path)
    ana, bo = a.session(ANA, INSTANCE), b.session(BO, INSTANCE)
    t_ana = ops.act(ana, "pack", "trial", None, {}, {"name": "c5", "crate": crate()})
    t_bo = ops.act(bo, "pack", "trial", None, {}, {"name": "c6", "crate": crate()})
    process = ops.trajectory(ana).process_records
    real = gitstore.RecordsTrialPort
    fired = []

    class Seam(real):
        def replace(self, copy, records, entry):
            super().replace(copy, records, entry)
            if not fired and entry.actor == "Ana":
                fired.append(ops.act(bo, "pack", "land", t_bo.handle, {}, None))

    monkeypatch.setattr(gitstore, "RecordsTrialPort", Seam)
    got = ops.act(ana, "pack", "land", t_ana.handle, {}, None)
    assert isinstance(fired[0], ops.Landed), fired
    assert isinstance(got, Refused) and got.refusal.kind is StepRefusalKind.STATE_CHANGED
    t = ops.trajectory(ana)
    assert [(e.action, e.actor) for e in t.entries] == [("@start", "Ana"), ("pack", "Bo")]
    assert t.process_records == process
    assert set(ops.state(ana).records) == {"c1", "c2", "c6"}


@dataclass
class Snapshot(Intent):
    """An intent naming a snapshot tag, as the snapshot act sets it."""

    tag: str | None = None


def test_R10_landings_signatures_and_waivers_survive_a_return_to_a_snapshot_on_the_git_store(
    tmp_path,
):
    """A return restores the snapshot's state and keeps every X_P record and trajectory entry: the return's
    commit is built on the version ref's commit, whose records it keeps, never on the tagged tree."""
    a, _ = _pair("git", tmp_path)
    session = a.session(ANA, INSTANCE)
    entry = session.entry()
    copy = session.view().copy()
    snap = admission.admit(
        "snapshot",
        copy,
        {"snapshot": "s1"},
        "a point",
        session,
        entry,
        intent=Snapshot(tag="s1"),
    )
    assert isinstance(snap, admission.Admitted), snap
    ((name, version),) = a.store.snapshots(INSTANCE)
    assert (name, version) == ("s1", snap.version)
    words = _earlier(a)
    before = ops.trajectory(session)
    state, settings = a.store.state_at(INSTANCE, version), a.store.settings_at(INSTANCE, version)
    back = admission.admit(
        "return",
        state,
        {"to": "s1"},
        "back to s1",
        session,
        entry,
        intent=Intent(settings=settings),
    )
    assert isinstance(back, admission.Admitted), back
    after = ops.trajectory(session)
    assert after.entries[: len(before.entries)] == before.entries
    assert after.process_records[: len(before.process_records)] == before.process_records
    assert after.entries[-1].action == "@return"
    assert [p.content for p in after.process_records if p.action == "excuse"] == [words]
    assert [p.content for p in after.process_records if p.attests] == ["Ana stamps c3"]
    assert ops.state(session).digest == digest(state)


def test_R10_one_store_object_serves_two_clients_of_one_service(tmp_path):
    """The two-client case through one service: both clients share the service's one store object."""
    one = GitStore(tmp_path)
    a, b = _client(one), _client(one)
    ops.start(a.session(ANA, INSTANCE), "crates", "the first state", SEED["crates"])
    ana, bo = a.session(ANA, INSTANCE), b.session(BO, INSTANCE)
    t_ana = ops.act(ana, "pack", "trial", None, {}, {"name": "c5", "crate": crate()})
    t_bo = ops.act(bo, "pack", "trial", None, {}, {"name": "c6", "crate": crate()})
    assert isinstance(ops.act(ana, "pack", "land", t_ana.handle, {}, None), ops.Landed)
    got = ops.act(bo, "pack", "land", t_bo.handle, {}, None)
    assert isinstance(got, Refused) and got.refusal.kind is StepRefusalKind.STATE_CHANGED


# ---- two operating-system processes racing the version ref ------------------------------------------

ROUNDS = 30 if os.environ.get("BYOO_FULL") == "1" else 12
WHOLE_ROUNDS = 10 if os.environ.get("BYOO_FULL") == "1" else 4

CHILD = r"""
import json, sys
sys.path[:0] = [{here!r}]
import test_concurrency as t
t.writer({root!r}, {who!r})
"""


def writer(root: str, who: str) -> None:
    """A writer process: its own surface and store object over the repository at `root`.

    Reads commands from standard input, one per line: `trial <name>` trials a pack of crate `<name>` and
    answers its handle and version; `land` lands the last trial and answers the outcome and how many times
    the conditional write was refused (`VersionMoved`) on the way."""
    claim = {"ana": ANA, "bo": BO}[who]
    store = GitStore(Path(root))
    moved = [0]
    real_open = store.open

    def open_(name):
        view = real_open(name)
        real = view.replace

        def replace(c, r, e):
            try:
                return real(c, r, e)
            except VersionMoved:
                moved[0] += 1
                raise

        view.replace = replace
        return view

    store.open = open_
    s = _client(store)
    session = s.session(claim, INSTANCE)
    handle = None
    for line in sys.stdin:
        words = line.split()
        if not words:
            continue
        if words[0] == "trial":
            got = ops.act(session, "pack", "trial", None, {}, {"name": words[1], "crate": crate()})
            handle = got.handle
            answer = {"version": got.trial.version}
        elif words[0] == "land":
            moved[0] = 0
            got = ops.act(session, "pack", "land", handle, {}, None)
            if isinstance(got, ops.Landed):
                answer = {"outcome": "landed", "version": got.version}
            elif isinstance(got, Refused):
                answer = {"outcome": got.refusal.kind.value, "since": [x.actor for x in got.since]}
            else:
                answer = {"outcome": "other", "value": repr(got)}
            answer["moved"] = moved[0]
        elif words[0] == "pin":
            pinned = store.open(INSTANCE)
            answer = {"version": pinned.version()}
            whole = words[1]
        elif words[0] == "whole":
            copy = pinned.copy()
            entries = []
            for part in ("a", "b"):
                copy.records[f"{whole}-{part}"] = crate()
                entries.append(_entry("pack", session.bound.actor))
            try:
                pinned.replace_whole(copy, (), entries)
                answer = {"outcome": "landed", "version": pinned.written}
            except VersionMoved:
                answer = {"outcome": "moved"}
        else:
            break
        print(json.dumps(answer), flush=True)


def _spawn(root: Path, who: str) -> subprocess.Popen:
    code = CHILD.format(here=str(HERE), root=str(root), who=who)
    return subprocess.Popen(
        [sys.executable, "-c", code],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
        cwd=str(HERE),
    )


def _ask(p: subprocess.Popen, line: str) -> None:
    assert p.stdin is not None
    p.stdin.write(line + "\n")
    p.stdin.flush()


def _answer(p: subprocess.Popen) -> dict:
    assert p.stdout is not None
    got = p.stdout.readline()
    assert got, "a writer process ended early"
    return json.loads(got)


def test_R10_two_processes_race_the_version_ref_and_exactly_one_lands_each_round(tmp_path):
    a = _client(GitStore(tmp_path))
    ops.start(a.session(ANA, INSTANCE), "crates", "the first state", SEED["crates"])
    _earlier(a)
    before = ops.trajectory(a.session(ANA, INSTANCE))
    procs = {who: _spawn(tmp_path, who) for who in ("ana", "bo")}
    started_at = time.monotonic()
    expected: list[tuple[str, str]] = []
    collisions = 0
    wholes = 0
    commits_before = _commits(a.store)
    try:
        for n in range(ROUNDS):
            for who, p in procs.items():
                _ask(p, f"trial {who}-{n}")
            versions = {who: _answer(p)["version"] for who, p in procs.items()}
            assert len(set(versions.values())) == 1  # both trialled from one version
            for p in procs.values():
                _ask(p, "land")
            outcomes = {who: _answer(p) for who, p in procs.items()}
            won = [w for w, o in outcomes.items() if o["outcome"] == "landed"]
            lost = [w for w, o in outcomes.items() if o["outcome"] == "state-changed"]
            assert len(won) == 1 and len(lost) == 1, outcomes
            (winner,), (loser,) = won, lost
            assert outcomes[loser]["since"] == [winner.capitalize()]
            collisions += outcomes[loser]["moved"] > 0
            expected.append((winner, f"{winner}-{n}"))
            # the second trials again and lands
            _ask(procs[loser], f"trial {loser}-{n}")
            _answer(procs[loser])
            _ask(procs[loser], "land")
            assert _answer(procs[loser])["outcome"] == "landed"
            expected.append((loser, f"{loser}-{n}"))
        # whole-set writes: two writers pinned at one version, each writing a set of two landings
        for n in range(WHOLE_ROUNDS):
            for who, p in procs.items():
                _ask(p, f"pin {who}-set{n}")
            assert len({_answer(p)["version"] for p in procs.values()}) == 1
            for p in procs.values():
                _ask(p, "whole")
            outcomes = {who: _answer(p)["outcome"] for who, p in procs.items()}
            assert sorted(outcomes.values()) == ["landed", "moved"], outcomes
            (winner,) = [w for w, o in outcomes.items() if o == "landed"]
            expected += [(winner, f"{winner}-set{n}-a"), (winner, f"{winner}-set{n}-b")]
            wholes += 1
    finally:
        for p in procs.values():
            if p.stdin:
                p.stdin.close()
            p.wait(timeout=30)
    elapsed = time.monotonic() - started_at
    session = a.session(ANA, INSTANCE)
    t = ops.trajectory(session)
    assert t.entries[: len(before.entries)] == before.entries  # nothing earlier lost or moved
    assert t.process_records[: len(before.process_records)] == before.process_records
    landed = [(e.actor.lower(), e.action) for e in t.entries[len(before.entries) :]]
    assert landed == [(who, "pack") for who, _ in expected]  # every landing, once, in order
    records = ops.state(session).records
    assert all(name in records for _, name in expected)
    assert len(
        {(p.action, p.name, p.at, p.actor, str(p.content)) for p in t.process_records}
    ) == len(t.process_records)
    assert _commits(a.store) == commits_before + 2 * ROUNDS + wholes  # a whole set is one commit
    print(
        f"\n{ROUNDS} rounds in {elapsed:.1f}s; the conditional write refused the loser {collisions} times"
    )


# ---- one conditional write of a whole set, and the state at an earlier version (SN-17) ----------------

AT = "2026-12-21T12:00:00+00:00"


def _entry(action, actor, attachments=()):
    from byoo.step import TrajectoryEntry

    return TrajectoryEntry(action, actor, "keeper", None, AT, tuple(attachments))


def _commits(store: GitStore) -> int:
    repo = store.repository(INSTANCE)
    return int(repo.run("rev-list", "--count", gitstore.STATE_REF).stdout)


def _set(view, who="Bo"):
    from byoo.step import ProcessRecord

    copy = view.copy()
    copy.records["c5"] = crate()
    copy.records["c6"] = crate()
    words = {"rule": "crate-colour", "record": "c2", "words": "in a set"}
    records = (ProcessRecord("words", words, "excuse", who, "keeper", AT),)
    entries = (_entry("pack", who), _entry("excuse", who, ("words",)), _entry("pack", who))
    return copy, records, entries


def test_SN17_a_whole_set_write_is_one_commit_and_one_move_of_the_version_ref(tmp_path):
    a, _ = _pair("git", tmp_path)
    before_t = ops.trajectory(a.session(ANA, INSTANCE))
    commits, moves = _commits(a.store), len(_reflog(a.store))
    view = a.store.open(INSTANCE)
    copy, records, entries = _set(view)
    view.replace_whole(copy, records, entries)
    assert _commits(a.store) == commits + 1 and len(_reflog(a.store)) == moves + 1
    t = ops.trajectory(a.session(ANA, INSTANCE))
    assert t.entries == (*before_t.entries, *entries)
    assert t.process_records == (*before_t.process_records, *records)
    acts = a.store.history(INSTANCE)
    assert [x.action for x in acts[-3:]] == ["pack", "excuse", "pack"]
    assert (
        {x.version for x in acts[-3:]}
        == {view.written}
        == {ops.state(a.session(ANA, INSTANCE)).version}
    )
    assert {"c5", "c6"} <= set(ops.state(a.session(ANA, INSTANCE)).records)


def test_SN17_a_whole_set_write_after_the_ref_moved_is_refused_whole_and_writes_nothing(tmp_path):
    a, b = _pair("git", tmp_path)
    view = a.store.open(INSTANCE)
    copy, records, entries = _set(view)
    landed = ops.act(
        b.session(BO, INSTANCE), "pack", "land", None, {}, {"name": "c9", "crate": crate()}
    )
    assert isinstance(landed, ops.Landed)
    before, commits = _hash(a), _commits(a.store)
    with pytest.raises(VersionMoved):
        view.replace_whole(copy, records, entries)
    assert _hash(a) == before and _commits(a.store) == commits and view.written is None


def test_SN17_a_whole_set_whose_records_do_not_follow_its_landings_writes_nothing(tmp_path):
    a, _ = _pair("git", tmp_path)
    view = a.store.open(INSTANCE)
    copy, records, entries = _set(view)
    before = _hash(a)
    with pytest.raises(gitstore.GitFailure):
        view.replace_whole(copy, records, entries[:1])
    assert _hash(a) == before


def test_SN17_the_state_at_each_earlier_version_is_that_state_exactly(tmp_path):
    a, b = _pair("git", tmp_path)
    ana = a.session(ANA, INSTANCE)
    seen = {}

    def note():
        st = ops.state(ana)
        seen[st.version] = (st.stage, st.records)

    note()
    words = _earlier(a)
    note()
    for name in ("c5", "c6"):
        ops.act(b.session(BO, INSTANCE), "pack", "land", None, {}, {"name": name, "crate": crate()})
        note()
    ops.act(ana, "unpack", "land", None, {}, {"record": "c5"})
    note()
    view = a.store.open(INSTANCE)
    view.replace_whole(*_set(view))
    note()
    first = a.store.history(INSTANCE)[0].version
    back = admission.admit(
        "return",
        a.store.state_at(INSTANCE, first),
        {"to": first},
        "back to the start",
        ana,
        ana.entry(),
        intent=Intent(settings=a.store.settings_at(INSTANCE, first)),
    )
    assert isinstance(back, admission.Admitted), back
    note()
    acts = a.store.history(INSTANCE)
    assert {x.version for x in acts} >= set(seen)
    for version, (stage, records) in seen.items():
        got = a.store.state_at(INSTANCE, version)
        assert (got.stage, got.records) == (stage, records), version
    assert (
        a.store.state_at(INSTANCE, back.version).records
        == a.store.state_at(INSTANCE, first).records
    )
    xp, entries = a.store.records_at(INSTANCE, acts[2].version)
    assert [p.content for p in xp if p.action == "excuse"] == [words]
    assert len(entries) == 3


def test_SN17_the_state_at_a_version_that_is_not_in_the_history_is_none(tmp_path):
    a, _ = _pair("git", tmp_path)
    head = ops.state(a.session(ANA, INSTANCE)).version
    for version in (f"{head}+1", gitstore.ZERO, "f" * 40, "not a version", head[:12]):
        assert a.store.state_at(INSTANCE, version) is None, version
    other = _client(GitStore(tmp_path / "other"))
    ops.start(other.session(ANA, INSTANCE), "crates", "elsewhere", "shut")
    foreign = ops.state(other.session(ANA, INSTANCE)).version
    assert a.store.state_at(INSTANCE, foreign) is None


# ---- a reader during racing writers: no torn pair of refs --------------------------------------------

HAMMER_ROUNDS = 40 if os.environ.get("BYOO_FULL") == "1" else 8

PINNER = r"""
import sys
sys.path[:0] = [{here!r}]
import test_concurrency as t
t.pinner({root!r}, {stop!r})
"""


def pinner(root: str, stop: str) -> None:
    """A reader process: pins a fresh view of the instance again and again until `stop` exists; prints
    how many pins it made and every error it met."""
    from byoo_surface.layer.refusals import Stop

    store = GitStore(Path(root))
    pins, errors = 0, []
    while not os.path.exists(stop):
        try:
            store.open(INSTANCE).version()
            pins += 1
        except Stop as stopped:
            errors.append(f"{stopped.error.kind}: {stopped.error.found}")
    print(json.dumps({"pins": pins, "errors": errors[:5], "count": len(errors)}), flush=True)


def test_R10_a_reader_pinning_while_three_writers_race_never_sees_a_torn_pair_of_refs(tmp_path):
    """Each landing moves the version ref and the surface's last-written ref in one transaction, which
    git applies ref by ref: a reader must never take the instant between as a change made outside."""
    a = _client(GitStore(tmp_path))
    ops.start(a.session(ANA, INSTANCE), "crates", "the first state", SEED["crates"])
    stop = tmp_path / "stop"
    reader = subprocess.Popen(
        [sys.executable, "-c", PINNER.format(here=str(HERE), root=str(tmp_path), stop=str(stop))],
        stdout=subprocess.PIPE,
        text=True,
        cwd=str(HERE),
    )
    procs = [_spawn(tmp_path, who) for who in ("ana", "bo", "ana")]
    winners = []
    try:
        for n in range(HAMMER_ROUNDS):
            for i, p in enumerate(procs):
                _ask(p, f"trial r{n}p{i}")
            assert len({_answer(p)["version"] for p in procs}) == 1
            for p in procs:
                _ask(p, "land")
            outcomes = [_answer(p)["outcome"] for p in procs]
            assert outcomes.count("landed") == 1, outcomes
            assert outcomes.count("state-changed") == 2, outcomes
            winners.append(f"r{n}p{outcomes.index('landed')}")
    finally:
        for p in procs:
            if p.stdin:
                p.stdin.close()
            p.wait(timeout=30)
        stop.write_text("")
        out = reader.communicate(timeout=30)[0]
    seen = json.loads(out)
    assert seen["pins"] > 0
    assert seen["count"] == 0, seen["errors"]
    assert all(name in ops.state(a.session(ANA, INSTANCE)).records for name in winners)


# ---- snapshot names that are taken or clash ------------------------------------------------------------


def _tag(s, name):
    from byoo_surface.layer.refusals import Stop

    session = s.session(ANA, INSTANCE)
    copy = session.view().copy()
    try:
        return admission.admit(
            "snapshot",
            copy,
            {"snapshot": name},
            "a point",
            session,
            session.entry(),
            intent=Snapshot(tag=name),
        )
    except Stop as stopped:
        return stopped.error


@pytest.mark.parametrize(
    "first, second",
    [("ok1", "ok1"), ("ok1", "ok1/b"), ("ok2/b", "ok2")],
)
def test_R10_a_snapshot_name_taken_or_clashing_is_refused_as_such_and_not_as_a_moved_version(
    first, second, tmp_path
):
    a, _ = _pair("git", tmp_path)
    assert isinstance(_tag(a, first), admission.Admitted)
    attempts = []
    original = a.store.open

    def open_(name):
        view = original(name)
        real = view.replace

        def replace(c, r, e):
            attempts.append(1)
            return real(c, r, e)

        view.replace = replace
        return view

    a.store.open = open_
    before, commits = _hash(a), _commits(a.store)
    got = _tag(a, second)
    a.store.open = original
    assert isinstance(got, SurfaceError) and got.kind == gitstore.SNAPSHOT_TAKEN, got
    assert len(attempts) == 1  # not retried as a moved version
    assert _hash(a) == before and _commits(a.store) == commits
    assert [n for n, _ in a.store.snapshots(INSTANCE)] == [first]


def test_R10_a_snapshot_name_git_cannot_take_is_refused_and_writes_nothing(tmp_path):
    a, _ = _pair("git", tmp_path)
    before = _hash(a)
    for name in ("a b", "x\ncreate refs/heads/evil HEAD", "../x", "a..b", "a.lock"):
        got = _tag(a, name)
        assert isinstance(got, SurfaceError) and got.kind == BAD_ARGUMENTS, (name, got)
    assert _hash(a) == before and a.store.snapshots(INSTANCE) == ()


# ---- the content of process records, and the user's git configuration -----------------------------------


@pytest.mark.parametrize(
    "content",
    [
        '=json:{"x":1}',
        "=json:",
        "=json:not json",
        "=json",
        "=",
        " =json:1",
        {"k": "=json:1"},
        "",
        " ",
        "line one\nline two",
        "a\x01b",
        "a\r\nb",
        None,
        0,
        1.5,
        True,
        [1, "x"],
    ],
)
def test_R10_an_attachment_s_content_reads_back_unchanged(content, tmp_path):
    from byoo.step import ProcessRecord

    a, _ = _pair("git", tmp_path)
    view = a.store.open(INSTANCE)
    record = ProcessRecord("words", content, "excuse", "Bo", "keeper", AT)
    view.replace(view.copy(), (record,), _entry("excuse", "Bo", ("words",)))
    back = a.store.open(INSTANCE).process_records()[-1]
    assert back.content == content and type(back.content) is type(content)


def test_R10_a_tuple_in_an_attachment_s_content_reads_back_as_a_list(tmp_path):
    """The codec is JSON: a tuple is written as a JSON array and read back as a list."""
    from byoo.step import ProcessRecord

    a, _ = _pair("git", tmp_path)
    view = a.store.open(INSTANCE)
    view.replace(
        view.copy(),
        (ProcessRecord("words", (1, 2), "excuse", "Bo", "keeper", AT),),
        _entry("excuse", "Bo", ("words",)),
    )
    assert a.store.open(INSTANCE).process_records()[-1].content == [1, 2]


def test_R10_the_user_s_own_git_configuration_is_never_read(tmp_path, monkeypatch):
    home = tmp_path / "home"
    (home / ".config" / "git").mkdir(parents=True)
    hooks = home / "hooks"
    hooks.mkdir()
    for hook in ("reference-transaction", "pre-commit"):
        (hooks / hook).write_text("#!/bin/sh\nexit 1\n")
        (hooks / hook).chmod(0o755)
    hostile = (
        "[commit]\n\tgpgSign = true\n[gpg]\n\tprogram = false\n"
        f"[core]\n\thooksPath = {hooks}\n[i18n]\n\tlogOutputEncoding = UTF-16\n"
    )
    (home / ".gitconfig").write_text(hostile)
    (home / ".config" / "git" / "config").write_text(hostile)
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(home / ".config"))
    a, b = _pair("git", tmp_path / "repos")
    got = ops.act(
        b.session(BO, INSTANCE), "pack", "land", None, {}, {"name": "c5", "crate": crate()}
    )
    assert isinstance(got, ops.Landed), got
    assert "c5" in ops.state(a.session(ANA, INSTANCE)).records
    assert [x.action for x in a.store.history(INSTANCE)] == ["@start", "pack"]


# ---- reads create nothing; a missing git program -------------------------------------------------------


def test_SN17_reads_of_an_instance_never_started_create_no_repository(tmp_path):
    store = GitStore(tmp_path)
    assert store.state_at("never", "a" * 40) is None
    assert store.settings_at("never", "a" * 40) is None
    assert store.records_at("never", "a" * 40) is None
    assert store.snapshots("never") == ()
    assert store.settings("never") is None
    assert store.history("never") == ()
    assert store.kept_trials("never") == ()
    assert store.kept_trial("never", "abc") is None
    assert store.open("never").version() == gitstore.ZERO
    assert not any(p.name.endswith(".git") for p in tmp_path.iterdir())


def test_R10_a_missing_git_program_is_a_named_error(tmp_path, monkeypatch):
    monkeypatch.setattr(gitstore, "_PROGRAM", [str(tmp_path / "no-such-git")])
    with pytest.raises(gitstore.GitMissing):
        GitStore(tmp_path / "repos").open("x").replace(TrialCopy("", {}), (), _entry("pack", "Bo"))


@pytest.mark.parametrize("torn", ["written", "tag"])
def test_R10_a_pin_that_meets_a_landing_half_applied_reads_again_and_reports_nothing(
    torn, tmp_path
):
    """The instant inside another writer's ref transaction, made certain: the first read of the refs
    sees one ref of a pair moved and its partner not yet; the pin reads again and finds them in line."""
    a, _ = _pair("git", tmp_path)
    assert isinstance(_tag(a, "s1"), admission.Admitted)
    store = a.store
    real = store._refs
    first = [True]

    def refs(repo):
        got = dict(real(repo))
        if first[0]:
            first[0] = False
            if torn == "written":
                got[gitstore.WRITTEN_REF] = store.history(INSTANCE)[0].version
            else:
                got.pop(gitstore.TAKEN_REF + "s1")
        return got

    store._refs = refs
    view = store.open(INSTANCE)
    assert view.version() == ops.state(a.session(ANA, INSTANCE)).version
    assert not first[0]


def test_R10_a_git_program_gone_after_the_start_is_a_named_error_on_read_and_write(
    tmp_path, monkeypatch
):
    _pair("git", tmp_path)
    store = GitStore(tmp_path)
    monkeypatch.setattr(gitstore, "_PROGRAM", [str(tmp_path / "no-such-git")])
    with pytest.raises(gitstore.GitMissing):
        store.open(INSTANCE).version()
    with pytest.raises(gitstore.GitMissing):
        store.history(INSTANCE)


@pytest.mark.parametrize("read", ["view", "settings", "surface"])
def test_R10_a_git_failure_in_the_second_read_of_a_torn_pair_is_a_named_error_never_an_empty_instance(
    read, tmp_path
):
    """The first read of the refs meets a landing half applied; git fails in the read again. The
    failure reaches the caller as itself: never an instance read as empty, never started, or changed
    outside the surface."""
    a, _ = _pair("git", tmp_path)
    store = a.store
    real = store._refs
    calls = [0]

    def refs(repo):
        calls[0] += 1
        if calls[0] == 1:
            got = dict(real(repo))
            assert got[gitstore.STATE_REF] == got[gitstore.WRITTEN_REF] != gitstore.ZERO
            got.pop(gitstore.WRITTEN_REF)
            return got
        if calls[0] == 2:
            raise gitstore.GitFailure("git for-each-ref failed: injected")
        return real(repo)

    store._refs = refs
    with pytest.raises(gitstore.GitFailure, match="injected"):
        if read == "view":
            store.open(INSTANCE).version()
        elif read == "settings":
            store.settings(INSTANCE)
        else:
            ops.state(a.session(ANA, INSTANCE))
    assert calls[0] == 2
