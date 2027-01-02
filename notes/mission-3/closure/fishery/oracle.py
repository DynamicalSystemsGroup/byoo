"""The oracle's execute job with its bound, through the node (WP36-E3a; D-2): C-B2's interface.

Phase 3 proof, not the base (R-18 as 02:21 reads it).

S10's pick (A): C-B2's interface in own code on the standard library, its checks by hand, and the
call's bound a deadline: the call runs in a daemon thread and the wait ends at the bound (S10's
recommendation, the cost bound). C8g's step limit bounds the base's calls into a game's own code and
leaves an oracle's call to C-B2.6's clock (its proposed C-B5.38), so the bound here is time. On the
node the proposer asks the oracle in ``PrepareProposal`` under the bound and records its rows, none at
the bound, or its fault in the block's clock item; ``FinalizeBlock`` and a replay read the record and
never ask (WP35-M5's option (c), ``mitigations/time.md`` section 4, in WP35-C5's ``C5App``, imported
and subclassed, not edited). Nothing here edits E1b's or E2's files:

- :func:`assemble`, C-B2.3 and C-B2.6 at assembly: the oracle behind its bound, or a :class:`Refused`
  finding naming the oracle and the metrics;
- :class:`Bounded`, the wait ended at the bound as TimeoutError, which ``spec/`` reads as cannot be
  determined; a late answer is kept in ``late``, held for no one;
- :func:`checked`, C-B2.1 and C-B2.4 on each call's output;
- :data:`PROJECT`, the execute ``project``: one to four stock levels, each a state of the batch, asked
  of :func:`project`, a plain callable standing for the outside engine; :data:`GAME` and :func:`played`.

``spec/`` takes an execute's answer in the resolution that asks and holds no answer as a signal (C-B2's
Interface names the departure; C-B5.34, C-B5.36, C-B5.37), so the job here is taken and answered in
one resolution, and the estimate's measures stay ``spec/``'s, one mapping each (S10's finding 2).
"""

import dataclasses
import functools
import inspect
import itertools
import math
import queue
import reprlib
import sys
import threading
from collections import Counter, deque
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import applied as ap
import c5
import declaration as d
from functional import base as ex
from functional.evaluate import Evaluator
from game_app import Game
from logical import components, oracles
from logical.components import BASE

CUSTODIAN, DECLARED, LATE = 1.0, 0.3, 0.6
"""The custodian's bound on a job, provisioned with the rig; the game's shorter one; when level 96's
answer comes, after the game's bound and within the custodian's (seconds)."""
METRICS = tuple(m.name for m in d.extended().metric.metrics)
K = len(METRICS)
BATCH = ({"stock": 30.0}, {"stock": 12.0})
"""A batch the signature is bound to at assembly, never given to the oracle (his ruling of 19:30)."""


class Refused(ValueError):
    """A conformance finding at assembly: its kind, naming the oracle and the metrics, never an output."""

    def __init__(self, kind, oracle):
        self.kind, self.oracle = kind, oracle
        super().__init__(f"{kind}: the oracle {oracle!r} for the metrics {', '.join(METRICS)}")


RELEASE = queue.SimpleQueue()
"""Each returned call's copy of its batch and raw answer or fault, emptied in the releaser's thread, so no
engine object is released on the proposer's thread or MainThread. The releaser is a daemon: entries still
queued at the rig's exit are dropped with the process, their finalizers not run. Not covered: an engine
object in a reference cycle is freed by Python's cyclic collector, in whichever thread runs it, the
proposer's included; and a finalizer that never returns stalls the releaser, the queue then growing for
the rig's life."""


def _release(entries=RELEASE):
    while True:  # the queue held in this daemon thread's frame, never released at exit
        entries.get().clear()


threading.Thread(target=_release, name="releaser", daemon=True).start()


class Failed(RuntimeError):
    """An engine's fault as byoo records it: its type's plain name only, built within the bound."""


