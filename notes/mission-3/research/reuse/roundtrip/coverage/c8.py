"""The actuator worker across the games under (g), the cursor read, and the "cannot say" path (WP35-C8).

``python c8.py <game>.<sequence> [silent|again <variable>]`` plays a sequence through the node with
WP33's worker beside it, on WP35-M7f's (g) (``../../mitigations/proofs/replay_g.py``), then replays
it from the blocks, as ``replay_g.proved`` does. Its calls and base are C2's (``actors.py``); a line
refused at entry is judged against the contract base (``carrier.known``, F-4). ``Worked`` is M7f's
``Proposed`` (C6's ``GameWorkerApp`` with M7c's entries, under (g)) with these changes:

- **the carrier as C7 to C7h left it**: entry's and CheckTx's records go first in a proposal and are
  checked there, and FinalizeBlock passes over an item past its instant and prunes on the block's time;
- **the cursor read** (C-B1.4): FinalizeBlock reads from the attachment only the records its
  ``changed`` names, whose token moved since the committed cursor; the rest are held from the state of
  play (``kept``, each record's last reading committed, in the app hash);
- **the bound** (C-B1.10, C-B1.3): the proposer's copy reads a record again where the system of record
  gives no answer (TimeoutError), up to ``TRIES`` reads; a record with no answer by then is attached
  with a token of none, which FinalizeBlock reads as no record: cannot be determined;
- **C8b**: option (a), each actuation carrying the write values the engine computed at its index,
  which ``GameWorker`` writes (``Given``); a stray receipt run through the game's ledger rule at its
  index (C-B5.34); and the replay's system of record ``Unread``, whose read fails the run;
- **C6's settle on any game**: a receipt on its move's case (C6 puts it on the game's one), an
  assessment's of no case, and the game's own pipeline (C6 writes to gating's).

``GameWorker`` is WP33's worker with the game's actuator and the outside change on the game's case,
taken in the call's own resolution as ``spec/`` takes it. ``silent <variable>`` gives the proposer's
adapter no answer for the variable, and the base's sensors no record; ``again <variable>`` no answer
to each first try. Nothing of WP33's, C6's or M7f's is edited.
"""

import base64
import contextlib
import copy
import dataclasses
import hashlib
import itertools
import json
import sys
import threading
import time
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parents[2] / "mitigations" / "proofs")]

import actors
import carrier
import replay_g as rg
from app import fishery_app as fa
from app import worker
from app.worker_app import ACTUATION
from functional import base as ex
from replay_g import abci, compare_worker, drive
from support.world import EmulatedWorld

ENTRIES = "ledger pipeline.entries"
TRIES = 3
"""The proposer's bound: reads of one record in one round."""


class Bounded(rg.Gated):
    """(g)'s world, the copy's read made through ``adapter`` and again until the bound."""

    def record(self, key):
        if self.asked is None:
            return super().record(key)
        for _ in range(TRIES):
            try:
                self.asked[key] = got = self.adapter(key)
                return got
            except TimeoutError:
                self.again += 1
        self.asked[key] = None  # no answer by the bound: a token of none
        return None


