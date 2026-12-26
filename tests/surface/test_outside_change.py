"""R-17 (F-12, UC-28 (iii)): a change made to the stored content outside the surface is refused, or detected
at the next read and reported as made outside the step, and is not accepted into the trajectory unless it is
in the state space (MX-8).

Run on the two forms of the git store: the **shared** store (a bare repository, as a service holds it) and
the **local** store (the same repository on a local directory, with a copy of the state files kept for the
person to read). The outsider is another program: `git` itself, run as a separate process with an identity
of its own, cloning the repository, committing and pushing, or moving a tag; or, in the local form, an
editor changing the copied state files. After the change every read and every write of the instance ends
with `surface:outside-change`, naming what was done and by whom, and nothing is written on top of it. The
change enters the trajectory only through the admission routine: `admit-outside` admits the outside state if
it is in X (and the routine's judgement refuses it otherwise, writing nothing), or a return goes back to the
last version the surface wrote. Either keeps every record of X_P and the trajectory as the surface wrote
them; record files touched outside are never taken in.

(The in-memory store holds an instance in the service's own memory, which nothing outside the surface can
reach, so R-17 has no case there.)
"""

from __future__ import annotations

import json
import os
import subprocess
from dataclasses import dataclass
from pathlib import Path

import pytest
from byoo_surface.layer import admission
from byoo_surface.layer import operations as ops
from byoo_surface.layer.refusals import NOT_IN_STATE_SPACE, Refused, SurfaceError, data
from byoo_surface.layer.store import Intent, digest
from byoo_surface.stores import git as gitstore
from byoo_surface.stores import outside
from byoo_surface.stores.git import GitStore
from entries_kit import waiver_params
from surface_kit import ANA, BO, SEED, as_held, bindings_for, crate, kind_installed, surface

from byoo.step import StateSpaceRefusal, TrialCopy

INSTANCE = "crates-outside"
GRANTS = frozenset({"start", "snapshot", "return", "admit-outside"})
FORMS = ("shared", "local")


def _store(form: str, root: Path) -> GitStore:
    if form == "local":
        return GitStore(root / "repos", checkout=root / "copy")
    return GitStore(root / "repos")


def _started(form: str, root: Path):
    s = surface(
        kind_installed("crates"),
        bindings=bindings_for("crates", INSTANCE, ana=GRANTS),
        store=_store(form, root),
    )
    got = ops.start(s.session(ANA, INSTANCE), "crates", "the first state", SEED["crates"])
    assert isinstance(got, ops.Admitted), got
    bo = s.session(BO, INSTANCE)
    tried = ops.act(bo, "load_all", "trial", None, {}, {"crates": {"c3": crate()}})
    assert isinstance(
        ops.act(bo, "load_all", "land", tried.handle, {"stamp": "Bo stamps"}, None), ops.Landed
    )
    words = "paint ordered"
    params = waiver_params("crate-colour", "c2")
    assert isinstance(ops.act(bo, "excuse", "land", None, {"words": words}, params), ops.Landed)
    return s


def _env(tmp: Path) -> dict[str, str]:
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(
        GIT_CONFIG_GLOBAL=os.devnull,
        GIT_CONFIG_NOSYSTEM="1",
        GIT_AUTHOR_NAME="Mallory",
        GIT_AUTHOR_EMAIL="mallory@outside.invalid",
        GIT_COMMITTER_NAME="Mallory",
        GIT_COMMITTER_EMAIL="mallory@outside.invalid",
        HOME=str(tmp),
    )
    return env


def _git(env, *args, cwd=None):
    return subprocess.run(
        [gitstore.program(), *args], cwd=cwd, env=env, check=True, capture_output=True, text=True
    )


def _file_of(name: str) -> str:
    return "form/" + gitstore.JsonForm.path(name)


def _outsider(s, tmp: Path, edit) -> str:
    """Another program clones the repository, changes files with `edit(worktree)`, commits and pushes."""
    repo = s.store.repository(INSTANCE).path
    work = tmp / f"outsider-{len(list(tmp.glob('outsider-*')))}"
    env = _env(tmp)
    _git(env, "clone", "-q", str(repo), str(work))
    edit(work)
    _git(env, "add", "-A", cwd=work)
    _git(env, "commit", "-q", "-m", "an edit made outside", cwd=work)
    _git(env, "push", "-q", "origin", "HEAD:" + gitstore.STATE_REF, cwd=work)
    return _git(env, "rev-parse", "HEAD", cwd=work).stdout.strip()


