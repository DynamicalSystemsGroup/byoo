"""What the platform the tests run on answers, asked at run time, so a test asserts byoo's contract and not a
value the platform chooses (the test guide, `tests/README.md`, rule 4).

A test that held the platform's answer as its expected value (an `errno` written out, a path length the OS is
assumed to refuse, the text `ps` prints, the number of the signal a child died by) asks here instead:

- `PATH_MAX` and `os_error_for(path)`: the error byoo passes through is compared with the error the platform
  gives for the same call, by class, `errno` and `filename`;
- `rss_bytes(pid)`: the resident memory of a process, read in one place;
- `processes_with(text)`: the processes whose command line holds a text (a stray one a test left, or one it may
  stop because it is its own);
- `was_killed(returncode, *by)`: a process ended by a signal, whichever (or one of the signals named, when the
  contract names them).

The module is not called `platform`: `tests/support` is put first on `sys.path` (and on a child's
`PYTHONPATH`), where a file of that name would hide the standard library's `platform` from every import after it,
and pytest has already imported the standard one, so `from platform import ...` would not find these names.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

LINUX_PATH_MAX = 4096
"""Linux's `PATH_MAX` (`include/uapi/linux/limits.h`, `#define PATH_MAX 4096`): the fallback of `PATH_MAX`."""


def _path_max() -> int:
    """`pathconf("/", _PC_PATH_MAX)` where the platform has it (macOS 1024, Linux 4096); `LINUX_PATH_MAX`
    where it has not (no `os.pathconf`, as on Windows) or gives no limit (-1)."""
    try:
        got = os.pathconf("/", "PC_PATH_MAX")
    except (AttributeError, ValueError, OSError):
        return LINUX_PATH_MAX
    return got if got > 0 else LINUX_PATH_MAX


PATH_MAX = _path_max()
"""The longest path, in bytes, the platform's calls take under `/`: a path of `PATH_MAX + 1` is one it refuses."""


def os_error_for(path: str | os.PathLike[str]) -> OSError:
    """The `OSError` that `open(path, "rb")` raises on this platform, to compare with the one byoo passes through
    for the same path. The same call on every platform; a path that opens is an error of the test."""
    try:
        with open(path, "rb"):
            pass
    except OSError as error:
        return error
    raise AssertionError(f"{path!s} opened: the platform raises no error for it")


def rss_bytes(pid: int) -> int:
    """The resident memory of the process `pid`, in bytes; 0 when it has ended (or is a zombie that holds none).

    Linux: the `VmRSS` line of `/proc/<pid>/status` (kB). Elsewhere (macOS): `ps -o rss= -p <pid>` (KiB)."""
    if sys.platform.startswith("linux"):
        try:
            text = Path(f"/proc/{pid}/status").read_text(encoding="ascii", errors="replace")
        except OSError:
            return 0
        for line in text.splitlines():
            if line.startswith("VmRSS:"):
                return int(line.split()[1]) * 1024
        return 0
    got = subprocess.run(
        ["ps", "-o", "rss=", "-p", str(pid)], capture_output=True, text=True, check=False
    )
    return int(got.stdout.strip() or 0) * 1024


def processes_with(text: str) -> list[int]:
    """The pids of the processes whose command line holds `text`, this process left out.

    Linux: each `/proc/<pid>/cmdline`, its arguments joined by spaces (a process that ends while it is read is
    passed over). Elsewhere (macOS): `ps -axo pid=,command=`."""
    found: list[int] = []
    if sys.platform.startswith("linux"):
        for entry in Path("/proc").iterdir():
            if not entry.name.isdigit():
                continue
            try:
                held = (entry / "cmdline").read_bytes()
            except OSError:
                continue
            line = held.replace(b"\0", b" ").decode(errors="replace")
            if text in line:
                found.append(int(entry.name))
    else:
        out = subprocess.run(
            ["ps", "-axo", "pid=,command="], capture_output=True, text=True, check=False
        ).stdout
        for line in out.splitlines():
            pid, _, command = line.strip().partition(" ")
            if pid.isdigit() and text in command:
                found.append(int(pid))
    return [pid for pid in found if pid != os.getpid()]


def was_killed(returncode: int | None, *by: int) -> bool:
    """The process ended by a signal, whichever; by one of `by` when the contract names the signals (by name,
    such as `signal.SIGKILL`, never a number written out, and never read from the code under test).

    POSIX: `subprocess` gives a death by signal N as the return code -N. Windows has no such signals: a process
    ended there has the exit code it was given, never a negative one, so this is False."""
    if returncode is None or returncode >= 0:
        return False
    return not by or -returncode in by
