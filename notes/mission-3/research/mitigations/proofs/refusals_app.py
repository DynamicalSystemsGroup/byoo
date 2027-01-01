"""Option (b) of ``../refusals.md`` on WP33's harness: a refusal at entry carried by the next block.

``Recorded`` extends WP33's fishery application (``app/fishery_app.py``, imported and not edited):

- ``CheckTx`` is entry by intake's form alone (C-B5.29): a request for a case not held passes, to be
  refused at its index (C-B5.7). A request refused at entry is replied to at once, as WP33's is; before
  the reply its refusal record (a number ``r``, its kinds and its two instants, no credential and no
  actor) is appended to the rig's own file and flushed to disk, and the wake is called;
- ``PrepareProposal`` puts each record not yet carried first in the block, in turn, then any wake
  items, then the batch WP33's application closes (a transaction the application adds is not put in
  the mempool: ``spec/abci/abci++_methods.md`` at v0.38.17);
- ``ProcessProposal`` accepts records only first, numbered on from the last carried, and each the one
  the rig's file holds; the rest goes to WP33's check;
- ``FinalizeBlock`` links each record in the chain of no case (C-B3.8) and takes no index for it; the
  head and the last record's number are in the state the app hash covers.
"""

import hashlib
import json
import os
import sys
import time
from pathlib import Path

ROUNDTRIP = Path(__file__).resolve().parents[2] / "reuse" / "roundtrip"
if str(ROUNDTRIP) not in sys.path:
    sys.path.insert(0, str(ROUNDTRIP))

import compare
from app import fishery_app as fa
from node import configure
from tendermint.abci import types_pb2 as abci

__all__ = ["Recorded", "abci", "chain", "check", "compare", "configure", "fa", "kind"]
NOT_AT_ENTRY = "case not held"
"""The one kind WP33's intake gives that entry does not check: it is read at the index (C-B5.7)."""


def kind(tx):
    """``"refusal"`` or ``"wake"`` for this option's own items; None for any other transaction."""
    try:
        (k, _), *more = json.loads(tx).items()
    except (ValueError, AttributeError, UnicodeDecodeError):
        return None
    return k if not more and k in ("refusal", "wake") else None


def chain(records, head=b""):
    """Each record's entry in the chain of no case: the record, its predecessor's hash and its own."""
    out = []
    for record in records:
        before, head = (
            head,
            hashlib.sha256(head + json.dumps(record, sort_keys=True).encode()).digest(),
        )
        out.append({"record": record, "predecessor": before.hex(), "hash": head.hex()})
    return out


def check(entries):
    """The position of the first entry whose hash or link fails (C-B3.9), or None if all hold."""
    for i, (entry, again) in enumerate(zip(entries, chain(e["record"] for e in entries))):
        before = entries[i - 1]["hash"] if i else b"".hex()
        if entry["hash"] != again["hash"] or entry["predecessor"] != before:
            return i
    return None


class Recorded(fa.FisheryApp):
    """The fishery with each refusal at entry recorded in the rig's file and carried by a block."""

    def __init__(self, wal, wake=None, clock=time.time_ns):
        super().__init__()
        self.wal, self.wake, self.clock = Path(wal), wake, clock
        self.head, self.last, self.entries = b"", 0, []
        lines = self.wal.read_text().splitlines() if self.wal.exists() else []
        self.held = {r["r"]: r for r in map(json.loads, lines)}

    def check_tx(self, request):
        out = super().check_tx(request)
        kinds = [k for k in out.log.split(", ") if k != NOT_AT_ENTRY]  # code 1's text kept
        kinds = json.loads(out.log)["kinds"] if out.codespace == fa.CHECK else kinds  # F-15's log
        if kind(request.tx) == "wake" or (out.code and not kinds):
            return abci.ResponseCheckTx(code=0)
        if out.code and out.code != 1 and request.type == abci.CheckTxType.NEW:
            at = self.clock()
            record = {"r": max([self.last, *self.held]) + 1, "kinds": kinds, "arrived": at}
            record["source"] = json.loads(request.tx)["request"].get("time", at)
            with self.wal.open("a") as f:  # written before the reply
                f.write(json.dumps(record, sort_keys=True) + "\n")
                f.flush()
                os.fsync(f.fileno())
            self.held[record["r"]] = record
            if self.wake:
                self.wake(record["r"])
        return out

    def _pending(self):
        return [self.held[r] for r in sorted(self.held) if r > self.last]

    def prepare_proposal(self, request):
        rest = abci.RequestPrepareProposal(max_tx_bytes=request.max_tx_bytes)
        rest.txs.extend(t for t in request.txs if kind(t) is None)
        records = [json.dumps({"refusal": r}, sort_keys=True).encode() for r in self._pending()]
        wakes = [t for t in request.txs if kind(t) == "wake"]
        return abci.ResponsePrepareProposal(
            txs=[*records, *wakes, *super().prepare_proposal(rest).txs]
        )

    def process_proposal(self, request):
        txs, reject = list(request.txs), abci.ResponseProcessProposal.REJECT
        records = [json.loads(t)["refusal"] for t in txs if kind(t) == "refusal"]
        wakes = sum(kind(t) == "wake" for t in txs)
        in_turn = records == self._pending()[: len(records)]
        placed = [kind(t) for t in txs[: len(records) + wakes]].count(None) == 0
        if not (
            in_turn
            and placed
            and [kind(t) for t in txs[: len(records)]] == ["refusal"] * len(records)
        ):
            return abci.ResponseProcessProposal(status=reject)
        rest = abci.RequestProcessProposal(txs=txs[len(records) + wakes :])
        return super().process_proposal(rest)

    def finalize_block(self, request):
        results = []
        for tx in request.txs:
            if kind(tx) == "refusal":
                record = json.loads(tx)["refusal"]
                (entry,) = chain([record], self.head)
                self.head, self.last = bytes.fromhex(entry["hash"]), record["r"]
                self.entries.append(entry)  # what the engine hands to the pipeline
                results.append(
                    abci.ExecTxResult(data=json.dumps({"refusal": record["r"]}).encode())
                )
            elif kind(tx) == "wake":
                results.append(abci.ExecTxResult())
            else:
                results.append(self._finalize(*fa.decode(tx)))
        self.record(results)  # WP33's hash covers the results since WP35-C7
        return abci.ResponseFinalizeBlock(tx_results=results, app_hash=self.app_hash())

    def app_hash(self):
        """WP33's hash of the game's state, with the head of the chain of no case and the last record."""
        state = super().app_hash() + self.head + self.last.to_bytes(8, "big")
        return hashlib.sha256(state).digest()