def _set_crate(name: str, rec: dict):
    def edit(work: Path) -> None:
        (work / _file_of(name)).write_text(gitstore.canonical({"name": name, "record": rec}))

    return edit


def _held(s):
    """What the repository holds at its version ref, read past the surface's check."""
    store = s.store
    head = store.head(INSTANCE)
    tree = store.tree(INSTANCE, head)
    return head, tree.copy(), tree.trajectory(), tree.process_records()


def _is_outside(got) -> bool:
    return isinstance(got, SurfaceError) and got.kind == outside.OUTSIDE_CHANGE


@pytest.mark.parametrize("form", FORMS)
def test_R17_a_commit_made_outside_is_reported_at_the_next_read_and_refuses_every_write(
    form, tmp_path
):
    s = _started(form, tmp_path)
    ana = s.session(ANA, INSTANCE)
    _, _, entries, process = _held(s)
    made = _outsider(s, tmp_path, _set_crate("c1", crate(weight=9)))

    for read in (ops.state, ops.findings, ops.trajectory, ops.outstanding):
        got = read(ana)
        assert _is_outside(got), got
        assert "made outside" in got.found
        assert [c[0] for c in got.detail["commits"]] == [made]
        assert got.detail["commits"][0][1] == "Mallory"  # the claimed author
    landed = ops.act(ana, "pack", "land", None, {}, {"name": "c5", "crate": crate()})
    tried = ops.act(ana, "pack", "trial", None, {}, {"name": "c5", "crate": crate()})
    assert _is_outside(landed) and _is_outside(tried)
    head, copy, after_entries, after_process = _held(s)
    assert head == made  # nothing written on top of it
    assert "c5" not in copy.records
    assert after_entries == entries and after_process == process  # not in the trajectory


@pytest.mark.parametrize("form", FORMS)
def test_R17_an_outside_change_in_X_is_admitted_through_MX8_with_who_admitted_it(form, tmp_path):
    s = _started(form, tmp_path)
    ana = s.session(ANA, INSTANCE)
    _, _, entries, process = _held(s)
    made = _outsider(s, tmp_path, _set_crate("c1", crate(weight=9)))

    got = outside.admit_outside(ana, "the weights were corrected on the scales")
    assert isinstance(got, admission.Admitted), got
    t = ops.trajectory(ana)
    assert t.entries[: len(entries)] == entries  # nothing earlier lost
    assert as_held(t.process_records[: len(process)]) == process
    last = t.entries[-1]
    assert (last.action, last.actor, last.role) == ("@admit-outside", "Ana", "keeper")
    facts = json.loads(t.process_records[-1].content)
    assert facts["outside"]["commits"][0] == [made, "Mallory"]
    assert ops.state(ana).records["c1"]["weight"] == 9
    assert isinstance(
        ops.act(ana, "pack", "land", None, {}, {"name": "c5", "crate": crate()}), ops.Landed
    )


@pytest.mark.parametrize("form", FORMS)
def test_R17_an_outside_change_not_in_X_is_refused_writes_nothing_and_a_return_restores(
    form, tmp_path
):
    s = _started(form, tmp_path)
    ana = s.session(ANA, INSTANCE)
    written = ops.state(ana)
    _, _, entries, process = _held(s)
    made = _outsider(
        s, tmp_path, _set_crate("c1", crate(weight=None))
    )  # a crate with no weight: hard

    got = outside.admit_outside(ana, "take it as it is")
    if isinstance(got, Refused):
        assert isinstance(got.refusal, StateSpaceRefusal)
    else:
        assert isinstance(got, SurfaceError) and got.kind == NOT_IN_STATE_SPACE, got
    head, _, after_entries, after_process = _held(s)
    assert head == made and after_entries == entries and after_process == process
    assert _is_outside(ops.state(ana))  # still reported, still not accepted

    back = outside.return_to_written(ana, "back to what we landed")
    assert isinstance(back, admission.Admitted), back
    now = ops.state(ana)
    assert now.digest == written.digest and now.version != written.version
    t = ops.trajectory(ana)
    assert (
        t.entries[: len(entries)] == entries
        and as_held(t.process_records[: len(process)]) == process
    )
    assert t.entries[-1].action == "@return"
    reported = {(r.finding.id, r.finding.record): r for r in ops.findings(ana).findings}
    assert reported[("crate-colour", "c2")].waived  # the earlier waiver still in force


