"""A load guard for a gate (ACE, 23 Dec, after two load events in 30 minutes: instructions were not enough).

While a gate is running (its lock file names a live PID with that process's start time: scripts/gate-shards.sh
writes its own PID and start time there when it starts and removes the file on exit; the path is named in scripts/gate-lock-path, or GATE_LOCK; a missing file, or
one naming a dead PID or a PID whose start time differs (reused), means no gate; command lines are not read for this), every INTERVAL seconds each pytest (or a script of the never-outside-a-gate
list) that is OUR OWN (its working directory, or a path it runs, lies under the worktrees folder or the scratchpad,
where the review trees are; a run whose working directory cannot be read is judged by its command line) and that is
OUTSIDE the gate tree is stopped with SIGTERM (SIGKILL after GRACE seconds) when it:

- runs a directory, or no path at all (a whole-tree run);
- uses `-n` / `--numprocesses` (xdist) or `-p xdist`;
- runs a file of the never-outside-a-gate list (test_locality, test_real_loader, test_differential, scat_differential,
  test_locality_ant, the probe3d tests);
- runs, under `BYOO_FULL=1`, a file of the HEAVY list (the files whose full tier takes many minutes).

A run on a temporary tree (a test's own pytest under tmp_path, say) is never touched, whatever interpreter runs it:
where a run is, not which interpreter it uses, makes it ours. A run the PM has scheduled between gates is not stopped: the guard acts only while a gate runs, and a process whose
environment holds `BYOO_GUARD_ALLOW=1` is skipped. Only PIDs are signalled, never names or groups, and only after
their command line has been read and matched; the PID, the working directory and the command line of each stop are
appended to LOG.

Usage: python3 gate-guard.py [interval_s=2]   (nohup, one copy)   |   --selftest: prints what it would stop
"""

from __future__ import annotations

import itertools
import os
import re
import signal
import subprocess
import sys
import time
from pathlib import Path

OURS = (
    "/Users/z/Documents/GitHub/byoo-wt/",
    "/private/tmp/claude-501/s/028331487638/scratchpad",
)
GATE_TREE = re.compile(r"/byoo-wt/gate-trees/gate\d+")
NEVER = (
    "test_locality.py",
    "test_real_loader.py",
    "test_differential.py",
    "scat_differential.py",
    "test_locality_ant.py",
    "probe3d",
)
HEAVY_FULL = ("test_bounded_everywhere.py", "test_surface_bounded.py")
WITH_VALUE = {
    "-k", "-m", "-p", "-n", "-c", "-o", "-W", "--tb", "--ignore", "--ignore-glob", "--deselect", "--rootdir",
    "--maxfail", "--durations", "--durations-min", "--numprocesses", "--confcutdir", "--import-mode",
    "--junitxml", "--basetemp", "--capture", "--color", "--log-level", "--timeout", "--cov",
}  # fmt: skip
PLACE_OPTIONS = {"--rootdir", "-c", "--confcutdir", "--directory", "--project"}
"""Options whose value names where a run is (pytest's, and uv run's --directory and --project)."""
LOG = "/private/tmp/claude-501/s/028331487638/scratchpad/gate-guard.log"
GRACE = 2


def _ps(extra: str = "") -> list[tuple[int, str]]:
    out = subprocess.run(
        ["ps", "-axo", "pid=,command=" + extra], capture_output=True, text=True, check=False
    ).stdout
    found = []
    for line in out.splitlines():
        parts = line.strip().split(None, 1)
        if len(parts) == 2 and parts[0].isdigit():
            found.append((int(parts[0]), parts[1]))
    return found


def _cwd(pid: int) -> str:
    out = subprocess.run(
        ["lsof", "-a", "-p", str(pid), "-d", "cwd", "-Fn"],
        capture_output=True,
        text=True,
        check=False,
    ).stdout
    for line in out.splitlines():
        if line.startswith("n"):
            return line[1:]
    return ""


def _env(pid: int) -> str:
    out = subprocess.run(
        ["ps", "eww", "-p", str(pid), "-o", "command="], capture_output=True, text=True, check=False
    ).stdout
    return out


