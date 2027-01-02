"""The mitigation of ``../replay.md`` on WP35-C6's worker path: readings as their own transactions (option (e)).

Under W-1 the actuator worker writes the system of record outside FinalizeBlock, so an observation that
reads the sensors inside FinalizeBlock reads, on a replay, a world the first run never read (C6's
finding 1). Here the observation reads only readings the blocks carry:

- ``Reader`` is the sensor side beside the node: it reads the system of record and submits what it read
  as its own transaction, ``{"reading": {"source", "procedure", "taken_at", "records"}}``, each record
  ``[case, variable, value, token]`` (C-B1.5, C-B1.16);
- ``Sensing`` is WP33's worker (``app/worker.py``, imported) with the reader before each request: the
  harness's broadcast of a request first commits a reading, so the reading clears before the request;
- ``Recorded`` is C6's ``GameWorkerApp`` (imported from ``coverage/c6.py``): entry refuses a reading from
  an unbound source (C-B5.29); at its index a reading is held in the run's world, which the game's
  sensors read and the app hash covers, and nothing else writes it. So FinalizeBlock depends only on the
  blocks and the state, and a fresh application given the stored blocks rebuilds the same app hash.

``Unhashed``, ``unhashed`` and ``diverged`` are for the check that today's halt is no artefact of the harness: the app
hash leaves the world out, and the replaying application meets a fresh world (as C6's harness gives
it) or the system of record as the first run left it (as a real replay would). Nothing of WP33's, C1's or C6's is edited.
"""

import contextlib
import json
import sys
import threading
from datetime import UTC, datetime
from pathlib import Path

COVERAGE = Path(__file__).resolve().parents[2] / "reuse" / "roundtrip" / "coverage"
if str(COVERAGE) not in sys.path:
    sys.path.insert(0, str(COVERAGE))

import c6  # puts WP33's round trip and the coverage folder on the path
import compare_worker
import drive
from app import fishery_app as fa
from app import worker
from support.world import EmulatedWorld
from tendermint.abci import types_pb2 as abci

SOURCE = "system of record"
"""The reader's declared source, the one the application binds."""
UNBOUND = 5
"""CheckTx's code for a reading from an unbound source."""


def decode(tx):
    """WP33's forms (``fa.decode``) and a reading; ValueError for neither."""
    try:
        (kind, value), *more = json.loads(tx).items()
    except (ValueError, AttributeError, UnicodeDecodeError):
        return fa.decode(tx)
    if kind != "reading":
        return fa.decode(tx)
    records = value.get("records") if isinstance(value, dict) else None
    if more or not isinstance(records, list) or any(len(r) != 4 for r in records):
        raise ValueError("no transaction of the form 'reading'")
    return kind, value


class Reader:
    """The sensor side beside the node: each reading is what the system of record holds now."""

    def __init__(self, world, source=SOURCE, procedure="emulated read"):
        self.world, self.source, self.procedure = world, source, procedure

    def reading(self):
        records = [[*k, v, t] for k, (v, t) in sorted(self.world.snapshot().items())]
        taken = datetime.now(UTC).isoformat()
        value = {"source": self.source, "procedure": self.procedure, "taken_at": taken}
        return json.dumps({"reading": value | {"records": records}}).encode()


class Sensing(worker.Worker):
    """WP33's worker, the reader's reading committed before each request the harness broadcasts."""

    def __init__(self, decl, world, port, reader):
        super().__init__(decl, world, port)
        self.reader = reader

    def broadcast(self, tx):
        if decode(tx)[0] == "request":
            super().broadcast(self.reader.reading())
        return super().broadcast(tx)


class Recorded(c6.GameWorkerApp):
    """C6's worker application whose observation reads only the readings the blocks carry."""

    def __init__(self, game, sources=(SOURCE,)):
        super().__init__(game)
        self.sources = sources

    def check_tx(self, request):
        try:
            kind, value = decode(request.tx)
        except ValueError as err:
            return abci.ResponseCheckTx(code=1, log=str(err))
        if kind != "reading":
            return super().check_tx(request)
        if value.get("source") not in self.sources:
            return abci.ResponseCheckTx(code=UNBOUND, log="unbound source")
        return abci.ResponseCheckTx(code=0)

    def prepare_proposal(self, request):
        """The null, as WP33's: a reading is a signal and closes no batch."""
        txs, size = [], 0
        for tx in request.txs:
            size += len(tx)
            if size > request.max_tx_bytes:
                break
            txs.append(tx)
            if decode(tx)[0] == "request":
                break
        return abci.ResponsePrepareProposal(txs=txs)

    def process_proposal(self, request):
        kinds = [decode(tx)[0] for tx in request.txs]
        ok = "request" not in kinds[:-1]
        status = abci.ResponseProcessProposal.ACCEPT if ok else abci.ResponseProcessProposal.REJECT
        return abci.ResponseProcessProposal(status=status)

    def finalize_block(self, request):
        self.time = request.time.ToJsonString()
        results = [self._finalize(*decode(tx)) for tx in request.txs]
        return abci.ResponseFinalizeBlock(tx_results=results, app_hash=self.app_hash())

    def _finalize(self, kind, value):
        if kind != "reading":
            return super()._finalize(kind, value)
        seq, self.seq = self.seq, self.seq + 1  # a signal at its own index (C-B1.16)
        for case, variable, v, token in value["records"]:
            # the world's store (``EmulatedWorld``'s own), set to the reading as read, token included
            self.run.world._rec[(case, variable)] = (v, token)
        return abci.ExecTxResult(data=json.dumps({"seq": seq}).encode())


