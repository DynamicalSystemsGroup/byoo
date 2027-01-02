"""The fishery's ABCI++ application over the bindings' server (WP33, D-3; default 5).

It runs the fishery's rules by importing ``spec/`` and ``tests/contract_examples/fishery.py``
unchanged, and keeps the game's state, with the emulated world, in memory for one run:

- ``CheckTx`` is entry: a request ``spec/``'s intake refuses by its form is refused, taking no index
  (C-B5.29), with the check as its codespace (``intake``), the first kind's code, and a JSON log of the
  check, the kinds and the declared names, never a value (C-B5.6; F-15, WP35-M7c's pick); a request for a case not held passes, to be refused at
  its index, which it keeps (C-B5.7); a transaction of no known form is refused with code 1;
- ``PrepareProposal`` closes the batch under the null: transactions in the mempool's order, up to and
  including the first request, so each block carries one request (C-P4.10's order, none reordered);
  with ``close_at``, a count rule (C-P4.8), it closes at that many items instead, as a test setting;
- ``ProcessProposal`` accepts a proposal of that shape, which its own always is;
- ``FinalizeBlock`` fixes each item's sequence index and resolves each request as ``spec/`` does; its
  events are returned for indexing (an outside change of no declared kind as ``reported``), and its ``app_hash`` is the hash of
  the state of play and of every result so far, never of the emulated system of record (G-Y2, WP35-C7;
  C5's gap, pick (f)). At v0.38 ``Commit`` returns only a retain height; the hash is FinalizeBlock's.

Receipts, the system of record's reachability and outside changes enter as their own transactions
(the prior-art pattern, ``prior-art.md``) and are held until the next request's resolution, as the
null holds a signal for the next request (C-B5.31). Receipts and requests take sequence indices; the
reachability, an outside change and the stock's regrowth are the emulated world's inputs and take none.
"""

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "spec")]  # import spec as the tests do

from bindings import server
from contract_examples.fishery import CASE, Run
from functional import base as ex
from logical import components
from tendermint.abci import types_pb2 as abci

SAYS = {"done": ("done", None), "mismatch": ("mismatch", None)}
SAYS |= {s: ("declined", s) for s in ("deferred", "compensated")}
"""What each receipt a transaction names says, as a ``spec/`` receipt's kind and declared status."""
ENTRY = {"malformed draft": 2, "undeclared action": 3}
"""CheckTx's code for each kind ``spec/``'s intake refuses by form; 1 is a transaction of no known form."""
CHECK = "intake"
"""The check entry's form runs: CheckTx's codespace and the check its log names (C-B5.6)."""
AT_INDEX = "case not held"
"""The kind ``spec/``'s intake gives that entry leaves to the resolution at the index (C-B5.7, C-B5.29)."""


def decode(tx):
    """The transaction's one field as ``(kind, value)``; ValueError if it has no known form."""
    try:
        (kind, value), *more = json.loads(tx).items()
    except (ValueError, AttributeError, UnicodeDecodeError) as err:
        raise ValueError(f"not one JSON field: {err}") from None
    ok = {
        "request": lambda v: isinstance(v, dict) and isinstance(v.get("action"), str),
        "receipt": lambda v: isinstance(v, dict) and v.get("says") in SAYS and "key" in v,
        "outside": lambda v: isinstance(v, dict) and v and bool(json.dumps(v, allow_nan=False)),
        "unreachable": lambda v: v is True,
        "regrowth": lambda v: v is True,
    }
    if more or kind not in ok or not ok[kind](value):
        raise ValueError(f"no transaction of the form {kind!r}")
    return kind, value


def read(tx):
    """``decode``'s ``(kind, value)``, or ``(None, None)`` for a transaction of no known form."""
    try:
        return decode(tx)
    except (ValueError, TypeError):  # NaN or inf in an outside change: ValueError (WP36-K5)
        return None, None


def draft(value):
    """A request transaction's draft, on the bay unless it names a case."""
    return ex.Act(
        value["action"], value.get("case", CASE), value.get("params", {}), value.get("identity")
    )


def inputs(act, receipts, change, unreachable):
    """One resolution's inputs: the warden's draft, the disturbance and the receipts it carries."""
    shock = ex.Shock(
        {(CASE, k): v for k, v in change.items()}, "unreachable" if unreachable else "receipt"
    )
    return {
        "request": {"credential": "any", "draft": act},
        "disturbance input": {"disturbance": shock},
        "receipt input": {"receipts": tuple(ex.Receipt(CASE, k, *SAYS[s]) for k, s in receipts)},
    }


def typed(value):
    """A reading as JSON carries it: the unknown mark as ``{"unknown": reason}``, anything else as it is."""
    return {"unknown": value.reason} if isinstance(value, ex.UnknownFact) else value


