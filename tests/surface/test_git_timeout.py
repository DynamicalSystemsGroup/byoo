"""A wall-clock limit on every git process the store starts (the store setting `git_timeout`).

A loop of folders under `refs/` makes git's own `for-each-ref` run for ever, so a hostile or damaged
repository could hang a read for ever. Every git process the store starts is given `git_timeout` seconds (60 by
default; the variable `BYOO_SURFACE_GIT_TIMEOUT`, read where the other store settings are, with the same
bounded refusals for a bad value). When the limit passes the process is stopped by its own pid (never left
running), and the read or the landing ends in one bounded printable line that names the git command and the
setting, with the repository's refs and files as they were (a landing that timed out is made whole by the same
landing again).

- the real loop (a link to a folder of the same name, built under `refs/tags/snapshot`) runs in a subprocess
  killed on a time limit, a hung git of it included, as the repo's hang-test rule says;
- every place the store starts a git process is covered through a stand-in `git` that hangs for five seconds on
  the one command named: `git --exec-path`; `init`, `config` and `symbolic-ref` of a repository made;
  `for-each-ref`, `ls-tree`, `cat-file`, `log`, `merge-base`, `check-ref-format`, `hash-object` (a landing's
  blobs and a kept trial), `mktree`, `commit-tree`, and `update-ref` (the landing's move, a kept trial, and
  the copy's ref after a landing);
- a git that holds ref locks when the limit passes (a `reference-transaction` hook holds them) leaves none;
- the setting: default, range, library, variable, command line, MCP entry point and the design note.
"""

from __future__ import annotations

import hashlib
import io
import json
import os
import signal
import stat
import subprocess
import sys
import time
from pathlib import Path

import pytest
from byoo_surface.cli import main as cli_main
from byoo_surface.layer import operations as ops
from byoo_surface.layer import snapshot as snap
from byoo_surface.layer import store as layer_store
from byoo_surface.layer.refusals import BAD_ARGUMENTS, RAISED, Stop, SurfaceError
from byoo_surface.mcp import __main__ as mcp_main
from byoo_surface.stores import git as gitstore
from byoo_surface.stores.git import GitStore
from probes_kit import one_line, opened, started
from surface_kit import ANA, ROOT

INSTANCE = "hung"
HERE = Path(__file__).parent
LIMIT = 2.5
"""The store setting the stand-in cases run with, in seconds (the stand-in hangs for five). It bounds every
git command of a read or a landing, so it is several times what an ordinary command takes on a busy machine."""
HANG = 5
"""How long the stand-in `git` hangs, in seconds: never longer."""


# ---- a stand-in git that hangs on one command ------------------------------------------------------------------------


class Fake:
    """A `git` that runs the real one except for the commands named, on which it hangs for `HANG` seconds
    (`exec sleep`, so the process it started is the one that hangs). Every process started with it is noted,
    to show that each is stopped and none is left running."""

    def __init__(self, folder: Path, real: str, patterns: tuple[str, ...]):
        folder.mkdir(parents=True, exist_ok=True)
        self.script = folder / "git"
        self.procs: list[subprocess.Popen] = []
        cases = "|".join(f"*'{p}'*" for p in patterns)
        self.script.write_text(
            f'#!/bin/sh\ncase "$*" in\n  {cases}) exec sleep {HANG} ;;\nesac\nexec "{real}" "$@"\n'
        )
        self.script.chmod(self.script.stat().st_mode | stat.S_IXUSR)

    def noted(self, monkeypatch) -> Fake:
        """Note each process started with the stand-in (by its path, or by the name `git` on the path)."""
        fake, started_by = self, subprocess.Popen

        class Noting(started_by):  # type: ignore[misc, valid-type]
            def __init__(self, args, *rest, **kwargs):
                super().__init__(args, *rest, **kwargs)
                if args[0] in (str(fake.script), "git"):
                    fake.procs.append(self)

        monkeypatch.setattr(gitstore.subprocess, "Popen", Noting)
        return self

    def stopped(self) -> None:
        """Some process of it was stopped by a signal, and none is left running."""
        assert any(p.returncode in (-signal.SIGTERM, -signal.SIGKILL) for p in self.procs), [
            p.returncode for p in self.procs
        ]
        for proc in self.procs:
            if proc.poll() is None:
                proc.kill()  # a process this test made: not left behind, whatever the code did
                raise AssertionError(f"the git process {proc.pid} is still running")


