"""N8's first part: the drain guard on each write, reading F1's register, through the node (WP37-F2b; D-4).

Phase 3 proof, not the base (R-18 as MISSION-3-decisions, Fri 01 Jan 2027, 02:21 reads it).

A2's T-1 pick (``../../synthesis.md``, section 5): the drain guard, a MUST in the rules on each write the
designer chooses, reading the observed kind ``regime``. By the PM's default of 10:04 (``WP37-decisions.md``)
that kind has one build, F1's register sensor (``../path_b.py``): the office's register outside every case.
Writing *draining* there is the custodian's posture for a release; every case reads it by observation, not
by a move. It extends E1b's extended fishery (``notes/mission-3/closure/fishery/``) and F2's bounded quota
(``quota.py``) by import, and edits neither they nor WP33's or WP35's harness. Two runs:

- **the drain**, every write guarded, with a listing as a query (F1's path): under *draining* each write is
  refused naming the guard, at every stage, and reads are returned; a register that cannot be read, or reads
  text it does not know, refuses as cannot be determined; back to *running*, a landing and the close are
  admitted;
- **a landing queued before the drain**, on the worker under (g) with F2's holding worker, the recovery move
  ``restock`` spared (the variant of the PM's default of 10:04; the synthesis, section 2): the drain refuses
  a new landing, admits the restock, and the queued landing is settled by the actuator adapter's late
  receipt (C-B1.14, C-B5.27), which no move composes.

The replay across the version boundaries, each event naming its version, is F2c's (``revision.py``; C-B3.3).
``python drain.py`` runs both and prints their lines.
"""

import dataclasses
import sys
import threading
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent)]

import path_b as pb
import quota as q

ap, d = q.ap, q.ap.d
READINGS = ("running", "reduced", "draining", "unrecorded")
"""The register's readings (the synthesis, section 5); any other is no known reading."""
SPARED = ("restock",)
"""The recovery move the designer leaves unguarded in the second run."""
LATE = ("mismatch", "stale")
"""The queued landing's late receipt and the move's state it gives: its check read the register's token,
which the office's write moved (as the restock moved the bay's stock), so the system of record answers
mismatch (C-B1.2, C-B5.14)."""


def not_draining(x):
    """The register does not read draining; cannot be determined where it cannot be read, or reads
    nothing it knows."""
    r = x.observation.get((x.case, pb.KIND))
    return r.value != "draining" if r is not None and r.value in READINGS else None


def drained(spared=()):
    """E1a's declaration with F2's ``set_quota``, and the drain guard on each write not ``spared``."""
    decl = q.with_quota(d.extended())
    more = ("MUST", "not_draining")
    acts = [
        dataclasses.replace(a, guards=(*a.guards, more))
        if a.kind == "write" and a.name not in spared
        else a
        for a in decl.actions
    ]
    guard = q.Condition("not_draining", not_draining, frozenset({pb.KIND}))
    return dataclasses.replace(
        decl,
        actions=tuple(acts),
        conditions=(*decl.conditions, guard),
        ledger=ap.LEDGER,
        events=ap.EVENTS,
    )


class Run(pb.Run):
    """F1's run on the office's world with the register sensor, on the drain's declaration."""

    def __init__(self, spared=()):
        self.spared = spared
        super().__init__()

    @property
    def decl(self):
        return self._decl

    @decl.setter
    def decl(self, value):  # F1's declaration becomes the drain's; C8's stand-in passes through
        f1 = isinstance(value, q.GameDeclaration)
        f1 = f1 and all(c.name != "not_draining" for c in value.conditions)
        self._decl = drained(self.spared) if f1 else value


def reading(v):
    """The register the call's case read, none where its checks read none."""
    seen = (v["observation.observation"] or {}).get((v["request.draft"].case, pb.KIND))
    return None if seen is None else seen.value


GAME = q.Game("extended fishery with a drain guard", "bay", Run, reading)
KEPT = dataclasses.replace(GAME, run=lambda: Run(SPARED))
WARDEN, SKIPPER_1, SKIPPER_2 = "tok-warden", pb.SKIPPER_1, pb.SKIPPER_2
DRAIN = [
    ("open_season", {}),
    ("open_season", {"case": "cove"}),
    pb.haul(SKIPPER_1, 2.0),
    pb.outside(pb.KIND, "draining"),
    pb.haul(SKIPPER_1, 2.0),
    ("restock", {"params": {"amount": 2.0}}),
    ("set_quota", {"params": {"quota": 8.0}}),
    ("close_season", {}),
    ("open_season", {"case": "shoal"}),
    ("survey", {"credential": pb.SCIENTIST, "case": "cove"}),
    ("list", {"credential": WARDEN}),
    pb.outside(pb.KIND, "lots"),
    pb.haul(SKIPPER_1, 2.0),
    pb.outside(pb.KIND, None),
    pb.haul(SKIPPER_1, 2.0),
    pb.outside(pb.KIND, "running"),
    pb.haul(SKIPPER_1, 2.0),
    ("close_season", {}),
]
"""The drain, every write guarded: the office writes its register on a survey's block, as in F1."""
H1 = (
    "harvest",
    {"credential": SKIPPER_1, "params": {"haul": 4.0}, "identity": "h1", "unreachable": True},
)
STEPS = [
    ("open_season", {}),
    H1,
    pb.outside(pb.KIND, "draining"),
    ("harvest", {"credential": SKIPPER_2, "params": {"haul": 3.0}}),
    ("restock", {"params": {"amount": 2.0}}),
    ("receipt", ("h1", LATE[0])),
    pb.outside(pb.KIND, "running"),
    ("harvest", {"credential": SKIPPER_2, "params": {"haul": 2.0}, "identity": "h3"}),
]
"""The queued landing, ``restock`` spared. The base's: h1's system of record unreachable in its call, and
its late receipt after the restock, as F2's base gives it (``quota.py``)."""
MOVED = [
    ("open_season", {}),
    H1,
    *(pb.outside(pb.KIND, r) for r in ("draining", "running")),
    ("open_season", {"case": "cove"}),
    ("receipt", ("h1", "mismatch")),
]
"""Only the register moves before cove's ``open_season`` releases h1."""
STILL = [("open_season", {}), H1, ("open_season", {"case": "cove"}), ("receipt", ("h1", "done"))]
"""The control: nothing moves before the release."""