class Bounded:
    """An oracle behind its bound: its call and the reading of its output (:func:`checked`) run in a daemon
    thread, the wait ending at the bound as TimeoutError (C-B2.5, C-B2.6); after it, only values byoo built
    cross. A returned call's copy of its batch and raw answer or fault go to :data:`RELEASE`, so none is read
    or released past the bound; a late answer goes to ``late``, held for no one; a stuck call's thread runs
    on (S10's caveats)."""

    def __init__(self, oracle, bound):
        self.oracle, self.bound, self.late, self.asked = oracle, bound, [], Counter()

    def __call__(self, batch):
        self.asked[len(batch)] += 1
        got, lock, ready, waiting = [], threading.Lock(), threading.Event(), [True]

        def call():
            given = tuple(map(dict, batch))  # the engine's own copy, never read
            try:
                out = checked(len(given), raw := self.oracle(given))
            except ex.CANNOT_SAY as cannot:
                raw, out = cannot, None
            except BaseException as failed:  # noqa: BLE001  the oracle's fault, or one in reading its output
                raw, out = failed, Failed(named(failed))
            with lock:
                (got if waiting[0] else self.late).append(out)
                ready.set()
            entry = [given, raw]
            del given, raw  # the releaser's thread drops the last reference
            RELEASE.put(entry)

        threading.Thread(target=call, name="oracle call", daemon=True).start()
        ready.wait(self.bound)
        with lock:
            waiting[0] = False
            if not got:
                raise TimeoutError(f"no answer within the bound of {self.bound:g} s")
        if got[0] is None or type(got[0]) is Failed:
            raise got[0] or TimeoutError("the oracle could not say")
        return got[0]


def measure(x):
    """A plain int or float, read once as a float, if finite and non-negative; else None. Only those two types
    are read, so no engine code runs in the reading (C-B2.6); the base and the block share this reader."""
    try:
        f = float(x) if type(x) is int or type(x) is float else math.nan
    except OverflowError:  # an int too long for a float
        return None
    return f if math.isfinite(f) and f >= 0 else None


def real(x):
    return measure(x) is not None


def named(x):
    """The name of ``x``'s type, past any metaclass, as plain text of at most 80 characters."""
    return str.__str__(type.__dict__["__name__"].__get__(type(x)))[:80]


def shown(x):
    """``x`` as a refusal shows it, at most 80 characters; its type's name where it cannot be shown."""
    try:
        return str.__str__(reprlib.repr(x))[:80]
    except Exception:  # noqa: BLE001  a form that cannot be shown: its type's name
        return f"a {named(x)}"


def _items(xs, n):
    """At most ``n + 1`` of a plain list's or tuple's items, read once; none for any other type."""
    return tuple(itertools.islice(xs, n + 1)) if type(xs) is list or type(xs) is tuple else ()


def _row(r, k):
    if len(r := _items(r, k)) != k:
        return ex.Malformed(f"a row not of {k} measures")
    xs = tuple(map(measure, r))
    return ex.Malformed("a measure not finite or negative") if None in xs else xs


def checked(n, rows, k=K):
    """C-B2.1 and C-B2.4 on one call's output: a row per state, each of ``k`` finite, non-negative
    measures, each read once as a float, else that row is malformed measure output; output not of
    ``n`` rows, read at most one row past the batch, makes every row so."""
    if len(rows := _items(rows, n)) != n:
        return (ex.Malformed("the output is not one row per state"),) * n
    return tuple(_row(r, k) for r in rows)


