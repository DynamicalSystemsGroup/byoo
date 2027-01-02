"""The mitigation of ``../readings.md`` on WP33's harness: a declared fusion run at each reading's index.

``Fused`` extends WP33's test-only world model (``app/readings.py``, imported and not edited):

- a reading, ``{"reading": {"sensor", "variable", "value", "taken_at"}}``, is checked at entry for a
  sensor bound to its variable (C-B5.29) and, at its index in ``FinalizeBlock``, held apart under its
  variable and sensor with its value, source instant and index, replacing its own sensor's only (C-B5.34);
- each fusion over that variable then reads the held readings of its bound sensors, in the order it
  declares them, and writes its fact, with the fusion's name and each input, where its combining gives a
  value; where it gives none, the fact keeps its last value (C-P1.9, C-P1.11; G-F1);
- the custodian's binding item, ``{"binding": {"sensor", "variable", "bound"}}``, binds or drops a sensor
  at its place in the block; it takes no index and writes no fact (G-F3);
- the held readings, the facts, the binding and the next index are the state the app hash covers, so a
  replay of the stored blocks rebuilds them.
"""

import hashlib
import json
import sys
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path

ROUNDTRIP = Path(__file__).resolve().parents[2] / "reuse" / "roundtrip"
if str(ROUNDTRIP) not in sys.path:
    sys.path.insert(0, str(ROUNDTRIP))

import compare
from app import readings
from node import configure
from tendermint.abci import types_pb2 as abci

__all__ = [
    "Fused",
    "Fusion",
    "assemble",
    "binding",
    "committed",
    "compare",
    "configure",
    "entry_code",
    "reading",
]


@dataclass(frozen=True)
class Fusion:
    """A declared fusion: the fact it writes, the variable, the sensors it reads, and its combining.

    ``combine`` maps the held readings of the bound sensors (sensor to its reading's value, source
    instant and index, in the declared order, an absent sensor left out) to a value, or to None for no
    fact. It reads no clock and calls no hookup, so a replay gives the same value.
    """

    fact: str
    variable: str
    sensors: tuple
    combine: Callable[[Mapping[str, Mapping]], float | None]


def assemble(fusions, bound, facts):
    """The fusions by fact; a fusion naming an unbound sensor or an undeclared fact, or two fusions
    writing one fact, is refused at assembly naming it (a conformance finding)."""
    out = {}
    for f in fusions:
        if f.fact not in facts:
            raise ValueError(
                f"the fusion {f.fact!r} writes {f.fact!r}, and {f.fact!r} is no declared fact"
            )
        for s in f.sensors:
            if s not in bound.get(f.variable, ()):
                raise ValueError(
                    f"the fusion {f.fact!r} names the sensor {s!r}, not bound to {f.variable!r}"
                )
        if f.fact in out:
            raise ValueError(f"the fact {f.fact!r} is written by two fusions")
        out[f.fact] = f
    return out


def tx(**field):
    return json.dumps(field).encode()


def reading(sensor, variable, value, taken_at):
    return tx(
        reading={"sensor": sensor, "variable": variable, "value": value, "taken_at": taken_at}
    )


def binding(sensor, variable, bound):
    return tx(binding={"sensor": sensor, "variable": variable, "bound": bound})


class Fused(readings.ReadingsApp):
    """Readings held apart by sensor, fused only by the declared fusions, all in the replayed state."""

    def __init__(self, fusions, bound, facts):
        super().__init__(assemble(fusions, bound, facts))
        self.bound = {v: sorted(s) for v, s in bound.items()}
        self.held, self.height = {}, 0

    def check_tx(self, request):
        try:
            item = json.loads(request.tx)
            if "binding" in item:  # the custodian's item; checking its signer is the rig's
                return abci.ResponseCheckTx(code=0)
            r = item["reading"]
            ok = r["sensor"] in self.bound.get(r["variable"], ()) and isinstance(r["value"], float)
        except (ValueError, KeyError, TypeError):
            ok = False
        return abci.ResponseCheckTx(code=0 if ok else 1)

    def finalize_block(self, request):
        self.height = request.height
        results = [self.take(t) for t in request.txs]
        return abci.ResponseFinalizeBlock(tx_results=results, app_hash=self.app_hash())

    def take(self, t):
        """One item at its place in the block: a binding takes no index; a reading takes the next."""
        item = json.loads(t)
        if "binding" in item:
            b = item["binding"]
            now = set(self.bound.get(b["variable"], ())) - {b["sensor"]}
            self.bound[b["variable"]] = sorted(now | ({b["sensor"]} if b["bound"] else set()))
            return abci.ExecTxResult()
        r = item["reading"]
        self.held[(r["variable"], r["sensor"])] = {
            "value": r["value"],
            "taken_at": r["taken_at"],
            "index": self.seq,
        }
        self.seq += 1
        for fact, f in self.fusions.items():
            if f.variable == r["variable"] and r["sensor"] in f.sensors:
                self._fuse(fact, f)
        return abci.ExecTxResult(data=json.dumps({"seq": self.seq - 1}).encode())

    def _fuse(self, fact, f):
        bound = self.bound.get(f.variable, ())
        got = {
            s: self.held[(f.variable, s)]
            for s in f.sensors
            if s in bound and (f.variable, s) in self.held
        }
        value = f.combine(got)
        if value is not None:
            inputs = [[s, h["taken_at"], h["index"]] for s, h in got.items()]
            self.facts[fact] = {"value": value, "fusion": f.fact, "inputs": inputs}

    def app_hash(self):
        """The SHA-256 of the held readings, the facts, the binding and the next index."""
        state = {
            "held": sorted([*k, v] for k, v in self.held.items()),
            "facts": self.facts,
            "bound": self.bound,
            "seq": self.seq,
        }
        return hashlib.sha256(json.dumps(state, sort_keys=True).encode()).digest()


def committed(home, t):
    """Send one transaction and wait until the node commits it; return its block's height."""
    r = compare.rpc(home.rpc, f"broadcast_tx_commit?tx=0x{t.hex()}")
    assert r["check_tx"]["code"] == r["tx_result"]["code"] == 0, r
    return int(r["height"])


def entry_code(home, t):
    """The code ``CheckTx`` gives at entry, where a refused item is answered and never pooled."""
    return compare.rpc(home.rpc, f"broadcast_tx_sync?tx=0x{t.hex()}")["code"]
