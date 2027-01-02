"""F1's rows that waited on WP36-E4, through the node on E4's ledger (WP37-F1c; D-4): N1, N6, N10.

Phase 3 proof, not the base (R-18 as 02:21 reads it; the scope's R-6). It builds on F1's register and
office world (``path_b.py``), E4's ledger (``notes/mission-3/closure/fishery/ledger.py``) and F2's
holding worker (``f2/quota.py``), with WP33's and WP35's harness, all imported and none edited:

- **N1**: each assessment recorded by the ledger slot's own rule (C-K5, C-P4.2) and read out of the
  export by :func:`assessed`, a reader with ``json`` alone, against the acceptable ranges;
- **N6's chain part**: a harvest queued under *running* settled by its late receipt after the office
  writes *draining*, before the warden's closing write, and the closed chain checked against the
  anchor its holder took;
- **N10's in-game part**: the log's sink down, the custodian's monitor writing *unrecorded* in the
  register as a scripted outside change, and F1's MUST ``running`` refusing ``harvest`` under it.

The rules are ``spec/``'s on both sides, as F1's. ``python path_b_ledger.py`` plays the three runs
through the node beside ``spec/`` and prints them.
"""

import dataclasses
import json
import math
import sys
import threading
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE / "f2"), str(HERE.parents[1] / "closure" / "fishery")]

import ledger as lg
import path_b as pb
import quota as q
from path_b import KIND, SCIENTIST, SKIPPER_1, SKIPPER_2, haul, outside

ap, d = lg.ap, lg.ap.d
RANGES = tuple((m.name, m.eps) for m in d.extended().metric.metrics)
"""The acceptable ranges as governance sets them, given to the reader as plain pairs (C-P3.3)."""


class Run(pb.Run):
    """F1's run with E4's ledger: its slot, the census reporting the stock and its pipeline, which
    gives a kind the game declares, raised by an actuation, the provenance actuated (E4-G1)."""

    pipeline, stamp = lg.Ledgered.pipeline, lg.Ledgered.stamp  # the pipeline and its hook (E4b)

    def __init__(self):
        decl = dataclasses.replace(pb.declared(), ledger=lg.SLOT[0], events=lg.SLOT[1])
        self.decl, self.ledger, self.heads = decl, [], {}
        self.world = pb.Office({**d.RECORDS, pb.REGISTER: "running"}, dynamics=ap.regrowth)
        told = lg.REPORTS
        sensors = [
            pb.Sensor(n, self.world, r, procedure=p, reports=told.get(n))
            for n, (r, p) in d.GAUGES.items()
        ]
        b = pb.emulated_bind(
            self.decl,
            [*sensors, pb.register_sensor(self.world)],
            pb.Actuator(self.decl, self.world, alias=d.ALIAS),
            pb.components.Custodian(ap.AUTHORITY.identify, self.pipeline),
            oracle_calls=pb.components.oracle_calls(d.MEASURES),
        )
        self.ev = pb.Evaluator(b, **pb.BASE)
        self.x = {"world": {}, "held": pb.ex.HeldState(dict.fromkeys(d.CASES))}


def reading(v):
    """F1's reading; on an assessment, E1b's: each metric, and whether it lies out of range."""
    return (ap.reading if v["request.draft"].action == ap.A_Y else pb.reading)(v)


GAME = ap.Game("extended fishery, path B on E4's ledger", "bay", Run, reading)
ASSESS = (ap.A_Y, {"credential": SCIENTIST, "case": None})
SEQUENCES = {
    "assessments": [
        ("open_season", {}),
        ASSESS,
        haul(SKIPPER_1, 4.0),
        outside("stock", 12.0),
        ASSESS,
        ("restock", {"params": {"amount": 5.0}}),
        ASSESS,
    ],
    "unrecorded": [
        ("open_season", {}),
        haul(SKIPPER_1, 2.0),
        haul(SKIPPER_1, 2.0),
        outside(KIND, "unrecorded"),
        haul(SKIPPER_1, 2.0),
        ("restock", {"params": {"amount": 2.0}}),
        outside(KIND, "running"),
        haul(SKIPPER_1, 2.0),
    ],
}
OUTAGE = {"assessments": (), "unrecorded": range(2, 6)}
"""The calls whose line the sink fails to take: the sink down from call 2, the monitor writing
*unrecorded* at call 3 and *running* at call 6, scripted, not driven by the sink; back at call 6."""