def assemble(oracle, batch=BATCH, custodian=CUSTODIAN, declared=None, version=d.VECTOR_VERSION):
    """C-B2.3 and C-B2.6 at assembly: ``oracle`` behind the game's bound, or the custodian's where the
    game declares none; a :class:`Refused` finding for a bound longer than the custodian's, no call, a
    signature that does not take a batch, or reported names or version that differ; the oracle is
    not called (his ruling of 19:30, oracle sweep #4)."""
    try:
        name = str.__str__(str(oracle.__name__))[:80]
    except Exception:  # noqa: BLE001  no name, or one that cannot be read: its type's
        name = named(oracle)
    bound = custodian if declared is None else measure(declared)
    if declared is not None and not (bound and bound <= custodian):
        form = f"{bound:g}" if bound is not None else shown(declared)
        raise Refused(f"a bound of {form} s, not within the custodian's {custodian:g} s", name)
    if not callable(oracle):
        raise Refused("no call", name)
    try:
        inspect.signature(oracle).bind(batch)
    except TypeError:
        raise Refused("a signature that does not take a batch", name) from None
    except Exception:  # noqa: BLE001, S110  no signature to read: C-B2.4 checks each call
        pass
    reports = (
        ("names", lambda x: tuple(x) == METRICS, "reported names that differ"),
        ("version", lambda x: x == version, "a reported version that differs"),
    )
    for field, same, kind in reports:
        try:
            differ = (said := getattr(oracle, field, None)) is not None and not same(said)
        except Exception:  # noqa: BLE001  a report that cannot be read differs
            differ = True
        if differ:
            raise Refused(f"{kind} from the declaration", name)
    return Bounded(oracle, bound)


SEEN = deque(maxlen=64)
"""The last 64 batches the engine was given: a recording stub (C-B2.7), bounded so the rig's memory stays
flat."""
PLANTED = {91: (math.nan, 0.0), 92: (-1.0, 0.0), 93: (0.0, 0.0, 0.0), 94: (0.0,)}


def project(batch):
    """The outside engine, a plain callable (C-B2.2): for each stock level, the season's projected
    overcatch and depletion. Planted levels give each other answer: 91 not finite, 92 negative, 93 a
    measure too many, 94 one too few, 95 a fault, 96 its answer after the game's bound, 97 none, 98 a
    row short."""
    SEEN.append(batch)
    levels = [s["stock"] for s in batch]
    if 95 in levels:
        raise RuntimeError("the engine failed")
    if 96 in levels or 97 in levels:
        threading.Event().wait(LATE if 97 not in levels else None)
    rows = [PLANTED.get(s, (max(0.0, 10 - s / 5), max(0.0, d.FLOOR - s))) for s in levels]
    return rows[:-1] if 98 in levels else rows


@functools.cache
def face():
    """The rig's oracle: :func:`project` assembled behind the game's bound."""
    return assemble(project, declared=DECLARED)


def levels(p):
    """``project``'s check: one to four stock levels as text, each finite and non-negative."""
    try:
        xs = [float(x) for x in p["levels"].split()] if set(p) == {"levels"} else []
    except (AttributeError, TypeError, ValueError):
        return False
    return 1 <= len(xs) <= 4 and all(map(real, xs))


def states(params):
    return tuple({"stock": float(x)} for x in params["levels"].split())


def scope(decl, ctx):
    """scope: each stock level a state of the batch, one item each."""
    items = (oracles.Item(None, ctx.move.case, s) for s in states(ctx.move.params))
    return oracles.Scoped(ctx.move.action, tuple(items), {})


def typed(decl, raw):
    """interpret: each state's row; ``spec/``'s ruling where the job cannot be determined or failed;
    malformed measure output for a row that fails C-B2.4's checks."""

    def one(it, out):
        if isinstance(out, ex.Malformed) and not it.refusal:
            kinds = [("malformed measure output", raw.action)]
            return oracles.Answer(None, it.case, None, ex.refused(kinds))
        return oracles.Answer(None, it.case, None if it.refusal else out, it.refusal)

    answers = (one(it, out) for it, out in zip(raw.scoped.items, raw.output, strict=True))
    return oracles.ProcessedResult(raw.action, tuple(answers))


