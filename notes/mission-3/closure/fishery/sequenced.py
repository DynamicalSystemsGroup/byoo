"""The extended fishery's ledger at version 2, its pipeline and the null's machinery through the node
(WP36-E4b; D-2).

Phase 3 proof, not the base (R-18 as 02:21 reads it).

It builds on E4's ledger (``ledger.py``) and the harness of WP33 and WP35, imported:

- :data:`V2`, item (b)'s version 2, put in ``spec/``'s ``COVERED`` only inside :func:`covering`, and
  :class:`Sequenced`, its bundle (C-B3.18): the stand-in for gap E4b-G1, below;
- :class:`Versioned`, E4's run writing version 2 from the index ``raised`` on, earlier items at
  version 1 (C-B3.14), each entry handed to the custodian's pipeline (C-B3.13);
- :class:`Stamped`, E4's logging carrier stamping each item with its index, batch, place and instants;
- :class:`Pipe`, a stub of the custodian's pipeline that keeps each entry once by its id.

Gap E4b-G1: ``spec/``'s ``COVERED`` names version 1 only, and its ``Envelope`` has no sequence
fields, so ``spec/`` can neither build nor check an entry of version 2 (C-B3.14, C-B3.18; item (b)).

M5's clock item is not built: an item's arrival here is its block's time, as WP33-U5b's is (G-T1,
F-7), and its source instant the same, since a request carries none; a refusal at entry's two
instants are its record's (WP35-C7c).
"""

import contextlib
import dataclasses
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import ledger as lg

ap, ex = lg.ap, lg.ex

SEQUENCE = ("sequence", "batch", "place", "arrived", "source")
V2 = (*ex.COVERED[1], *SEQUENCE, "schema")
"""Item (b)'s version 2: version 1's list, the sequence's five fields, then the schema version."""


@contextlib.contextmanager
def covering():
    """Version 2 in ``spec/``'s ``COVERED`` for the block only, unless there before (E4b-G1)."""
    if ex.COVERED.get(2, V2) != V2:
        raise RuntimeError("spec/'s COVERED names another version 2")
    had, ex.COVERED[2] = 2 in ex.COVERED, V2
    try:
        yield
    finally:
        if not had:
            del ex.COVERED[2]


@dataclasses.dataclass(frozen=True)
class Sequenced(ex.Envelope):
    """Version 2's bundle (C-B3.18): a sequenced item's index, its batch's number and its place in
    the batch, and its arrival and source instants (ns); a refusal at entry's, the instants alone."""

    sequence: int | None = None
    batch: int | None = None
    place: int | None = None
    arrived: int | None = None
    source: int | None = None


class Pipe:
    """The custodian's pipeline, a stub: it keeps each line once by its id, dropping a repeat and
    refusing another line under a held id, and fails as told, by the count of lines handed to it:
    ``down`` before it accepts a line, ``lost`` after it has accepted one, so the append's outcome
    is unknown to the base."""

    def __init__(self, down=(), lost=()):
        self.held, self.handed, self.down, self.lost = {}, 0, set(down), set(lost)

    def append(self, line):
        k, self.handed = self.handed, self.handed + 1
        if k in self.down:
            raise ConnectionError("the pipeline cannot be reached")
        if self.held.setdefault(json.loads(line)["id"], line) != line:
            raise ValueError("another line under an id the pipeline holds")
        if k in self.lost:
            raise TimeoutError("the append's outcome is unknown")


class Versioned(lg.Ledgered):
    """E4's run at version 2 where the carrier says so (``version``), with the item's stamp (``at``),
    each entry handed to ``pipe`` as its export line once written (C-B3.13). ``answers`` keeps each
    hand-over's outcome and ``unsent`` each line not known appended, as written, for a retry."""

    version, at, pipe = 1, {}, None

    def __init__(self):
        super().__init__()
        self.answers, self.unsent = [], []

    def stamp(self, e):
        return {"schema": 2, "envelope": Sequenced, **self.at} if self.version == 2 else {}

    def pipeline(self, i):
        out = super().pipeline(i)
        for z in out["entries"] if self.pipe is not None else ():
            self.answers.append(self.hand(lg.exported([z])[0]))
        return out

    def hand(self, line):
        """Hand one line to the pipeline: ``appended``, or ``cannot be determined`` where it cannot
        be reached, the append's outcome is unknown or it answers anything, never a crash and never
        a silent drop; the call's result is unchanged (what the action does then is C-B5's)."""
        try:
            said = self.pipe.append(line)
        except Exception:  # noqa: BLE001  the custodian's pipeline may fail in any way
            said = False
        if said is not None:  # any answer but a quiet append: not known appended
            self.unsent.append(line)
            return "cannot be determined"
        return "appended"

    def retry(self):
        """Resend each line not known appended, the same bytes: its id tells the pipeline a repeat."""
        lines, self.unsent = self.unsent, []
        return [self.hand(x) for x in lines]