def _log(text: str) -> None:
    with open(LOG, "a") as handle:
        handle.write(f"{time.strftime('%H:%M:%S')} {text}\n")


SHELLS = (
    "sh",
    "bash",
    "zsh",
    "dash",
    "fish",
    "perl",
    "nohup",
    "timeout",
    "env",
    "time",
    "caffeinate",
)


def _is_pytest(command: str) -> bool:
    """True only for a process that IS pytest: `.../pytest ...`, `python -m pytest ...` or `uv run ... pytest ...`.
    A shell wrapper, a probe child whose path merely contains the word (pytest-of-z), a `-c` program: not."""
    words = command.split()
    if not words or os.path.basename(words[0]) in SHELLS:
        return False
    first = os.path.basename(words[0])
    if not (first.startswith("python") or first in ("uv", "pytest", "py.test")):
        return False
    for i, word in enumerate(words[1:], 1):
        if os.path.basename(word) in ("pytest", "py.test") or (
            word == "-m" and i + 1 < len(words) and words[i + 1] == "pytest"
        ):
            return True
        if word == "-c":
            return False
    return first in ("pytest", "py.test")


def _is_never(command: str) -> bool:
    """True for a python/uv/pytest process whose argument is a never-outside-a-gate file or script."""
    words = command.split()
    if not words or os.path.basename(words[0]) in SHELLS:
        return False
    first = os.path.basename(words[0])
    if not (first.startswith("python") or first in ("uv", "pytest")):
        return False
    skip = False
    for word in words[1:]:
        if word == "-c":
            return False
        if skip:
            skip = False
            continue
        if word.startswith("-"):
            skip = word in WITH_VALUE  # the value of -k / -m / -p ... is not a path
            continue
        base = os.path.basename(word.split("::")[0])
        if base.endswith(".py") and any(
            ("probe3d" in base) if n == "probe3d" else base.startswith(n.removesuffix(".py"))
            for n in NEVER
        ):
            return True
    return False


def _tokens(command: str) -> list[str]:
    """The arguments after the `pytest` word, for the path judgement."""
    words = command.split()
    for i, word in enumerate(words):
        if os.path.basename(word) in ("pytest", "py.test") or (
            word == "-m" and i + 1 < len(words) and words[i + 1] == "pytest"
        ):
            return words[i + 1 + (word == "-m") :]
    return []


def _paths(tokens: list[str], cwd: str) -> list[str]:
    """The positional (path) arguments of a pytest command line."""
    found, skip = [], False
    for token in tokens:
        if skip:
            skip = False
            continue
        if token.startswith("-"):
            if token in WITH_VALUE:
                skip = True
            continue
        found.append(token.split("::")[0])
    return found


def _under(path: str, root: str) -> bool:
    return (os.path.normpath(path) + "/").startswith(root.rstrip("/") + "/")


def _located(command: str, cwd: str) -> bool:
    """Whether the run lies in our trees: its working directory, or a path it runs, under a root of OURS.
    The interpreter's own path does not count, so a test's run on a temporary tree is not ours. A run whose
    working directory could not be read is judged by its command line."""
    if not cwd:
        return any(o in command for o in OURS)
    words = _tokens(command) if _is_pytest(command) else command.split()[1:]
    named = _paths(words, cwd)
    every = command.split()
    named += [v for o, v in itertools.pairwise(every) if o in PLACE_OPTIONS]
    named += [w.split("=", 1)[1] for w in every if w.split("=", 1)[0] in PLACE_OPTIONS and "=" in w]
    places = [cwd, *(p if os.path.isabs(p) else os.path.join(cwd, p) for p in named)]
    return any(_under(place, o) for place in places for o in OURS)


