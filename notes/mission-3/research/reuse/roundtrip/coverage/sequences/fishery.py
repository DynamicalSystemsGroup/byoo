"""The fishery and its sequences (WP35-C1, D-2; default 2).

The game is drawn from ``tests/contract_examples/fishery.py`` by reading it, not by importing it:
its declaration without the forecasting option (and so without ``stock_recovers``, which only that
option guards), the bay's starting facts, the stock's law of motion, the three gauges and the
warden's authority. It stands on ``spec/`` and the emulated world's kit (``tests/support``), which
WP33's application already imports. ``tests/test_coverage_drive.py`` holds the reading to its source:
the base column it gives is WP33's.

``fixed`` is the fishery's fixed sequence (``notes/mission-3/research/reuse/proofs/README.md``,
section 1), as WP33's ``compare.FIXED`` has it: ten calls, the stock's regrowth between them, and
the receipts each carries.
"""

from itertools import count

from functional import base as ex
from functional.base import Pos, Who
from functional.evaluate import Evaluator
from game_app import Game
from logical import components
from logical.components import BASE
from logical.declarations import (
    Action,
    Condition,
    GameDeclaration,
    Metric,
    Metrics,
    Updates,
    as_real,
)
from support.harness import emulated_bind
from support.world import Actuator, EmulatedWorld, Sensor

CASE, CAPACITY, RATE = "bay", 100.0, 0.5
START = {"stock": 40.0, "catch": 0.0, "quota": 10.0}
ALIAS = {"stock_sonar": "stock", "stock_trawl": "stock"}
SIGHTED = frozenset({"stock_sonar", "stock_trawl"})
GAUGES = [
    ("sonar", {"stock_sonar": "stock"}, "echo sounding", 0),
    ("trawl", {"stock_trawl": "stock"}, "net haul", 30),
    ("tally", {"catch": "catch", "quota": "quota"}, "landing ledger", None),
]
"""Each gauge: its name, what it reads, its procedure and the minute past nine its clock starts."""


def _read(x, *names):
    got = [x.observation.get((x.case, k)) for k in names]
    return [r.value if r is not None else None for r in got]


def under_quota(x):
    (quota,) = _read(x, "quota")
    return None if quota is None else x.after("catch") <= quota


def stock_sighted(x):
    sonar, trawl = _read(x, "stock_sonar", "stock_trawl")
    return None if sonar is None or trawl is None else sonar > 0 and trawl > 0


def harvested(state, params, time):
    return {
        "catch": state["catch"] + params["haul"],
        "stock": max(0.0, state["stock"] - params["haul"]),
    }


def grown(state, interval):
    s = state["stock"]
    for _ in range(interval):
        s = s + RATE * s * (1 - s / CAPACITY)
    return {"stock": s}


def gauged(state, variable, reading):
    return {"stock": reading.value} if variable in ALIAS else {}


def haul_valid(p):
    h = p.get("haul")
    return isinstance(h, int | float) and not isinstance(h, bool) and h > 0


def overcatch(cases):
    worst = 0.0
    for c in cases.values():
        if c.get("catch") is None or c.get("quota") is None:
            return None
        worst = max(worst, c["catch"] - c["quota"])
    return worst


def declaration():
    """The fishery's declaration, as ``fishery()`` builds it with no forecasting and a range of 0."""
    wr = frozenset({"catch", "stock"})
    guards = (("MUST", "under_quota"), ("MUST", "stock_sighted"))
    harvest = {"wr": wr, "valid": haul_valid, "guards": guards, "update": "harvest"}
    return GameDeclaration(
        "fishery",
        (
            Action("open_season", at=(None,)),
            Action("harvest", frozenset({"haul"}), ("open",), **harvest),
        ),
        lambda action, at, p: Pos("open"),
        {"open": {"catch", "stock"}},
        (
            Condition("under_quota", under_quota, frozenset({"catch", "quota"}), posterior=True),
            Condition("stock_sighted", stock_sighted, SIGHTED),
        ),
        metric=Metrics((Metric("overcatch", ("catch", "quota"), as_real, 0.0),)),
        sigma_reads="case",
        updates=Updates({"harvest": harvested}, grown, gauged, {"harvest": wr}, {"harvest": wr}),
    )


def regrowth(values, t):
    return {(CASE, "stock"): grown({"stock": values[(CASE, "stock")]}, 1)["stock"]}


def identify(i):
    if stop := ex.ended(i["after"]):
        return {"actor": None, "verdict": stop}
    return {"actor": Who("warden"), "verdict": ex.ALLOWED}


def ticking(minute):
    calls = count(minute)

    def now(n):
        m = next(calls)
        return f"2026-12-30T{9 + m // 60:02d}:{m % 60:02d}:00-05:00"

    return now


class Run:
    """One run: the emulated world with its law of motion, the game bound to it, the evaluator."""

    def __init__(self):
        self.decl = declaration()
        self.world = EmulatedWorld({(CASE, k): v for k, v in START.items()}, dynamics=regrowth)
        sensors = [
            Sensor(
                name,
                self.world,
                reads,
                procedure=how,
                **({} if m is None else {"clock": ticking(m)}),
            )
            for name, reads, how, m in GAUGES
        ]
        binding = emulated_bind(
            self.decl,
            sensors,
            Actuator(self.decl, self.world, alias=ALIAS),
            components.Custodian(identify, None),
            oracle_calls=components.oracle_calls((overcatch,)),
        )
        self.ev = Evaluator(binding, **BASE)
        self.x = {"world": {}, "held": ex.HeldState({CASE: None})}

    def grow(self):
        self.world.apply(self.world.disturbance())


def reading(v):
    """The gauges' column: the stock the sonar read, on a harvest."""
    seen = (v["observation.observation"] or {}).get((CASE, "stock_sonar"))
    return seen.value if seen is not None and v["request.draft"].action == "harvest" else None


GAME = Game("fishery", CASE, Run, reading)
SEQUENCES = {
    "fixed": [
        ("open_season", {}),
        ("grow", {}),
        ("harvest", {"params": {"haul": 4.0}, "identity": "h1", "unreachable": True}),
        ("receipt", ("h1", "deferred")),
        ("harvest", {"params": {"haul": 4.0}, "identity": "h1"}),
        ("receipt", ("h1", "mismatch")),
        ("harvest", {"params": {"haul": 3.0}, "identity": "h2"}),
        ("grow", {}),
        ("harvest", {"params": {"haul": 4.0}, "outside": {"stock": 30.0}}),
        ("harvest", {"params": {"haul": 4.0}}),
        ("harvest", {"params": {"haul": 4.0}}),
        ("receipt", ("h9", "done")),
        ("harvest", {"params": {"haul": 3.0}}),
        ("harvest", {"params": {"haul": 1.0}}),
        ("harvest", {"params": {"haul": 4.0}, "identity": "h1"}),
    ],
}