class Sink:
    """The log's sink, down for the calls in ``down``: a hand-over then raises."""

    def __init__(self, down=()):
        self.down, self.lines, self.calls = set(down), [], 0

    def __call__(self, line):
        self.calls += 1
        if self.calls - 1 in self.down:
            raise OSError("the log's sink is down")
        self.lines.append(line)


def logged(name):
    """A sequence through the node on E4's logging carrier, beside ``spec/``: a dict of the labels, the
    base, the node's rows, the lines, the status, the ledger, each hand-over's outcome and the lines."""
    steps, sink = SEQUENCES[name], Sink(OUTAGE[name])
    plan, app = ap.actors.calls(GAME, steps, ap.CREDENTIAL), lg.Logged(GAME, sink)
    base = ap.actors.on_base(GAME, steps, ap.CREDENTIAL)
    with ap.compare.serving(app) as home:
        node = ap.carrier.on_node(home.rpc, [t for _, t in plan])
    again = ap.carrier.without(lambda s: ap.actors.on_base(GAME, s, ap.CREDENTIAL), steps)
    labels = [label for label, _ in plan]
    lines, status = ap.carrier.report(labels, base, node, again)
    keys = ("labels", "base", "node", "lines", "status", "ledger", "said", "sunk")
    got = (labels, base, node, lines, status, app.run.ledger, app.said, sink.lines)
    return dict(zip(keys, got, strict=True))


def plain(x):
    """A value of S5's byte form as plain JSON: a sequence a list, a map or a dataclass a dict."""
    if isinstance(x, list) and x and x[0] in ("seq", "set"):
        return [plain(v) for v in x[1]]
    if isinstance(x, list) and x and x[0] in ("map", "dc"):
        return {k: plain(v) for k, v in x[-1]}
    return x


def assessed(lines, ranges, version=d.VECTOR_VERSION):
    """The test-side reader of the recorded assessments, with ``json`` alone past the export's check:
    each assessment's index, its metrics by name and the names out of their acceptable range. An
    export whose check fails is not read: the failing chains are returned, by position alone. An
    assessment that is not one finite number per range, of the metric vector ``version``, each index
    after the last, is refused at its line, ``("assessment",)``, never read out (09:55)."""
    failed = {c: v for c, v in lg.check_export(lines).items() if not v.ok}
    if failed:
        return failed
    out, names = [], [n for n, _ in ranges]
    for j, r in enumerate(map(json.loads, lines)):
        if r.get("kind") != "measurement":
            continue
        try:
            covered, payload = plain(json.loads(r["text"]))
            head, ys = dict(covered), payload["y"][0]
            n, fine = head["n"], head["versions"]["metric vector"] == version
            fine = fine and len(ys) == len(names) and type(n) is int and (not out or n > out[-1][0])
            fine = fine and all(type(y) in (int, float) and math.isfinite(y) for y in ys)
        except (ValueError, TypeError, KeyError, IndexError, AttributeError, OverflowError):
            fine = False
        if not fine:
            return {("assessment",): lg.ex.Chain(False, j)}
        values = dict(zip(names, ys, strict=True))
        out.append((n, values, [m for m, e in ranges if values[m] > e]))
    return out


H1 = (
    "harvest",
    {"credential": SKIPPER_1, "params": {"haul": 4.0}, "identity": "h1", "unreachable": True},
)
CLOSING = [
    ("open_season", {}),
    H1,
    outside(KIND, "draining"),
    haul(SKIPPER_2, 3.0),
    ("restock", {"params": {"amount": 2.0}}),
    ("receipt", ("h1", "mismatch")),
    ("close_season", {}),
]
"""N6's chain part, the base's: h1's system of record unreachable in its call and its late receipt after
the restock, as F2's base gives it. On the node F2's holding worker holds h1 until the restock acts."""
NODE = [
    (n, {k: v for k, v in a.items() if k != "unreachable"}) for n, a in CLOSING if n != "receipt"
]