class Worked(rg.Proposed):
    """M7f's ``Proposed`` on the carrier, reading its cursor at FinalizeBlock, under a bound."""

    def __init__(self, game, system, adapter=None):
        super().__init__(game, system)
        self.adapter, self.kept, self.looked, self.none, self.again = adapter, {}, [], 0, 0
        self.logged = []  # the entries of stray receipts since the last request
        w = self.run.world
        w.__class__, w.adapter, w.again = Bounded, adapter or system.record, 0
        if not hasattr(self.run, "pipeline"):  # C6's settle writes to gating's own alone
            self.run.pipeline = self.pipeline

    def copy(self):
        self.made = type(self)(self.game, self.system, self.adapter)
        for request in self.blocks:
            self.made.finalize_block(request)
        return self.made

    def prepare_proposal(self, request):
        first = self.carrying(request.txs, request.time.ToNanoseconds())  # the records first
        txs = super().prepare_proposal(request).txs
        self.again += self.made.run.world.again
        return abci.ResponsePrepareProposal(txs=[*first, *txs])

    def process_proposal(self, request):
        txs, now = list(request.txs), request.time.ToNanoseconds()
        kinds = [carrier.item(t)[0] for t in txs]
        k = len(list(itertools.takewhile(lambda kind: kind in carrier.ITEMS, kinds)))
        nonces = [n for n in map(self._nonce, txs) if n]
        ok = kinds[:k] == sorted(kinds[:k]) and not set(carrier.ITEMS) & set(kinds[k:])
        ok = ok and not any(self._forged_tx(t) or self._past(t, now) for t in txs)
        ok = ok and len(nonces) == len(set(nonces))  # strings, where nothing is forged
        try:
            for kind, v in map(rg.decode, txs[k:]) if ok else ():  # as FinalizeBlock reads it
                if kind == "attached":
                    v["at"], {(c, n): (x, t) for c, n, x, t in v["records"]}
                    {*map(tuple, v["changed"])}
                    ok = ok and all(type(s) is str for r in v["records"] for s in r[:2])  # O-18
            pairs = itertools.pairwise(rg.decode(t)[0] for t in txs[k:])  # O-19: attached before
            ok = ok and all(a == "attached" for a, b in pairs if b == "request")
            if ok:
                return super().process_proposal(abci.RequestProcessProposal(txs=txs[k:]))
        except (ValueError, KeyError, TypeError):  # no form: rejected, not a crash
            pass
        return abci.ResponseProcessProposal(status=abci.ResponseProcessProposal.REJECT)

    def finalize_block(self, request):
        self.blocks.append(request)
        self.time, now = request.time.ToJsonString(), request.time.ToNanoseconds()
        past = abci.ExecTxResult(code=carrier.UNTAGGED, log=carrier.EXPIRED)
        kinds = [carrier.item(t) if carrier.item(t)[0] else rg.decode(t) for t in request.txs]
        results = [
            past if self._past(t, now) else self._finalize(*kv)
            for t, kv in zip(request.txs, kinds, strict=True)
        ]
        return self.pruned(now, results)

    def _finalize(self, kind, value):
        w, n, game, logged = self.run.world, self.run.x["held"].n, self.game, self.logged
        state = {k: got for k, got in w.attached.items() if got}  # the readings at the index
        if kind == "request" and logged:  # the call's stray receipts' entries, on its line
            self.game, self.logged = (
                dataclasses.replace(
                    game, reading=lambda v: game.reading({**v, ENTRIES: (*logged, *v[ENTRIES])})
                ),
                [],
            )
        try:
            result = super()._finalize(kind, value)
        finally:
            self.game = game
        if kind == "request" and w.asked is None:
            self._valued(result, state, n)
        if kind == "attached":  # C-B1.4: only what moved since the committed cursor is read
            w, moved = self.run.world, {tuple(k) for k in value["changed"]}
            read = sorted(k for k, got in w.attached.items() if got and k in moved)
            held = sorted(k for k, got in w.attached.items() if got and k not in moved)
            w.attached = {
                k: got and (got if k in moved else self.kept.get(k))
                for k, got in w.attached.items()
            }
            self.kept |= {k: w.attached[k] for k in read}
            self.looked.append((read, held))
            self.none += sum(got is None for got in w.attached.values())
        return result

    def _valued(self, result, state, n):
        """Option (a) (WP35-C8b): each actuation carries the write values the engine computed at its
        index, over the readings the attachment gave, in the conditional write's value."""
        for e in result.events:  # the worker's: spec/'s own, of the type, carry no ask
            if not (asked := {a.key: a.value for a in e.attributes}.get("asked")):
                continue
            asked = json.loads(asked)
            facts = {k: v for (c, k), (v, _) in state.items() if c == asked["case"]}
            try:
                values = self.run.decl.writes(asked["action"], asked["params"], facts, n)
            except Exception:  # noqa: BLE001  no record, or a code failure as `ex.supplied` has it
                values = None
            e.attributes.append(abci.EventAttribute(key="values", value=json.dumps(values)))

    def _settle(self, value):
        """C6's, the receipt on its move's case where C6 puts it on the game's one (C5's lift)."""
        key, game = self.keys.get(str(value["key"]), value["key"]), self.game
        hit = next((q for q in self._queue() if q.key == key), None)
        self.game = dataclasses.replace(game, case=hit.move.case) if hit else game
        x, bare = self.run.x, hit and hit.move.case is None  # an assessment's: of no case
        if bare:  # spec/'s settle reads the position of its case: a KeyError for none
            x["held"] = dataclasses.replace(x["held"], sigma={**x["held"].sigma, None: None})
        try:
            result = super()._settle(value)
            if hit is None and self.rules:  # C-B5.34: recorded by the game's rule (WP35-C8b)
                r = ex.Receipt(self.game.case, key, *fa.SAYS[value["says"]])
                events = ex.reported(ex.unmatched([r]), x["held"].n - 1)  # M7c's n
                payloads = self.rules({"events": events, "positions": {}, "observation": {}})
                if payloads["payloads"]:
                    with contextlib.suppress(ValueError):  # a key of no canonical form (NaN):
                        self.logged += self.run.pipeline(payloads)["entries"]  # its event alone
            return result
        finally:
            self.game, sigma = game, x["held"].sigma
            x["held"] = dataclasses.replace(x["held"], sigma={k: sigma[k] for k in sigma if k})

    def _raise(self, hit, state):
        """C6's, a move of no declared action (the assessment) writing nothing, as the actuator has it."""
        decl = self.run.decl
        if decl.action(hit.move.action) is None:  # C6's reads its declared writes, and fails
            self.run.decl = SimpleNamespace(coupled=False)
        try:
            return super()._raise(hit, state)
        finally:
            self.run.decl = decl

    def app_hash(self):
        """M7f's hash, with the readings the state of play holds."""
        kept = json.dumps(sorted([*k, *v] for k, v in self.kept.items())).encode()
        return hashlib.sha256(super().app_hash() + kept).digest()


