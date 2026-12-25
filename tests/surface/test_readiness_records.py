"""The HTTP server's own logger, audited (hosted readiness, item 4).

With the log detail `fixed`, every record uvicorn makes itself (at start, at stop, on a bad request, on a
failure) is written as one printable line: its level, its logger and a fixed event name from `lines.EVENTS`,
with the class names of its exception: never its message, arguments or traceback, so never anything a request
carried. No record uvicorn makes in normal operation is `unclassified`, and a stop (an interrupt, an exit, a
cancellation) that uvicorn logs as an exception in the application is `stopped`, not `unhandled`. With `full`
(local only) each record is one bounded line, shown whole.

The table below is every message the HTTP server's source logs at its own logger that the service can
reach; the real runs start the entry point in a process of its own (so the handler, the factory and the
logging configuration are those its start puts in), send it a bad request and an unsupported upgrade, stop it
with an interrupt, and, for a start that cannot bind, read what it wrote.
"""

from __future__ import annotations

import asyncio
import json
import logging
import os
import re
import secrets
import signal
import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest
from byoo_surface.mcp import lines, sdk, settings
from test_operator import hosted_env

HERE = Path(__file__).resolve().parent
LOGGER = "uvicorn.error"

TRACEBACK = (
    'Traceback (most recent call last):\n  File "app.py", line 1, in lifespan\n'
    "RuntimeError: something the application said\n"
)

# (message, arguments, the event name it is written as)
MESSAGES = [
    ("Started server process [%d]", (4242,), "server-starting"),
    ("Waiting for application startup.", (), "server-starting"),
    ("Application startup complete.", (), "server-started"),
    ("Uvicorn running on %s://%s:%d (Press CTRL+C to quit)", ("http", "127.0.0.1", 8000), "server-started"),
    ("Shutting down", (), "server-stopping"),
    ("Waiting for connections to close. (CTRL+C to force quit)", (), "server-stopping"),
    ("Waiting for application shutdown.", (), "server-stopping"),
    ("Application shutdown complete.", (), "server-stopped"),
    ("Finished server process [%d]", (4242,), "server-stopped"),
    ("Invalid HTTP request received.", (), "invalid-request"),
    ("Unsupported upgrade request.", (), "unsupported-upgrade"),
    ("No supported WebSocket library detected. Please use \"pip install 'uvicorn[standard]'\"", (), "unsupported-upgrade"),
    ("Exceeded concurrency limit.", (), "concurrency-limit"),
    ("Exception in ASGI application\n", (), "unhandled"),
    ("ASGI callable returned without starting response.", (), "bad-app-return"),
    ("ASGI callable returned without completing response.", (), "bad-app-return"),
    ("ASGI callable should return None, but returned '%s'.", ("a value",), "bad-app-return"),
    ("Application startup failed. Exiting.", (), "startup-failed"),
    ("Application shutdown failed. Exiting.", (), "shutdown-failed"),
    ("Exception in 'lifespan' protocol\n", (), "lifespan-failed"),
    ("ASGI 'lifespan' protocol appears unsupported.", (), "lifespan-unsupported"),
    (TRACEBACK, (), "lifespan-failed"),
    ("Cancel %s running task(s), timeout graceful shutdown exceeded", (3,), "shutdown-timeout"),
    (OSError(48, "error while attempting to bind on address ('127.0.0.1', 8000): address already in use"), (), "bind-failed"),
]  # fmt: skip


def _record(message, args, exc=None, level=logging.ERROR) -> logging.LogRecord:
    info = None if exc is None else (type(exc), exc, None)
    return logging.LogRecord(LOGGER, level, __file__, 1, message, args, info)


@pytest.mark.parametrize(
    ("message", "args", "event"), MESSAGES, ids=[m[2] + str(i) for i, m in enumerate(MESSAGES)]
)
def test_every_record_the_http_server_makes_itself_is_written_as_its_fixed_event(
    message, args, event
):
    shown = lines.bounded(_record(message, args), lines.FIXED)
    assert shown.getMessage() == f"event={event}", shown.getMessage()
    assert event != lines.UNCLASSIFIED


def test_every_event_of_the_table_is_one_the_allow_list_names():
    named = {kind for _logger, _begins, kind in lines.EVENTS}
    assert {event for _m, _a, event in MESSAGES} <= named | {"bind-failed"}


@pytest.mark.parametrize("stopper", [KeyboardInterrupt(), SystemExit(1), asyncio.CancelledError()])
def test_a_stop_the_http_server_logs_as_an_exception_in_the_application_is_written_as_a_stop(
    stopper,
):
    shown = lines.bounded(_record("Exception in ASGI application\n", (), stopper), lines.FIXED)
    assert shown.getMessage() == f"event=stopped class={type(stopper).__name__}", shown.getMessage()


def test_a_failure_the_http_server_logs_as_an_exception_in_the_application_stays_unhandled():
    shown = lines.bounded(
        _record("Exception in ASGI application\n", (), ValueError("v")), lines.FIXED
    )
    assert shown.getMessage() == "event=unhandled class=ValueError"


def test_a_message_that_only_begins_like_a_known_one_in_another_logger_is_still_unclassified():
    other = logging.LogRecord("some.library", logging.ERROR, __file__, 1, "Shutting down", (), None)
    assert lines.bounded(other, lines.FIXED).getMessage() == "event=unclassified"


