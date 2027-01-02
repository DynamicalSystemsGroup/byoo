"""Option (a) of ``../fourth-form.md`` on WP33's harness: a fourth-form rule judged again in FinalizeBlock.

``Fourth`` is an application over WP33's bindings server (imported, not edited), with one case and one
potential, the gap ``g``, weighting 1. The one action, ``cut``, writes ``g - r`` and ``r * factor``, so its
weighted change is ``-r``; a fourth-form rule (C-P3.5) binds it. Under W-1 a write is sent at actuation
and applied only by its receipt, its own transaction at a later index.

- ``PrepareProposal``: under the null (``close_at`` None) a block per request, as WP33's application
  does; under a count rule it holds requests until ``close_at`` are pooled (the batch's state, C-P4.13),
  and carries receipts alone when no request is pooled;
- ``FinalizeBlock``: each item takes its index in block order. A request is decided against the state
  its checks read (the previous index's under the null; the batch's under a count rule), then actuated
  in sequence order: under *settle first* it waits while an earlier move of its batch is sent or waiting
  (``settle_across``, the option for G-N1, waits on any earlier move); otherwise, and when a receipt ends
  its wait, it is judged again against the state the earlier moves left (C-B5.35): sent, or stale;
- every state change is logged at its index, and the app hash covers the facts, the moves and the log.
"""

import hashlib
import json
import sys
from dataclasses import dataclass
from pathlib import Path

ROUNDTRIP = Path(__file__).resolve().parents[2] / "reuse" / "roundtrip"
if str(ROUNDTRIP) not in sys.path:
    sys.path.insert(0, str(ROUNDTRIP))

import compare
from bindings import server
from node import configure
from tendermint.abci import types_pb2 as abci

__all__ = ["Fourth", "FourthForm", "abci", "compare", "configure", "cut", "receipt"]
START = {"g": 4.0, "r": 1.0}
PENDING = ("sent", "waiting")


@dataclass(frozen=True)
class FourthForm:
    """C-P3.5's fourth form over one weighting: holds when the weighted change is at most -c * s."""

    coefficient: float
    scale: float

    def __post_init__(self):
        if not (self.coefficient > 0 and self.scale > 0):
            raise ValueError("a fourth-form rule needs a positive coefficient and a positive scale")

    def holds(self, change):
        return change <= -self.coefficient * self.scale


def cut(key, factor):
    return json.dumps({"request": {"action": "cut", "key": key, "factor": factor}}).encode()


def receipt(key):
    return json.dumps({"receipt": {"key": key, "says": "done"}}).encode()


def decode(tx):
    ((kind, value),) = json.loads(tx).items()
    return kind, value


class Fourth(server.Application):
    def __init__(self, close_at=2, settle_first=True, settle_across=False):
        self.close_at, self.settle_first, self.settle_across = close_at, settle_first, settle_across
        self.rule = FourthForm(coefficient=0.5, scale=2.0)
        self.facts, self.moves, self.order, self.heights = dict(START), {}, [], {}
        self.seq, self.commits, self.log, self.read = 0, 0, [], None

    def check_tx(self, request):
        try:
            kind, _ = decode(request.tx)
        except (ValueError, AttributeError):
            return abci.ResponseCheckTx(code=1, log="no known form")
        return abci.ResponseCheckTx(code=0 if kind in ("request", "receipt") else 1)

    def prepare_proposal(self, request):
        txs = list(request.txs)
        at = [k for k, t in enumerate(txs) if decode(t)[0] == "request"]
        want = 1 if self.close_at is None else self.close_at
        if not at:
            return abci.ResponsePrepareProposal(txs=txs)
        if len(at) < want:
            return abci.ResponsePrepareProposal(txs=[])
        return abci.ResponsePrepareProposal(txs=txs[: at[want - 1] + 1])

    def process_proposal(self, request):
        kinds = [decode(t)[0] for t in request.txs]
        want = 1 if self.close_at is None else self.close_at
        ok = "request" not in kinds or (kinds.count("request") == want and kinds[-1] == "request")
        status = abci.ResponseProcessProposal.ACCEPT if ok else abci.ResponseProcessProposal.REJECT
        return abci.ResponseProcessProposal(status=status)

    def finalize_block(self, request):
        self.read = None  # the batch's state is read at its first request, after its signals clear
        results = [self._item(request.height, *decode(t)) for t in request.txs]
        return abci.ResponseFinalizeBlock(tx_results=results, app_hash=self.app_hash())

    def _item(self, height, kind, value):
        at, self.seq, key = self.seq, self.seq + 1, value["key"]
        before = len(self.log)
        if kind == "receipt":
            if self.moves.get(key, {}).get("state") == "sent":
                m = self.moves[key]
                self.facts = {"g": self.facts["g"] - self.facts["r"], "r": self.facts["r"] * m["f"]}
                self._set(at, key, "applied")
                for k in [k for k in self.order if self.moves[k]["state"] == "waiting"]:
                    if not self._blocked(k):
                        self._judge(at, k)
        else:
            if self.close_at is None or self.read is None:
                self.read = dict(self.facts)
            self.moves[key], self.heights[key] = {"f": value["factor"], "batch": height}, height
            self.order.append(key)
            if not self.rule.holds(-self.read["r"]):
                self._set(at, key, "refused")
            elif self._blocked(key):
                self._set(at, key, "waiting")
            else:
                self._judge(at, key)
        data = json.dumps({"seq": at, "events": self.log[before:]}).encode()
        return abci.ExecTxResult(data=data)

    def _blocked(self, key):
        """Whether settle first holds the move: an earlier move it waits on is sent or waiting."""
        if not self.settle_first or (self.close_at is None and not self.settle_across):
            return False  # the switches act under the batch's state only, unless G-N1's (ii)
        batch = self.moves[key]["batch"]
        earlier = self.order[: self.order.index(key)]
        return any(
            self.moves[k]["state"] in PENDING
            and (self.settle_across or self.moves[k]["batch"] == batch)
            for k in earlier
        )

    def _judge(self, at, key):
        """C-B5.35's judgment again, against the state the earlier moves left: sent, or stale."""
        self._set(at, key, "sent" if self.rule.holds(-self.facts["r"]) else "stale")

    def _set(self, at, key, state):
        self.moves[key]["state"] = state
        self.log.append([at, key, state])

    def states(self):
        return {k: self.moves[k]["state"] for k in self.order}

    def change(self):
        """The potential's change since the start: the gap now less the gap then."""
        return self.facts["g"] - START["g"]

    def commit(self, request):
        self.commits += 1
        return abci.ResponseCommit()

    def app_hash(self):
        state = {"facts": self.facts, "moves": self.moves, "seq": self.seq, "log": self.log}
        return hashlib.sha256(json.dumps(state, sort_keys=True).encode()).digest()
