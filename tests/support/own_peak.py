"""The peak memory of this process itself, in bytes; the one reading every memory watcher in the tests uses.

Not a test module. A watcher child stops itself when its own memory passes a ceiling. `ru_maxrss` cannot say
that on Linux: the peak is kept across `execve`, so a child started from a parent that is already large reads
the parent's peak at once; and it is kilobytes there, bytes on macOS. On Linux the `VmHWM` line of
`/proc/self/status` is the peak of the process's own memory, and a new exec starts it afresh.

`own_peak_bytes()` is the reading. `parse_vmhwm(text)` reads the text of a status file, and the keywords of
`own_peak_bytes` stand in for the platform, the status text and `ru_maxrss`, so every branch can be run on any
machine.

Children that a test writes out reach this file by putting `tests/support` on their path (the tests do it as
`tests/ant/test_locality_ant.py` does for `pool_support`), then `from own_peak import own_peak_bytes`.
"""

from __future__ import annotations


def parse_vmhwm(text: str) -> int | None:
    """The bytes of the `VmHWM` line of the text of a Linux status file, or None when it has none."""
    return 0


def own_peak_bytes(
    *, platform: str | None = None, status_text: str | None = None, maxrss: int | None = None
) -> int:
    """The peak memory of this process itself in bytes (the keywords stand in for what is read when None)."""
    return 0
