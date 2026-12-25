"""A start whose application cannot start says so (hosted readiness, item 5).

`cannot serve on <address>` is for a server that could not take its address. When the application's startup
itself raises (its lifespan), the HTTP server stops with the same exit status; the entry point says so in a
line of its own, fixed, with no value from the failure, and the HTTP server's records of it are fixed events
(`startup-failed`, `lifespan-failed`): nothing the failure carried is written with the log detail `fixed`.

The case is real: the entry point starts in a process of its own, with the session manager's start made to
raise a canary, and the process's own error stream is read.
"""

from __future__ import annotations

import json
import os
import re
import secrets
import subprocess
import sys
from pathlib import Path

from byoo_surface.mcp import sdk, settings
from test_operator import hosted_env

HERE = Path(__file__).resolve().parent

CHILD = """
import json, sys
from contextlib import asynccontextmanager

from mcp.server import streamable_http_manager as manager


@asynccontextmanager
async def broken(self):
    raise RuntimeError("the start failed: " + sys.argv[2])
    yield


manager.StreamableHTTPSessionManager.run = broken

from byoo_surface.mcp import __main__ as entry

sys.exit(entry.main([], json.loads(sys.argv[1]), preflight=True))
"""

LINE = "byoo_surface.mcp: cannot start: the application's startup failed"


def _failed_start(tmp_path, detail: str, canary: str) -> tuple[int, list[str]]:
    port = sdk.free_port()
    env = hosted_env(
        tmp_path, port, **{settings.PORT_VARIABLE: str(port), settings.LOG_DETAIL_VARIABLE: detail}
    )
    try:
        done = subprocess.run(
            [sys.executable, "-c", CHILD, json.dumps(env), canary],
            env={"PATH": os.environ.get("PATH", ""), "PYTHONPATH": str(HERE)},
            stdin=subprocess.DEVNULL,
            capture_output=True,
            timeout=10,
            check=False,
        )
    except subprocess.TimeoutExpired:
        raise AssertionError("the start did not end in 10 seconds") from None
    return done.returncode, done.stderr.decode("utf-8", "replace").splitlines()


def test_a_failed_startup_is_refused_in_a_line_of_its_own_with_nothing_the_failure_carried(
    tmp_path,
):
    canary = "canary" + secrets.token_hex(6)
    status, written = _failed_start(tmp_path, "fixed", canary)
    assert status == 2, written[-5:]
    assert written[-1] == LINE, written[-3:]
    assert sum(line.startswith("byoo_surface.mcp: cannot") for line in written) == 1, written
    assert "cannot serve" not in " ".join(written), written
    for line in written:
        assert line.isprintable() and len(line.encode("utf-8")) < 1024, line[:200]
        assert canary not in line.lower() and "Traceback" not in line, line


def test_the_records_of_a_failed_startup_are_fixed_events_and_none_is_unclassified(tmp_path):
    canary = "canary" + secrets.token_hex(6)
    _status, written = _failed_start(tmp_path, "fixed", canary)
    records = [line for line in written if " uvicorn" in line.split(":")[0]]
    events = [re.match(r"^\w+ uvicorn\.error: event=([a-z-]+)", line).group(1) for line in records]
    assert "startup-failed" in events and "unclassified" not in events, written
    assert set(events) <= {"startup-failed", "lifespan-failed"}, events


def test_a_failed_startup_with_the_full_log_detail_is_the_same_line_and_one_line_per_record(
    tmp_path,
):
    canary = "canary" + secrets.token_hex(6)
    status, written = _failed_start(tmp_path, "full", canary)
    assert status == 2 and written[-1] == LINE, written[-3:]
    for line in written:
        assert line.isprintable() and len(line.encode("utf-8")) < 1024, line[:200]
