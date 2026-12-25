"""The gate guard knows a gate by its lock file, not by command-line text (unit WP8-CI1-S, ACE addition).

Requirements (PM5 to the writer, 24 Dec, after the guard took a dry run of the gate script for a gate):
* scripts/gate-shards.sh writes a lock file holding its own PID when it starts and removes it on exit
  (`trap ... EXIT`, and on INT and TERM); the lock's path is named in one place, scripts/gate-lock-path,
  which the script and the guard both read (GATE_LOCK overrides it in both, for tests);
* work-packages/briefs/gate-guard.py acts only while the lock names a live PID: with no lock, a lock
  naming a dead PID, or one that names no PID, it would stop nothing, even when a process names
  gate-shards.sh or runs in a gate tree; with a live lock it stops the kinds it always stopped, and
  BYOO_GUARD_ALLOW=1 and the gate tree's own processes stay exempt.
No test signals a process: liveness is injected, or read for this test's own PID or an exited child's.
"""

from __future__ import annotations

import importlib.util
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
GUARD_PY = ROOT / "work-packages" / "briefs" / "gate-guard.py"
GATE = ROOT / "scripts" / "gate-shards.sh"
LOCK_PATH_FILE = ROOT / "scripts" / "gate-lock-path"


def _load():
    spec = importlib.util.spec_from_file_location("byoo_gate_guard", GUARD_PY)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


guard = _load()

WT = "/Users/z/Documents/GitHub/byoo-wt/WP9-X"
GATE_TREE = "/Users/z/Documents/GitHub/byoo-wt/gate-trees/gate49"
WHOLE = "uv run --frozen --all-packages pytest -q"
PROCS = [  # (pid, command, cwd, environment)
    (101, f"bash {WT}/scripts/gate-shards.sh {GATE_TREE} g49 2", WT, ""),
    (102, WHOLE, WT, ""),
    (103, f"{WT}/.venv/bin/python -m pytest -n 4 tests/test_smoke.py", WT, ""),
    (104, "uv run pytest tests/domain/test_locality.py", WT, ""),
    (105, "uv run pytest tests/test_bounded_everywhere.py", WT, "BYOO_FULL=1"),
    (106, WHOLE, WT, "BYOO_GUARD_ALLOW=1"),
    (107, f"{GATE_TREE}/.venv/bin/pytest -q tests/surface", GATE_TREE, "BYOO_FULL=1"),
    (108, "uv run pytest tests/test_smoke.py", WT, ""),
    (109, WHOLE, "/Users/someone/else", ""),
]
STOPPED = {102, 103, 104, 105}


def _lock(tmp_path, text):
    p = tmp_path / "gate.lock"
    p.write_text(text)
    return str(p)


def test_no_lock_means_no_gate_even_when_a_process_names_the_script(tmp_path):
    assert guard.would_stop(PROCS, str(tmp_path / "absent.lock"), alive=lambda pid: True) == []


def test_a_lock_naming_a_dead_pid_means_no_gate(tmp_path):
    lock = _lock(tmp_path, "4242\n")
    assert guard.would_stop(PROCS, lock, alive=lambda pid: False) == []
    child = subprocess.run(
        [sys.executable, "-c", "import os; print(os.getpid())"], capture_output=True, check=False
    )
    dead = int(child.stdout)  # exited and reaped: no live process holds it now
    assert guard.gate_pid(_lock(tmp_path, f"{dead}\n"), alive=guard._alive) is None
    assert guard.would_stop(PROCS, _lock(tmp_path, f"{dead}\n")) == []


def test_a_lock_naming_no_pid_means_no_gate(tmp_path):
    for text in ("", "not a pid\n", "-3\n"):
        assert guard.would_stop(PROCS, _lock(tmp_path, text), alive=lambda pid: True) == [], text


def _live(tmp_path, start=None):
    """A lock naming this test's own live process, with its start time (or the one given)."""
    pid = os.getpid()
    return _lock(tmp_path, f"{pid}\n{start if start is not None else guard._started(pid)}\n")


