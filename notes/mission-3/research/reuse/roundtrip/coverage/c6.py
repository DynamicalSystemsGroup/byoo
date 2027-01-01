"""Identity gating, the refusal kinds, the actuator worker across games, and replay (WP35-C6, D-1).

``python c6.py <path> <game>.<sequence>`` plays a sequence of ``sequences/`` on the base and through the
node, on one of four paths. A step's ``credential`` names its caller; the base identifies each request
by it (``on_base``: ``drive.on_base`` with the credential given).

- ``carried``: WP33's path for any game, through the one carrier (``carrier.py``; WP35-C7): the game's
  authority is asked before the node, and each request carries the actor and roles (``Carried``).
- ``entry``: WP35-M7a's entry beside the node (its ``proofs/credentials_app.py``, imported): the
  authority is asked and the credential dropped before the node, and the node takes only what entry
  tagged and resolves each request as the actor and claims it carries (``EntryApp``).
- ``worker``: ``compare_worker.py``'s form for any game: ``GameWorkerApp`` actuates nothing in
  FinalizeBlock, and WP33's worker (``app/worker.py``) acts on the game's emulated world; then replay.
- ``replay``: the carried path, then a fresh application given the node's stored blocks by its
  handshake (``replayed``); the results, the ledger and the app hash of both runs, or the node's halt.

After the carried and entry paths the files under the node's home that hold each credential are listed
(C-B4.4). Only what ``drive.py``, ``game_app.py``, WP33's files and M7a's proof give is imported; none is
edited.
"""

import base64
import contextlib
import dataclasses
import importlib
import json
import secrets
import sys
import threading
import time
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parents[2] / "mitigations" / "proofs")]

import carrier
import compare
import compare_worker
import credentials_app as ca
import drive
from app import fishery_app as fa
from app import worker, worker_app
from carrier import Carrier, Entry
from functional import base as ex
from logical import components
from node import configure, fetch
from tendermint.abci import types_pb2 as abci


def credentials(steps):
    return [a.get("credential") for name, a in steps if name not in ("grow", "receipt")]


def on_base(game, steps):
    """``drive.on_base``, each request identified by its own credential (WP33's ``any`` where none)."""
    given = iter(credentials(steps))

    def run():
        r = game.run()
        resolve = r.ev.resolve

        def identified(x, i):
            i["request"]["credential"] = next(given) or "any"
            return resolve(x, i)

        r.ev = SimpleNamespace(resolve=identified)
        return r

    return drive.on_base(dataclasses.replace(game, run=run), steps)


def calls(game, steps):
    """``drive.calls``, each request through entry with its credential, each label naming its caller."""
    return Entry(game)(named(game, steps))


def named(game, steps):
    """``drive.calls``, each request carrying its credential, as M7a's entry takes it."""
    out = []
    for (label, txs), c in zip(drive.calls(game, steps), credentials(steps), strict=True):
        if c is not None:
            t = json.loads(txs[-1])
            t["request"]["credential"] = c
            label, txs = f"{c.removeprefix('tok-')}: {label}", [*txs[:-1], json.dumps(t).encode()]
        out.append((label, txs))
    return out


class Carried(Carrier):
    """The carrier, keeping each result for the replay's comparison."""

    def __init__(self, game):
        super().__init__(game)
        self.log = []

    def _finalize(self, kind, value):
        result = super()._finalize(kind, value)
        self.log.append(result.SerializeToString())
        return result


EntryApp = Carrier
WAL = carrier.FILES / "m7a-entry.jsonl"
"""The rig's file of M7a's entry, for its records (WP35-C7c)."""
"""The game behind M7a's entry, folded into the carrier (WP35-C7b): it takes only requests entry
tagged under the run's key, and resolves each as the actor and claims it carries."""


class Authority(ca.Authority):
    """M7a's stand-in over a game's identities, with one credential standing for the authority down."""

    def __init__(self, identities, down):
        super().__init__(identities)
        self.down = down

    def verify(self, credential):
        down = ("cannot be determined", None)
        return down if credential == self.down else super().verify(credential)


def entry_gate(module, key=None):
    """M7a's entry over a sequences module's identities. It carries the claims the game's mapping
    names, which the resolution maps to roles as the base does (C-B4.5, C-B4.7)."""
    m = importlib.import_module(f"sequences.{module}")
    known = {c: dict(zip(("issuer", "subject", "claims"), v)) for c, v in m.IDENTITIES.items()}
    return ca.Intake(Authority(known, m.DOWN), {c: c for c in m.MU}, key or carrier.KEY)