def node_of(steps):
    """The node's sequence: no receipt or unreachable system of record, which the worker holds."""
    return [
        (n, {k: v for k, v in a.items() if k != "unreachable"}) for n, a in steps if n != "receipt"
    ]


def played():
    """The drain through the node beside ``spec/``, the listing an ``abci_query``: as ``path_b.played``."""
    calls, points = pb.queries.split(DRAIN)
    plan = ap.actors.calls(GAME, calls, WARDEN)
    base = ap.actors.on_base(GAME, calls, WARDEN)
    lists = pb.queries.on_base(GAME, calls, points, WARDEN)
    with pb.compare.serving(pb.queries.ListingApp(GAME)) as home:
        node, listings = pb.queries.on_node(home.rpc, plan, points)
    labels = [label for label, _ in plan]
    lines, status = pb.queries.report(GAME, labels, base, node, points, lists, listings)
    actions, cases = [n for n, _ in calls], [a.get("case", GAME.case) for _, a in calls]
    keys = ("labels", "actions", "cases", "base", "node", "lines", "status", "listings")
    got = (labels, actions, cases, base, node, lines, status, listings)
    return dict(zip(keys, got, strict=True))


def rows_of(listing):
    """Each row of a listing in full: the harness's line shows a warning in place of a refusal."""
    out = []
    for r in listing["rows"]:
        refused = [] if r[2] == "allowed" else r[2]
        pairs = [f"{k} {n}" for ks, ns in refused for k, n in zip(ks, ns, strict=True)]
        said = "refused " + ", ".join(pairs) if pairs else "allowed"
        out.append(f"  {r[0]:<12} {r[1] or '-':<5} {said}")
    return out


def proved(steps=STEPS):
    """The queued landing through the node with F2's holding worker, then a replay of the stored blocks:
    ``(base, rows, lines, same, (first, again), worker)``, as ``quota.proved``."""
    plan, source = [t for _, t in ap.actors.calls(KEPT, node_of(steps), WARDEN)], KEPT.run()
    made, workers = [], []

    def make():  # the replay's system of record fails any read
        made.append(q.c8.Worked(KEPT, q.c8.Unread() if made else source.world))
        return made[-1]

    def play(app, home):
        workers.append(w := q.Holding(KEPT, source, home.rpc))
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
    return ap.actors.on_base(KEPT, steps, WARDEN), rows, lines, same, tuple(made), workers[0]


def report(season, steps=STEPS):
    """The queued run's lines: each call beside the base, the late receipt, the replay."""
    base, rows, lines, _, (first, again), w = season
    labels = [label[:27] for label, _ in ap.actors.calls(KEPT, node_of(steps), WARDEN)]
    out = ["sequence queued, option (g), restock spared, the landing h1 held"]
    out += q.c8.lines_of(labels, base, rows, set())
    out += ["", f"{len(base)} calls, {len(q.compare_worker.differs(base, rows))} differ"]
    out += [f"  late receipt {k}: {s}, the move {m}, block {h}" for k, (s, m, h) in w.late.items()]
    return out + lines[1:] + [f"  sensor reads: first run {first.reads}, replay {again.reads}"]


def main():
    run = played()
    head = "sequence drain, every write guarded, spec/'s rules on both sides"
    print(head, *run["lines"], sep="\n")
    for k, (listing, _) in enumerate(run["listings"], 1):
        print(f"listing {k} through the node, each row in full", *rows_of(listing), sep="\n")
    season = proved()
    print("", *report(season), sep="\n")
    base, rows, _, same, _, w = season
    late = {k: (s, m) for k, (s, m, _) in w.late.items()} == {"h1": LATE}
    ok = not run["status"] and not q.compare_worker.differs(base, rows) and late and same
    print(f"exit status {int(not ok)}")
    return int(not ok)


if __name__ == "__main__":
    sys.exit(main())