@pytest.fixture
def real() -> str:
    return gitstore.program()


def _hang(monkeypatch, tmp_path, real: str, *patterns: str) -> Fake:
    fake = Fake(tmp_path / "fake", real, patterns).noted(monkeypatch)
    monkeypatch.setattr(gitstore, "_PROGRAM", [str(fake.script)])
    return fake


def _back(monkeypatch, real: str) -> None:
    monkeypatch.setattr(gitstore, "_PROGRAM", [real])


def _kept(root: Path) -> str:
    """A digest of every file and folder under `root` but the objects (written and never referenced) and the
    scratch folder: the refs, the logs, the files of the instance."""
    h = hashlib.sha256()
    for p in sorted(root.rglob("*")):
        rel = p.relative_to(root)
        if "objects" in rel.parts or ".scratch" in rel.parts:
            continue
        h.update(rel.as_posix().encode() + b"\0")
        if p.is_file():
            h.update(p.read_bytes())
    return h.hexdigest()


def _no_lock(root: Path) -> None:
    held = [p for p in root.rglob("*.lock")]
    assert not held, held


def _land(s, name: str):
    return ops.act(
        s.session(ANA, INSTANCE), "stub", "land", params={"name": name, "type": "concern"}
    )


def _made(tmp_path, **settings):
    """A store over a real repository with two landings, and a second store over it (fresh caches) that
    runs with the short limit."""
    root = tmp_path / "store"
    first = started(root, kind="scat", instance=INSTANCE, **settings)
    assert isinstance(_land(first, "concerns/a.md"), ops.Landed)
    return root, opened(root, "scat", INSTANCE, git_timeout=LIMIT, **settings)


def _try(call):
    """What `call` gives, or the surface error it stops with; any other exception is a failed assertion."""
    try:
        return call()
    except Stop as stopped:
        return stopped.error
    except Exception as exc:  # noqa: BLE001 (a raw exception is the failure under test)
        raise AssertionError(f"raised {type(exc).__name__}: {str(exc)[:160]}") from None


def _timed(monkeypatch) -> list[float]:
    """Note how long each call of the store's limited runner takes, in seconds. A call that ran past the limit
    is the one that was stopped; the time of the other commands of a read or a landing (late on a busy
    machine) is no part of what the limit bounds, so a test judges the longest single call, not the whole."""
    taken: list[float] = []
    run = gitstore._limited

    def timed(*args, **kwargs):
        began = time.monotonic()
        try:
            return run(*args, **kwargs)
        finally:
            taken.append(time.monotonic() - began)

    monkeypatch.setattr(gitstore, "_limited", timed)
    return taken


def _refused(got, command: str) -> str:
    assert isinstance(got, SurfaceError), got
    assert got.kind == RAISED, got
    one_line(got.found)
    assert f"`git {command}`" in got.found and "`git_timeout`" in got.found, got.found
    return got.found


# ---- reads: each command a read starts ---------------------------------------------------------------------------------


@pytest.mark.parametrize("command", ["for-each-ref", "ls-tree", "cat-file"])
def test_a_read_whose_git_command_hangs_ends_in_a_bounded_refusal_naming_the_command(
    tmp_path, monkeypatch, real, command
):
    root, s = _made(tmp_path)
    before = _kept(root)
    taken = _timed(monkeypatch)
    fake = _hang(monkeypatch, tmp_path, real, command)
    got = _try(lambda: ops.state(s.session(ANA, INSTANCE)))
    _refused(got, command)
    assert max(taken) < HANG - 0.2, f"a git call waited {max(taken):.2f} s for a hung git"
    fake.stopped()
    assert _kept(root) == before
    _no_lock(root)
    _back(monkeypatch, real)
    assert type(ops.state(opened(root, "scat", INSTANCE).session(ANA, INSTANCE))).__name__ == (
        "StateRead"
    )


def test_a_hung_log_names_the_command_for_the_history_the_store_gives(tmp_path, monkeypatch, real):
    _, s = _made(tmp_path)
    fake = _hang(monkeypatch, tmp_path, real, "log --first-parent")
    _refused(_try(lambda: s.store.history(INSTANCE)), "log")
    fake.stopped()


