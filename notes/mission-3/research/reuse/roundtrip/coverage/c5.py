"""Several cases and actors, execute jobs with their bound, and batches under a count rule (WP35-C5).

``python c5.py harbour.<sequence>`` plays one of ``sequences/harbour.py``'s sequences on the base and
through the node, as ``drive.py`` does, with ``C5App``, the one carrier (``carrier.py``) subclassed:

- **several cases and actors**: a receipt or an outside change names its case, and a request's
  credential (a synthetic token) is dropped at entry, the request carrying its actor and roles;
- **n from the index**: a reply's n is the held state's index before its resolution, not its events';
- **a count rule** (C-P4.8) that holds a batch until its count of sequenced items (requests and
  receipts; the emulated world's inputs ride with them), where WP33's ``close_at`` only caps a block;
- **the clock item's stand-in** (``clock=True``; M5's option (c), ``mitigations/time.md`` section 4,
  of which no proof is under ``mitigations/proofs``): ``PrepareProposal`` puts a clock item first in
  each block carrying anything, with the custodian's instant and the oracle's answer to each execute
  in the block, asked there; nothing here times the wait: the bound is the oracle's own TimeoutError,
  read as cannot be determined as ``spec/`` reads it. A job at its bound closes its batch (C-B5.31).
  ``FinalizeBlock`` reads the answers from the item and calls no oracle and no clock.
  Left out, since no sequence reads them: arrivals, due instants, the wake and the time criteria.

Without the clock item, the application calls the oracle inside ``FinalizeBlock``, on the wall clock
(F-7's instance). The groups of a sequence are broadcast without waiting; a call not committed
``HOLD`` blocks after its group was sent is held, and its line says so.
"""

import base64
import dataclasses
import hashlib
import importlib
import json
import sys
import time
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1])]

import carrier
import compare
import drive
from app import fishery_app as fa
from carrier import Carrier, Entry
from functional import base as ex
from logical import oracles
from node import configure
from tendermint.abci import types_pb2 as abci

HOLD = 3
SEQUENCED = ("request", "receipt")


def inputs(act, credential, receipts, change, unreachable):
    """One resolution's inputs: the draft and credential, the outside change and receipts on any case."""
    return {
        "request": {"credential": credential, "draft": act},
        "disturbance input": {
            "disturbance": ex.Shock(dict(change), "unreachable" if unreachable else "receipt")
        },
        "receipt input": {"receipts": tuple(ex.Receipt(c, k, *fa.SAYS[s]) for c, k, s in receipts)},
    }


def outcome(game, v, n):
    """WP33's outcome, with n the resolution's index and the game's reading, typed, last."""
    reply = v["reply.result"]
    refused = [[list(k), list(names)] for _, k, names in getattr(reply.decision, "refusals", ())]
    return [reply.decision_state, refused, reply.move_state, n, fa.typed(game.reading(v))]


def digest(tx):
    return hashlib.sha256(tx).hexdigest()


