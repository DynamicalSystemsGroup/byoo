"""A test-only world model beside the fishery, for P-4 (WP33-U5; C-P1.9, C-B5.34).

The fishery declares no fusion, and ``spec/`` has no form to declare one (F-5), so this application
stands in: each sensor's reading enters as its own transaction, ``{"reading": {"sensor", "variable",
"value"}}``, takes a sequence index, and is held apart under its variable and its sensor, replacing
only its own sensor's earlier reading. A fact is written only by a fusion the world model declares,
naming the variable, the sensors it reads and the fact it writes, once each of them has a reading.
"""

import json
from dataclasses import dataclass
from statistics import fmean

from bindings import server
from tendermint.abci import types_pb2 as abci


@dataclass(frozen=True)
class Fusion:
    """A declared fusion: the variable, the sensors whose readings it reads, and how it combines them."""

    variable: str
    sensors: tuple
    combine: object = fmean


class ReadingsApp(server.Application):
    """Readings held apart; ``fusions`` maps each fact to the fusion that writes it."""

    def __init__(self, fusions=None):
        self.fusions, self.readings, self.facts = fusions or {}, {}, {}
        self.seq, self.commits = 0, 0

    def check_tx(self, request):
        try:
            r = json.loads(request.tx)["reading"]
            ok = {"sensor", "variable", "value"} == set(r) and isinstance(r["value"], float)
        except (ValueError, KeyError, TypeError):
            ok = False
        return abci.ResponseCheckTx(code=0 if ok else 1)

    def prepare_proposal(self, request):
        return abci.ResponsePrepareProposal(txs=request.txs)

    def process_proposal(self, request):
        return abci.ResponseProcessProposal(status=abci.ResponseProcessProposal.ACCEPT)

    def finalize_block(self, request):
        return abci.ResponseFinalizeBlock(tx_results=[self._take(tx) for tx in request.txs])

    def _take(self, tx):
        r = json.loads(tx)["reading"]
        self.readings[(r["variable"], r["sensor"])] = (r["value"], self.seq)
        self.seq += 1
        for fact, f in self.fusions.items():
            got = [self.readings.get((f.variable, s)) for s in f.sensors]
            if f.variable == r["variable"] and None not in got:
                self.facts[fact] = f.combine([value for value, _ in got])
        return abci.ExecTxResult(data=json.dumps({"seq": self.seq - 1}).encode())

    def commit(self, request):
        self.commits += 1
        return abci.ResponseCommit()