@pytest.mark.parametrize("form", FORMS)
def test_R17_record_files_touched_outside_are_reported_and_never_taken_into_X_P(form, tmp_path):
    s = _started(form, tmp_path)
    ana = s.session(ANA, INSTANCE)
    _, _, entries, process = _held(s)

    def edit(work: Path) -> None:
        held = sorted((work / "records").glob("*.ttl"))
        held[0].write_text(held[0].read_text().replace("Bo", "Mallory"))
        held[1].unlink()
        forged = work / "records" / ("f" * 32 + ".ttl")
        forged.write_text(held[2].read_text())

    _outsider(s, tmp_path, edit)
    got = ops.trajectory(ana)
    assert _is_outside(got)
    kinds = {kind for kind, _ in got.detail["records"]}
    assert {"changed", "removed", "added"} <= kinds
    admitted = outside.admit_outside(ana, "the state is fine; the record files are not ours")
    assert isinstance(admitted, admission.Admitted), admitted
    t = ops.trajectory(ana)
    assert t.entries[:-1] == entries and as_held(t.process_records[: len(process)]) == process
    assert (
        len(t.process_records) == len(process) + 2
    )  # the admission's own two records, nothing forged


@dataclass
class Snapshot(Intent):
    """An intent naming a snapshot tag, as the snapshot act sets it."""

    tag: str | None = None


def _snapshot(s, name: str) -> admission.Admitted:
    session = s.session(ANA, INSTANCE)
    entry = session.entry()
    copy = session.view().copy()
    got = admission.admit(
        "snapshot",
        copy,
        {"snapshot": name, "digest": digest(copy)},
        "a point to come back to",
        session,
        entry,
        intent=Snapshot(tag=name),
    )
    assert isinstance(got, admission.Admitted), got
    return got


@pytest.mark.parametrize("form", FORMS)
def test_R17_a_snapshot_tag_moved_or_removed_outside_is_reported(form, tmp_path):
    s = _started(form, tmp_path)
    ana = s.session(ANA, INSTANCE)
    taken = _snapshot(s, "before-shipping")
    assert s.store.snapshots(INSTANCE) == (("before-shipping", taken.version),)
    assert isinstance(ops.state(ana), ops.StateRead)
    repo = s.store.repository(INSTANCE)
    env = _env(tmp_path)
    first = s.store.history(INSTANCE)[0].version
    _git(
        env,
        f"--git-dir={repo.path}",
        "update-ref",
        gitstore.SNAPSHOT_REF + "before-shipping",
        first,
    )
    got = ops.state(ana)
    assert _is_outside(got) and "`before-shipping` moved" in got.found
    _git(
        env, f"--git-dir={repo.path}", "update-ref", "-d", gitstore.SNAPSHOT_REF + "before-shipping"
    )
    got = ops.state(ana)
    assert _is_outside(got) and "`before-shipping` removed" in got.found
    admitted = outside.admit_outside(ana, "the tag was dropped on purpose")
    assert isinstance(admitted, admission.Admitted), admitted
    assert isinstance(ops.state(ana), ops.StateRead)
    assert (
        "before-shipping"
        in json.loads(ops.trajectory(ana).process_records[-1].content)["outside"]["tags"][0]
    )


def test_R17_local_an_edit_of_the_copied_state_files_is_reported_and_admitted_only_if_in_X(
    tmp_path,
):
    s = _started("local", tmp_path)
    ana = s.session(ANA, INSTANCE)
    copy_dir = s.store.checkout_dir(INSTANCE)
    target = copy_dir / _file_of("c1")
    assert json.loads(target.read_text())["record"] == crate()
    _, _, entries, process = _held(s)

    target.write_text(gitstore.canonical({"name": "c1", "record": crate(weight=None)}))
    got = ops.state(ana)
    assert _is_outside(got) and got.detail["edited"] == [_file_of("c1")]
    assert _is_outside(ops.act(ana, "pack", "land", None, {}, {"name": "c5", "crate": crate()}))
    refused = outside.admit_outside(ana, "as edited")
    assert isinstance(refused, Refused | SurfaceError) and not _is_outside(refused)
    assert _held(s)[2] == entries

    target.write_text(gitstore.canonical({"name": "c1", "record": crate(weight=12)}))
    admitted = outside.admit_outside(ana, "weighed again by hand")
    assert isinstance(admitted, admission.Admitted), admitted
    assert ops.state(ana).records["c1"]["weight"] == 12
    t = ops.trajectory(ana)
    assert t.entries[:-1] == entries and as_held(t.process_records[: len(process)]) == process
    assert json.loads(target.read_text())["record"]["weight"] == 12