class C5App(Carrier):
    """A game on one node: several cases and actors, a count rule, and the clock item's stand-in."""

    def __init__(self, game, count=None, clock=False, oracle=None, source=time.time):
        self.oracle, self.clock, self.source, made = oracle, clock, source, game.run
        self.answers, self.asked, self.last, self.log, self.current = {}, {}, 0.0, [], None
        run = (lambda: made(self._hook)) if oracle else made
        super().__init__(dataclasses.replace(game, run=run), close_at=count)

    def _hook(self, scoped):
        """The execute's process hook: the oracle, or under the clock item the answer in the block."""
        if not self.clock:
            return self.oracle(scoped)
        answer = self.answers[self.current]
        if answer is None:
            raise TimeoutError("the job reached its bound")
        if isinstance(answer, dict) and answer.keys() == {"raised"}:  # its fault, carried (O-28)
            raise RuntimeError(answer["raised"])  # ``supplied`` types it: a code failure
        return (answer,)

    def _ask(self, value):
        """The proposer's one ask of an execute's oracle: its answer, None where it cannot say (at the
        job's bound or unreached, C-B2.5), or what it raised (``{"raised": ...}``), carried (O-28)."""
        item = oracles.Item(None, value.get("case", self.game.case), dict(value.get("params", {})))
        try:
            (answer,) = self.oracle(oracles.Scoped(value["action"], (item,), {}))
        except ex.CANNOT_SAY:
            return None
        except Exception as failed:  # noqa: BLE001  the oracle's fault: a code failure at its index
            return {"raised": f"{type(failed).__name__}: {failed}"}
        return answer

    def _execute(self, value):
        """Whether a transaction's value is a request of an execute the game declares."""
        try:
            return self.run.decl.action(value["action"]).kind == "execute"
        except (AttributeError, KeyError, LookupError, TypeError):
            return False

    def _batch(self, txs, answer):
        """The leading transactions that close a batch, or none while it is held (C-P4.8, C-B5.31)."""
        count = 0
        for k, tx in enumerate(txs):
            kind, value = fa.decode(tx)
            count += kind in SEQUENCED
            bound = kind == "request" and self._execute(value) and answer(tx) is None
            if bound or count == self.close_at or (self.close_at is None and kind == "request"):
                return txs[: k + 1]
        return txs if self.close_at is None else []

    def _answer(self, value, tx):
        if not (self.clock and self._execute(value)):
            return False
        if digest(tx) not in self.asked:
            self.asked[digest(tx)] = self._ask(value)
        return self.asked[digest(tx)]

    def prepare_proposal(self, request):
        at = max(self.source(), self.last + 0.001) if self.clock else 0  # judged by it (WP35-C7h)
        now = round(at * 1e9) or request.time.ToNanoseconds()  # s to ns, else the header's
        first = self.carrying(request.txs, now)  # M3's records, after the clock item (WP35-C7c)
        request = self.tagged_only(request, now)  # propose only tagged requests (WP35-C7b)
        txs = self._batch(list(request.txs), lambda tx: self._answer(fa.decode(tx)[1], tx))
        if not (self.clock and (txs or first)):  # a block of records alone has its clock item
            return abci.ResponsePrepareProposal(txs=[*first, *txs])
        held = {digest(tx): self.asked[digest(tx)] for tx in txs if digest(tx) in self.asked}
        item = json.dumps({"clock": {"at": at, "answers": held}}).encode()
        return abci.ResponsePrepareProposal(txs=[item, *first, *txs])

    def process_proposal(self, request):
        txs, answers, ok, now = list(request.txs), {}, True, request.time.ToNanoseconds()
        if self.clock and txs:
            kind, value = self._decode(txs.pop(0))
            at = value.get("at") if kind == "clock" and isinstance(value, dict) else None
            ok = type(at) in (int, float) and self.last < at < 1e18  # finite, in range (O-1)
            ok = ok and type(value.get("answers")) is dict
            answers = value.get("answers", {}) if ok else {}
            now = round(value["at"] * 1e9) if ok else now  # the clock item's instant, s to ns
        if (txs := self.peeled(txs, now)) is None or any(map(self._formless, txs)):  # C7c, O-20
            return abci.ResponseProcessProposal(status=abci.ResponseProcessProposal.REJECT)
        asked = [digest(t) in answers for t in txs if self._execute(fa.decode(t)[1])]
        ok = ok and (all(asked) or not self.clock)
        ok = ok and self._batch(txs, lambda tx: answers.get(digest(tx), False)) == txs
        accept = abci.ResponseProcessProposal.ACCEPT if ok else abci.ResponseProcessProposal.REJECT
        return abci.ResponseProcessProposal(status=accept)

    @staticmethod
    def _formless(tx):  # an outside change not ``{case: {fact: value}}`` (O-20); a receipt's case
        kind, value = carrier.item(tx)  # not text or none (O-29)
        outside = kind == "outside" and not all(isinstance(f, dict) for f in value.values())
        return outside or kind == "receipt" and type(value.get("case")) not in (str, type(None))

    def _forged_tx(self, tx):  # and one of no form, left out at PrepareProposal (O-29)
        return super()._forged_tx(tx) or self._formless(tx)

    def check_tx(self, request):
        if self._formless(request.tx):  # code 1: no known form, as WP33's
            return abci.ResponseCheckTx(code=1, log="no transaction of a known form")
        return super().check_tx(request)

    def _decode(self, tx):
        try:
            (kind, value), *more = json.loads(tx).items()
            if kind == "clock" and not more:
                return kind, value
        except (ValueError, AttributeError):
            pass
        return (None, None) if self._formless(tx) else carrier.item(tx)  # a faulty block's: code 1

    def finalize_block(self, request):
        results, header = [], request.time.ToNanoseconds()  # judged by the clock item (WP35-C7g)
        for tx in request.txs:
            self.current, now = digest(tx), round(self.last * 1e9) or header  # s to ns
            past = abci.ExecTxResult(code=carrier.UNTAGGED, log=carrier.EXPIRED)  # passed over
            results.append(past if self._past(tx, now) else self._finalize(*self._decode(tx)))
        return self.pruned(round(self.last * 1e9) or header, results)  # and the set pruned

    def _finalize(self, kind, value):
        if kind == "clock":
            self.last, self.answers = value["at"], value["answers"]
            return abci.ExecTxResult()
        if kind == "outside":
            self.change.update({(c, k): x for c, facts in value.items() for k, x in facts.items()})
            return abci.ExecTxResult()
        if kind not in SEQUENCED:
            return super()._finalize(kind, value)
        seq, self.seq = self.seq, self.seq + 1
        if kind == "receipt":
            self.receipts.append((value.get("case", self.game.case), value["key"], value["says"]))
            return abci.ExecTxResult(data=json.dumps({"seq": seq}).encode())
        held, n = (self.receipts, self.change, self.unreachable), self.run.x["held"].n
        self.carry(value)
        self.given = inputs(fa.draft(value), "any", *held)
        self.receipts, self.change, self.unreachable = [], {}, False
        self.run.x, v = self.run.ev.resolve(self.run.x, None)
        self.log.append(outcome(self.game, v, n))
        return abci.ExecTxResult(data=json.dumps({"seq": seq, "outcome": self.log[-1]}).encode())