class GameWorkerApp(worker_app.WorkerApp, Carried):
    """U5b's worker application over ``Carried``: a write is sent queued with its actuation event. A
    write settled at its receipt raises there the events its final state adds, and the ledger's rules
    and the pipeline write their entries (F-14; WP35-M7c's pick, ``../../mitigations/entries.md``, 3)."""

    def __init__(self, game):
        Carried.__init__(self, game)
        self.time, self.keys, self.last, decl = "", {}, None, self.run.decl
        self.sent = {}  # each queued move's key: its decision event, the positions and observation read
        self.raising = components.raise_events(decl)
        self.rules = components.ledger_rules(decl) if decl.ledger else None
        resolve = self.run.ev.resolve

        def keep(x, i):
            x, self.last = resolve(x, i)
            return x, self.last

        self.run.ev = SimpleNamespace(resolve=keep)

    def _queue(self):
        return [q for qs in self.run.x["held"].queue.values() for q in qs]

    def _finalize(self, kind, value):
        before, result = self._queued(), super()._finalize(kind, value)
        if kind == "request":
            v = self.last
            for q in (q for q in self._queue() if q.key not in before):
                decision = next(e for e in v["raise events.events"] if e.kind == "decision")
                read = (v["observation.positions"], v["observation.observation"])
                self.sent[q.key] = (decision, *read)
        return result

    def _settle(self, value):  # U5b's, on the game's case in place of the bay, with its events
        seq, self.seq = self.seq, self.seq + 1
        key = self.keys.get(str(value["key"]), value["key"])
        receipt = ex.Receipt(self.game.case, key, *fa.SAYS[value["says"]])
        hit = next((q for q in self._queue() if q.key == key), None)
        self.run.x["held"], stray = ex.settle(self.run.x["held"], [receipt])
        move = ex.next_state("Move", "queued", receipt.event) if hit else None
        attrs = [abci.EventAttribute(key="key", value=str(key), index=True)]
        events = [abci.Event(type=ex.UNMATCHED.replace(" ", "_"), attributes=attrs)] * bool(stray)
        for e in self._raise(hit, move) if move in ("applied", "stale") else ():
            said = [("case", e.case), ("n", e.n), ("settles", key)]
            attrs = [abci.EventAttribute(key=k, value=str(x), index=True) for k, x in said]
            events.append(abci.Event(type=e.kind.replace(" ", "_"), attributes=attrs))
        data = json.dumps({"seq": seq, "key": key, "move": move}).encode()
        return abci.ExecTxResult(data=data, events=events)

    def _raise(self, hit, state):
        """The settled move's events, as ``spec/``'s ``raise events`` raises a move settled in its own
        resolution: its decision again, marked settled, then for an applied move the kinds that fire.
        Their entries go to the pipeline, from the case's head as it stands; what was kept is dropped."""
        decision, positions, observation = self.sent.pop(hit.key)
        u, decl = hit.move, self.run.decl
        applied = state == "applied" and decl.coupled
        written = tuple(sorted(decl.action(u.action).written(u.params))) if applied else ()
        first, *rest = self.raising(
            {
                "decision": decision.payload["decision"],
                "move_result": ex.MoveResult(state, written),
                "held_after": self.run.x[
                    "held"
                ],  # n: the last resolution's (entries.md, section 3)
                "actor": decision.actor,
                "roles": decision.roles,
                "estimate": decision.payload["estimate"],
                "processed": decision.payload.get("processed"),
                "reports": (),
            }
        )["events"]
        events = (dataclasses.replace(first, payload=first.payload | {"settled": True}), *rest)
        if self.rules:
            i = {"events": events, "positions": positions, "observation": observation}
            self.run.pipeline({"payloads": self.rules(i)["payloads"]})
        return events


def entered(gate, tx):
    """M7a's entry of a request, a fresh nonce tagged with the rest (WP35-C7c)."""
    until = time.time_ns() + carrier.WINDOW  # the custodian's window (WP35-C7d)
    return gate.enter(json.loads(tx)["request"] | {"nonce": secrets.token_hex(8), "until": until})


def on_node(port, plan, gate=None):
    """Each call's outcome through the node and where it ended: its block and index, or entry."""
    rows = []
    for txs in plan:
        for tx in txs[:-1]:
            compare.rpc(port, f"broadcast_tx_commit?tx=0x{tx.hex()}")
        if (refused := carrier.refusal(txs[-1])) is not None:  # the carrier's entry (C-B5.29)
            reading = carrier.linked(port, txs[-1])  # its record, in the chain of no case (C7c)
            rows.append((carrier.at_entry(refused, reading), f"at entry: {'/'.join(refused[0])}"))
            continue
        tx, refusal = (txs[-1], None) if gate is None else entered(gate, txs[-1])
        if refusal is None:
            r = compare.rpc(port, f"broadcast_tx_commit?tx=0x{tx.hex()}")
            code, refusal = r["check_tx"]["code"], r["check_tx"]["log"]
            if not code:
                data = json.loads(base64.b64decode(r["tx_result"]["data"]))
                rows.append((data["outcome"], f"block {r['height']} seq {data['seq']}"))
                continue
            row = carrier.checked(refusal, carrier.woken(port))  # its record, by the wake
            rows.append((row, f"at CheckTx code {code}: {refusal}"))
            continue
        record = carrier.recorded(carrier.KEY, WAL, "identify", [refusal], [])  # M7a names the kind
        reading = carrier.linked(port, carrier.carried(record))
        rows.append((["refused", [[[refusal], []]], None, "-", reading], f"at entry: {refusal}"))
    return rows