def test_a_hung_merge_base_names_the_command_for_a_version_looked_up(tmp_path, monkeypatch, real):
    _, s = _made(tmp_path)
    version = s.store.head(INSTANCE)
    fake = _hang(monkeypatch, tmp_path, real, "merge-base")
    _refused(_try(lambda: s.store.known(INSTANCE, version)), "merge-base")
    fake.stopped()


@pytest.mark.parametrize("call", ["head", "snapshots", "kept_trials", "kept_trial"])
def test_a_hung_listing_of_refs_is_refused_whichever_read_asks_for_it(
    tmp_path, monkeypatch, real, call
):
    _, s = _made(tmp_path)
    fake = _hang(monkeypatch, tmp_path, real, "for-each-ref")
    args = (INSTANCE, "h1") if call == "kept_trial" else (INSTANCE,)
    _refused(_try(lambda: getattr(s.store, call)(*args)), "for-each-ref")
    fake.stopped()


# ---- landings: nothing half moved --------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "command,pattern",
    [
        ("hash-object", "hash-object"),
        ("mktree", "mktree"),
        ("commit-tree", "commit-tree"),
        ("update-ref", "update-ref -m"),
    ],
)
def test_a_landing_whose_git_command_hangs_is_refused_and_leaves_the_repository_as_it_was(
    tmp_path, monkeypatch, real, command, pattern
):
    root, s = _made(tmp_path)
    before, version = _kept(root), s.store.head(INSTANCE)
    taken = _timed(monkeypatch)
    fake = _hang(monkeypatch, tmp_path, real, pattern)
    got = _try(lambda: _land(s, "concerns/b.md"))
    assert max(taken) < HANG - 0.2, taken
    _refused(got, command)
    fake.stopped()
    assert _kept(root) == before, "a refs or file of the repository changed"
    assert GitStore(root).head(INSTANCE) == version
    _no_lock(root)
    _back(monkeypatch, real)
    again = _land(opened(root, "scat", INSTANCE), "concerns/b.md")
    assert isinstance(again, ops.Landed), again
    assert again.version != version


def test_a_snapshot_whose_name_check_hangs_is_refused_and_leaves_the_repository_as_it_was(
    tmp_path, monkeypatch, real
):
    root, s = _made(tmp_path)
    before = _kept(root)
    fake = _hang(monkeypatch, tmp_path, real, "check-ref-format")
    got = _try(lambda: snap.snapshot(s.session(ANA, INSTANCE), "first-cut", "a cut"))
    _refused(got, "check-ref-format")
    fake.stopped()
    assert _kept(root) == before
    _no_lock(root)


@pytest.mark.parametrize(
    "pattern,command",
    [("hash-object -w --stdin", "hash-object"), ("update-ref refs/byoo/trials", "update-ref")],
)
def test_a_kept_trial_whose_git_command_hangs_is_refused_and_keeps_no_ref(
    tmp_path, monkeypatch, real, pattern, command
):
    root, s = _made(tmp_path)
    fake = _hang(monkeypatch, tmp_path, real, pattern)
    _refused(_try(lambda: s.store.keep_trial(INSTANCE, "h1", {"at": "x"})), command)
    fake.stopped()
    _back(monkeypatch, real)
    assert GitStore(root).kept_trial(INSTANCE, "h1") is None
    _no_lock(root)


def test_a_hung_update_of_the_copy_s_ref_says_the_landing_was_made(tmp_path, monkeypatch, real):
    root, s = _made(tmp_path, checkout=tmp_path / "copy")
    s = opened(root, "scat", INSTANCE, checkout=tmp_path / "copy", git_timeout=LIMIT)
    version = s.store.head(INSTANCE)
    fake = _hang(monkeypatch, tmp_path, real, "update-ref refs/byoo/checkout")
    got = _try(lambda: _land(s, "concerns/b.md"))
    found = _refused(got, "update-ref")
    fake.stopped()
    moved = GitStore(root).head(INSTANCE)
    assert moved != version, "the landing is made before the copy's ref is moved"
    assert "the landing is made" in found and moved[:12] in found, found
    _no_lock(root)


# ---- the repository a store makes, and the program itself -------------------------------------------------------------