def closed():
    """N6's chain part through the node with F2's holding worker, then a replay of the stored blocks:
    ``(base, rows, lines, same, (first, again), worker)``, as ``quota.proved``."""
    plan, source = [t for _, t in ap.actors.calls(GAME, NODE, ap.CREDENTIAL)], GAME.run()
    made, workers = [], []

    def make():  # the replay's system of record fails any read
        made.append(q.c8.Worked(GAME, q.c8.Unread() if made else source.world))
        return made[-1]

    def play(app, home):
        workers.append(w := q.Holding(GAME, source, home.rpc))
        thread = threading.Thread(target=w.run, name="actuator-worker", daemon=True)
        thread.start()
        try:
            if not w.ready.wait(30) or w.errors:
                raise RuntimeError(f"the worker did not subscribe: {w.errors}")
            return q.c8.on_node(w, home.rpc, plan)
        finally:
            w.stopping.set()
            thread.join(10)

    rows, lines, same = q.c8.rg.c6.replayed(make, play)
    base = ap.actors.on_base(GAME, CLOSING, ap.CREDENTIAL)
    return base, rows, lines, same, tuple(made), workers[0]


def shown(z):
    """E4's line for an entry, with the stock a stock entry holds."""
    return f"  {lg.shown(z)}" + (f" stock {z.payload['stock']:g}" if "stock" in z.payload else "")


def main():
    status = 0
    for name, said in (("assessments", "N1"), ("unrecorded", "N10, the sink down at 2 to 5")):
        run = logged(name)
        print(f"sequence {name} ({said}), spec/'s rules, E4's carrier", *run["lines"], sep="\n")
        print("  log outcomes:", " ".join("e" if s == "emitted" else "?" for s in run["said"]))
        print(*map(shown, run["ledger"]), sep="\n")
        for n, values, out in assessed(lg.exported(run["ledger"]), RANGES):
            shown_ = " ".join(f"{k}={v:g}" for k, v in values.items())
            print(f"  the reader: assessment n {n}: {shown_}; out of range: {out or '-'}")
        print()
        status |= run["status"] or not all(v.ok for v in lg.checked(run["ledger"]).values())
    base, rows, lines, same, (first, again), w = closed()
    labels = [label[:27] for label, _ in ap.actors.calls(GAME, NODE, ap.CREDENTIAL)]
    print("sequence closing (N6's chain part), option (g), the landing h1 held")
    print(*q.c8.lines_of(labels, base, rows, set()), sep="\n")
    differ = q.compare_worker.differs(base, rows)
    print(f"\n{len(base)} calls, {len(differ)} differ")
    print(*(f"  late receipt {k}: {s}, the move {m}, block {h}" for k, (s, m, h) in w.late.items()))
    print(*map(shown, first.run.ledger), sep="\n")
    export, bay = lg.exported(first.run.ledger), lg.chains(first.run.ledger)["bay"]
    anchor = {"bay": bay[-1].env.hash}
    dropped = [x for x in export if anchor["bay"] not in x]
    print(f"  the holder's anchor {anchor['bay'][:6]}:", lg.check_export(export, anchor)["bay"])
    print("  the closing entry dropped, no anchor:", lg.check_export(dropped)["bay"])
    print("  the closing entry dropped, the anchor:", lg.check_export(dropped, anchor)["bay"])
    print(*lines[1:], sep="\n")
    same = same and lg.exported(again.run.ledger) == export
    print(f"  the replay's export the same: {same}")
    status |= bool(differ) or not same or w.late["h1"][:2] != ("mismatch", "stale")
    print(f"exit status {int(status)}")
    return int(status)


if __name__ == "__main__":
    sys.exit(main())
