"""R-13 (F-8): one refusal for a snapshot name already taken, whichever part of the surface finds it.

The layer finds a taken name in the snapshots X_P holds; the git store finds it again at its write entry
(a tag that exists, or a name clashing with a taken one as a folder of it), when the layer's look is passed
by. Both give the one surface error `surface:snapshot-exists`, with what was found, where (the instance and
the snapshot) and what is required.
"""

from __future__ import annotations

import pytest
from byoo_surface.layer import refusals
from byoo_surface.layer import snapshot as snap
from byoo_surface.layer.admission import Admitted
from byoo_surface.layer.refusals import Stop, SurfaceError
from byoo_surface.stores import git as gitstore
from byoo_surface.stores.git import GitStore
from surface_kit import ANA, SEED, bindings_for, kind_installed, surface

from byoo.step import ProcessRecord, TrajectoryEntry

AT = "2026-12-21T12:00:00+00:00"


def _started(store, instance="names-1"):
    from byoo_surface.layer import operations as ops

    s = surface(kind_installed("crates"), bindings=bindings_for("crates", instance), store=store)
    got = ops.start(s.session(ANA, instance), "crates", "the first state", SEED["crates"])
    assert isinstance(got, Admitted), got
    return s, instance


def _complete(error: SurfaceError, name: str, instance: str) -> None:
    assert error.kind == "surface:snapshot-exists"
    assert name in error.found
    assert instance in error.where and name in error.where
    assert error.required


def test_R13_one_error_id_for_a_taken_snapshot_name():
    assert refusals.SNAPSHOT_EXISTS == "surface:snapshot-exists"
    assert snap.SNAPSHOT_EXISTS == refusals.SNAPSHOT_EXISTS
    assert gitstore.SNAPSHOT_TAKEN == refusals.SNAPSHOT_EXISTS


@pytest.mark.parametrize("kind", ["memory", "git"])
def test_R13_the_layer_s_path_gives_the_one_error_complete(kind, tmp_path):
    from byoo_surface.layer.memory import MemoryStore

    store = MemoryStore() if kind == "memory" else GitStore(tmp_path / "repos")
    s, instance = _started(store)
    session = s.session(ANA, instance)
    assert isinstance(snap.snapshot(session, "one", "first"), Admitted)
    again = snap.snapshot(session, "one", "again")
    assert isinstance(again, SurfaceError)
    _complete(again, "one", instance)


@pytest.mark.parametrize("taken, asked", [("one", "one"), ("a", "a/b"), ("a/b", "a")])
def test_R13_the_git_store_s_path_gives_the_one_error_complete(taken, asked, tmp_path):
    store = GitStore(tmp_path / "repos")
    _s, instance = _started(store)

    def write(name):
        view = store.open(instance)
        view.intent = snap.Tagged(tag=name)
        view.version()
        copy = view.copy()
        record = ProcessRecord("words", "w", "@snapshot", "Ana", "keeper", AT)
        view.replace(
            copy, (record,), TrajectoryEntry("@snapshot", "Ana", "keeper", None, AT, ("words",))
        )

    write(taken)
    commits = store.history(instance)
    with pytest.raises(Stop) as stopped:
        write(asked)
    _complete(stopped.value.error, asked, instance)
    assert store.history(instance) == commits
