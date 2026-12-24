"""The wall-clock limit on git processes, hardened after its review.

- a landing whose copy-of-the-state ref hangs leaves the local copy and its ref in agreement, so a later read
  or landing is not refused as a change made outside the surface;
- a timed-out move of the version ref is followed by a read of the refs: a ref moved says the landing is made
  (a retry would land twice), a ref not moved is the plain refusal, and refs that cannot be read say so; a
  child that has exited by the time it is reaped is a success, never a refusal;
- the output of a git process is capped (standard output by the store's own read limit, standard error by a
  small fixed number) and the process stopped past it, with a peak memory that stays small;
- a git that ignores the request to end is killed after the grace; the children it forked are stopped with it
  (git runs in a session of its own and the store signals that group only);
- the entry point's note names the variable.

Every stand-in `git` hangs for five seconds at most (three where it ignores the request); a flood runs in a subprocess killed on a time limit.
"""

from __future__ import annotations

import json
import os
import signal
import stat
import subprocess
import sys
import time
from pathlib import Path

import pytest
from byoo_surface.layer import operations as ops
from byoo_surface.layer.refusals import RAISED, Stop, stop
from byoo_surface.mcp import __main__ as mcp_main
from byoo_surface.stores import git as gitstore
from byoo_surface.stores.git import GitStore
from probes_kit import one_line, opened
from support import budgets
from test_git_timeout import (
    HANG,
    HERE,
    INSTANCE,
    LIMIT,
    _back,
    _hang,
    _land,
    _made,
    _no_lock,
    _refused,
    _strays,
    _try,
)

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "support"))  # tests/ is not a package

from platform_probes import processes_with, was_killed


@pytest.fixture
def real() -> str:
    return gitstore.program()


def _stand(folder: Path, real: str, pattern: str, body: str) -> Path:
    """A `git` that runs `body` (shell) for a command holding `pattern`, else the real one."""
    folder.mkdir(parents=True, exist_ok=True)
    script = folder / "git"
    script.write_text(
        f'#!/bin/sh\ncase "$*" in\n  *\'{pattern}\'*)\n{body}\n    ;;\nesac\nexec "{real}" "$@"\n'
    )
    script.chmod(script.stat().st_mode | stat.S_IXUSR)
    return script


PATIENCE = 30
"""The limit, in seconds, of a stand-in that tells the store when to stop it (`_on_ready`): the store's own clock
never reaches it; it is the bound after which a stand-in that never became ready is refused."""


def _on_ready(monkeypatch, ready: Path) -> None:
    """Make the store's limit fire when the stand-in is ready, not after a time. The stand-in creates `ready`
    once it has done its part (written its pids, set its trap); from then on the store's clock reads an hour
    ahead, so its next look at the process finds the limit passed. The stand-in is then stopped after its setup
    and before it ends, however late a loaded machine ran the setup: the test judges the stop, never a duration."""
    real = time.monotonic

    class Clock:
        def __getattr__(self, name):
            return getattr(time, name)

        @staticmethod
        def monotonic() -> float:
            return real() + (3600.0 if ready.exists() else 0.0)

    monkeypatch.setattr(gitstore, "time", Clock())


def _recording(monkeypatch) -> list:
    """Every process started through the store's module is noted here."""
    started_by = subprocess.Popen
    seen: list = []

    class Noting(started_by):  # type: ignore[misc, valid-type]
        def __init__(self, args, *rest, **kwargs):
            super().__init__(args, *rest, **kwargs)
            seen.append(self)

    monkeypatch.setattr(gitstore.subprocess, "Popen", Noting)
    return seen


def _bare(tmp_path: Path, real: str) -> Path:
    path = tmp_path / "r.git"
    subprocess.run([real, "init", "--bare", "-q", str(path)], check=True, capture_output=True)
    return path


def _alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    return True


# ---- a git that ignores the request to end -------------------------------------------------------------------------


