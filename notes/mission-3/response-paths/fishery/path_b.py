"""Path B's picks on the extended fishery through the node (WP37-F1; D-4): the register and the band.

Phase 3 proof, not the base (R-18 as 02:21 reads it; the scope's R-6).

E1a's declaration and E1b's application (``notes/mission-3/closure/fishery/``) run on the harness of
WP33 and WP35, all imported and none edited. This module adds what ``synthesis.md`` section 5 gives F1
and no later E unit blocks:

- **the register sensor** (N5): the fisheries office keeps a register, outside the game, reading
  *running* or *reduced*; a sensor hookup under C-B1 gives it to every case as the observed kind
  ``regime``, and ``harvest`` holds the MUST guard ``running`` on it (C-K2.3, C-P2.5);
- **the declared band** (N2, rung 0): the SHOULD guard ``above_band`` on ``harvest``, the stock after
  the haul at or above ``BAND``, read on the posterior, which warns and never blocks (C-P2.5).

The rules are ``spec/``'s, one inform-only rule per action, on both sides. E1b's rules refuse both
picks by their own design, on WP36-E2's estimate (on ``spec/``'s, G1 refuses the restocks and admits
the band's hauls with their warning): ``recovery`` refuses a restock that leaves ``depletion``
unchanged, and ``stock_guard`` a haul that raises it. F1b, on E1b's rules with E2, restocks a
depleted case (stock below 19) and sets the band's edge above the floor (say 25), so that a band
lies between the warning and ``stock_guard``'s refusal. ``python path_b.py`` plays both sequences
through the node beside ``spec/`` and prints them.
"""

import dataclasses
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1] / "closure" / "fishery")]

import applied as ap
import compare
import queries
from functional import base as ex
from functional.evaluate import Evaluator
from logical import components
from logical.components import BASE
from logical.declarations import Condition
from support.harness import emulated_bind
from support.world import Actuator, EmulatedWorld, Sensor

d = ap.d
KIND, BAND = "regime", d.FLOOR
"""The register's observed kind, and the band's inner edge: the floor below which ``depletion``
counts, inside its acceptable range (5.0), so the band warns before the metric leaves it."""
REGISTER = ("fisheries-office", KIND)
"""The office's register: one record, outside every case."""


class Office(EmulatedWorld):
    """The emulated world with the office's register beside the cases: every case's ``regime`` is the
    one register, and an outside change to any case's ``regime`` is the office writing it."""

    def __init__(self, state, **kw):
        self.register = (None, 0)
        super().__init__(state, **kw)

    def record(self, key):
        """A case's record; for ``regime`` the register, none while it holds none (unreadable)."""
        if key[1] != KIND:
            return super().record(key)
        return None if self.register[0] is None else self.register

    def put(self, key, value):
        if key[1] != KIND:
            return super().put(key, value)
        self.register = (value, self.register[1] + 1)
        return None


def running(x):
    """The register reads running; cannot be determined where it cannot be read."""
    r = x.observation.get((x.case, KIND))
    return None if r is None or r.value is None else r.value == "running"


def above_band(x):
    """The stock after the move stays at or above the band's inner edge."""
    return x.after("stock") >= BAND


def declared():
    """E1a's declaration with the regime's guard and the band's on ``harvest``."""
    decl, more = d.extended(), (("MUST", "running"), ("SHOULD", "above_band"))
    acts = [
        dataclasses.replace(a, guards=(*a.guards, *more)) if a.name == "harvest" else a
        for a in decl.actions
    ]
    conditions = (
        *decl.conditions,
        Condition("running", running, frozenset({KIND})),
        Condition("above_band", above_band, d.f.K_PHI["stock_sighted"], posterior=True),
    )
    return dataclasses.replace(
        decl, actions=tuple(acts), conditions=conditions, ledger=ap.LEDGER, events=ap.EVENTS
    )


def register_sensor(world):
    """The register sensor, the one build of ``regime``: a hookup under C-B1 over the office's register."""
    return Sensor("register", world, {KIND: KIND}, procedure="office register")


class Run(ap.Run):
    """E1b's run on the office's world, with the register sensor bound beside the four gauges."""

    def __init__(self):
        self.decl, self.ledger, self.heads = declared(), [], {}
        self.world = Office({**d.RECORDS, REGISTER: "running"}, dynamics=ap.regrowth)
        sensors = [Sensor(n, self.world, r, procedure=p) for n, (r, p) in d.GAUGES.items()]
        sensors.append(register_sensor(self.world))
        b = emulated_bind(
            self.decl,
            sensors,
            Actuator(self.decl, self.world, alias=d.ALIAS),
            components.Custodian(ap.AUTHORITY.identify, self.pipeline),
            oracle_calls=components.oracle_calls(d.MEASURES),
        )
        self.ev = Evaluator(b, **BASE)
        self.x = {"world": {}, "held": ex.HeldState(dict.fromkeys(d.CASES))}