@pytest.mark.parametrize("command", ["init", "config", "symbolic-ref"])
def test_a_hung_command_of_a_repository_being_made_is_refused_and_leaves_none_behind(
    tmp_path, monkeypatch, real, command
):
    fake = _hang(monkeypatch, tmp_path, real, command)
    root = tmp_path / "fresh"
    store = GitStore(root, git_timeout=LIMIT)
    _refused(_try(lambda: store.repository("new")), command)
    fake.stopped()
    assert not [p for p in root.iterdir() if p.name.endswith(".git") or p.name.startswith(".new-")]


def test_a_hung_exec_path_lookup_is_refused(tmp_path, monkeypatch, real):
    folder = tmp_path / "bin"
    fake = Fake(folder, real, ("--exec-path",)).noted(monkeypatch)
    monkeypatch.setattr(gitstore, "_PROGRAM", [])
    monkeypatch.setenv("PATH", f"{folder}{os.pathsep}{os.environ['PATH']}")
    store = GitStore(tmp_path / "fresh", git_timeout=LIMIT)
    _refused(_try(lambda: store.repository("new")), "--exec-path")
    fake.stopped()
    assert gitstore._PROGRAM == [], "a lookup that was refused is not kept"


def test_a_limit_changed_after_the_repository_is_open_takes_effect(tmp_path, monkeypatch, real):
    root, _ = _made(tmp_path)
    store = GitStore(root)
    store.head(INSTANCE)  # the repository is open, at the default limit
    store.set_limits(git_timeout=LIMIT)
    taken = _timed(monkeypatch)
    fake = _hang(monkeypatch, tmp_path, real, "for-each-ref")
    assert isinstance(_try(lambda: store.head(INSTANCE)), SurfaceError)
    assert max(taken) < HANG - 0.2, taken
    fake.stopped()


def test_a_command_that_ends_in_time_is_not_disturbed(tmp_path, real):
    _, s = _made(tmp_path)
    assert type(ops.state(s.session(ANA, INSTANCE))).__name__ == "StateRead"
    assert isinstance(_land(s, "concerns/b.md"), ops.Landed)


# ---- git holding ref locks when the limit passes ----------------------------------------------------------------------


def test_a_git_stopped_while_it_holds_the_ref_locks_leaves_none(tmp_path, monkeypatch):
    root, s = _made(tmp_path)
    repo = s.store.repository(INSTANCE)
    hook = Path(repo.path) / "hooks" / "reference-transaction"
    hook.parent.mkdir(exist_ok=True)
    hook.write_text(f'#!/bin/sh\nif [ "$1" = prepared ]; then exec sleep {HANG}; fi\n')
    hook.chmod(hook.stat().st_mode | stat.S_IXUSR)
    before = _kept(root)
    taken = _timed(monkeypatch)
    got = _try(lambda: _land(s, "concerns/b.md"))
    assert max(taken) < HANG - 0.2, taken
    _refused(got, "update-ref")
    assert _kept(root) == before
    _no_lock(root)
    hook.unlink()
    assert isinstance(_land(opened(root, "scat", INSTANCE), "concerns/b.md"), ops.Landed)


# ---- the real loop of folders, in a subprocess killed on a time limit -------------------------------------------------

CHILD = """
import json, sys, time
from pathlib import Path
from byoo_surface.layer import operations as ops
from byoo_surface.layer import snapshot as snap
from byoo_surface.layer.refusals import Stop, SurfaceError
from probes_kit import opened
from surface_kit import ANA

root, instance, what = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
s = opened(root, "scat", instance, git_timeout=1)
began = time.monotonic()
try:
    if what == "state":
        got = ops.state(s.session(ANA, instance))
    elif what == "land":
        got = ops.act(s.session(ANA, instance), "stub", "land",
                      params={"name": "concerns/b.md", "type": "concern"})
    else:
        got = getattr(s.store, what)(instance)
except Stop as stopped:
    got = stopped.error
out = {"took": time.monotonic() - began, "type": type(got).__name__}
if isinstance(got, SurfaceError):
    out.update(kind=got.kind, found=got.found)
print(json.dumps(out))
"""