def test_a_git_that_ignores_the_request_to_end_is_killed_after_the_grace(
    tmp_path, monkeypatch, real
):
    monkeypatch.setattr(gitstore, "STOP_GRACE", 0.3)
    ready = tmp_path / "ready"
    script = _stand(
        tmp_path / "fake",
        real,
        "for-each-ref",
        f"    trap '' TERM\n    : > {ready}\n    exec sleep {budgets.seconds(3):g}",
    )
    monkeypatch.setattr(gitstore, "_PROGRAM", [str(script)])
    seen = _recording(monkeypatch)
    # the stand-in sets its trap, then creates `ready`; the limit fires on `ready` (however late that is), and
    # the hang (sleep 3) outlasts the grace, so a request that was enough would not be what ended it
    _on_ready(monkeypatch, ready)
    repo = gitstore.Repository(_bare(tmp_path, real), timeout=PATIENCE)
    got = _try(lambda: repo.refs("refs/"))
    took = time.time() - ready.stat().st_mtime
    _refused(got, "for-each-ref")
    hung = [p for p in seen if p.args[0] == str(script)]
    assert hung and was_killed(hung[-1].returncode, signal.SIGKILL), [p.returncode for p in hung]
    # from the stand-in's readiness: the grace 0.3 + 2 s of margin, under the hang of 3 (both scaled to the machine)
    assert took < 0.3 + budgets.seconds(2.0), took


# ---- what a git forked goes with it ---------------------------------------------------------------------------------


def test_the_children_a_hung_git_forked_are_stopped_with_it_one_that_ignores_the_request_too(
    tmp_path, monkeypatch, real
):
    monkeypatch.setattr(gitstore, "STOP_GRACE", 0.5)
    pids, ready = tmp_path / "pids", tmp_path / "ready"
    body = (
        f"    sleep 60 &\n    echo $! >> {pids}\n    (trap '' TERM; exec sleep 60) &\n"
        f"    echo $! >> {pids}\n    : > {ready}\n    exec sleep {HANG}"
    )
    script = _stand(tmp_path / "fake", real, "for-each-ref", body)
    monkeypatch.setattr(gitstore, "_PROGRAM", [str(script)])
    # the stand-in writes its pids, then `ready`; the limit fires on `ready` (however late that is), not on a time
    _on_ready(monkeypatch, ready)
    repo = gitstore.Repository(_bare(tmp_path, real), timeout=PATIENCE)
    try:
        _refused(_try(lambda: repo.refs("refs/")), "for-each-ref")
        sleepers = [int(x) for x in pids.read_text().split()]
        assert len(sleepers) == 2
        until = time.monotonic() + 4
        while any(_alive(p) for p in sleepers) and time.monotonic() < until:
            time.sleep(0.05)
        left = [p for p in sleepers if _alive(p)]
        assert not left, f"children of the hung git are still running: {left}"
    finally:
        # a sleeper this test made, left by a store that did not stop it
        ours = [int(x) for x in pids.read_text().split()] if pids.exists() else []
        for pid in set(ours) & set(processes_with("sleep 60")):
            os.kill(pid, signal.SIGKILL)


def test_the_store_signals_only_the_group_of_the_process_it_started(tmp_path, monkeypatch, real):
    sent: list = []
    group = os.killpg

    def noted(pgid, sig):
        sent.append(pgid)
        return group(pgid, sig)

    monkeypatch.setattr(os, "killpg", noted)
    script = _stand(tmp_path / "fake", real, "for-each-ref", f"    exec sleep {HANG}")
    monkeypatch.setattr(gitstore, "_PROGRAM", [str(script)])
    seen = _recording(monkeypatch)
    repo = gitstore.Repository(_bare(tmp_path, real), timeout=0.3)
    _refused(_try(lambda: repo.refs("refs/")), "for-each-ref")
    hung = [p.pid for p in seen if p.args[0] == str(script)]
    assert sent and set(sent) <= set(hung), (sent, hung)
    assert os.getpgid(0) not in sent


# ---- a child that exited by the time it is reaped is a success -------------------------------------------------------