def _on(game, receipt):
    """A receipt step's ``(case, key, says)``: on the game's case where it names none."""
    return tuple(receipt) if len(receipt) == 3 else (game.case, *receipt)


def _outside(game, args):
    """An outside change as ``{case: {fact: value}}``: on the game's case where it names none."""
    change = args.get("outside", {})
    return change if all(isinstance(v, dict) for v in change.values()) else {game.case: change}


def calls(game, steps):
    """Each group of calls, each call as ``(label, transactions)``, its request last."""
    groups, group, pending = [], [], []
    for name, args in steps:
        if name == "wait":
            groups, group = [*groups, group], []
        elif name == "grow":
            pending.append({"regrowth": True})
        elif name == "receipt":
            case, key, says = _on(game, args)
            pending.append({"receipt": {"key": key, "says": says, "case": case}})
        else:
            signals = [
                f"+{t['receipt']['says']}({t['receipt']['case']}:{t['receipt']['key']})"
                for t in pending
                if "receipt" in t
            ]
            pending += [{"unreachable": True}] if args.get("unreachable") else []
            pending += [{"outside": _outside(game, args)}] if "outside" in args else []
            case, params, ident = (
                args.get("case", game.case),
                args.get("params", {}),
                args.get("identity"),
            )
            who = args.get("as")
            request = {
                "action": name,
                "case": case,
                "params": params,
                "identity": ident,
                "credential": who or "any",
            }
            label = [name, *map(drive._g, params.values()), ident or "", case, (who or "")[4:]]
            label += ["unreachable"] if args.get("unreachable") else []
            label += [f"outside={c}" for c in _outside(game, args)]
            txs = [json.dumps(t).encode() for t in [*pending, {"request": request}]]
            group.append((" ".join(" ".join(label + signals).split()), txs))
            pending = []
    entry = Entry(game)
    return [entry(g) for g in [*groups, group] if g]


def on_base(game, steps):
    """Each call's outcome on the base: ``spec/``'s resolution, one at a time in the order sent."""
    run, receipts, rows = game.run(), [], []
    for name, args in steps:
        if name == "grow":
            run.grow()
        elif name == "receipt":
            receipts.append(_on(game, args))
        elif name != "wait":
            act = ex.Act(
                name, args.get("case", game.case), args.get("params", {}), args.get("identity")
            )
            facts = _outside(game, args).items()
            change = {(c, k): x for c, got in facts for k, x in got.items()}
            given = inputs(act, args.get("as", "any"), receipts, change, args.get("unreachable"))
            n = run.x["held"].n
            run.x, v = run.ev.resolve(run.x, given)
            rows.append(json.loads(json.dumps(outcome(game, v, n))))
            receipts = []
    return rows


