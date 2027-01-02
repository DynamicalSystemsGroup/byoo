"""The fishery's application with no actuation in FinalizeBlock (WP33-U5b; F-3, W-1).

It is U4's application (``fishery_app.py``), unchanged but for two calls:

- a request is resolved as ``spec/`` resolves it with no receipt within the resolution, so a move with a
  write replies queued and nothing is written (C-B5.25). For each actuation the resolution sends,
  FinalizeBlock emits an event carrying C-B1.15's fields: the player (the move's actor), what was asked,
  the request's two instants (C-B5.28: its arrival on the base's clock, the block's time, and its
  source instant, which is its arrival, since the request carries no time of its own) and the key (the
  move's identity, or else its sequence index), with the tokens the checks read, which the conditional
  write carries (C-B1's interface);
- a receipt, entering as its own transaction, settles the queued move its key names at its own index,
  in its own block (C-B5.27, C-B5.34), and its result gives the move's state after it; one naming no
  queued move changes nothing and is recorded as an ``unmatched_receipt`` event (C-B5.34).

The emulated world's inputs (the stock's regrowth, an outside change, the reachability) no longer enter
through the node: they are the worker's (``worker.py``).
"""

import json
from types import SimpleNamespace

from app import fishery_app as fa
from contract_examples.fishery import CASE
from functional import base as ex
from tendermint.abci import types_pb2 as abci

ACTUATION = "actuation"
"""The event FinalizeBlock emits for each actuation it sends."""
FIELDS = ("player", "asked", "arrival", "source", "key", "tokens")
"""Its attributes: C-B1.15's fields, and the conditional write's tokens."""


class WorkerApp(fa.FisheryApp):
    """The fishery on one node, its actuation left to the actuator worker."""

    def __init__(self):
        super().__init__()
        self.time, self.keys, self.last = "", {}, None
        resolve = self.run.ev.resolve

        def keep(x, i):  # keeps the resolution's values, for the decision's actor and reads
            x, self.last = resolve(x, i)
            return x, self.last

        self.run.ev = SimpleNamespace(
            resolve=keep
        )  # the evaluator is frozen: U4's call goes through

    def finalize_block(self, request):
        self.time = request.time.ToJsonString()
        return super().finalize_block(request)

    def _finalize(self, kind, value):
        if kind == "receipt":
            return self._settle(value)
        if kind != "request":
            return super()._finalize(kind, value)
        seq, before = self.seq, self._queued()
        self.unreachable = True  # no receipt within the resolution: a write is sent and left queued
        result = super()._finalize(kind, value)
        d = self.last["decide.decision"]
        for q in (q for qs in self.run.x["held"].queue.values() for q in qs):
            if q.key in before:
                continue
            key = q.move.identity or str(seq)
            self.keys[key] = q.key  # C-B1.15's key, to the key spec/ holds the move by
            asked = {"action": q.move.action, "case": q.move.case, "params": dict(q.move.params)}
            tokens = [[*k, t] for k, t in sorted(d.reads.get("tokens", {}).items())]
            values = (
                d.actor.subject,
                json.dumps(asked | {"identity": q.move.identity}),
                self.time,
                self.time,
                key,
                json.dumps(tokens),
            )
            attrs = [
                abci.EventAttribute(key=f, value=v, index=True) for f, v in zip(FIELDS, values)
            ]
            result.events.append(abci.Event(type=ACTUATION, attributes=attrs))
        return result

    def _queued(self):
        return {q.key for qs in self.run.x["held"].queue.values() for q in qs}

    def _settle(self, value):
        seq, self.seq = self.seq, self.seq + 1
        key = self.keys.get(str(value["key"]), value["key"])
        receipt = ex.Receipt(CASE, key, *fa.SAYS[value["says"]])
        queued = key in self._queued()
        self.run.x["held"], stray = ex.settle(self.run.x["held"], [receipt])
        move = ex.next_state("Move", "queued", receipt.event) if queued else None
        data = json.dumps({"seq": seq, "key": key, "move": move}).encode()
        attrs = [abci.EventAttribute(key="key", value=str(key), index=True)]
        events = (
            [abci.Event(type=ex.UNMATCHED.replace(" ", "_"), attributes=attrs)] if stray else []
        )
        return abci.ExecTxResult(data=data, events=events)  # a receipt naming no move is recorded
