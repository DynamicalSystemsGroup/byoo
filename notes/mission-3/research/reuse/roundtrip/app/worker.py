"""The actuator worker: it acts on the emulated system of record outside FinalizeBlock (WP33-U5b; F-3).

A thread the harness starts beside the node. It subscribes to the node's events over the RPC's websocket
on 127.0.0.1 (``/websocket``, JSON-RPC ``subscribe`` with a query; the tag's RPC documentation,
https://github.com/cometbft/cometbft/blob/v0.38.17/rpc/openapi/openapi.yaml, read Fri 01 Jan 2027),
through the ``websockets`` package, pinned by ``--with`` (default 6; ``worker.md``). For each actuation
event it acts on the emulated world by ``spec/``'s emulated actuator, the stale test on the tokens the
event carries, then the declared writes, and returns the receipt as its own transaction, broadcast over
the RPC: done where the write was applied, mismatch where the stale test failed, and none where the
system of record is unreachable, which leaves the move queued (C-B5.14, C-B5.25, C-B5.27).

The emulated world's own inputs are the worker's, as the harness sets them: the stock's regrowth, an
outside change and the reachability, each taken by the next actuation. The application's gauges read
the same world, as a real system of record is read by sensors and written by its actuator.
"""

import json
import threading
import urllib.request

from app.worker_app import ACTUATION
from contract_examples.fishery import ALIAS, CASE
from functional import base as ex
from support.world import Actuator

QUERY = f"tm.event='Tx' AND {ACTUATION}.key EXISTS"
"""The subscription's query: every committed transaction that sent an actuation."""
SAYS = {"applied": "done", "stale": "mismatch"}
"""What the receipt says for each state the emulated actuator ends a write in; queued sends none."""


def actuations(message):
    """The actuation events in one subscription message, each as its fields with the block's height."""
    value = ((json.loads(message).get("result") or {}).get("data") or {}).get("value") or {}
    if "TxResult" not in value:
        return []
    tx = value["TxResult"]
    return [
        {a["key"]: a["value"] for a in e["attributes"]} | {"height": int(tx["height"])}
        for e in tx["result"].get("events", [])
        if e["type"] == ACTUATION
    ]


class Worker:
    """The custodian's actuator worker for the one emulated world, against the node's RPC at ``port``."""

    def __init__(self, decl, world, port):
        self.actuator, self.world, self.port = Actuator(decl, world, alias=ALIAS), world, port
        self.outside, self.unreachable = {}, False
        self.done, self.errors = (
            {},
            [],
        )  # each key's receipt result (none if no receipt), and errors
        self.ready, self.stopping = threading.Event(), threading.Event()

    def act(self, fields):
        """Act on the emulated world for one actuation's fields: what its receipt says, none if unreachable."""
        asked = json.loads(fields["asked"])
        move = ex.Act(asked["action"], asked["case"], asked["params"], asked["identity"])
        tokens = {(c, k): t for c, k, t in json.loads(fields["tokens"])}
        change = {(CASE, k): v for k, v in self.outside.items()}
        shock = ex.Shock(change, "unreachable" if self.unreachable else "receipt")
        self.outside, self.unreachable = {}, False
        out = self.actuator.actuate(
            {
                "decision": ex.Permissible(move, {"tokens": tokens}),
                "held": ex.HeldState({move.case: None}),  # the worker holds no state of play
                "disturbance": shock,
            }
        )
        return SAYS.get(out["move_result"].kind)

    def grow(self):
        """The world moves by itself: the stock regrows."""
        self.world.apply(self.world.disturbance())

    def broadcast(self, tx):
        """Broadcast a transaction and wait until it is committed; the RPC's result."""
        url = f"http://127.0.0.1:{self.port}/broadcast_tx_commit?tx=0x{tx.hex()}"
        with urllib.request.urlopen(url, timeout=30) as response:
            return json.load(response)["result"]

    def run(self):
        """Subscribe, then act on each actuation until stopped."""
        from websockets.exceptions import ConnectionClosed, InvalidHandshake
        from websockets.sync.client import connect

        try:
            with connect(f"ws://127.0.0.1:{self.port}/websocket") as ws:
                subscribe = {"jsonrpc": "2.0", "method": "subscribe", "id": 1}
                ws.send(json.dumps(subscribe | {"params": {"query": QUERY}}))
                ws.recv(timeout=10)  # the subscription's acknowledgement
                self.ready.set()
                while not self.stopping.is_set():
                    try:
                        message = ws.recv(timeout=0.2)
                    except TimeoutError:
                        continue
                    for fields in actuations(message):
                        says, result = self.act(fields), None
                        if says:
                            receipt = {"receipt": {"key": fields["key"], "says": says}}
                            result = self.broadcast(json.dumps(receipt).encode())
                        self.done[fields["key"]] = result
        except (OSError, ValueError, KeyError, ConnectionClosed, InvalidHandshake) as err:
            # reported to the harness, which stops the run
            self.errors.append(err)
            self.ready.set()