class Given:
    """A declaration whose write values are those the actuation carries (option (a))."""

    def __init__(self, decl, values):
        self.decl, self.values = decl, values

    def __getattr__(self, name):
        return getattr(self.decl, name)

    def writes(self, *_):
        return dict(self.values)


class Unread:
    """The replay's system of record: a replay reads the blocks alone, so a read here fails it."""

    def record(self, key):
        raise AssertionError(f"the replay read the sensor for {key}")


class GameWorker(worker.Worker):
    """WP33's worker on any game: the game's own actuator, outside changes on its case, its motion."""

    def __init__(self, game, source, port):
        super().__init__(source.decl, source.world, port)
        self.actuator = copy.copy(game.run().ev.binding.binds["actuate"].__self__)
        self.actuator.world, self.case = source.world, game.case
        self.grow = getattr(source, "grow", self.grow)  # a still world moves by WP33's
        self.declared = self.actuator.decl

    def act(self, fields):
        if fields.get("values") == "null":  # values the engine could not determine: no receipt
            return self.taken()  # its move left queued, status unknown (C-B5.16)
        self.world.apply(self.change())
        given = json.loads(fields.get("values", "null"))  # option (a): the engine's values
        self.actuator.decl = self.declared if given is None else Given(self.declared, given)
        return super().act(fields)

    def change(self):
        change, self.outside = self.outside, {}
        return ex.Shock({(self.case, k): v for k, v in change.items()})

    def taken(self):
        """After a call that sent no write: its outside change applied, as ``spec/``'s actuate
        applies it in the call's own resolution, and its reachability spent."""
        self.world.apply(self.change())
        self.unreachable = False


def on_node(w, port, plan, timeout=30):
    """``compare_worker.on_node``'s rows, a call refused at entry a line of block ``ENTRY``; only
    the worker's actuation events are waited on (``spec/``'s own, of the same type, carry no key)."""
    rows = []
    for txs in plan:
        for tx in txs[:-1]:
            compare_worker.emulate(w, tx) or w.broadcast(tx)
        if (refused := carrier.refusal(txs[-1])) is not None:
            line = carrier.at_entry(refused, carrier.linked(port, txs[-1]))
            rows.append((line, line, carrier.ENTRY, None))
            continue
        result, at = w.broadcast(txs[-1]), None
        reply = json.loads(base64.b64decode(result["tx_result"]["data"]))["outcome"]
        settled, events = copy.deepcopy(reply), result["tx_result"]["events"]
        fields = [{a["key"]: a["value"] for a in e["attributes"]} for e in events]
        for key in [
            f["key"] for e, f in zip(events, fields) if e["type"] == ACTUATION and "key" in f
        ]:
            deadline = time.monotonic() + timeout
            while key not in w.done:  # the worker's receipt, committed
                if w.errors or time.monotonic() > deadline:
                    raise RuntimeError(f"no action on the actuation {key}: {w.errors}")
                time.sleep(0.05)
            if receipt := w.done[key]:
                data = json.loads(base64.b64decode(receipt["tx_result"]["data"]))
                settled[2], at = data["move"] or settled[2], int(receipt["height"])
        w.taken()  # by a call that sent no write
        rows.append((reply, settled, int(result["height"]), at))
    return rows


class Unanswered(EmulatedWorld):
    """The base's world with no record of ``quiet`` variables for its sensors: no answer."""

    def record(self, key):
        return None if key[1] in self.quiet else super().record(key)

    def held(self):
        return tuple(k for k in super().held() if k[1] not in self.quiet)


def unanswered(game, quiet):
    def run():
        r = game.run()
        r.world.__class__, r.world.quiet = Unanswered, quiet
        return r

    return dataclasses.replace(game, run=run)


def silent(read, quiet, every=None):
    """``read`` giving no answer for ``quiet`` variables: to every try, or to each but every ``every``-th."""
    tries = {}

    def adapter(key):
        if key[1] in quiet:
            tries[key] = n = tries.get(key, 0) + 1
            if every is None or n % every:
                raise TimeoutError(f"no answer for {key}")
        return read(key)

    return adapter