def _loop(repo: Path) -> None:
    """A folder under the snapshot refs that holds a link to itself and one to its parent."""
    folder = repo / "refs" / "tags" / "snapshot"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "self").symlink_to(".")
    (folder / "up").symlink_to("..")


def _strays(where: Path) -> list[int]:
    """The pids of processes whose command line holds `where` (this test's own repository)."""
    out = subprocess.run(
        ["ps", "-axo", "pid=,command="], capture_output=True, text=True, check=False
    ).stdout
    return [
        int(line.split(None, 1)[0])
        for line in out.splitlines()
        if str(where) in line and int(line.split(None, 1)[0]) != os.getpid()
    ]


@pytest.mark.parametrize("what", ["state", "land", "head", "snapshots"])
def test_a_loop_of_folders_under_the_refs_ends_a_read_or_a_landing_in_a_bounded_refusal(
    tmp_path, what
):
    root, s = _made(tmp_path)
    repo = Path(s.store.repository(INSTANCE).path)
    _loop(repo)
    before = _kept(root)
    env = {**os.environ, "PYTHONPATH": str(HERE)}
    try:
        done = subprocess.run(
            [sys.executable, "-c", CHILD, str(root), INSTANCE, what],
            capture_output=True,
            text=True,
            check=False,
            timeout=12,
            env=env,
            cwd=tmp_path,
        )
        stopped = None
    except subprocess.TimeoutExpired:
        stopped = "the read did not end within 12 s: the loop hangs git"
    finally:
        for pid in _strays(
            repo
        ):  # the hung git of an unfixed store: made by this test, stopped by it
            os.kill(pid, signal.SIGKILL)
    assert stopped is None, stopped
    assert done.returncode == 0, done.stderr[-500:]
    out = json.loads(done.stdout.strip().splitlines()[-1])
    assert out["type"] == "SurfaceError" and out["kind"] == RAISED, out
    one_line(out["found"])
    assert "`git for-each-ref`" in out["found"] and "`git_timeout`" in out["found"], out
    assert 0.9 < out["took"] < 6, out
    assert _strays(repo) == [], "a git process is left running"
    assert _kept(root) == before


# ---- the setting ------------------------------------------------------------------------------------------------------

BAD = {
    "zero": 0,
    "negative": -1,
    "past-max": 3601,
    "huge": 10**30,
    "nan": float("nan"),
    "inf": float("inf"),
    "text": "5",
    "true": True,
    "list": [5],
}


def _refusal(call) -> SurfaceError:
    try:
        call()
    except Stop as stopped:
        return stopped.error
    raise AssertionError("no refusal")


def test_the_git_timeout_defaults_to_60_seconds_and_takes_above_0_up_to_3600(tmp_path):
    assert layer_store.GIT_TIMEOUT == 60 and layer_store.GIT_TIMEOUT_MAX == 3600
    assert GitStore(tmp_path / "s").git_timeout == 60
    assert GitStore(tmp_path / "s", git_timeout=0.5).git_timeout == 0.5
    assert GitStore(tmp_path / "s", git_timeout=3600).git_timeout == 3600
    store = GitStore(tmp_path / "s")
    store.set_limits(git_timeout=12)
    assert store.git_timeout == 12
    store.set_limits(file_bytes=5000)  # a limit not given is kept
    assert store.git_timeout == 12


@pytest.mark.parametrize("name", BAD)
def test_a_bad_git_timeout_is_refused_naming_the_setting_in_the_library(tmp_path, name):
    error = _refusal(lambda: GitStore(tmp_path / "s", git_timeout=BAD[name]))
    assert error.kind == BAD_ARGUMENTS
    one_line(error.found)
    assert "`git_timeout`" in error.found and "`git_timeout`" in error.where


@pytest.mark.parametrize("name", BAD)
def test_a_bad_git_timeout_given_to_set_limits_sets_nothing(tmp_path, name):
    store = GitStore(tmp_path / "s")
    before = (store.limits, store.lock_wait, store.git_timeout)
    error = _refusal(lambda: store.set_limits(file_bytes=5000, git_timeout=BAD[name]))
    one_line(error.found)
    assert "`git_timeout`" in error.found
    assert (store.limits, store.lock_wait, store.git_timeout) == before