def report(labels, base, node, again=None):
    """``drive.report``'s lines, with where each call ended on the node; the exit status. Known lines
    are judged against the contract base ``again`` (``carrier.known``)."""
    head = f"{'decision':<9} {'refused by':<12} {'move':<8} {'n':>2} {'gauges':>6}"
    lines = [f"{'call':<36}| base (spec/){' ' * 29}| node (CometBFT {fetch.PIN['tag']})"]
    lines.append(f"{'':<36}| {head} | {head} |")
    where = compare.differs(base, [o for o, _ in node])
    for k, (label, b, (o, at)) in enumerate(zip(labels, base, node, strict=True)):
        mark, kinds = "DIFFERS" if k in where else "same", "/".join(x for ks, _ in b[1] for x in ks)
        kinds = f" [base: {kinds}]" if kinds else ""
        lines.append(f"{label:<36}| {drive.cells(b)} | {drive.cells(o)} | {mark:<7} {at}{kinds}")
    lines = [*lines, "", f"{len(base)} calls, {len(where)} differ"]
    ends = {"at entry": carrier.ENTRY, "at CheckTx": carrier.CHECKED}
    ended = [(o, next((e for a, e in ends.items() if at.startswith(a)), at)) for o, at in node]
    return carrier.tagged(lines, base, ended, 1 if where else 0, again)


@contextlib.contextmanager
def acting(app, home):
    """WP33's worker beside the node, acting on the application's emulated world."""
    w = worker.Worker(app.run.decl, app.run.world, home.rpc)
    thread = threading.Thread(target=w.run, name="actuator-worker", daemon=True)
    thread.start()
    try:
        if not w.ready.wait(30) or w.errors:
            raise RuntimeError(f"the worker did not subscribe: {w.errors}")
        yield w
    finally:
        w.stopping.set()
        thread.join(10)


def replayed(make, play):
    """``play(app, home)``'s rows on a first application, then the lines of a fresh one given the
    node's stored blocks by its handshake, and whether the two agree."""
    first, again, halt = make(), make(), None
    with configure.node_home(compare.BINARY) as home:
        with compare.started(first, home):
            rows = play(first, home)
        try:
            with compare.started(again, home, ready=lambda: again.seq == first.seq):
                pass
        except RuntimeError:  # the node stopped: its panic is in its log
            log = (home.path / "node.log").read_text().splitlines()
            halt = next((line for line in log if line.startswith("panic:")), "the node stopped")
    lines = ["", "a fresh application given the node's stored blocks:"]
    for name, app in (("first run", first), ("replay", again)):
        ledger = getattr(app.run, "ledger", [])
        lines.append(
            f"  {name:<9} app hash {app.app_hash().hex()[:16]}, {len(app.log)} results, "
            f"{len(ledger)} ledger entries, the last {ledger[-1].env.hash[:16] if ledger else '-'}"
        )
    if halt:
        lines.append(f"  the node halts at sequence index {again.seq} of {first.seq}: {halt}")
    same = [
        first.log == again.log,
        getattr(first.run, "ledger", None) == getattr(again.run, "ledger", None),
    ]
    same.append(first.app_hash() == again.app_hash())
    lines.append(
        "  results, ledger, app hash: " + ", ".join("same" if s else "DIFFER" for s in same)
    )
    return rows, lines, all(same) and not halt


def worked(plan):
    def play(app, home):
        with acting(app, home) as w:
            return compare_worker.on_node(w, plan)

    return play


def main(argv):
    path, name = argv
    game, steps = drive.load(name)
    plan, base = (calls if path != "entry" else named)(game, steps), on_base(game, steps)
    again = carrier.without(lambda s: on_base(game, s), steps)  # the contract base (WP35-C7c)
    labels, txs = [label for label, _ in plan], [t for _, t in plan]
    print(f"sequence {name}, game {game.name}, path {path}")
    if path == "worker":
        rows, more, same = replayed(lambda: GameWorkerApp(game), worked(txs))
        where = compare_worker.differs(base, rows)
        print("\n".join(compare_worker.table([s[:27] for s in labels], base, rows)))
        print("\n".join([f"\n{len(base)} calls, {len(where)} differ", *more]))
        return 1 if where or not same else 0
    if path == "replay":
        node, more, same = replayed(lambda: Carried(game), lambda app, home: on_node(home.rpc, txs))
        lines, status = report(labels, base, node, again)
        print("\n".join(lines + more))
        return status or (0 if same else 1)
    app, gate = (
        (Carried(game), None)
        if path == "carried"
        else (EntryApp(game), entry_gate(name.split(".")[0]))
    )
    with compare.serving(app) as home:
        node = on_node(home.rpc, txs, gate)
        kept = {c: ca.holding(home.path, c) for c in dict.fromkeys(credentials(steps)) if c}
    lines, status = report(labels, base, node, again)
    print("\n".join(lines))
    for c, files in kept.items():
        print(f"{c} in the node's files: {', '.join(files) or 'none'}")
    return status


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
