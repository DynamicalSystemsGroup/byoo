"""The stock-gauging game: the fishery's stock, its level and its variance kept as facts, corrected by a gauge.

A synthetic game (it has no source outside this repository). The world model's facts for the one case, the bay,
are ``level`` (the fish), ``variance`` (how uncertain the level is) and ``gauge`` (the last reading of a gauge, none
before one). The world model declares its three updates so that together they are a scalar predict and correct:

- a harvest's move update lowers the level by the haul, to no less than nothing; it leaves the variance as it is,
  because a haul is counted, not estimated (no process noise enters a move);
- the forecast is the stock's logistic regrowth over the interval asked, from the level the state of play holds; the
  variance grows by the declared process noise ``NOISE`` each step, through the slope of the growth law;
- the observation update takes a gauge's reading, of declared variance ``GAUGE_VARIANCE``, to a gain, a corrected level
  and a reduced variance.

A forecast reaches no fact, and an observation's correction is that resolution's state of play only: the estimate
carries forward only through the move that records it. ``record`` is that move: its update writes the corrected level
and variance, the posterior of the latest observation, to their authority. The game holds no metric.
"""

from __future__ import annotations

from collections.abc import Mapping

from functional import base as ex
from functional.base import Pos, Who
from functional.evaluate import Evaluator
from logical import components
from logical.components import BASE
from logical.declarations import Action, Condition, GameDeclaration, Updates
from support.harness import emulated_bind
from support.world import Actuator, EmulatedWorld, Sensor

CASE = "bay"
CAPACITY = 100.0
"""The level the bay carries when full."""
RATE = 0.5
"""The regrowth rate of the law of motion."""
NOISE = 4.0
"""The process noise the forecast adds to the variance at each step."""
GAUGE_VARIANCE = 9.0
"""The declared variance of the gauge's reading."""
START = {"level": 40.0, "variance": 25.0, "gauge": None}
"""The bay at the start: the level believed, its variance, and no reading yet."""

SCOPE = {"open": {"level", "variance"}}
K_PHI = {
    "tracked": frozenset({"level", "variance"}),
    "sighted": frozenset({"gauge", "level", "variance"}),
}


def _have(x: ex.Belief, *names: str) -> bool | None:
    got = [x.observation.get((x.case, k)) for k in names]
    return None if any(r is None or r.value is None for r in got) else True


def tracked(x: ex.Belief) -> bool | None:
    """The level and its variance are held."""
    return _have(x, "level", "variance")


def sighted(x: ex.Belief) -> bool | None:
    """A reading is held with the level and the variance it corrects."""
    return _have(x, "gauge", "level", "variance")


def recovers(x: ex.Belief) -> bool | None:
    """The level is forecast to grow over the interval asked: a condition that reads a forecast."""
    ahead, now = x.forecast.get("level"), x.observation.get((x.case, "level"))
    return None if ahead is None or now is None else ahead > now.value


def harvested(state: Mapping, params: Mapping, time: int) -> dict:
    """A harvest's move update: the level falls by the haul, to no less than nothing; the variance is untouched."""
    return {"level": max(0.0, state["level"] - params["haul"])}


def grown(state: Mapping, interval: object) -> dict:
    """The forecast: logistic regrowth of the level over ``interval`` steps, the variance grown by the noise."""
    x, p = state["level"], state["variance"]
    for _ in range(interval):
        slope = 1 + RATE * (1 - 2 * x / CAPACITY)
        x, p = x + RATE * x * (1 - x / CAPACITY), slope * slope * p + NOISE
    return {"level": x, "variance": p}


def gauged(state: Mapping, variable: str, reading: ex.Read) -> dict:
    """The observation update: a gauge's reading corrects the level and reduces its variance; no other bears."""
    if variable != "gauge" or reading.value is None:
        return {}
    x, p = state["level"], state["variance"]
    gain = p / (p + GAUGE_VARIANCE)
    return {"level": x + gain * (reading.value - x), "variance": (1 - gain) * p}


