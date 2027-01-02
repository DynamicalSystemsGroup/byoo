"""The pick of ``../replay.md``, (g): the reading carried on the request's item, M5's shape (WP35-M7f).

``Proposed`` is C6's ``GameWorkerApp`` (imported through M7b's ``replay_app``) with three changes:

- ``PrepareProposal`` runs the block's items on a copy of the state, a fresh application given every
  committed block; at each request the copy's sensors read the system of record, and the records they
  read, with their tokens, go in an *attachment*, ``{"attached": {"for", "at", "records"}}``, put just
  before the request: ``for`` is the request's hash, ``at`` the index the copy gave it. The proposer adds
  the attachment, so it never enters the pool, and ``CheckTx`` refuses its form (WP33's ``decode``);
- ``PrepareProposal`` proposes only requests with entry's tag, and ``ProcessProposal`` refuses a block
  holding one without it (WP35-C7b) or a request not preceded by its attachment;
- ``FinalizeBlock`` gives the attachment no index and asks no sensor: the run's world (``Gated``) holds
  nothing and serves the request's reads from its attachment. So the app hash never covers the system
  of record (G-Y2), and a replay of the stored blocks reads only what they carry.
"""

import hashlib
import json
import threading

import replay_app as ra
from replay_app import abci, c6, compare_worker, drive, fa
from support.world import EmulatedWorld

__all__ = ["Gated", "Proposed", "abci", "attachment", "c6", "compare_worker", "drive", "proved"]


class Gated(EmulatedWorld):
    """The run's world under (g): a read is the system of record's, recorded (the copy, with ``asked``
    set), or else the attachment's; ``served`` and ``missed`` count the latter."""

    def record(self, key):
        if self.asked is not None:
            self.asked[key] = got = self.system.record(key)
            return got
        self.served += 1
        self.missed += key not in self.attached
        return self.attached.get(key)


def attachment(tx, at, asked, cursor=None):
    """The request's attachment; ``changed`` names the records whose token moved since ``cursor``."""
    records = [[*k, *(v or (None, None))] for k, v in sorted(asked.items())]
    changed = [[*k] for k, v in sorted(asked.items()) if v and (cursor or {}).get(k) != v[1]]
    value = {"for": hashlib.sha256(tx).hexdigest(), "at": at, "records": records}
    value["changed"] = changed
    return json.dumps({"attached": value}).encode()


def decode(tx):
    """WP33's forms and an attachment."""
    try:
        (kind, value), *more = json.loads(tx).items()
    except (ValueError, AttributeError, UnicodeDecodeError):
        return fa.decode(tx)
    if kind == "attached" and not more and isinstance(value, dict):
        return kind, value
    return fa.decode(tx)


def read(tx):
    """``decode``'s pair, or ``(None, None)`` for no form: FinalizeBlock gives a faulty block's such
    transaction code 1 (WP36-K5b), and ``Proposed``'s ProcessProposal rejects its block (WP36-K5)."""
    try:
        return decode(tx)
    except ValueError:
        return None, None


