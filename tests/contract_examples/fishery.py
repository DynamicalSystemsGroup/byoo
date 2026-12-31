"""The fishery game: a fish stock that regrows by its own law of motion, read by two gauges, under a quota guard.

A synthetic game, built to show what three contract lines do (it has no source outside this repository). The world
model's facts for the one case, the bay, are ``stock`` (the fish), ``catch`` (the season's running total) and
``quota`` (its bound). The world model declares three updates: what a harvest does to the facts (:func:`harvested`),
the stock's regrowth as a forecast (:func:`grown`, run only where a condition asks for it) and how a gauge's reading
bears on the stock (:func:`gauged`). The stock also regrows on its own in the emulated world, by the same law as its
``dynamics`` (:func:`regrowth`), which no resolution runs. Two gauges read the one stock under two declared
variables, ``stock_sonar`` and ``stock_trawl``; a third reads ``catch`` and ``quota``. The rules: the season is
opened, and ``harvest`` is afforded while the catch is within the quota after the haul and both gauges sight fish. The one metric,
``overcatch``, is the catch above the quota, and is declared with the acceptable range 0.0: it comes from the recorded catch and the quota, so any excess is
outside it. The game fills the world model, the rules and the metrics; roles, ledger and playbooks are empty.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from itertools import count

from functional import base as ex
from functional.base import Pos, Who
from functional.evaluate import Evaluator
from logical import binding as bd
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

CASE = "bay"
CAPACITY = 100.0
"""The stock the bay carries when full."""
RATE = 0.5
"""The regrowth rate of the law of motion."""
START = {"stock": 40.0, "catch": 0.0, "quota": 10.0}
"""The bay at the start of the season."""

ALIAS = {"stock_sonar": "stock", "stock_trawl": "stock"}
"""The variable of the world each gauge's declared variable reads, for the actuator's stale test."""
SCOPE = {"open": {"catch", "stock"}}
K_PHI = {
    "under_quota": frozenset({"catch", "quota"}),
    "stock_sighted": frozenset({"stock_sonar", "stock_trawl"}),
}


def _read(x: ex.Belief, *names: str) -> list:
    """The values of the named variables of the case, none where one is unobserved."""
    got = [x.observation.get((x.case, k)) for k in names]
    return [r.value if r is not None else None for r in got]


def under_quota(x: ex.Belief) -> bool | None:
    """The season's catch after the haul stays within the quota: a bound on a running total, read on the posterior."""
    (quota,) = _read(x, "quota")
    return None if quota is None else x.after("catch") <= quota


def stock_sighted(x: ex.Belief) -> bool | None:
    """Both gauges read some fish."""
    sonar, trawl = _read(x, "stock_sonar", "stock_trawl")
    return None if sonar is None or trawl is None else sonar > 0 and trawl > 0


def stock_recovers(x: ex.Belief) -> bool | None:
    """The stock is forecast to grow over the interval asked: a condition that reads a forecast."""
    grown_to, now = x.forecast.get("stock"), _read(x, "stock")[0]
    return None if grown_to is None or now is None else grown_to > now


def harvested(state: Mapping, params: Mapping, time: int) -> dict:
    """A harvest's move update: the catch grows by the haul and the stock falls by it, to no less than nothing."""
    return {
        "catch": state["catch"] + params["haul"],
        "stock": max(0.0, state["stock"] - params["haul"]),
    }


def grown(state: Mapping, interval: object) -> dict:
    """The stock's forecast: logistic regrowth over ``interval`` steps, from the stock the state of play holds."""
    s = state["stock"]
    for _ in range(interval):
        s = s + RATE * s * (1 - s / CAPACITY)
    return {"stock": s}


def gauged(state: Mapping, variable: str, reading: ex.Read) -> dict:
    """An observation's update: either gauge's reading is the stock; no other reading bears on a fact."""
    return {"stock": reading.value} if variable in ALIAS else {}


UPDATES = Updates(
    {"harvest": harvested},
    grown,
    gauged,
    {"harvest": frozenset({"catch", "stock"})},
    {"harvest": frozenset({"catch", "stock"})},  # what harvested reads of the state
)
"""The world model's three updates."""


def tau(action: str, at: Pos | None, p: Mapping[str, object]) -> Pos:
    """tau_a: the season opens, and a harvest leaves the bay open; no stage depends on the stock."""
    return Pos("open")


def _haul_valid(p: Mapping[str, object]) -> bool:
    h = p.get("haul")
    return isinstance(h, int | float) and not isinstance(h, bool) and h > 0


def overcatch(cases: Mapping[str, Mapping[str, object]]) -> float | None:
    """The measure: the catch above the quota, the worst over the cases; none if a value is unobserved."""
    worst = 0.0
    for c in cases.values():
        catch, quota = c.get("catch"), c.get("quota")
        if catch is None or quota is None:
            return None
        worst = max(worst, catch - quota)
    return worst


MEASURES = (overcatch,)