def recorded(state: Mapping, params: Mapping, time: int) -> dict:
    """A record's move update: the posterior the move is given becomes the level and the variance held."""
    return {"level": params["level"], "variance": params["variance"]}


UPDATES = Updates(
    {"harvest": harvested, "record": recorded},
    grown,
    gauged,
    {"harvest": frozenset({"level"}), "record": frozenset({"level", "variance"})},
    {"harvest": frozenset({"level"}), "record": frozenset()},
)
"""The world model's three updates."""


def tau(action: str, at: Pos | None, p: Mapping[str, object]) -> Pos:
    """The season opens, and nothing else moves a stage."""
    return Pos("open")


def _haul_valid(p: Mapping[str, object]) -> bool:
    h = p.get("haul")
    return isinstance(h, int | float) and not isinstance(h, bool) and h > 0


def _posterior_valid(p: Mapping[str, object]) -> bool:
    return all(
        isinstance(p.get(k), int | float) and not isinstance(p.get(k), bool)
        for k in ("level", "variance")
    )


def gauging() -> GameDeclaration:
    """The game's declarations: a season to open, a harvest, a record of the estimate, a survey that reads the gauge and a check."""
    return GameDeclaration(
        "stock gauging",
        (
            Action("open_season", at=(None,)),
            Action(
                "harvest",
                frozenset({"haul"}),
                ("open",),
                wr=frozenset({"level"}),
                valid=_haul_valid,
                guards=(("MUST", "tracked"),),
                update="harvest",
            ),
            Action(
                "record",
                frozenset({"level", "variance"}),
                ("open",),
                wr=frozenset({"level", "variance"}),
                valid=_posterior_valid,
                update="record",
            ),
            Action("survey", at=("open",), kind="read", guards=(("MUST", "sighted"),)),
            Action("check", at=("open",), kind="read", guards=(("SHOULD", "recovers"),)),
        ),
        tau,
        SCOPE,
        (
            Condition("tracked", tracked, K_PHI["tracked"]),
            Condition("sighted", sighted, K_PHI["sighted"]),
            Condition(
                "recovers",
                recovers,
                K_PHI["tracked"],
                forecast=frozenset({"level", "variance"}),
                over=1,
            ),
        ),
        sigma_reads="case",
        updates=UPDATES,
    )


class Run:
    """One run: the emulated world holding the facts, the game bound to it, and a warden who allows every draft."""

    def __init__(self) -> None:
        self.decl = gauging()
        self.world = EmulatedWorld({(CASE, k): v for k, v in START.items()})
        sensors = [
            Sensor("gauge", self.world, {"gauge": "gauge"}, procedure="gauge reading"),
            Sensor(
                "tally",
                self.world,
                {"level": "level", "variance": "variance"},
                procedure="stock ledger",
            ),
        ]
        self.binding = emulated_bind(
            self.decl,
            sensors,
            Actuator(self.decl, self.world),
            components.Custodian(
                lambda i: {
                    "actor": None if ex.ended(i["after"]) else Who("warden"),
                    "verdict": ex.ended(i["after"]) or ex.ALLOWED,
                },
                None,
                None,
            ),
        )
        self.ev = Evaluator(self.binding, **BASE)
        self.x = {"world": {}, "held": ex.HeldState({CASE: None})}

    def do(self, action: str, case: str | None = CASE, params=None):
        """One resolution of the warden's draft, with no outside change."""
        i = {
            "request": {"credential": "any", "draft": ex.Act(action, case, params or {})},
            "disturbance input": {"disturbance": ex.Shock()},
        }
        self.x, v = self.ev.resolve(self.x, i)
        return v

    def read_gauge(self, reading: float):
        """The gauge reads ``reading``: the world changes outside, and a survey resolves.

        The corrected facts are on that resolution's reads and reports only; the world's level and variance
        are what they were until a ``record`` move writes them.
        """
        self.world.apply(ex.Shock({(CASE, "gauge"): reading}))
        return self.do("survey")