@contextlib.contextmanager
def acting(app, home, system):
    """``c6.acting`` with the reader: the worker and the reader act on ``system``, not the run's world."""
    w = Sensing(app.run.decl, system, home.rpc, Reader(system))
    thread = threading.Thread(target=w.run, name="actuator-worker", daemon=True)
    thread.start()
    try:
        if not w.ready.wait(30) or w.errors:
            raise RuntimeError(f"the worker did not subscribe: {w.errors}")
        yield w
    finally:
        w.stopping.set()
        thread.join(10)


def recorded(name):
    """Option (e) on a sequence: ``(base, rows, lines, same)``, then the replay's lines."""
    game, steps = drive.load(name)
    plan = [t for _, t in c6.calls(game, steps)]

    def play(app, home):
        with acting(app, home, game.run().world) as w:  # the system of record, apart from the run's
            return compare_worker.on_node(w, plan)

    rows, lines, same = c6.replayed(lambda: Recorded(game), play)
    return c6.on_base(game, steps), rows, lines, same


class Unhashed(c6.GameWorkerApp):
    """C6's worker application with the world left out of the app hash."""

    def app_hash(self):
        world, self.run.world = self.run.world, EmulatedWorld()
        try:
            return super().app_hash()
        finally:
            self.run.world = world


def unhashed(game, left=False):
    """A maker of ``Unhashed`` applications, kept in ``make.made``. With ``left``, the second (the replay)
    meets the system of record as the first run left it, as a real replay would; without, a fresh world,
    as C6's harness gives it."""

    def make():
        app = Unhashed(game)
        if left and make.made:  # the replay reads the world the worker wrote in the first run
            app.run.world._rec = make.made[0].run.world._rec
        make.made.append(app)
        return app

    make.made = []
    return make


def diverged(make):
    """Where the replay's results first leave the first run's: ``(request, first's outcome, replay's)``,
    the request counted from 1; None if they agree."""
    first, again = (
        [json.loads(abci.ExecTxResult.FromString(r).data)["outcome"] for r in app.log]
        for app in make.made
    )
    k = next((k for k, (a, b) in enumerate(zip(first, again, strict=False)) if a != b), None)
    return None if k is None else (k + 1, first[k], again[k])


def today(name, make=None):
    """C6's worker path on a sequence, then its replay: ``(rows, lines, same)``."""
    game, steps = drive.load(name)
    plan = [t for _, t in c6.calls(game, steps)]
    return c6.replayed(make or (lambda: c6.GameWorkerApp(game)), c6.worked(plan))


def main(argv):
    name = argv[0] if argv else "gating.worker"
    game = drive.load(name)[0]
    print(f"{datetime.now(UTC).isoformat(timespec='seconds')} | sequence {name}")
    runs = [("today, as C6 ran it", None)]
    runs += [("today, the world out of the app hash, the replay on a fresh world", unhashed(game))]
    runs += [("the same, the replay meeting the world as left", unhashed(game, left=True))]
    for label, make in runs:
        _, lines, same = today(name, make)
        print(f"\n{label}:", *lines[2:], f"  replay agrees: {same}", sep="\n")
        if make:
            print(f"  first divergence (request, first run, replay): {diverged(make)}")
    base, rows, lines, same = recorded(name)
    labels = [label[:27] for label, _ in c6.calls(*drive.load(name))]
    where = compare_worker.differs(base, rows)
    print("\noption (e), readings as their own transactions:")
    print("\n".join(compare_worker.table(labels, base, rows)))
    print(
        f"\n{len(base)} calls, {len(where)} differ",
        *lines[1:],
        f"  replay agrees: {same}",
        sep="\n",
    )
    return 0 if same and not where else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
