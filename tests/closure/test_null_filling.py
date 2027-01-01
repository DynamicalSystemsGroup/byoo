"""The engine slot's null filling: a simple game resolved by the base alone (WP28-G8).

His ruling of Fri 01 Jan 2027, 12:13 (`work-packages/MISSION-3-decisions.md`) makes the engine a slot: a game that
declares no sequencing rule takes the null filling, the base alone, in one process with atomic writes
(`notes/mission-3/design/sequencing.md`, section 6). The dock gate (``contract_examples.dock_gate``) declares none.
Here it is played through the base, with no node and no module of the engine filling: each write replies at once
with its result, the requests resolve in the order they arrive, and the child process that plays it loads nothing
of the engine.
"""

from __future__ import annotations

import json
import subprocess
import sys

from contract_examples import dock_gate as dg
from functional.base import Act, MoveResult, Shock
from functional.evaluate import Evaluator
from logical.components import BASE
from support.harness import emulated_bind

ENGINE = (
    "tendermint",
    "bindings",
    "app",
    "node",
    "websockets",
    "grpc_tools",
    "grpc",
    "google.protobuf",
)
"""The engine filling's modules: WP33's generated bindings, application and node helpers, and their transport."""
ROUNDTRIP = "roundtrip"
"""The folder of WP33's round trip, where the engine filling's code lives; nothing is loaded from it."""


def play(*moves: tuple[str, str]) -> tuple[list, list, object]:
    """Resolve each move through the base alone; give each reply, the world after each, and the final state."""
    w = dg.world()
    ev = Evaluator(
        emulated_bind(dg.gate(), [dg.records(w)], dg.actuator(w), dg.custodian()), **BASE
    )
    x, replies, worlds = {"world": w.snapshot(), "held": dg.start()["held"]}, [], []
    for action, case in moves:
        request = {"credential": "tok-guard", "draft": Act(action, case, {}, None)}
        x, v = ev.resolve(
            x,
            {
                "request": request,
                "disturbance input": {"disturbance": Shock()},
                "receipt input": {"receipts": ()},
            },
        )
        replies.append(v["reply.result"])
        worlds.append(w.values())
    return replies, worlds, x["held"]


def test_a_write_replies_at_once_with_its_result_not_queued():
    (reply,), (world,), held = play(("enter", "b1"))
    assert reply.move_result == MoveResult("applied", ("confirmed",))  # the result, in the reply
    assert world[("b1", "confirmed")] is True  # the write has landed when the reply is given
    assert held.queue == {} and held.n == 1  # nothing waits for a later receipt


def test_requests_resolve_in_the_order_they_arrive():
    moves = [("enter", "b1"), ("enter", "b2"), ("leave", "b1"), ("enter", "b2")]
    replies, _, held = play(*moves)
    kinds = [r.move_result.kind if r.move_result else "refused" for r in replies]
    assert kinds == ["applied", "refused", "applied", "applied"]  # b2 waits its turn behind b1
    assert held.n == len(moves) and held.queue == {}
    swapped, _, _ = play(("enter", "b2"), ("enter", "b1"))
    assert [bool(r.move_result) for r in swapped] == [True, False]  # the first to arrive enters


CHILD = """
import json, runpy, sys, threading
ns = runpy.run_path(sys.argv[1])
replies, _, _ = ns["play"](("enter", "b1"), ("enter", "b2"), ("leave", "b1"), ("enter", "b2"))
engine = sorted(m for m in sys.modules if any(m == e or m.startswith(e + ".") for e in ns["ENGINE"]))
files = sorted(f for f in (getattr(m, "__file__", None) or "" for m in list(sys.modules.values())) if ns["ROUNDTRIP"] in f)
print(json.dumps({"engine": engine, "files": files, "threads": threading.active_count(), "replies": len(replies)}))
"""


def test_nothing_of_the_engine_is_loaded_and_it_runs_in_one_process():
    out = subprocess.run(
        [sys.executable, "-c", CHILD, __file__], capture_output=True, text=True, check=True
    )
    seen = json.loads(out.stdout)
    assert seen == {"engine": [], "files": [], "threads": 1, "replies": 4}