@pytest.mark.parametrize("poll_lies", [False, True], ids=["exited", "exited-while-asked-to-end"])
def test_a_child_that_has_exited_when_the_limit_passes_is_a_success(monkeypatch, poll_lies):
    started_by = subprocess.Popen

    class Racy(started_by):  # type: ignore[misc, valid-type]
        """A child that has finished (and written) by the time the wait is cut short at its limit."""

        timed = False

        def wait(self, timeout=None):
            if timeout is None:
                return super().wait()
            super().wait()
            raise subprocess.TimeoutExpired(self.args, timeout)

        def communicate(self, input=None, timeout=None):
            if timeout is not None and not self.timed:
                self.timed = True
                super().wait()
                raise subprocess.TimeoutExpired(self.args, timeout)
            return super().communicate(input)

        def poll(self):
            return None if poll_lies else super().poll()

        def terminate(self):
            pass

    monkeypatch.setattr(gitstore.subprocess, "Popen", Racy)
    done = _try(lambda: gitstore._limited([sys.executable, "-c", "print('done')"], timeout=0.05))
    assert isinstance(done, subprocess.CompletedProcess), done
    assert done.returncode == 0 and done.stdout == b"done\n", done


# ---- a move of the version ref that timed out ------------------------------------------------------------------------


def test_a_move_stopped_after_git_moved_the_ref_says_the_landing_is_made(tmp_path):
    _, s = _made(tmp_path)
    root = tmp_path / "store"
    repo = s.store.repository(INSTANCE)
    version = s.store.head(INSTANCE)
    hook = Path(repo.path) / "hooks" / "reference-transaction"
    hook.parent.mkdir(exist_ok=True)
    hook.write_text(f'#!/bin/sh\nif [ "$1" = committed ]; then exec sleep {HANG}; fi\n')
    hook.chmod(hook.stat().st_mode | stat.S_IXUSR)
    got = _try(lambda: _land(s, "concerns/b.md"))
    head = GitStore(root).head(INSTANCE)
    assert head != version, "the hook runs after git moved the refs"
    found = _refused(got, "update-ref")
    assert "the landing is made" in found and head[:12] in found, found
    _no_lock(root)
    hook.unlink()
    assert type(ops.state(opened(root, "scat", INSTANCE).session(*_who()))).__name__ == "StateRead"


def _who():
    from surface_kit import ANA

    return ANA, INSTANCE


def test_a_move_stopped_before_git_moved_the_ref_says_it_is_not_made(tmp_path, monkeypatch, real):
    _, s = _made(tmp_path)
    fake = _hang(monkeypatch, tmp_path, real, "update-ref -m")
    found = _refused(_try(lambda: _land(s, "concerns/b.md")), "update-ref")
    fake.stopped()
    assert "the landing is made" not in found, found


def test_when_the_refs_cannot_be_read_after_a_stopped_move_the_refusal_says_so(
    tmp_path, monkeypatch, real
):
    _, s = _made(tmp_path)
    _hang(monkeypatch, tmp_path, real, "update-ref -m")
    state = {"stopped": False}
    run, refs = gitstore.Repository.run, gitstore.Repository.refs

    def run_noting(self, *args, **kwargs):
        try:
            return run(self, *args, **kwargs)
        except Stop:
            state["stopped"] = True
            raise

    def refs_failing(self, *args, **kwargs):
        if state["stopped"]:
            raise stop(
                RAISED,
                "`git for-each-ref` ran longer than the store setting `git_timeout`",
                "x",
                "y",
            )
        return refs(self, *args, **kwargs)

    monkeypatch.setattr(gitstore.Repository, "run", run_noting)
    monkeypatch.setattr(gitstore.Repository, "refs", refs_failing)
    got = _try(lambda: _land(s, "concerns/b.md"))
    assert getattr(got, "kind", None) == RAISED, got
    one_line(got.found)
    assert "whether the landing was made is not known" in got.found, got.found


# ---- the copy and its ref agree after a hung update of the ref ---------------------------------------------------------


def test_after_a_hung_update_of_the_copy_s_ref_the_copy_and_the_ref_agree(
    tmp_path, monkeypatch, real
):
    copy = tmp_path / "copy"
    root, _ = _made(tmp_path, checkout=copy)
    s = opened(root, "scat", INSTANCE, checkout=copy, git_timeout=LIMIT)
    fake = _hang(monkeypatch, tmp_path, real, "update-ref refs/byoo/checkout")
    _refused(_try(lambda: _land(s, "concerns/b.md")), "update-ref")
    fake.stopped()
    _back(monkeypatch, real)

    def agree(store: GitStore) -> str:
        ref = store.repository(INSTANCE).refs(gitstore.CHECKOUT_REF)[gitstore.CHECKOUT_REF]
        assert store.checkout_files(INSTANCE) == store.tree(INSTANCE, ref).state_files(), (
            "the local copy is not the state at its ref"
        )
        return ref

    agree(GitStore(root, checkout=copy))
    again = opened(root, "scat", INSTANCE, checkout=copy)
    read = ops.state(again.session(*_who()))
    assert type(read).__name__ == "StateRead", read
    landed = _land(again, "concerns/c.md")
    assert isinstance(landed, ops.Landed), landed
    final = GitStore(root, checkout=copy)
    assert agree(final) == final.head(INSTANCE)