def test_a_lock_naming_a_live_pid_stops_the_listed_kinds(tmp_path):
    lock = _live(tmp_path)
    assert guard.gate_pid(lock) == os.getpid()
    stops = dict(guard.would_stop(PROCS, lock))
    assert set(stops) == STOPPED, stops
    assert "whole-tree" in stops[102] and "xdist" in stops[103]
    assert "never-outside-a-gate" in stops[104] and "heavy" in stops[105]


def test_the_gate_is_not_recognised_by_command_line_or_gate_tree(tmp_path):
    absent = str(tmp_path / "absent.lock")
    in_tree = [(201, f"{GATE_TREE}/.venv/bin/pytest -q tests/surface", GATE_TREE, ""), *PROCS]
    assert guard.would_stop(in_tree, absent, alive=lambda pid: True) == []
    code = GUARD_PY.read_text()
    running = code[code.index("def gate_pid") : code.index("def main")]
    assert "gate-shards.sh" not in running and "GATE_TREE" not in running


def test_the_lock_path_is_named_in_one_place(monkeypatch):
    named = LOCK_PATH_FILE.read_text().strip()
    assert named.endswith("gate.lock"), named
    monkeypatch.delenv("GATE_LOCK", raising=False)
    assert guard.lock_path() == named
    monkeypatch.setenv("GATE_LOCK", "/elsewhere/x.lock")
    assert guard.lock_path() == "/elsewhere/x.lock"
    script = GATE.read_text()
    assert "scripts/gate-lock-path" in script and "gate.lock" not in script


def test_the_script_traps_exit_int_and_term():
    code = [ln for ln in GATE.read_text().splitlines() if not ln.lstrip().startswith("#")]
    traps = [ln for ln in code if re.match(r"\s*trap\s", ln)]
    on_exit = [ln for ln in traps if re.search(r"\bEXIT\b", ln)]
    assert len(on_exit) == 1 and 'rm -f "$GATE_LOCK"' in on_exit[0], traps
    for sig in ("INT", "TERM"):
        assert any(re.search(rf"\b{sig}\b", ln) and "exit" in ln for ln in traps), (sig, traps)
    first_stage = next(i for i, ln in enumerate(code) if re.match(r"\s*want fast", ln))
    writes = [i for i, ln in enumerate(code) if 'echo $$ > "$GATE_LOCK"' in ln]
    assert writes and writes[0] < first_stage, "the lock is written before any stage starts"


def test_the_script_writes_its_pid_and_removes_the_lock_on_exit(tmp_path):
    # A dry run of a copy under another name (no command line holds the script's name).
    copy = tmp_path / "gate_dry_copy.sh"
    copy.write_text(GATE.read_text())
    lock = tmp_path / "gate.lock"
    (tmp_path / "S").mkdir()
    env = {k: v for k, v in os.environ.items() if not k.startswith("BYOO_")}
    env.update({"GATE_DRY_RUN": "1", "S": str(tmp_path / "S"), "GATE_LOCK": str(lock)})
    r = subprocess.run(
        ["bash", str(copy), str(ROOT), "lbl", "2", "s4-rest"],
        capture_output=True,
        text=True,
        check=False,
        env=env,
        timeout=60,
    )
    assert r.returncode == 0, r.stderr
    held = re.search(rf"^lock: {re.escape(str(lock))} holds (\d+)$", r.stdout, re.MULTILINE)
    assert held, r.stdout
    assert not lock.exists(), "the trap removes the lock on exit"
    r = subprocess.run(
        ["bash", str(copy), str(ROOT), "lbl", "2", "no-such-shard"],
        capture_output=True,
        text=True,
        check=False,
        env=env,
        timeout=60,
    )
    assert r.returncode == 2 and not lock.exists(), r.stdout + r.stderr


# --- the lock holds the PID and its start time (ACE ruling, round 2) ----------------------------------


def test_the_start_time_of_a_live_process_is_read():
    start = guard._started(os.getpid())
    assert start and re.search(r"\d\d:\d\d:\d\d", start), start
    child = subprocess.run([sys.executable, "-c", "print(1)"], capture_output=True, check=False)
    assert child.returncode == 0
    assert guard._started(999999999) is None