def test_R17_with_nothing_changed_outside_there_is_nothing_to_admit(tmp_path):
    s = _started("shared", tmp_path)
    got = outside.admit_outside(s.session(ANA, INSTANCE), "nothing")
    assert isinstance(got, SurfaceError) and got.kind == outside.NOTHING_OUTSIDE
    assert isinstance(ops.state(s.session(ANA, INSTANCE)), ops.StateRead)


def test_R17_admitting_an_outside_change_is_a_grant_no_identity_holds_by_default(tmp_path):
    s = _started("shared", tmp_path)
    _outsider(s, tmp_path, _set_crate("c1", crate(weight=9)))
    got = outside.admit_outside(s.session(BO, INSTANCE), "mine now")
    assert isinstance(got, SurfaceError) and got.kind == "surface:not-granted"


def test_R17_the_report_is_plain_data_for_every_adapter(tmp_path):
    s = _started("shared", tmp_path)
    _outsider(s, tmp_path, _set_crate("c1", crate(weight=9)))
    got = ops.state(s.session(ANA, INSTANCE))
    assert json.loads(json.dumps(data(got)))["kind"] == outside.OUTSIDE_CHANGE
    assert TrialCopy  # the state type the codec reads back into


# ---- the outside commit stays in the history; a second outside change during an admission -------------


@pytest.mark.parametrize("act", ["admit", "return"])
def test_R17_an_admission_or_a_return_keeps_the_outside_commit_in_the_history(act, tmp_path):
    s = _started("shared", tmp_path)
    ana = s.session(ANA, INSTANCE)
    made = _outsider(s, tmp_path, _set_crate("c1", crate(weight=9)))
    run = outside.admit_outside if act == "admit" else outside.return_to_written
    got = run(ana, "seen")
    assert isinstance(got, admission.Admitted), got
    repo = s.store.repository(INSTANCE)
    head = s.store.head(INSTANCE)
    assert repo.run("merge-base", "--is-ancestor", made, head, check=False).returncode == 0
    acts = s.store.history(INSTANCE)
    assert [(x.version, x.action, x.actor) for x in acts if x.version == made] == [
        (made, gitstore.OUTSIDE, "Mallory")
    ]
    assert acts[-1].action == ("@admit-outside" if act == "admit" else "@return")


@pytest.mark.parametrize("act", ["admit", "return"])
def test_R17_a_second_outside_change_during_an_admission_refuses_the_admission(act, tmp_path):
    s = _started("shared", tmp_path)
    ana = s.session(ANA, INSTANCE)
    _outsider(s, tmp_path, _set_crate("c1", crate(weight=9)))
    _, _, entries, process = _held(s)
    original = s.store.open
    second = []

    def open_(name):
        view = original(name)
        real = view.replace

        def replace(c, r, e):
            if not second:
                second.append(_outsider(s, tmp_path, _set_crate("c2", crate(weight=7))))
            return real(c, r, e)

        view.replace = replace
        return view

    s.store.open = open_
    run = outside.admit_outside if act == "admit" else outside.return_to_written
    got = run(ana, "seen")
    s.store.open = original
    assert isinstance(got, SurfaceError) and got.kind != outside.NOTHING_OUTSIDE, got
    head, copy, after_entries, after_process = _held(s)
    assert head == second[0]  # nothing written on top of the second change
    assert after_entries == entries and after_process == process
    assert copy.records["c2"]["weight"] == 7


def test_R17_a_deleted_version_ref_is_reported_on_read_as_a_change_made_outside(tmp_path):
    s = _started("shared", tmp_path)
    ana = s.session(ANA, INSTANCE)
    repo = s.store.repository(INSTANCE)
    _git(_env(tmp_path), f"--git-dir={repo.path}", "update-ref", "-d", gitstore.STATE_REF)
    for read in (ops.state, ops.trajectory, ops.pairing_version):
        got = read(ana)
        assert _is_outside(got), got
        assert "removed" in got.found
    assert _is_outside(ops.act(ana, "pack", "land", None, {}, {"name": "c5", "crate": crate()}))
    written = s.store.history(INSTANCE)  # nothing: the version ref is gone
    assert written == ()
    back = outside.return_to_written(ana, "put it back")
    assert isinstance(back, admission.Admitted), back
    assert isinstance(ops.state(ana), ops.StateRead)
    assert [x.action for x in s.store.history(INSTANCE)][:2] == [
        "@start",
        "load_all",
    ]  # history kept
