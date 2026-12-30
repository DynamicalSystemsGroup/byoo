"""The fishery game: a fish stock that regrows by its own law of motion, read by two gauges, under a quota guard.

A synthetic game, built to show what three contract lines do (it has no source outside this repository). The world
model's facts for the one case, the bay, are ``stock`` (the fish), ``catch`` (the season's running total) and
``quota`` (its bound). The stock regrows on its own: its law is the emulated world's ``dynamics`` here
(:func:`regrowth`), since the declarations have no place for it. Two gauges read the one stock under two declared
variables, ``stock_sonar`` and ``stock_trawl``; a third reads ``catch`` and ``quota``. The rules: the season is
opened, and ``harvest`` is afforded while the catch is under the quota and both gauges sight fish. The one metric,
``overcatch``, is the catch above the quota, and is declared with no acceptable range. The game fills the world
model, the rules and the metrics; roles, ledger and playbooks are empty.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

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
    """The season's catch is under the quota: a bound on a running total, not on an instant."""
    catch, quota = _read(x, "catch", "quota")
    return None if catch is None or quota is None else catch < quota


def stock_sighted(x: ex.Belief) -> bool | None:
    """Both gauges read some fish."""
    sonar, trawl = _read(x, "stock_sonar", "stock_trawl")
    return None if sonar is None or trawl is None else sonar > 0 and trawl > 0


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


def fishery(eps: float | None = None) -> GameDeclaration:
    """The game's declarations; the metric has no range unless ``eps`` is given."""
    metric = Metric("overcatch", ("catch", "quota"), as_real)
    if eps is not None:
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
                guards=(("MUST", "under_quota"), ("MUST", "stock_sighted")),
            ),
        ),
        tau,
        SCOPE,
        (
            Condition("under_quota", under_quota, K_PHI["under_quota"]),
            Condition("stock_sighted", stock_sighted, K_PHI["stock_sighted"]),
        ),
        metric=Metrics((metric,)),
        sigma_reads="case",
    )


def regrowth(values: Mapping[tuple[str, str], object], t: int) -> dict:
    """The stock's law of motion: logistic regrowth, run by the emulated world's dynamics at each disturbance."""
    s = values[(CASE, "stock")]
    return {(CASE, "stock"): s + RATE * s * (1 - s / CAPACITY)}


def supplied_writes(
    world: EmulatedWorld, case: str, action: str, params: Mapping[str, object]
) -> dict:
    """The values a harvest writes, which the systems of record supply: the catch grows, the stock falls."""
    now = world.values()
    return {
        "catch": now[(case, "catch")] + params["haul"],
        "stock": max(0.0, now[(case, "stock")] - params["haul"]),
    }


@dataclass
class Yard:
    """The rig's slot for the fishery: the authority, which verifies every credential; no roles, no ledger."""

    def identify(self, i):
        if stop := ex.ended(i["after"]):
            return {"actor": None, "verdict": stop}
        return {"actor": Who("warden"), "verdict": ex.ALLOWED}


def gauges(world: EmulatedWorld) -> list[Sensor]:
    """Two gauges that read the one stock under two declared variables, and a tally of the catch and the quota."""
    return [
        Sensor("sonar", world, {"stock_sonar": "stock"}),
        Sensor("trawl", world, {"stock_trawl": "stock"}),
        Sensor("tally", world, {"catch": "catch", "quota": "quota"}),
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
            Actuator(self.decl, self.world, alias=ALIAS, supply=supplied_writes),
            components.Custodian(self.yard.identify, None, None),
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
        }
        self.x, v = self.ev.resolve(self.x, i)
        return v

    def reading(self):
        """The assessment's metrics (``a_y`` is the contract's name for the act)."""
        return self.do("a_y", case=None)["metric evaluation.metrics"]


def sensed_twice() -> None:
    """Binding two sensors that claim one declared variable (the claim check of ``bind``)."""
    world = EmulatedWorld({(CASE, "stock"): 1.0})
    sensors = [
        Sensor("a", world, {"stock_sonar": "stock"}),
        Sensor("b", world, {"stock_sonar": "stock"}),
    ]
    bd.bind(
        fishery(),
        sensors,
        Actuator(fishery(), world),
        components.Custodian(Yard().identify, None, None),
    )
