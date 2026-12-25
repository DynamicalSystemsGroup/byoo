"""The drivers of the git store's, the outside-change check's and the exporter's text producers; not a test module."""

from __future__ import annotations

import dataclasses
import subprocess
import tempfile
from collections.abc import Iterable
from pathlib import Path
from typing import Any

from byoo_surface.export import attach, manifest
from byoo_surface.export.build import Exporter, Further
from byoo_surface.export.reading import take
from byoo_surface.layer import operations as ops
from byoo_surface.layer.refusals import Stop, SurfaceError
from byoo_surface.stores import git, outside
from byoo_surface.stores.git import GitStore
from probes_kit import GRANTS, outsider, write_file
from shown_drivers import driver
from surface_kit import ANA, bindings_for, kind_installed, surface
from surface_layer import INSTANCE, call, refused, started_crates


def _filename(value: str) -> str:
    """The value as the name of a file: a name takes no `/` or NUL, and at most 255 bytes of UTF-8."""
    name = value.replace("/", "_").replace("\0", "_")
    return name.encode("utf-8", "replace").decode("utf-8")[:60] or "_"


def _in_git(root: Path):
    s = surface(
        kind_installed("crates"),
        bindings=bindings_for("crates", INSTANCE, ana=GRANTS),
        store=GitStore(root / "repos"),
    )
    begun = ops.call(s, ANA, INSTANCE, "surface.start", {"entry": "crates", "justification": "j"})
    assert type(begun).__name__ == "Admitted", begun
    return s


@driver("git-store", values="names")
def git_store(value: Any) -> Iterable[Any]:
    out: list[Any] = []
    with tempfile.TemporaryDirectory(prefix="byoo-surface-git-") as tmp:
        root = Path(tmp)
        for setting in ("file_bytes", "expanded_values", "lock_wait", "git_timeout", "checkout"):
            out += refused(GitStore, root / "a", **{setting: value})
        s = _in_git(root)
        store = s.store
        for name, arguments in (
            ("surface.snapshot", {"name": value, "justification": "j"}),
            ("surface.snapshot-read", {"name": value}),
            ("surface.return", {"name": value, "justification": "j"}),
        ):
            out += call(s, name, arguments)
        out += refused(store.keep_trial, INSTANCE, value, {})
        out += refused(store.kept_trial, INSTANCE, value)
        out += refused(store.set_limits, file_bytes=value)
        out += refused(store.set_limits, lock_wait=value)
        out += _repository(store, value) + _outside(s, root, value)
    return out


def _repository(store: GitStore, value: Any) -> list[Any]:
    """The repository's own commands with the value as an argument, and the refusals it builds by itself."""
    repo = store.repository(INSTANCE)
    head = str.__getitem__(value, slice(0, 50_000))
    out = refused(repo.run, "cat-file", "-p", head) + refused(
        repo.run, "rev-parse", "--verify", "refs/" + head
    )
    out += refused(repo.listing, head) + refused(repo.blobs, [head]) + refused(repo.refs, head)
    hung = git._hung(["git", value], 1.0)
    out += [git._flooded(["git", value], 10).error, hung.error, git._made(hung, "a" * 40).error]
    out += [
        git._locked(Path(str.__str__(value)), 1.0).error,
        git._locked(Path(str.__str__(value)), 1.0, False).error,
    ]
    out += [
        git._taken(value, value).error,
        git._unreadable(Path(str.__str__(value)), OSError(value)).error,
    ]
    out += [git._after_stop(repo, repo.refs(git.STATE_REF)[git.STATE_REF], hung).error]
    entry = store.open(INSTANCE).trajectory()[0]
    grouped = dataclasses.replace(entry, action=value, attachments=("a",))
    return out + refused(git._grouped, [], [grouped]) + refused(store.held_lock, INSTANCE)


def _outside(s, root: Path, value: Any) -> list[Any]:
    """A change made to the repository outside the surface, and what the surface says of it."""
    out: list[Any] = []
    for edit in (
        write_file(_filename(value), value),
        write_file("form/" + _filename(value) + ".md", value),
        write_file("state.json", value),
        write_file("settings.json", value),
    ):
        try:
            outsider(s, INSTANCE, root / "outsider", edit)
        except (OSError, subprocess.CalledProcessError, ValueError):
            continue
        out += call(s, "surface.state")
        session = s.session(ANA, INSTANCE)
        out += [outside.admit_outside(session, "j"), outside.return_to_written(session, "j")]
    return out


@driver("export-build", values="names")
def export_build(value: Any) -> Iterable[Any]:
    return [x for x in _exports(value, INSTANCE) if x is not None]


def _exports(value: Any, instance: Any) -> list[Any]:
    out: list[Any] = []
    s = started_crates(instance)
    session = s.session(ANA, instance)
    reading = take(session)

    def raising(_reading: Any) -> bytes:
        raise ValueError("a fault of the pairing's own")

    def refusing(_session: Any) -> Any:
        raise Stop(SurfaceError("surface:raised", "found", "where", "required"))

    def echoing(_session: Any) -> Any:
        raise Stop(
            SurfaceError("surface:raised", value, "where", "required")
        )  # a pairing's refusal names it

    with tempfile.TemporaryDirectory(prefix="byoo-surface-export-") as tmp:
        for further in (
            (Further(value, "text/plain", lambda r: b"x"),),
            (Further("again", "text/plain", raising),),
            (Further(manifest.NAME, "text/plain", lambda r: b"x"),),
        ):
            exporter = Exporter(s, ANA, tmp, further=further, wait=1.0)
            out += refused(exporter.outputs, reading)
            out.append(exporter.put(reading))
        exporter = Exporter(s, ANA, tmp, wait=1.0)
        out += [exporter.build(value), exporter.build(instance, value)]
        out += [exporter.observer(session, value), exporter.observer(session, reading.version)]
        out.append(Exporter(s, ANA, tmp, deliverable=refusing, wait=1.0).build(instance))
        again = Exporter(s, ANA, tmp, deliverable=lambda r: builder[0].build(instance), wait=1.0)
        builder = [again]  # a deliverable that builds again, in the thread that is building
        out += refused(again.build, instance) + [again.observer(session, reading.version)]
        out += refused(take, session, refusing)
        out += refused(again.export, session)  # the exporter that is building: the build is busy
        out += refused(Exporter(s, ANA, tmp, deliverable=echoing, wait=1.0).export, session)
        folder = Path(tmp) / _filename(value)
        folder.write_text("a file")
        for path in (folder, folder / "under"):
            out += refused(attach.check, path, None, True)
        out += refused(attach.check, Path(tmp) / "inside", tmp, False)
    return out