class Stamped(lg.Logged):
    """E4's logging carrier stamping each item for version 2 (C-B3.18): its sequence index; its batch,
    counted by the blocks that carry a sequenced item, each request closing one under the null
    (C-P4.7); its place among them; and the block's time as both instants. The version is raised from
    the index ``raised`` on (C-B3.14)."""

    def __init__(self, game, sink, pipe=None, raised=0):
        super().__init__(game, sink)
        self.run.pipe, self.raised, self.batch, self.now, self.place = pipe, raised, -1, 0, 0

    def finalize_block(self, request):
        self.now, self.place = request.time.ToNanoseconds(), 0
        return super().finalize_block(request)

    def _finalize(self, kind, value):
        if kind in ("request", "receipt"):
            self.batch += self.place == 0
            at = {"sequence": self.seq, "batch": self.batch, "place": self.place}
            self.run.at, self.place = at | {"arrived": self.now, "source": self.now}, self.place + 1
        elif kind == "refusal":
            at = {k: value[k] for k in ("arrived", "source")}  # the source as sent (WP35-C7e)
            self.run.at = {k: v if type(v) is int else None for k, v in at.items()}
        self.run.version = 2 if self.seq >= self.raised else 1
        return super()._finalize(kind, value)


GAME = dataclasses.replace(lg.GAME, name="extended fishery, ledger at version 2", run=Versioned)


def on_node(steps=None, pipe=None, raised=0):
    """E4's ledger sequence through the node on :class:`Stamped`, beside ``spec/`` and the contract
    base: ``(rows, lines, status, app)``."""
    steps = lg.SEQUENCES["ledger"] if steps is None else steps
    plan = ap.actors.calls(GAME, steps, ap.CREDENTIAL)
    base, app = (
        ap.actors.on_base(GAME, steps, ap.CREDENTIAL),
        Stamped(GAME, [].append, pipe, raised),
    )
    with ap.compare.serving(app) as home:
        rows = ap.carrier.on_node(home.rpc, [t for _, t in plan])
    again = ap.carrier.without(lambda s: ap.actors.on_base(GAME, s, ap.CREDENTIAL), steps)
    lines, status = ap.carrier.report([label for label, _ in plan], base, rows, again)
    return rows, lines, status, app


def shown(z):
    e = z.env
    more = [f"{f}={getattr(e, f)}" for f in SEQUENCE] if e.schema == 2 else []
    return " ".join([f"v{e.schema}", lg.shown(z), *more])


def main():
    with covering():  # the entries of version 2 are built and checked inside it
        return run()


def run():
    pipe = Pipe(down={5}, lost={2})
    _, lines, status, app = on_node(pipe=pipe, raised=4)
    r = app.run
    print(
        "sequence ledger at version 2 from index 4, a pipeline down and lost once", *lines, sep="\n"
    )
    print(f"{len(r.ledger)} entries:", *(f"  {shown(z)}" for z in r.ledger), sep="\n")
    found = lg.checked(r.ledger)
    print("chains:", "; ".join(f"{c or 'no case'} {v}" for c, v in found.items()))
    print("the pipeline's answers:", *r.answers)
    print("held before the retry:", lg.check_export(list(pipe.held.values())))
    again = r.retry()
    print("the retry:", *again, f"held {len(pipe.held)} of {len(r.ledger)}")
    ok = all(v.ok for v in found.values()) and len(pipe.held) == len(r.ledger)
    return 0 if ok and not status and set(again) == {"appended"} else 1


if __name__ == "__main__":
    sys.exit(main())
