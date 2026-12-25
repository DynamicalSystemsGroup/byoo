"""The readiness route is isolated from everything else the service does (hosted readiness, items 2 and 3).

A probe must answer in a moment however the rest of the service is doing, and must answer 503 (never hang)
when the store does not answer:

- a token hook that blocks, with more requests waiting in it than the thread pool holds, does not make
  `/healthz` answer late or never (the hook runs in a worker thread: readiness has a limiter of its own);
- tool calls that block, many of them at once, do not either (a call is run off the event loop, one at a time
  as before, on a limiter of its own);
- a store read that hangs is answered 503 within `sdk.READY_BOUND`; the reads under way (each in a thread that
  cannot be stopped) are held to `sdk.READY_LIMIT`, so a store that stays hung does not grow the process, and a
  store that answers again is answered 200 again.

Each case runs in a process of its own, killed after 10 seconds (a hang is a failed assertion, never a hung
test run); the children are small (one service over a memory store).
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

from byoo_surface.mcp import sdk
from support import budgets

HERE = Path(__file__).resolve().parent

CHILD = r"""
import json, os, sys, threading, time

import httpx
from byoo_surface.mcp import sdk
from byoo_surface.mcp.identity import Verified
from byoo_surface.mcp.server import Service, hosted_app
from surface_kit import ANA, ISSUER
from test_readiness import INSTANCE, _memory_surface

scenario = sys.argv[1]
sdk.READY_BOUND = 0.5
held = threading.Event()  # never set before the end: whatever waits on it is hung
released = threading.Event()
surface = _memory_surface()
service = Service(surface, INSTANCE)
port = sdk.free_port()
url = f"http://127.0.0.1:{port}{sdk.PATH}"
base = f"http://127.0.0.1:{port}"


def hook(token):
    if scenario == "hook":
        held.wait(30)
    return Verified(ANA, url) if token == "t-ana" else None


if scenario == "calls":

    def slow(name, arguments, bearer):
        held.wait(30)
        raise RuntimeError("never answered")

    service.answer = slow

if scenario in ("store", "recovers"):

    def settings(instance):
        if not released.is_set():
            released.wait(30)
        return {"entry": "crates"}

    surface.store.settings = settings

BODY = {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "x", "arguments": {}}}
HEADERS = {
    "Authorization": "Bearer t-ana",
    "Accept": "application/json, text/event-stream",
    "Content-Type": "application/json",
}


def flood():
    try:
        httpx.post(url, json=BODY, headers=HEADERS, timeout=40)
    except Exception:
        pass


def probe(timeout=2.0):
    began = time.monotonic()
    try:
        got = httpx.get(base + sdk.READY_PATH, timeout=timeout)
        return [got.status_code, len(got.content), round(time.monotonic() - began, 3)]
    except Exception as exc:
        return [type(exc).__name__, 0, round(time.monotonic() - began, 3)]


served = sdk.background_http(hosted_app(service, hook, url, ISSUER), port)
served.__enter__()
out = {}
if scenario in ("hook", "calls"):
    for _ in range(80):
        threading.Thread(target=flood, daemon=True).start()
    time.sleep(1.5)
    out["probes"] = [probe(), probe()]
else:
    before = threading.active_count()
    answers = []
    for _ in range(7):
        answers.append(probe(timeout=2.0))
        if not isinstance(answers[-1][0], int):
            break
    out["probes"] = answers
    out["threads_grown"] = threading.active_count() - before
    if scenario == "recovers":
        released.set()
        time.sleep(0.5)
        out["after"] = probe()
print(json.dumps(out), flush=True)
os._exit(0)
"""


def _run(scenario: str) -> dict:
    """One scenario in a process of its own, killed at 10 s; its answers, or `{"killed": True}`."""
    try:
        done = subprocess.run(
            [sys.executable, "-c", CHILD, scenario],
            env={"PATH": os.environ.get("PATH", ""), "PYTHONPATH": str(HERE)},
            stdin=subprocess.DEVNULL,
            capture_output=True,
            timeout=10,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return {"killed": True}
    text = done.stdout.decode("utf-8", "replace").strip()
    assert text, done.stderr.decode("utf-8", "replace")[-600:]
    return json.loads(text.splitlines()[-1])


def test_the_probe_answers_in_under_a_second_while_the_token_hook_is_blocked_by_many_requests():
    got = _run("hook")
    assert "killed" not in got, "the run did not end in 10 seconds"
    for status, length, seconds in got["probes"]:
        assert (status, length) == (200, 0), got
        assert seconds < budgets.seconds(1.0), got


def test_the_probe_answers_in_under_a_second_while_many_tool_calls_are_blocked():
    got = _run("calls")
    assert "killed" not in got, "the run did not end in 10 seconds"
    for status, length, seconds in got["probes"]:
        assert (status, length) == (200, 0), got
        assert seconds < budgets.seconds(1.0), got


def test_a_store_read_that_hangs_is_answered_503_within_the_bound_and_never_hangs_the_route():
    got = _run("store")
    assert "killed" not in got, "the run did not end in 10 seconds"
    probes = got["probes"]
    assert len(probes) == 7, got
    for status, length, seconds in probes:
        assert (status, length) == (503, 0), got
        assert seconds < 0.5 + budgets.seconds(1.0), (
            got
        )  # the bound (0.5 in this run) and a second to spare


def test_reads_under_way_are_held_to_the_limit_so_a_store_that_stays_hung_does_not_grow_the_process():
    got = _run("store")
    assert "killed" not in got, "the run did not end in 10 seconds"
    assert 0 <= got["threads_grown"] <= sdk.READY_LIMIT, got
    beyond = got["probes"][sdk.READY_LIMIT :]
    bound = budgets.seconds(0.3)
    assert beyond and all(seconds < bound for _status, _length, seconds in beyond), (got, bound)


def test_a_store_that_answers_again_is_answered_200_again():
    got = _run("recovers")
    assert "killed" not in got, "the run did not end in 10 seconds"
    assert got["after"][:2] == [200, 0], got