# ---- the output of a git process is capped --------------------------------------------------------------------------

FLOOD = """
import json, sys, time
from pathlib import Path
from own_peak import own_peak_bytes
from byoo_surface.layer.refusals import Stop
from byoo_surface.stores import git as g

script, path = sys.argv[1], sys.argv[2]
g._PROGRAM[:] = [script]
cap = 8 * 1024 * 1024
repo = g.Repository(Path(path), timeout=1.5, cap=cap)
before = own_peak_bytes()
began = time.monotonic()
out = {}
try:
    repo.refs("refs/")
    out["ok"] = True
except Stop as stopped:
    out.update(kind=stopped.error.kind, found=stopped.error.found)
out["took"] = time.monotonic() - began
out["grew_mb"] = (own_peak_bytes() - before) / 1e6
print(json.dumps(out))
"""


@pytest.mark.parametrize("stream", ["output", "error"])
def test_a_git_that_floods_its_output_is_stopped_past_the_cap_with_memory_held_small(
    tmp_path, real, stream
):
    redirect = "" if stream == "output" else " >&2"
    body = f"    while :; do head -c 5000000 /dev/zero{redirect}; sleep 0.05; done"
    script = _stand(tmp_path / "fake", real, "for-each-ref", body)
    repo = _bare(tmp_path, real)
    try:
        done = subprocess.run(
            [sys.executable, "-c", FLOOD, str(script), str(repo)],
            capture_output=True,
            text=True,
            check=False,
            timeout=10,
            env={
                **os.environ,
                "PYTHONPATH": os.pathsep.join([str(HERE), str(Path(HERE).parent / "support")]),
            },
            cwd=tmp_path,
        )
        stopped = None
    except subprocess.TimeoutExpired:
        stopped = "the flood was not stopped within 10 s"
    finally:
        for pid in _strays(script):
            os.kill(pid, signal.SIGKILL)
    assert stopped is None, stopped
    assert done.returncode == 0, done.stderr[-400:]
    out = json.loads(done.stdout.strip().splitlines()[-1])
    assert out.get("kind") == RAISED, out
    one_line(out["found"])
    assert "`git for-each-ref`" in out["found"] and "output over the limit" in out["found"], out
    assert out["took"] < 1.4 and out["grew_mb"] < 80, out
    assert _strays(script) == []


def test_a_read_well_over_a_default_record_is_not_refused_by_the_cap(tmp_path, real):
    path = _bare(tmp_path, real)
    blob = tmp_path / "big"
    blob.write_bytes(b"x" * (20 * 1024 * 1024))
    oid = subprocess.run(
        [real, f"--git-dir={path}", "hash-object", "-w", str(blob)],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    got = gitstore.Repository(path, cap=gitstore.OUTPUT_CAP).blobs([oid])
    assert len(got[oid]) == 20 * 1024 * 1024


def test_the_cap_is_the_default_or_twice_the_file_limit_whichever_is_larger(tmp_path):
    assert GitStore(tmp_path / "a").repository("x").cap == gitstore.OUTPUT_CAP
    big = 2 * gitstore.OUTPUT_CAP
    store = GitStore(tmp_path / "b", file_bytes=big)
    assert store.repository("x").cap == 2 * big
    store.set_limits(file_bytes=1000)
    assert store.repository("x").cap == gitstore.OUTPUT_CAP


# ---- the note of the entry point ----------------------------------------------------------------------------------


def test_the_entry_point_s_note_names_the_git_timeout_variable():
    assert "BYOO_SURFACE_GIT_TIMEOUT" in (mcp_main.__doc__ or "")