def test_a_reused_pid_whose_start_time_differs_stops_nothing(tmp_path):
    lock = _live(tmp_path, start="Mon Jan  1 00:00:00 2001")
    assert guard.gate_pid(lock) is None
    assert guard.would_stop(PROCS, lock) == []


def test_a_lock_without_a_start_time_means_no_gate(tmp_path):
    assert guard.would_stop(PROCS, _lock(tmp_path, f"{os.getpid()}\n")) == []


def _dry(tmp_path, lock):
    copy = tmp_path / "gate_dry_copy.sh"
    copy.write_text(GATE.read_text())
    (tmp_path / "S").mkdir(exist_ok=True)
    env = {k: v for k, v in os.environ.items() if not k.startswith("BYOO_")}
    env.update({"GATE_DRY_RUN": "1", "S": str(tmp_path / "S"), "GATE_LOCK": lock})
    return subprocess.run(
        ["bash", str(copy), str(ROOT), "lbl", "2", "s4-rest"],
        capture_output=True,
        text=True,
        check=False,
        env=env,
        timeout=60,
    )


def test_a_gate_refuses_to_start_while_the_lock_names_a_live_gate(tmp_path):
    lock = _live(tmp_path)
    before = Path(lock).read_text()
    r = _dry(tmp_path, lock)
    assert r.returncode != 0, r.stdout
    assert "a gate is running" in r.stderr and str(os.getpid()) in r.stderr, r.stderr
    assert "start s4-rest" not in r.stdout, r.stdout
    assert Path(lock).read_text() == before, "the running gate's lock is left as it was"


@pytest.mark.parametrize("stale", ["reused", "dead"])
def test_a_stale_lock_is_overwritten(tmp_path, stale):
    if stale == "reused":
        lock = _live(tmp_path, start="Mon Jan  1 00:00:00 2001")
    else:
        child = subprocess.run(
            [sys.executable, "-c", "import os; print(os.getpid())"],
            capture_output=True,
            check=False,
        )
        lock = _lock(tmp_path, f"{int(child.stdout)}\nMon Jan  1 00:00:00 2001\n")
    r = _dry(tmp_path, lock)
    assert r.returncode == 0, r.stderr
    held = re.search(r"^lock: .* holds (\d+)$", r.stdout, re.MULTILINE)
    assert held and int(held.group(1)) != os.getpid(), r.stdout
    assert "start s4-rest" in r.stdout and not Path(lock).exists(), r.stdout


TMP_TREE = "/private/var/folders/x/T/pytest-of-z/pytest-1/test_coverage0"
RUN = f"{WT}/.venv/bin/python -m pytest --collect-only -q -p no:cacheprovider"


@pytest.mark.parametrize(
    ("command", "cwd", "stopped"),
    [
        (RUN, TMP_TREE, False),  # a test's own run on a temporary tree: never touched
        (RUN, WT, True),  # the same run in a worktree: a whole-tree run, stopped
        (f"{RUN} {WT}/tests/domain/test_locality.py", TMP_TREE, True),  # a target in a worktree
        (RUN, "", True),  # the working directory unread: judged by the command line, as before
        (f"{RUN} --rootdir {WT}", "/Users/z", True),  # a tree named through an option's value
        (f"uv run --directory {WT} pytest -q", "/Users/z", True),  # uv run in a worktree
    ],
)
def test_the_guard_acts_only_on_runs_located_in_our_trees(tmp_path, command, cwd, stopped):
    """Requirement (ACE, 24 Dec, after auto mode denied a test-side BYOO_GUARD_ALLOW): the guard acts only
    on pytest runs whose working directory or targets lie in the repository's trees (the worktrees, the
    review trees); a run on a temporary tree is never touched, whatever interpreter it runs under."""
    stops = dict(guard.would_stop([(301, command, cwd, "")], _live(tmp_path)))
    assert (301 in stops) is stopped, stops
