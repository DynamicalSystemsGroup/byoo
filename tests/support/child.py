"""The one starter of a child Python process in the tests, and the one memory watcher (the test guide, rule 1).

Not a test module. `run_child(code)` runs the script text `code` in a fresh interpreter (`sys.executable -c`) and
says how it ended, as a `ChildResult` whose `outcome` is one of:

- `ok`: the child exited 0 and its last line of output is JSON, which is `data`;
- `no JSON line`: the child exited 0 and its last line is not JSON, or it printed nothing (`returncode`, `stdout`);
- `exit <n>`: the child exited with status n (a raised error is `exit 1`, its traceback the end of `stderr`);
- `timed out`: the child ran past its time limit and was killed (`returncode` is None);
- `over the ceiling`: the watcher stopped the child, whose own peak memory passed its ceiling.

The keywords, each used by a starter of the tests: `args`, the child's `sys.argv[1:]`; `timeout`, the time limit as a
base in seconds, asked for through the budgets module (`budgets.seconds`), so that at calibration factor 1 it is the
base; `ceiling`, bytes of its own peak past which the watcher stops the child (`budgets.CHILD_CEILING`, or a budget
under it); `paths`, folders put first on the child's path, in order; `env`, the child's environment, passed as given
and never merged with this process's (None inherits it); `cwd`, the child's working directory (None inherits it);
`input`, text given to the child as its stdin.

`WATCHER` is the watcher's text at `CHILD_CEILING`, for a script that a test writes out and runs itself: it puts this
folder on the script's path, and a daemon thread stops the process with status `STOPPED` once `own_peak_bytes()`
passes the ceiling. A thread runs only while Python code does, so the time limit is the stop of last resort. The
guards that every watcher reads `own_peak_bytes` accept a file that `uses_the_watcher`.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

from support import budgets

SUPPORT = Path(__file__).resolve().parent

STOPPED = 97
"""The exit status the watcher stops a child with."""

_WATCH = """
import os as _os, sys as _sys, threading as _threading, time as _time
_sys.path.insert(0, {support!r})
from own_peak import own_peak_bytes as _own_peak_bytes
def _watch():
    while True:
        if _own_peak_bytes() > {ceiling}:
            _os._exit({stopped})
        _time.sleep(0.05)
_threading.Thread(target=_watch, daemon=True).start()
"""


def _watcher(ceiling: int) -> str:
    return _WATCH.format(support=str(SUPPORT), ceiling=int(ceiling), stopped=STOPPED)


WATCHER = _watcher(budgets.CHILD_CEILING)

_IMPORTED = re.compile(r"^from child import [^\n]*\b(?:run_child|WATCHER)\b", re.MULTILINE)


def uses_the_watcher(text: str) -> bool:
    """Whether the text of a test file starts its children under this watcher: it imports `run_child` or `WATCHER`
    from here, and passes a `ceiling=` or uses `WATCHER`."""
    return _IMPORTED.search(text) is not None and ("ceiling=" in text or "WATCHER" in text)


@dataclass(frozen=True)
class ChildResult:
    """How a child ended: `outcome` (see the module), the JSON of its last line when `ok` (else None), its output,
    its whole stderr, and its exit status (None when it was killed on its time limit)."""

    outcome: str
    data: object
    stdout: str
    stderr: str
    returncode: int | None


def _text(out: str | bytes | None) -> str:
    if isinstance(out, bytes):
        return out.decode(errors="replace")
    return out or ""


def run_child(
    code: str,
    *,
    args: Sequence[str] = (),
    timeout: float | None = None,
    ceiling: int | None = None,
    paths: Sequence[str | Path] = (),
    env: Mapping[str, str] | None = None,
    cwd: str | Path | None = None,
    input: str | None = None,
) -> ChildResult:
    """Run `code` in a child interpreter and say how it ended (the module says what each keyword does)."""
    prelude = ""
    if paths:
        prelude += f"import sys as _sys\n_sys.path[0:0] = {[str(p) for p in paths]!r}\n"
    if ceiling is not None:
        prelude += _watcher(ceiling)
    limit = None if timeout is None else budgets.seconds(timeout)
    try:
        done = subprocess.run(
            [sys.executable, "-c", prelude + code, *args],
            check=False,
            capture_output=True,
            text=True,
            timeout=limit,
            env=None if env is None else dict(env),
            cwd=cwd,
            input=input,
        )
    except subprocess.TimeoutExpired as expired:
        return ChildResult("timed out", None, _text(expired.stdout), _text(expired.stderr), None)
    status = done.returncode
    if ceiling is not None and status == STOPPED:
        return ChildResult("over the ceiling", None, done.stdout, done.stderr, status)
    if status != 0:
        return ChildResult(f"exit {status}", None, done.stdout, done.stderr, status)
    lines = done.stdout.strip().splitlines()
    try:
        data = json.loads(lines[-1])
    except (IndexError, ValueError):
        return ChildResult("no JSON line", None, done.stdout, done.stderr, 0)
    return ChildResult("ok", data, done.stdout, done.stderr, 0)
