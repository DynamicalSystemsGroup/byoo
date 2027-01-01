"""N7, adapt inside the game: the warden changes a bounded quota while landings are queued (WP37-F2; D-4).

Phase 3 proof, not the base (R-18 as MISSION-3-decisions, Fri 01 Jan 2027, 02:21 reads it).

A2's pick at rung 0 (``../../a-trade.md``, N7; ``../../synthesis.md``, section 5), the machinery as built:
the quota is a fact of the world model, written by a granted ``set_quota`` within the open stage's write
scope, held within its bounds by a MUST guard on the posterior (C-P1.3, C-K1.3, C-K2.7, C-P2.5). The bounds
sit in the declaration, so only a revision moves them (N8). It extends E1b's extended fishery
(``notes/mission-3/closure/fishery/applied.py``) by import; neither it nor WP33's or WP35's harness is
edited. This module adds:

- **the declaration's change** (:func:`with_quota`), made to every declaration E1b's run builds (:class:`Run`);
- **the holding worker** (:class:`Holding`): WP35's worker under (g), whose system of record takes the
  queued landings only after the next write it is asked, the warden's. Each landing's conditional write
  carries the quota's token its check read, so the system of record answers mismatch (C-B1.2, C-B5.14);
- **the sequence**, on the node and on the base. ``spec/`` settles a write in its call, so its base is
  given the same history in its own terms: each landing's system of record unreachable in the call, and
  the mismatch receipts before the next call (C-B5.27).

``python quota.py`` runs the sequence through the node, then a replay of the stored blocks, and prints
its lines.
"""

import base64
import dataclasses
import json
import sys
import threading
from pathlib import Path

HERE = Path(__file__).resolve().parent
MISSION = HERE.parents[2]
sys.path[:0] = [
    str(MISSION / "closure" / "fishery"),
    str(MISSION / "research/reuse/roundtrip/coverage"),
]

import actors
import applied as ap  # registers the extended fishery, as E1b's loaders find it
import c8
import compare_worker
from game_app import Game
from logical.declarations import Action, Condition, GameDeclaration, Roles

BOUNDS = (5.0, 20.0)
"""The quota's bounds, set in the declaration: only a revision moves them (N8)."""
HELD = ("h1", "h2")
"""The landings the system of record takes after the warden's change."""
CREDENTIAL = ap.CREDENTIAL


def in_bounds(x):
    """The quota after the move lies within its bounds, read on the posterior."""
    lo, hi = BOUNDS
    return lo <= x.after("quota") <= hi


def with_quota(decl):
    """``decl`` with ``set_quota``: its action, its guard, ``quota`` in the open stage's scope, its grant."""
    number = lambda p: isinstance(v := p.get("quota"), int | float) and not isinstance(v, bool)
    action = Action(
        "set_quota",
        frozenset({"quota"}),
        ("open",),
        values=lambda p: {"quota": p["quota"]},
        valid=number,
        guards=(("MUST", "quota_in_bounds"),),
        rule=ap.d.SHOWN,
    )
    return dataclasses.replace(
        decl,
        actions=(*decl.actions, action),
        scope={**decl.scope, "open": frozenset({*decl.scope["open"], "quota"})},
        conditions=(
            *decl.conditions,
            Condition("quota_in_bounds", in_bounds, frozenset({"quota"}), posterior=True),
        ),
        roles=Roles(decl.roles.mu, decl.roles.grants | {("warden", "set_quota", "open")}),
    )


class Run(ap.Run):
    """E1b's run, each declaration it is given extended by :func:`with_quota`."""

    @property
    def decl(self):
        return self._decl

    @decl.setter
    def decl(self, value):  # C8's stand-in for an undeclared action passes through
        new = isinstance(value, GameDeclaration) and value.action("set_quota") is None
        self._decl = with_quota(value) if new else value


def reading(v):
    """The quota the call's case read, none where its checks read none."""
    act = v["request.draft"]
    seen = (v["observation.observation"] or {}).get((act.case, "quota"))
    return None if seen is None else seen.value