def on_node(port, groups, count=None):
    """Each call's ``(outcome, height, seq)``, or ``(None, None, None)`` where it is never committed,
    and the calls held past their group: each group is broadcast without waiting, then waited on until
    committed or ``HOLD`` blocks pass. A call is known by its request's hash, so a sequence under a
    count sends no call twice (G-T2)."""
    if count is None:  # the null: each call waited on, its transactions committed one by one
        return carrier.on_node(port, [txs for group in groups for _, txs in group]), []
    sent, done, late, entered = [], {}, [], {}
    for group in groups:
        for _, txs in group:
            for tx in txs:  # a call refused at entry: its record is sent (WP35-C7c)
                r = compare.rpc(port, f"broadcast_tx_sync?tx=0x{tx.hex()}")
                if r["code"] != 0:
                    raise RuntimeError(f"{tx!r} refused at entry: {r['log']}")
            sent.append(r["hash"])
            if (refused := carrier.refusal(txs[-1])) is not None:  # refused at entry: no index
                entered[r["hash"]] = refused
        start, deadline = _height(port), time.monotonic() + 60
        while not set(sent[-len(group) :]) <= set(done) and time.monotonic() < deadline:
            if _height(port) >= start + HOLD + len(group):
                break
            for h in set(sent) - set(done):
                try:
                    done[h] = compare.rpc(port, f"tx?hash=0x{h}")
                except RuntimeError:  # not committed yet
                    pass
            time.sleep(0.1)
        late += [k + 1 for k in range(len(sent) - len(group), len(sent)) if sent[k] not in done]
    rows = []
    for h in sent:
        data = json.loads(base64.b64decode(done[h]["tx_result"]["data"])) if h in done else None
        if h in entered:
            rows.append(
                (carrier.at_entry(entered[h], data and data["reading"]), carrier.ENTRY, "-")
            )
            continue
        rows.append((data["outcome"], int(done[h]["height"]), data["seq"]) if data else (None,) * 3)
    return rows, late


def _height(port):
    return int(compare.rpc(port, "status")["sync_info"]["latest_block_height"])


def report(labels, base, node, late=(), again=None):
    """``drive.report``'s lines, with a call never committed said as held, and those held past
    their group named; known lines judged against the contract base ``again``."""
    shown = [
        (o, h, s) if o else ([*b[:2], "held", b[3], None], "-", "-")
        for b, (o, h, s) in zip(base, node, strict=True)
    ]
    lines, _ = drive.report(labels, base, shown)
    held = [k + 1 for k, (o, _, _) in enumerate(node) if o is None]
    where = [k for k, (b, (o, _, _)) in enumerate(zip(base, node, strict=True)) if b != o]
    lines[-1] = f"{len(base)} calls, {len(where)} differ"
    lines[-1] += f"; held past their group: {list(late)}" if late else ""
    lines[-1] += f"; held, never committed: {held}" if held else ""
    return carrier.tagged(lines, base, node, 1 if where else 0, again)


def replayed(make, groups, count=None):
    """The first run's rows, and lines comparing a fresh application given the stored blocks."""
    first, again, halt = make(False), make(True), None
    with configure.node_home(compare.BINARY) as home:
        with compare.started(first, home):
            rows, late = on_node(home.rpc, groups, count)
        before = sum(again.oracle.asked.values())
        try:
            with compare.started(again, home, ready=lambda: again.seq == first.seq):
                pass
        except RuntimeError:  # the node stopped: its panic is in its log
            halt = "the node stopped"
    lines = ["", "a fresh application given the node's stored blocks:"]
    lines.append(
        f"  the oracle asked in the replay: {sum(again.oracle.asked.values()) - before} times"
    )
    same = [first.log == again.log, first.app_hash() == again.app_hash(), halt is None]
    lines.append(
        "  results, app hash, node running: " + ", ".join("same" if s else "DIFFER" for s in same)
    )
    return (rows, late), lines, all(same)


class Refuses:
    """An oracle that may not be asked: a replay on the clock item must read the blocks alone."""

    def __init__(self):
        self.asked = {}

    def __call__(self, scoped):
        raise AssertionError("the oracle was asked in a replay")


def play(name, clock):
    """The lines and exit status of one sequence in one form: as it stands, or on the clock item."""
    game, steps = drive.load(name)
    module = importlib.import_module(f"sequences.{name.partition('.')[0]}")
    count = module.COUNT.get(name.partition(".")[2])
    groups, base, shared = calls(game, steps), on_base(game, steps), module.Oracle()

    def make(replay):
        oracle = Refuses() if replay and clock else shared
        return C5App(game, count, clock, oracle)

    (rows, late), extra, ok = replayed(make, groups, count)
    again = carrier.without(lambda s: on_base(game, s), steps)  # the contract base (WP35-C7c)
    lines, status = report([label for g in groups for label, _ in g], base, rows, late, again)
    form = "on the clock item" if clock else "as it stands"
    return [
        f"sequence {name}, game {game.name}, {form}, count {count or 'null'}",
        *lines,
        *extra,
    ], max(status, 0 if ok else 1)


def main(argv):
    name, status = argv[0], 0
    for clock in (False, True):
        lines, s = play(name, clock)
        print("\n".join([*lines, f"exit status {s}", ""]))
        status = max(status, s)
    return status


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