class Proposed(c6.GameWorkerApp):
    """C6's worker application under (g); ``system`` is the system of record the copy's sensors read."""

    def __init__(self, game, system):
        super().__init__(game)
        self.system, self.blocks, self.reads, self.window, self.at = system, [], 0, [], None
        self.cursor = {}  # each record's token as last committed: the sensor's cursor (C-B1.4)
        w = self.run.world
        w.__class__ = Gated  # the world the game's sensors are bound to, emptied
        w._rec, w.system, w.asked, w.attached, w.served, w.missed = {}, system, None, {}, 0, 0

    def copy(self):
        c = Proposed(self.game, self.system)
        for request in self.blocks:
            c.finalize_block(request)
        return c

    def prepare_proposal(self, request):
        request, c, txs = self.tagged_only(request), self.copy(), []  # entry's tag (WP35-C7b)
        for tx in request.txs:  # the null, as WP33's: up to and including the first request
            kind, value = decode(tx)
            if kind != "request":
                c._finalize(kind, value)
                txs.append(tx)
                continue
            at, c.run.world.asked = c.seq, {}
            c._finalize(kind, value)
            self.reads += len(c.run.world.asked)
            txs += [attachment(tx, at, c.run.world.asked, c.cursor), tx]
            break
        return abci.ResponsePrepareProposal(txs=txs)

    def process_proposal(self, request):
        kinds = [read(tx)[0] for tx in request.txs]
        ok = None not in kinds and "request" not in kinds[:-1]  # one of no form: rejected (WP36-K5)
        ok = ok and kinds.count("attached") == kinds.count("request")
        ok = ok and not any(self._forged_tx(t) for t in request.txs)  # entry's tag (WP35-C7b)
        if ok and "request" in kinds:
            item = decode(request.txs[-2])[1] if len(kinds) > 1 else {}
            ok = item.get("for") == hashlib.sha256(request.txs[-1]).hexdigest()
        status = abci.ResponseProcessProposal.ACCEPT if ok else abci.ResponseProcessProposal.REJECT
        return abci.ResponseProcessProposal(status=status)

    def finalize_block(self, request):
        self.blocks.append(request)
        self.time = request.time.ToJsonString()
        results = [self._finalize(*read(tx)) for tx in request.txs]
        self.record(results)  # WP33's hash covers the results (WP35-C7)
        return abci.ResponseFinalizeBlock(tx_results=results, app_hash=self.app_hash())

    def _finalize(self, kind, value):
        w = self.run.world
        if kind == "attached":  # no index: the request's own read, carried with it
            w.attached = {(c, k): None if t is None else (v, t) for c, k, v, t in value["records"]}
            self.at = value["at"]
            self.cursor |= {(c, k): t for c, k, _, t in value["records"] if t is not None}
            return abci.ExecTxResult()
        if kind == "request" and w.asked is None:
            self.window.append((self.at, self.seq))
        result = super()._finalize(kind, value)
        if kind == "request":
            w.attached = {}
        return result

    def app_hash(self):
        """WP33's hash of the state, with the cursor the blocks build."""
        cursor = json.dumps(sorted([*k, t] for k, t in self.cursor.items())).encode()
        return hashlib.sha256(super().app_hash() + cursor).digest()


def proved(name):
    """(g) on a sequence through the node, then a replay: ``(base, rows, lines, same, apps)``."""
    game, steps = drive.load(name)
    plan, system, made = [t for _, t in c6.calls(game, steps)], game.run().world, []

    def make():
        made.append(Proposed(game, system))
        return made[-1]

    def play(app, home):
        w = ra.worker.Worker(app.run.decl, system, home.rpc)
        thread = threading.Thread(target=w.run, name="actuator-worker", daemon=True)
        thread.start()
        try:
            if not w.ready.wait(30) or w.errors:
                raise RuntimeError(f"the worker did not subscribe: {w.errors}")
            return compare_worker.on_node(w, plan)
        finally:
            w.stopping.set()
            thread.join(10)

    rows, lines, same = c6.replayed(make, play)
    return c6.on_base(game, steps), rows, lines, same, made


def main(name):
    base, rows, lines, same, (first, again) = proved(name)
    labels = [label[:27] for label, _ in c6.calls(*drive.load(name))]
    print(f"sequence {name}, option (g)", *compare_worker.table(labels, base, rows), sep="\n")
    print(
        f"\n{len(base)} calls, {len(compare_worker.differs(base, rows))} differ",
        *lines[1:],
        sep="\n",
    )
    made = sum(at == seq for at, seq in first.window)
    print(
        f"  sensor reads: first run {first.reads} (in PrepareProposal's copies), replay {again.reads}"
    )
    print(
        f"  replay's reads served from attachments {again.run.world.served}, missed {again.run.world.missed}"
    )
    print(f"  readings made for their request's index: {made} of {len(first.window)}")
    print(
        f"  cursor: {len(first.cursor)} records; the replay's the same: {again.cursor == first.cursor}"
    )
    return 0 if same and not compare_worker.differs(base, rows) else 1


if __name__ == "__main__":
    import sys

    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "gating.worker"))