GAME = Game("extended fishery with a bounded quota", "bay", Run, reading)
APPLIED = dataclasses.replace(GAME, run=lambda: Run((ap.d.RULES, ap.d.ENTRIES)))
STEPS = [
    ("open_season", {}),
    *(
        ("harvest", {"credential": c, "params": {"haul": h}, "identity": k, "unreachable": True})
        for c, h, k in (("tok-skipper-1", 4.0, "h1"), ("tok-skipper-2", 3.0, "h2"))
    ),
    ("set_quota", {"params": {"quota": 40.0}}),
    ("set_quota", {"credential": "tok-skipper-1", "params": {"quota": 12.0}}),
    ("set_quota", {"params": {"quota": 8.0}}),
    *(("receipt", (k, "mismatch")) for k in HELD),
    ("harvest", {"credential": "tok-skipper-1", "params": {"haul": 2.0}, "identity": "h3"}),
]
"""The base's sequence. The node's (``NODE``) has no signal of the emulated world: its worker holds."""
NODE = [
    (name, {k: v for k, v in args.items() if k != "unreachable"})
    for name, args in STEPS
    if name != "receipt"
]


class Holding(c8.GameWorker):
    """C8's worker, whose system of record takes the ``HELD`` landings after the next write it is
    asked: each held landing is left queued with no receipt yet (C-B5.16), then acted on, its receipt
    broadcast (``late``: each key's receipt, the move's state it gives, and its block)."""

    def __init__(self, game, source, port):
        super().__init__(game, source, port)
        self.waiting, self.late = [], {}

    def act(self, fields):
        if json.loads(fields["asked"])["identity"] in HELD:
            self.waiting.append(fields)
            return None
        says = super().act(fields)
        for held in self.waiting:
            if late := super().act(held):  # as the worker's run, a receipt only for an answer
                got = self.broadcast(
                    json.dumps({"receipt": {"key": held["key"], "says": late}}).encode()
                )
                moved = json.loads(base64.b64decode(got["tx_result"]["data"]))["move"]
                self.late[held["key"]] = (late, moved, int(got["height"]))
        self.waiting = []
        return says


def proved():
    """The sequence through the node with the holding worker, then a replay of the stored blocks:
    ``(base, rows, lines, same, (first, again), worker)``, as E1b's ``proved`` with the worker."""
    plan, source = [t for _, t in actors.calls(APPLIED, NODE, CREDENTIAL)], APPLIED.run()
    made, workers = [], []

    def make():  # the replay's system of record fails any read
        made.append(c8.Worked(APPLIED, c8.Unread() if made else source.world))
        return made[-1]

    def play(app, home):
        workers.append(w := Holding(APPLIED, source, home.rpc))
        thread = threading.Thread(target=w.run, name="actuator-worker", daemon=True)
        thread.start()
        try:
            if not w.ready.wait(30) or w.errors:
                raise RuntimeError(f"the worker did not subscribe: {w.errors}")
            return c8.on_node(w, home.rpc, plan)
        finally:
            w.stopping.set()
            thread.join(10)

    rows, lines, same = c8.rg.c6.replayed(make, play)
    return actors.on_base(GAME, STEPS, CREDENTIAL), rows, lines, same, tuple(made), workers[0]


def report(season):
    """The run's lines: each call beside the base, the late receipts, the quota's record, the replay."""
    base, rows, lines, _, (first, again), w = season
    labels = [label[:27] for label, _ in actors.calls(APPLIED, NODE, CREDENTIAL)]
    out = ["sequence quota, option (g), the application's rule check, the landings held"]
    out += c8.lines_of(labels, base, rows, set())
    out += ["", f"{len(base)} calls, {len(compare_worker.differs(base, rows))} differ"]
    out += [f"  late receipt {k}: {s}, the move {m}, block {h}" for k, (s, m, h) in w.late.items()]
    value, token = w.world.record(("bay", "quota"))
    out += [f"  the bay's quota in the system of record: {value:g}, token {token}"]
    out += lines[1:]
    odd = [k for k, (a, b) in enumerate(zip(first.log, again.log, strict=True)) if a != b]
    out += [f"  the result at each of {len(first.log)} resolution indices: {len(odd)} differ"]
    return out + [f"  sensor reads: first run {first.reads}, replay {again.reads}"]


def main():
    season = proved()
    print(*report(season), sep="\n")
    base, rows, _, same, (first, again), w = season
    stale = {k: m for k, (_, m, _) in w.late.items()} == dict.fromkeys(HELD, "stale")
    exact = same and first.log == again.log
    return 0 if not compare_worker.differs(base, rows) and stale and exact else 1


if __name__ == "__main__":
    sys.exit(main())
