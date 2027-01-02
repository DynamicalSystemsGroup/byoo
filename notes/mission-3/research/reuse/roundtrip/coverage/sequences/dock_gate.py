"""The dock gate and its sequences (WP35-C2, D-2; default 2).

Drawn from ``tests/contract_examples/dock_gate.py`` by reading it, but for its late and lost
actuators: a late receipt is its own transaction here, and a lost one the system of record
unreachable. ``status`` runs ``gate(reads_status=True)``. The world is still: no sequence grows it.
"""

import dataclasses

from functional import base as ex
from functional.base import ALLOWED, HeldState, Pos, Who
from functional.evaluate import Evaluator
from game_app import Game
from logical import components
from logical.components import BASE
from logical.declarations import Action, Condition, GameDeclaration, LogRule
from support.harness import emulated_bind
from support.world import Actuator, EmulatedWorld, Sensor

CASE, RECORDS, BADGES = "b1", "dock records", ("b1", "b2")
TOKENS = {"tok-guard": Who("guard")}
SCOPE = {"inside": {"confirmed"}, "gone": set()}
K_PHI = {"berth_free": frozenset(), "confirmed_by_records": frozenset({"confirmed"})}
K_PHI["berth_clear"] = frozenset()


def tau(action, at, p):
    return Pos("inside") if action == "enter" else Pos("gone", status="closed")


def berth_free(x):
    return not any(p and p.stage == "inside" for c, p in x.positions.items() if c != x.case)


def confirmed_by_records(x):
    r = x.observation.get((x.case, "confirmed"))
    return None if r is None else r.value is True and r.source == RECORDS


def berth_clear(x):
    return berth_free(x) and ex.UNKNOWN not in {s for c, s in x.actuation.items() if c != x.case}


def gate(reads_status=False):
    enter = berth_clear if reads_status else berth_free
    guards = {"enter": (("MUST", enter),), "leave": (("MUST", confirmed_by_records),)}
    conditions = tuple(
        Condition(f.__name__, f, K_PHI[f.__name__]) for g in guards.values() for _, f in g
    )
    actions = (
        Action(
            "enter", at=(None,), wr=frozenset({"confirmed"}), guards=(("MUST", enter.__name__),)
        ),
        Action("leave", at=("inside",), guards=(("MUST", "confirmed_by_records"),)),
    )
    ledger = (LogRule(ex.UNMATCHED, "dock log", fields=("receipt",)),)
    return GameDeclaration("dock gate", actions, tau, SCOPE, conditions, ledger=ledger)


def identify(i):
    if stop := ex.ended(i["after"]):
        return {"actor": None, "verdict": stop}
    who = TOKENS.get(i["credential"])
    return {
        "actor": who,
        "verdict": ALLOWED if who else ex.refused([("credential not verified", "credential")]),
    }


def pipeline(heads):
    """The sources' in-memory log: each entry linked to its case's last (C-B3.8)."""

    def fill(i):
        out = []
        for e, payload, _ in i["payloads"]:
            out.append(z := ex.entry(e, payload, predecessor=heads.get(e.case)))
            heads[e.case] = z.env.hash
        return {"entries": tuple(out)}

    return fill


def confirms(world, case, action, params):
    return {"confirmed": True}


class Run:
    reads_status = False

    def __init__(self):
        self.decl = gate(self.reads_status)
        self.world = EmulatedWorld({(b, "confirmed"): False for b in BADGES})
        log = components.Custodian(identify, pipeline({}))
        sensor = Sensor(RECORDS, self.world, {"confirmed": "confirmed"}, procedure="emulated read")
        actuator = Actuator(self.decl, self.world, supply=confirms)
        self.ev = Evaluator(emulated_bind(self.decl, [sensor], actuator, log), **BASE)
        self.x = {"world": self.world.snapshot(), "held": HeldState(dict.fromkeys(BADGES))}


class StatusRun(Run):
    reads_status = True


STAGE = {None: "-", "inside": "in", "gone": "out"}


def reading(v):
    """Each badge's stage, ``?`` for an unknown status (C-B5.16); ``logged``: an unmatched receipt (C-K5)."""
    held, kinds = v["advance.held"], {z.env.kind for z in v["ledger pipeline.entries"]}
    unknown = ex.status_of(held)
    cells = [STAGE[p and p.stage] + "?" * (b in unknown) for b, p in held.sigma.items()]
    return "/".join(cells) + (" logged" if ex.UNMATCHED in kinds else "")


CREDENTIAL = "tok-guard"
GAME = Game("dock gate", CASE, Run, reading)
GAMES = {"status": dataclasses.replace(GAME, name="dock gate (berth_clear)", run=StatusRun)}
SEQUENCES = {
    "calls": [
        ("enter", {"credential": "tok-none"}),
        ("enter", {"identity": "m1", "unreachable": True}),
        ("enter", {"identity": "m1"}),
        ("receipt", ("m1", "done")),
        ("enter", {"case": "b2", "identity": "m1"}),
        ("enter", {"identity": "m1"}),
        ("receipt", ("m9", "done")),
        ("leave", {"case": "b2"}),
        ("receipt", ("m1", "done")),
        ("leave", {}),
        ("leave", {"outside": {"confirmed": True}}),
        ("leave", {}),
        ("enter", {}),
    ],
    "lost": [
        ("enter", {"unreachable": True}),
        ("enter", {"unreachable": True}),
        ("enter", {"case": "b2"}),
        ("receipt", (0, "mismatch")),
        ("receipt", (1, "deferred")),
        ("leave", {"case": "b2"}),
        ("receipt", (1, "compensated")),
        ("enter", {}),
        ("receipt", (1, "done")),
        ("leave", {}),
    ],
    "status": [
        ("enter", {"unreachable": True}),
        ("enter", {"case": "b2"}),
        ("receipt", (0, "mismatch")),
        ("enter", {"case": "b2"}),
        ("enter", {}),
    ],
}