@pytest.mark.parametrize(
    "text",
    ["0", "0.0", "-5", "1.5x", "", " 7", "true", "3601", str(10**30), "٣", "1e3", "0.0000001"],
)
def test_an_invalid_variable_is_refused_naming_the_variable(text):
    error = _refusal(lambda: layer_store.limits_from({"BYOO_SURFACE_GIT_TIMEOUT": text}))
    assert error.kind == BAD_ARGUMENTS
    one_line(error.found)
    assert "BYOO_SURFACE_GIT_TIMEOUT" in error.found and "BYOO_SURFACE_GIT_TIMEOUT" in error.where


def test_a_huge_variable_is_refused_on_one_bounded_line():
    error = _refusal(lambda: layer_store.limits_from({"BYOO_SURFACE_GIT_TIMEOUT": "9" * 5000}))
    one_line(error.found)
    assert "BYOO_SURFACE_GIT_TIMEOUT" in error.found


def test_the_variable_gives_the_setting(tmp_path):
    assert layer_store.limits_from({"BYOO_SURFACE_GIT_TIMEOUT": "90"}) == {"git_timeout": 90}
    assert layer_store.limits_from({"BYOO_SURFACE_GIT_TIMEOUT": "2.5"}) == {"git_timeout": 2.5}
    assert layer_store.limits_from({"BYOO_SURFACE_GIT_TIMEOUT": "0.001"}) == {"git_timeout": 0.001}
    store = GitStore(tmp_path / "s")
    layer_store.apply_limits(store, {"git_timeout": 7}, "here")
    assert store.git_timeout == 7


def test_a_store_that_takes_no_limits_is_refused_naming_the_git_timeout_variable():
    class Plain:
        pass

    error = _refusal(lambda: layer_store.apply_limits(Plain(), {"git_timeout": 7}, "here"))
    assert "BYOO_SURFACE_GIT_TIMEOUT" in error.found


def test_the_command_line_gives_the_variable_to_the_store_it_opens(tmp_path):
    opens: list = []
    status, out = _cli(tmp_path, {"BYOO_SURFACE_GIT_TIMEOUT": "2.5"}, opens)
    assert opens and opens[0].git_timeout == 2.5, (status, out[:300])


def test_the_command_line_refuses_an_invalid_variable_naming_it(tmp_path):
    status, out = _cli(tmp_path, {"BYOO_SURFACE_GIT_TIMEOUT": "0"}, [])
    got = json.loads(out)
    assert status != 0 and got["kind"] == BAD_ARGUMENTS
    assert "BYOO_SURFACE_GIT_TIMEOUT" in got["found"]
    one_line(got["found"])


def test_the_mcp_entry_point_gives_the_variable_to_the_surface_s_store(tmp_path):
    store = GitStore(tmp_path / "s")
    surface = type("Held", (), {})()
    surface.store = store
    mcp_main.store_limits(surface, {"BYOO_SURFACE_GIT_TIMEOUT": "33"})
    assert store.git_timeout == 33
    with pytest.raises(SystemExit) as refused:
        mcp_main.store_limits(surface, {"BYOO_SURFACE_GIT_TIMEOUT": "-1"})
    assert "BYOO_SURFACE_GIT_TIMEOUT" in str(refused.value)


def test_the_design_note_states_the_setting_its_variable_and_its_default():
    text = (ROOT / "docs" / "surface" / "design.md").read_text()
    line = next((x for x in text.split("\n") if "`git_timeout`" in x), "")
    assert "`BYOO_SURFACE_GIT_TIMEOUT`" in line and "60 seconds" in line
    assert "3600" in line and "`GitStore(root, git_timeout=...)`" in line


def _cli(tmp_path, environ, opens):
    bindings = tmp_path / "bindings.json"
    rows = [{"instance": "i", "subject": "ana", "actor": "Ana", "role": "coder"}]
    bindings.write_text(json.dumps({"bindings": rows}))
    out = io.StringIO()

    def open_store(root):
        store = GitStore(root)
        opens.append(store)
        return store

    head = ["--installed", "surface_kit:CRATES", "--bindings", str(bindings)]
    head += ["--store", str(tmp_path / "store"), "--instance", "i", "--actor", "ana"]
    status = cli_main.main(
        [*head, "state", "--json"], environ=environ, open_store=open_store, out=out
    )
    return status, out.getvalue()