def proved(name, quiet=(), every=None):
    """(g) through the node with the worker, then a replay: ``(base, rows, lines, same, apps)``."""
    game, steps, who = actors.load(name)
    plan, source, made = [t for _, t in actors.calls(game, steps, who)], game.run(), []
    adapter = silent(source.world.record, quiet, every) if quiet else None

    def make():
        made.append(Worked(game, Unread() if made else source.world, None if made else adapter))
        return made[-1]

    def play(app, home):  # c6.acting's, with the game's worker
        w = GameWorker(game, source, home.rpc)
        thread = threading.Thread(target=w.run, name="actuator-worker", daemon=True)
        thread.start()
        try:
            if not w.ready.wait(30) or w.errors:
                raise RuntimeError(f"the worker did not subscribe: {w.errors}")
            return on_node(w, home.rpc, plan)
        finally:
            w.stopping.set()
            thread.join(10)

    rows, lines, same = rg.c6.replayed(make, play)
    base = actors.on_base(unanswered(game, quiet) if quiet and every is None else game, steps, who)
    return base, rows, lines, same, made


def judged(name, base, rows, quiet=(), every=None, facts=False):
    """The calls that differ, less F-4's known gap, and that gap: on the whole line, or with ``facts``
    on its decision, refusals, move and n, the reading left out but for a call refused at entry."""
    game, steps, who = actors.load(name)
    game = unanswered(game, quiet) if quiet and every is None else game
    cut = (lambda o: o and [*o[:4], None]) if facts else (lambda o: o)
    again = carrier.without(lambda s: [cut(o) for o in actors.on_base(game, s, who)], steps)
    base = [cut(b) for b in base]
    rows = [(r, s, a, t) if a == carrier.ENTRY else (cut(r), cut(s), a, t) for r, s, a, t in rows]
    gap = carrier.known(base, [(s, at) for _, s, at, _ in rows], again)
    return [k for k in compare_worker.differs(base, rows) if k not in gap], gap


def lines_of(labels, base, rows, gap):
    """``compare_worker.table``'s lines, each reading shown as ``drive.cells`` shows it."""
    head = f"{'decision':<9} {'refused by':<12} {'move':<8} {'n':>2} {'gauges':>6}"
    lines = [f"{'call':<28}| base (spec/){' ' * 29}| reply   | settled through the worker"]
    lines.append(f"{'':<28}| {head} | move    | {head} |")
    where = compare_worker.differs(base, rows)
    for k, (label, b, (r, s, at, rat)) in enumerate(zip(labels, base, rows, strict=True)):
        mark, cells = "DIFFERS" if k in where else "same", (drive.cells(b), drive.cells(s))
        end = f"block {at}" + f", receipt {rat}" * bool(rat) + f" {carrier.KNOWN}" * (k in gap)
        lines.append(f"{label:<28}| {cells[0]} | {r[2] or '-':<7} | {cells[1]} | {mark:<7} {end}")
    return lines


def main(argv):
    name, mode, quiet = argv[0], argv[1] if len(argv) > 1 else None, set(argv[2:])
    every = 2 if mode == "again" else None
    base, rows, lines, same, (first, again) = proved(name, quiet, every)
    (where, gap), (facts, _) = (judged(name, base, rows, quiet, every, f) for f in (0, 1))
    labels = [label[:27] for label, _ in actors.calls(*actors.load(name))]
    table = lines_of(labels, base, rows, gap)
    form = f", {mode} {' '.join(sorted(quiet))}" if mode else ""
    print(f"sequence {name}, game {first.game.name}, option (g){form}", *table, sep="\n")
    tail = f" ({len(gap)} the known spec/ gap, F-4)" if gap else ""
    tail += f"; in decision, refusals, move and n: {len(facts)} differ"
    print(f"\n{len(base)} calls, {len(where)} differ{tail}", *lines[1:], sep="\n")
    made = sum(at == seq for at, seq in first.window)
    read = [sum(len(x[j]) for x in first.looked) for j in (0, 1)]
    print(
        f"  sensor reads: first run {first.reads} (in PrepareProposal's copies), replay {again.reads}",
        f"  replay's reads served from attachments {again.run.world.served}, missed {again.run.world.missed}",
        f"  readings made for their request's index: {made} of {len(first.window)}",
        f"  cursor: {len(first.cursor)} records; the replay's the same: {again.cursor == first.cursor}",
        f"  records read since the cursor {read[0]}, held from the state of play {read[1]};"
        f" the replay's the same: {again.looked == first.looked}",
        f"  tokens of none: first run {first.none}, replay {again.none}; reads given no answer {first.again}",
        sep="\n",
    )
    return 0 if same and not where and again.looked == first.looked else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