PROJECT = oracles.execute(
    "project",
    at=("open",),
    params=frozenset({"levels"}),
    scope=scope,
    interpret=typed,
    valid=levels,
)


def declared(decl):
    """E1a's declaration with ``project``, granted to the assessor at the open stage."""
    grants = decl.roles.grants | {("assessor", "project", "open")}
    roles = dataclasses.replace(decl.roles, grants=grants)
    return dataclasses.replace(decl, actions=(*decl.actions, PROJECT), roles=roles)


def hooked(bounded):
    """The in-process process hook: the batch asked and its output read, both behind the bound."""
    return lambda s: bounded(tuple(it.now for it in s.items))


def run(process=None):
    """E1b's run on the declaration with ``project``, its process hook ``process`` (the rig's oracle
    in process if none) in the oracle calls' bind."""
    r = ap.Run(shaped=declared)
    b = r.ev.binding
    calls = components.oracle_calls(d.MEASURES, {"project": process or hooked(face())})
    calls = ap.readable(r.decl, calls)
    r.ev = Evaluator(dataclasses.replace(b, binds={**b.binds, "oracle calls": calls}), **BASE)
    return r


def reading(v):
    """A projection's rows, or each state's ruling; else E1b's reading."""
    done = getattr(v["reply.result"], "processed", None)
    if v["request.draft"].action != "project" or done is None:
        return ap.reading(v)
    shown = (
        a.ruling.kinds[0] if a.ruling else ",".join(f"{x:g}" for x in a.value) for a in done.answers
    )
    return "; ".join(shown)


GAME = Game("extended fishery", "bay", run, reading)


class OracleApp(c5.C5App):
    """WP35-C5's application on the clock item, an execute's batch built from its parameters: the
    proposer asks the oracle behind its bound and records its rows, none at the bound, or its fault's
    type, never more than the batch's shape; each resolution reads the record and checks it (C-B2.4)."""

    def _ask(self, value):
        p = value.get("params")
        if not (isinstance(p, dict) and levels(p)):  # intake refuses it; nothing to ask
            return None
        try:
            rows = self.oracle(states(p))  # read as the base's hook reads it, behind the bound
        except ex.CANNOT_SAY:
            return None
        except Failed as failed:  # the oracle's fault: its type's plain name, a code failure
            return {"raised": failed.args[0]}
        return [list(r) if type(r) is tuple else "no row" for r in rows]

    def _hook(self, scoped):
        answer = self.answers[self.current]
        if answer is None:
            raise TimeoutError("the job reached its bound")
        if isinstance(answer, dict) and answer.keys() == {"raised"}:
            raise Failed(answer["raised"])
        return checked(len(scoped.items), answer)


def _p(given, who="tok-scientist"):
    return ("project", {"params": {"levels": given}, "as": who})


STEPS = [
    ("open_season", {"as": "tok-warden"}),
    *map(_p, ("30", "30 12", "30 12 7", "91 92 93 94", "30 98", "95", "96", "97")),
    ("harvest", {"params": {"haul": 4.0}, "as": "tok-skipper-1"}),
]


def played(steps=STEPS):
    """``steps`` on the base and through the node on the clock item, then a replay by a fresh
    application that may not ask the oracle: ``(lines, status, base, rows)``."""
    groups, base = c5.calls(GAME, steps), c5.on_base(GAME, steps)

    def make(replay):
        return OracleApp(GAME, None, True, c5.Refuses() if replay else face())

    (rows, late), extra, same = c5.replayed(make, groups)
    lines, status = c5.report([label for g in groups for label, _ in g], base, rows, late)
    return [*lines, *extra], max(status, 0 if same else 1), base, rows


def main():
    lines, status, _, _ = played()
    print("sequence project, on the clock item: the execute's job behind the game's bound")
    print(*lines, sep="\n")
    print(f"  late answers held for no one: {len(face().late)}")
    return status


if __name__ == "__main__":
    sys.exit(main())
