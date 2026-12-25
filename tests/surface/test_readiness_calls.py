"""Tool calls run off the event loop, one at a time, and a call nobody waits for any more does not start
(hosted readiness: the calls' own limiter).

- two calls that overlap in time do not run at once: the second starts only after the first has finished
  (`sdk.CALL_LIMIT` is 1: the landings of one process are serialised as they were when they ran on the event
  loop), and a readiness probe is answered meanwhile;
- a call waiting its turn behind a slow one, whose client has gone before its turn comes, is not run (it
  would commit with no one waiting for the answer);
- a call that is already running when its client goes is never abandoned: it runs to its end, once.

Each case runs in a process of its own, killed after 10 seconds (a hang is a failed assertion).
"""

from __future__ import annotations

import os
from pathlib import Path

from child import run_child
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

mode, slow = sys.argv[1], float(sys.argv[2])
service = Service(_memory_surface(), INSTANCE)
port = sdk.free_port()
url = f"http://127.0.0.1:{port}{sdk.PATH}"
base = f"http://127.0.0.1:{port}"
log = []
guard = threading.Lock()
began = time.monotonic()


class Done:
    text = "done"
    structured = None
    is_error = False


def answer(name, arguments, bearer):
    tag = arguments["tag"]
    with guard:
        log.append(["start", tag, round(time.monotonic() - began, 2)])
    time.sleep(slow if tag.startswith("slow") else 0.0)
    with guard:
        log.append(["commit", tag, round(time.monotonic() - began, 2)])
    return Done


service.answer = answer
HEADERS = {
    "Authorization": "Bearer t-ana",
    "Accept": "application/json, text/event-stream",
    "Content-Type": "application/json",
}


def post(tag, timeout=8):
    body = {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "x", "arguments": {"tag": tag}}}
    try:
        return httpx.post(url, json=body, headers=HEADERS, timeout=timeout).status_code
    except Exception as exc:
        return type(exc).__name__


def hook(token):
    return Verified(ANA, url) if token == "t-ana" else None


served = sdk.background_http(hosted_app(service, hook, url, ISSUER), port)
served.__enter__()
out = {}
if mode == "overlap":
    first = threading.Thread(target=post, args=("slow-a",))
    first.start()
    time.sleep(0.2)
    second = threading.Thread(target=post, args=("slow-b",))
    second.start()
    time.sleep(0.2)
    seen = time.monotonic()
    out["probe"] = [httpx.get(base + sdk.READY_PATH, timeout=3).status_code, round(time.monotonic() - seen, 2)]
    first.join()
    second.join()
elif mode == "abandoned-while-queued":
    first = threading.Thread(target=post, args=("slow-a",))
    first.start()
    time.sleep(0.2)
    out["gone"] = post("slow-b", timeout=0.4)  # the client leaves while its call waits its turn
    first.join()
    time.sleep(2.5)  # long enough for the abandoned call's turn to have come
    out["after"] = post("fast-c")
elif mode == "abandoned-while-running":
    out["gone"] = post("slow-a", timeout=0.4)  # the client leaves while its call runs
    out["probe"] = [httpx.get(base + sdk.READY_PATH, timeout=3).status_code, 0]
    time.sleep(1.8)
    out["after"] = post("fast-c")
out["log"] = log
print(json.dumps(out), flush=True)
os._exit(0)
"""


OVERLAP_SLOW = 2.7
"""Seconds each slow call takes in the overlap case: a probe held behind both (sent 0.4 s in) would take 5 s, above
the probe's scaled bound at every factor up to `budgets.FACTOR_LIMIT`."""


def _run(mode: str, slow: float = 1.0) -> dict:
    """The child's outcome in `mode`, each slow call taking `slow` seconds."""
    done = run_child(
        CHILD,
        args=[mode, str(slow)],
        env={"PATH": os.environ.get("PATH", ""), "PYTHONPATH": str(HERE)},
        input="",
        timeout=10,
    )
    if done.outcome == "timed out":
        return {"killed": True}
    assert done.outcome == "ok", done.stderr[-600:]
    return done.data


def _at(log: list, what: str, tag: str) -> float | None:
    return next((t for w, g, t in log if (w, g) == (what, tag)), None)


def test_two_overlapping_calls_run_one_after_the_other_and_a_probe_is_answered_meanwhile():
    got = _run("overlap", OVERLAP_SLOW)
    assert "killed" not in got, "the run did not end in 10 seconds"
    log = got["log"]
    assert _at(log, "start", "slow-b") >= _at(log, "commit", "slow-a"), log
    # capped below the 5 s a probe held behind both slow calls takes (with half a second to spare)
    held = 2 * OVERLAP_SLOW - 0.4
    assert got["probe"][0] == 200 and got["probe"][1] < min(budgets.seconds(1.0), held - 0.5), got


def test_a_call_waiting_its_turn_whose_client_has_gone_is_not_run():
    got = _run("abandoned-while-queued")
    assert "killed" not in got, "the run did not end in 10 seconds"
    log = got["log"]
    assert got["gone"] == "ReadTimeout", got
    assert _at(log, "start", "slow-b") is None, log  # never started: nothing committed for no one
    assert _at(log, "commit", "slow-a") is not None and _at(log, "commit", "fast-c") is not None, (
        log
    )


def test_a_call_already_running_when_its_client_goes_runs_to_its_end_once():
    got = _run("abandoned-while-running")
    assert "killed" not in got, "the run did not end in 10 seconds"
    log = got["log"]
    assert got["gone"] == "ReadTimeout" and got["probe"][0] == 200, got
    assert [e for e in log if e[:2] == ["start", "slow-a"]] and [
        e for e in log if e[:2] == ["commit", "slow-a"]
    ], log
    assert len([e for e in log if e[0] == "commit" and e[1] == "slow-a"]) == 1, log