def outcome(v):
    """One resolution's outcome, as JSON gives it back: the decision, the refusals' kinds and names, the
    reply's move state (C-B5.25), the index n, and the gauges' reading where a harvest's guards read it,
    typed (``typed``)."""
    reply, seen = v["reply.result"], (v["observation.observation"] or {}).get((CASE, "stock_sonar"))
    read = (
        typed(seen.value) if seen is not None and v["request.draft"].action == "harvest" else None
    )
    refused = [[list(k), list(names)] for _, k, names in getattr(reply.decision, "refusals", ())]
    (n,) = {e.n for e in v["raise events.events"]}
    return [reply.decision_state, refused, reply.move_state, n, read]


class FisheryApp(server.Application):
    """The fishery on one node, with its state in memory for one run."""

    results = b""
    """A running SHA-256 of each result's data, its outcome: what the app hash covers of the results."""

    def __init__(self, close_at=None):
        self.close_at = close_at  # None is the null: a block per request
        self.run, self.seq, self.commits = Run(), 0, 0
        self.intake = components.intake(self.run.decl)
        self.receipts, self.change, self.unreachable = [], {}, False

    def check_tx(self, request):
        try:
            kind, value = decode(request.tx)
        except ValueError as err:
            return abci.ResponseCheckTx(code=1, log=str(err))
        if kind == "request":
            verdict = self.intake({"held": self.run.x["held"], "draft": draft(value)})["verdict"]
            found = [(k, n) for k, n in zip(verdict.kinds, verdict.names) if k != AT_INDEX]
            if verdict.status == "refused" and found:
                kinds, names = [k for k, _ in found], [n for _, n in found]
                log = json.dumps({"check": CHECK, "kinds": kinds, "names": names})
                return abci.ResponseCheckTx(code=ENTRY.get(kinds[0], 1), codespace=CHECK, log=log)
        return abci.ResponseCheckTx(code=0)

    def prepare_proposal(self, request):
        txs, size = [], 0
        for tx in filter(lambda t: read(t)[0], request.txs):  # one of no form left out
            size += len(tx)
            if size > request.max_tx_bytes:
                break
            txs.append(tx)
            if len(txs) == self.close_at or (self.close_at is None and decode(tx)[0] == "request"):
                break
        return abci.ResponsePrepareProposal(txs=txs)

    def process_proposal(self, request):
        kinds = [read(tx)[0] for tx in request.txs]
        if None in kinds:  # one of no form: rejected
            ok = False
        elif self.close_at is None:
            ok = kinds.count("request") <= 1 and "request" not in kinds[:-1]
        else:
            ok = len(kinds) <= self.close_at
        status = abci.ResponseProcessProposal.ACCEPT if ok else abci.ResponseProcessProposal.REJECT
        return abci.ResponseProcessProposal(status=status)

    def finalize_block(self, request):
        results = [self._finalize(*read(tx)) for tx in request.txs]
        self.record(results)
        return abci.ResponseFinalizeBlock(tx_results=results, app_hash=self.app_hash())

    def record(self, results):
        """Fold each result's data into the running hash of the results."""
        for r in results:
            self.results = hashlib.sha256(self.results + r.data).digest()

    def _finalize(self, kind, value):
        if kind is None:  # a faulty proposer's, not hashed
            return abci.ExecTxResult(code=1, log="no transaction of a known form")
        if kind == "regrowth":
            self.run.grow()
            return abci.ExecTxResult()
        if kind == "outside":
            self.change.update(value)
            return abci.ExecTxResult()
        if kind == "unreachable":
            self.unreachable = True
            return abci.ExecTxResult()
        seq, self.seq = self.seq, self.seq + 1
        if kind == "receipt":
            self.receipts.append((value["key"], value["says"]))
            return abci.ExecTxResult(data=json.dumps({"seq": seq}).encode())
        held = inputs(draft(value), self.receipts, self.change, self.unreachable)
        self.receipts, self.change, self.unreachable = [], {}, False
        self.run.x, v = self.run.ev.resolve(self.run.x, held)
        events = [
            abci.Event(
                type=(e.kind or "reported").replace(" ", "_"),  # a report of no declared kind
                attributes=[
                    abci.EventAttribute(key=k, value=str(x), index=True)
                    for k, x in (("case", e.case), ("n", e.n), ("seq", seq))
                ],
            )
            for e in v["raise events.events"]
        ]
        data = json.dumps({"seq": seq, "outcome": outcome(v)}).encode()
        return abci.ExecTxResult(data=data, events=events)

    def commit(self, request):
        self.commits += 1
        return abci.ResponseCommit()

    def app_hash(self):
        """The SHA-256 of the state of play: the held state's index, identities and queue, the next
        sequence index, what is held for the next request, and the running hash of the results. The
        emulated system of record is not in it: the worker writes it outside the blocks (G-Y2)."""
        held = self.run.x["held"]
        state = {
            "results": self.results.hex(),
            "n": held.n,
            "spent": sorted([str(k), r.kind if r else None] for k, (_, r) in held.spent.items()),
            "queue": sorted(str(q.key) for qs in held.queue.values() for q in qs),
            "seq": self.seq,
            "held": [self.receipts, sorted(self.change.items()), self.unreachable],
        }
        return hashlib.sha256(json.dumps(state, sort_keys=True).encode()).digest()