def reading(v):
    """The regime and the stock the call's case read, and each warning's name."""
    act, decision = v["request.draft"], v["reply.result"].decision
    seen = v["observation.observation"] or {}
    shown = [f"{r.value}" for r in [seen.get((act.case, KIND))] if r is not None]
    shown += [number(r.value) for r in [seen.get((act.case, "stock"))] if r is not None]
    warned = [n for _, n in getattr(decision, "warnings", ())]
    return " ".join([*shown, *(["warn", *warned] if warned else [])]) or None


def number(x):
    """``:g`` for a number, else the text: a stock set to anything through ``outside`` never raises."""
    return f"{x:g}" if isinstance(x, int | float) and not isinstance(x, bool) else str(x)


GAME = ap.Game("extended fishery, path B", "bay", Run, reading)
SKIPPER_1, SKIPPER_2, SCIENTIST = "tok-skipper-1", "tok-skipper-2", "tok-scientist"


def haul(who, amount, case="bay"):
    return ("harvest", {"credential": who, "case": case, "params": {"haul": amount}})


def outside(kind, value):
    """The world moves by itself, carried on a survey's block (a read, so no move goes stale): the
    office writing its register, or the stock falling."""
    return ("survey", {"credential": SCIENTIST, "outside": {kind: value}})


SEQUENCES = {
    "pause": [
        ("open_season", {}),
        ("open_season", {"case": "cove"}),
        ("open_season", {"case": "shoal"}),
        haul(SKIPPER_1, 2.0),
        haul(SKIPPER_2, 3.0, "cove"),
        outside(KIND, "reduced"),
        haul(SKIPPER_1, 2.0),
        haul(SKIPPER_2, 3.0, "cove"),
        haul(SKIPPER_2, 1.0, "shoal"),
        ("restock", {"case": "shoal", "params": {"amount": 2.0}}),
        ("survey", {"credential": SCIENTIST, "case": "cove"}),
        ("list", {"credential": SKIPPER_1}),
        outside(KIND, None),
        haul(SKIPPER_1, 2.0),
        outside(KIND, "running"),
        haul(SKIPPER_1, 2.0),
        haul(SKIPPER_2, 1.0, "shoal"),
        outside("stock", "lots"),
        haul(SKIPPER_1, 2.0),
    ],
    "band": [
        ("open_season", {}),
        outside("stock", 23.0),
        haul(SKIPPER_1, 4.0),
        ("restock", {"params": {"amount": 4.0}}),
        haul(SKIPPER_1, 2.0),
        haul(SKIPPER_1, 2.0),
    ],
}


def played(name):
    """A sequence through the node beside ``spec/``, each listing an ``abci_query``: a dict of the
    labels, each call's case, the base, the node's rows, the lines, the status and the listings."""
    calls, points = queries.split(SEQUENCES[name])
    plan = ap.actors.calls(GAME, calls, ap.CREDENTIAL)
    base = ap.actors.on_base(GAME, calls, ap.CREDENTIAL)
    lists = queries.on_base(GAME, calls, points, ap.CREDENTIAL)
    with compare.serving(queries.ListingApp(GAME)) as home:
        node, listings = queries.on_node(home.rpc, plan, points)
    labels = [label for label, _ in plan]
    lines, status = queries.report(GAME, labels, base, node, points, lists, listings)
    cases = [args.get("case", GAME.case) for _, args in calls]
    full = [verdicts(x) for x, _ in listings]
    keys = ("labels", "cases", "base", "node", "lines", "status", "listings", "full")
    return dict(zip(keys, (labels, cases, base, node, lines, status, listings, full), strict=True))


def verdicts(listing):
    """Each harvest row's verdict in full: the harness's line shows a warning in place of a refusal."""
    out = []
    for r in (r for r in listing["rows"] if r[0] == "harvest"):
        said = "allowed"
        if r[2] != "allowed":
            pairs = [f"{k} {n}" for ks, ns in r[2] for k, n in zip(ks, ns, strict=True)]
            said = "refused " + ", ".join(pairs)
        warned = ", ".join(f"{k} {n}" for k, n in r[3]) or "-"
        out.append(f"  harvest {r[1]:<5} {said}; warned {warned}")
    return out


def main():
    status = 0
    for name, said in (("pause", "N5, stress 7 and 8"), ("band", "N2 on rung 0's band")):
        run = played(name)
        print(f"sequence {name} ({said}), spec/'s rules on both sides", *run["lines"], sep="\n")
        for k, full in enumerate(run["full"], 1):
            print(f"listing {k} through the node, each harvest row in full", *full, sep="\n")
        print()
        status |= run["status"]
    print(f"exit status {status}")
    return status


if __name__ == "__main__":
    sys.exit(main())