def verdict(pid: int, command: str, cwd: str, env: str) -> str | None:
    """Why this process is to be stopped, or None."""
    in_gate = GATE_TREE.search(command) or GATE_TREE.search(cwd)
    ours = _located(command, cwd)
    if in_gate or not ours or "BYOO_GUARD_ALLOW=1" in env:
        return None
    if _is_never(command):
        return "a file of the never-outside-a-gate list"
    if not _is_pytest(command):
        return None
    if re.search(r"(^|\s)(-n\s*\S+|--numprocesses[= ]\S+|-p\s+xdist)", command):
        return "xdist (-n)"
    paths = _paths(_tokens(command), cwd)
    if not paths:
        return "a whole-tree run (no path)"
    for path in paths:
        full = path if os.path.isabs(path) else os.path.join(cwd, path)
        if os.path.isdir(full):
            return f"a directory ({path})"
    if "BYOO_FULL=1" in env and any(h in p for p in paths for h in HEAVY_FULL):
        return "a heavy file under BYOO_FULL=1"
    return None


ROOT = Path(__file__).resolve().parents[2]
LOCK_PATH_FILE = ROOT / "scripts" / "gate-lock-path"


def _alive(pid: int) -> bool:
    out = subprocess.run(
        ["ps", "-p", str(pid), "-o", "pid="], capture_output=True, text=True, check=False
    )
    return out.stdout.strip() == str(pid)


def _started(pid: int) -> str | None:
    """The process's start time as `ps -o lstart=` gives it (whitespace folded), or None when no process
    has that PID. Stable for one process; a reused PID has another."""
    out = subprocess.run(
        ["ps", "-o", "lstart=", "-p", str(pid)], capture_output=True, text=True, check=False
    )
    start = " ".join(out.stdout.split())
    return start or None


def lock_path() -> str:
    """The gate's lock file: GATE_LOCK, else the path named in scripts/gate-lock-path (which the gate
    script reads too)."""
    return os.environ.get("GATE_LOCK") or LOCK_PATH_FILE.read_text().strip()


def gate_pid(lock: str, alive=_alive, started=_started) -> int | None:
    """The PID of the running gate: its lock holds the PID (first line) and that process's start time
    (second line, `ps -o lstart=`); the PID counts only while it lives and its start time matches.
    Else None: no lock, no start time, a dead PID, or a reused one."""
    try:
        lines = Path(lock).read_text().splitlines()
    except OSError:
        return None
    if len(lines) < 2 or not lines[0].strip().isdigit() or int(lines[0]) <= 0:
        return None
    pid, start = int(lines[0]), " ".join(lines[1].split())
    if not start or not alive(pid) or started(pid) != start:
        return None
    return pid


def would_stop(procs, lock: str, alive=_alive, started=_started) -> list[tuple[int, str]]:
    """The (pid, reason) of each process to stop: none unless the lock names a live gate.
    procs: (pid, command, cwd, environment) of each candidate."""
    if gate_pid(lock, alive, started) is None:
        return []
    found = []
    for pid, command, cwd, env in procs:
        why = verdict(pid, command, cwd, env)
        if why is not None:
            found.append((pid, why))
    return found


def main() -> None:
    selftest = "--selftest" in sys.argv
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    interval = float(args[0]) if args else 2.0
    me = os.getpid()
    lock = lock_path()
    _log(
        f"gate-guard started: every {interval} s, pid {me}, lock {lock}{' (selftest)' if selftest else ''}"
    )
    seen: set[int] = set()
    while True:
        if selftest or gate_pid(lock) is not None:
            for pid, command in _ps():
                if pid == me or pid in seen or "gate-guard" in command:
                    continue
                if not _is_pytest(command) and not _is_never(command):
                    continue
                cwd = _cwd(pid)
                why = verdict(pid, command, cwd, _env(pid))
                seen.add(pid)
                if why is None:
                    continue
                _log(
                    f"{'WOULD STOP' if selftest else 'STOP'} pid {pid} ({why}) cwd {cwd}: {command[:400]}"
                )
                if selftest:
                    continue
                for sig in (signal.SIGTERM, signal.SIGKILL):
                    try:
                        os.kill(pid, sig)
                    except ProcessLookupError:
                        break
                    time.sleep(GRACE)
                    if not any(p == pid for p, _ in _ps()):
                        break
        time.sleep(interval)


if __name__ == "__main__":
    main()
