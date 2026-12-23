"""A memory watchdog for a run (ACE, 23 Dec, after three memory incidents).

Every INTERVAL seconds (1 by default: a runaway test grows over 2 GB a second), any python process whose command
line holds a WATCHED path (the worktrees folder or the scratchpad) and whose resident memory is over LIMIT_MB is
stopped by its PID, and the stop is appended with its command line to <scratch>/watchdog.log: over HARD_MB
(4096) with SIGKILL at once; between LIMIT_MB and HARD_MB with SIGTERM, then SIGKILL after GRACE seconds if it
is still there. Only PIDs are signalled, never names or groups. rlimits are not enforced on macOS, so this is
the bound.

Usage: python3 watchdog.py [limit_mb=2048] [interval_s=1]   (run it with nohup, one copy per run)
"""

from __future__ import annotations

import os
import signal
import subprocess
import sys
import time

WATCHED = (
    "/Users/z/Documents/GitHub/byoo-wt/",
    "/private/tmp/claude-501/s/028331487638/scratchpad",
)
LOG = "/private/tmp/claude-501/s/028331487638/scratchpad/watchdog.log"
GRACE = 1
HARD_MB = 4096
GATE = (
    "/private/tmp/claude-501/s/028331487638/scratchpad/gate",
    "/Users/z/Documents/GitHub/byoo-wt/gate-trees/",
)
GATE_MB = 4096
"""A gate's own test shards (a scratch tree named gate*) legitimately hold more than 2 GB (one existing test builds
a million wide texts, about 13 GB): they get this higher limit, still a bound."""


def _processes() -> list[tuple[int, int, str]]:
    out = subprocess.run(
        ["ps", "-axo", "pid=,rss=,command="], capture_output=True, text=True, check=False
    ).stdout
    found = []
    for line in out.splitlines():
        parts = line.split(None, 2)
        if len(parts) == 3 and parts[0].isdigit() and parts[1].isdigit():
            found.append((int(parts[0]), int(parts[1]), parts[2]))
    return found


def _log(text: str) -> None:
    with open(LOG, "a") as handle:
        handle.write(f"{time.strftime('%H:%M:%S')} {text}\n")


def main() -> None:
    limit_kb = int(float(sys.argv[1]) * 1024) if len(sys.argv) > 1 else 2048 * 1024
    interval = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
    me = os.getpid()
    _log(f"watchdog started: limit {limit_kb // 1024} MB, every {interval} s, pid {me}")
    while True:
        for pid, rss, command in _processes():
            if pid == me or "watchdog.py" in command:
                continue
            if rss <= (GATE_MB * 1024 if any(g in command for g in GATE) else limit_kb):
                continue
            if "python" not in command.lower() or not any(path in command for path in WATCHED):
                continue
            _log(f"STOP pid {pid} rss {rss // 1024} MB: {command[:400]}")
            sigs = (
                (signal.SIGKILL,)
                if rss > HARD_MB * 1024 or any(g in command for g in GATE)
                else (signal.SIGTERM, signal.SIGKILL)
            )
            for sig in sigs:
                try:
                    os.kill(pid, sig)
                except ProcessLookupError:
                    break
                time.sleep(GRACE)
                if not any(p == pid for p, _, _ in _processes()):
                    break
        time.sleep(interval)


if __name__ == "__main__":
    main()