# ---- the entry point in a process of its own ---------------------------------------------------------------

CHILD = """
import json, sys
from byoo_surface.mcp import __main__ as entry
sys.exit(entry.main([], json.loads(sys.argv[1]), preflight=sys.argv[2] == "1"))
"""

FIXED_LINE = re.compile(
    r"^(INFO|WARNING|ERROR|CRITICAL) uvicorn\.error: event=([a-z-]+)( class=[A-Za-z_<-]+)?$"
)


def _spawn(tmp_path, port: int, detail: str, preflight: bool) -> subprocess.Popen:
    env = hosted_env(
        tmp_path,
        port,
        **{settings.PORT_VARIABLE: str(port), settings.LOG_DETAIL_VARIABLE: detail},
    )
    return subprocess.Popen(
        [sys.executable, "-c", CHILD, json.dumps(env), "1" if preflight else "0"],
        env={"PATH": os.environ.get("PATH", ""), "PYTHONPATH": str(HERE)},
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )


def _up(port: int, proc: subprocess.Popen) -> None:
    deadline = time.monotonic() + 30
    while time.monotonic() < deadline:
        assert proc.poll() is None, proc.stderr.read().decode("utf-8", "replace")[-600:]
        try:
            socket.create_connection(("127.0.0.1", port), timeout=1).close()
            return
        except OSError:
            time.sleep(0.1)
    raise AssertionError("the service did not start in 30 seconds")


def _send(port: int, raw: bytes) -> None:
    with socket.create_connection(("127.0.0.1", port), timeout=5) as s:
        s.sendall(raw)
        s.settimeout(1)
        try:
            s.recv(4096)
        except OSError:
            pass


def _finish(proc: subprocess.Popen, stop: bool) -> tuple[int, list[str]]:
    """The status and the lines the process wrote to its error stream; an interrupt first when `stop`."""
    try:
        if stop:
            proc.send_signal(signal.SIGINT)
        _out, err = proc.communicate(timeout=15)
    except subprocess.TimeoutExpired:
        proc.kill()
        _out, err = proc.communicate()
        raise AssertionError(
            "the process did not end in 15 seconds: " + err.decode()[-400:]
        ) from None
    return proc.returncode, err.decode("utf-8", "replace").splitlines()


def _audited(written: list[str], detail: str, canary: str) -> list[str]:
    """The lines of the HTTP server's own logger, each checked; every line is one printable bounded line."""
    found = []
    for line in written:
        assert line.isprintable() and len(line.encode("utf-8")) < 1024, line[:200]
        assert "Traceback" not in line, line
        if " uvicorn" not in line.split(":")[0]:
            continue
        found.append(line)
        if detail == "fixed":
            kept = FIXED_LINE.match(line)
            assert kept, line
            assert kept.group(2) != lines.UNCLASSIFIED, line
            assert kept.group(2) in {kind for _l, _b, kind in lines.EVENTS} | {
                "bind-failed",
                "stopped",
            }, line
            assert canary not in line.lower(), line
    return found


@pytest.mark.parametrize("detail", ["fixed", "full"])
def test_a_bad_request_an_unsupported_upgrade_and_an_interrupt_leave_only_fixed_one_line_records(
    tmp_path, detail
):
    canary = "canary" + secrets.token_hex(6)
    port = sdk.free_port()
    proc = _spawn(tmp_path, port, detail, preflight=True)
    try:
        _up(port, proc)
        _send(port, f"{canary} /{canary}\r\n\r\n".encode())
        upgrade = (
            f"GET /{canary} HTTP/1.1\r\nHost: 127.0.0.1\r\nUpgrade: {canary}\r\n"
            f"Connection: Upgrade\r\nX-{canary}: {canary}\r\n\r\n"
        )
        _send(port, upgrade.encode())
        time.sleep(0.3)
    finally:
        status, written = _finish(proc, stop=True)
    assert status == 0, written[-5:]
    records = _audited(written, detail, canary)
    assert len(records) >= 3, written  # the bad request, and the upgrade's two warnings
    if detail == "fixed":
        events = [FIXED_LINE.match(r).group(2) for r in records]
        assert events.count("invalid-request") == 1 and events.count("unsupported-upgrade") == 2, (
            events
        )


@pytest.mark.parametrize("detail", ["fixed", "full"])
def test_a_start_that_cannot_bind_writes_one_fixed_record_and_the_one_line_refusal(
    tmp_path, detail
):
    taker = socket.socket()
    taker.bind(("127.0.0.1", 0))
    taker.listen()
    port = taker.getsockname()[1]
    canary = "canary" + secrets.token_hex(6)
    try:
        proc = _spawn(tmp_path, port, detail, preflight=False)
        status, written = _finish(proc, stop=False)
    finally:
        taker.close()
    assert status == 2, written[-5:]
    records = _audited(written, detail, canary)
    assert len(records) == 1, written
    if detail == "fixed":
        assert records == ["ERROR uvicorn.error: event=bind-failed"], records
    assert written[-1].startswith("byoo_surface.mcp: cannot serve on 127.0.0.1:"), written[-1]