def fishery(eps: float = 0.0, *, forecasting: bool = False) -> GameDeclaration:
    """The game's declarations; the metric's range is ``eps``, the catch's excess over the quota that is acceptable.

    With ``forecasting`` a harvest also has the SHOULD guard ``stock_recovers``, which reads the stock's forecast
    over one step; without it no condition asks for a forecast and none runs.
    """
    # exact: from the recorded catch and the quota (the stock is estimated, but it is not a metric)
    metric = Metric("overcatch", ("catch", "quota"), as_real, eps)
    return GameDeclaration(
        "fishery",
        (
            Action("open_season", at=(None,)),
            Action(
                "harvest",
                frozenset({"haul"}),
                ("open",),
                wr=frozenset({"catch", "stock"}),
                valid=_haul_valid,
                guards=(("MUST", "under_quota"), ("MUST", "stock_sighted"))
                + ((("SHOULD", "stock_recovers"),) if forecasting else ()),
                update="harvest",
            ),
        ),
        tau,
        SCOPE,
        (
            Condition("under_quota", under_quota, K_PHI["under_quota"], posterior=True),
            Condition("stock_sighted", stock_sighted, K_PHI["stock_sighted"]),
            Condition(
                "stock_recovers",
                stock_recovers,
                K_PHI["stock_sighted"],
                forecast=frozenset({"stock"}),
                over=1,
            ),
        ),
        metric=Metrics((metric,)),
        sigma_reads="case",
        updates=UPDATES,
    )


def regrowth(values: Mapping[tuple[str, str], object], t: int) -> dict:
    """The world's own regrowth of the stock: the law of :func:`grown`, run by the emulated world's dynamics at each
    disturbance; a forecast reaches no fact, so this is the only thing that moves the stock between resolutions."""
    return {(CASE, "stock"): grown({"stock": values[(CASE, "stock")]}, 1)["stock"]}


@dataclass
class Yard:
    """The rig's slot for the fishery: the authority, which verifies every credential; no roles, no ledger."""

    def identify(self, i):
        if stop := ex.ended(i["after"]):
            return {"actor": None, "verdict": stop}
        return {"actor": Who("warden"), "verdict": ex.ALLOWED}


def ticking(minute: int) -> Callable[[int], str]:
    """A sensor's clock for the example: each call is the next minute from ``minute`` past nine, ISO 8601 with offset."""
    calls = count(minute)

    def now(n: int) -> str:
        m = next(calls)
        return f"2026-12-30T{9 + m // 60:02d}:{m % 60:02d}:00-05:00"

    return now


def gauges(world: EmulatedWorld) -> list[Sensor]:
    """Two gauges that read the one stock under two declared variables, and a tally of the catch and the quota.

    Each declares its procedure and keeps its own clock, so the gauges differ in how and in when they read; the
    procedures and times are this example's choice.
    """
    return [
        Sensor(
            "sonar", world, {"stock_sonar": "stock"}, procedure="echo sounding", clock=ticking(0)
        ),
        Sensor("trawl", world, {"stock_trawl": "stock"}, procedure="net haul", clock=ticking(30)),
        Sensor("tally", world, {"catch": "catch", "quota": "quota"}, procedure="landing ledger"),
    ]


class Run:
    """One run: the emulated world with its law of motion, the game bound to it, and the warden's resolutions."""

    def __init__(self, decl: GameDeclaration | None = None, state=None, *, sensors=None):
        self.decl = decl or fishery()
        self.world = EmulatedWorld(
            {(CASE, k): v for k, v in (state or START).items()}, dynamics=regrowth
        )
        self.yard = Yard()
        self.binding = emulated_bind(
            self.decl,
            sensors if sensors is not None else gauges(self.world),
            Actuator(self.decl, self.world, alias=ALIAS),
            components.Custodian(self.yard.identify, None),
            oracle_calls=components.oracle_calls(MEASURES),
        )
        self.ev = Evaluator(self.binding, **BASE)
        self.x = {"world": {}, "held": ex.HeldState({CASE: None})}

    def grow(self) -> None:
        """The world moves by itself: the stock regrows, between resolutions."""
        self.world.apply(self.world.disturbance())

    def do(self, action: str, case: str | None = CASE, params=None):
        """One resolution of the warden's draft, with no outside change."""
        i = {
            "request": {"credential": "any", "draft": ex.Act(action, case, params or {})},
            "disturbance input": {"disturbance": ex.Shock()},
            "receipt input": {"receipts": ()},
        }
        self.x, v = self.ev.resolve(self.x, i)
        return v

    def assessment(self):
        """The assessment's metrics (``a_y`` is the contract's name for the act)."""
        return self.do("a_y", case=None)["metric evaluation.metrics"]


def sensed_twice() -> None:
    """Binding two sensors that claim one declared variable (the claim check of ``bind``)."""
    world = EmulatedWorld({(CASE, "stock"): 1.0})
    sensors = [
        Sensor("a", world, {"stock_sonar": "stock"}, procedure="emulated read"),
        Sensor("b", world, {"stock_sonar": "stock"}, procedure="emulated read"),
    ]
    bd.bind(
        fishery(),
        sensors,
        Actuator(fishery(), world),
        components.Custodian(Yard().identify, None),
    )
