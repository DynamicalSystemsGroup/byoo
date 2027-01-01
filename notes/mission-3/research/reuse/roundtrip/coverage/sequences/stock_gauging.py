"""Stock gauging and its sequences (WP35-C3a, D-2; default 2).

The game is drawn from ``tests/contract_examples/stock_gauging.py`` by reading it, not importing it:
the bay's level, its variance and its stamp kept as facts, a gauge (one sensor) and a tally (another)
read apart, and the world model's three updates making a scalar predict and correct (C-P1.9): a
harvest carries the level to its own time and lowers it; the forecast carries it over the interval
asked; the observation update carries it to the reading's time and corrects it with the gauge. The
correction is that resolution's state of play only; ``record`` writes it. The stages, the guards
(``tracked``, ``sighted`` and the SHOULD ``recovers``) and the warden are the example's.

The gauge's readings are the outside world: each ``grow`` sets the gauge to the next of ``READINGS``
before the next request, as the example's ``read_gauge`` does, and the sensor then reads it.

``readings`` is the example's run of events (a reading, its record, a harvest and a check, three
times), after a survey with no reading (cannot be determined), then a record above the capacity and a
check it warns on (the SHOULD ``recovers``). Calls that entry refuses are WP35-C3b's.
Each record's values are the posterior of the reading before it, worked out below by the same updates.
``unrecorded`` reads twice with no record between: the second prior is the authority's old value.
"""

from functional import base as ex
from functional.base import Pos, Who
from functional.evaluate import Evaluator
from game_app import Game
from logical import components
from logical.components import BASE
from logical.declarations import Action, Condition, GameDeclaration, Updates
from support.harness import emulated_bind
from support.world import Actuator, EmulatedWorld, Sensor

CASE, CAPACITY, RATE, NOISE, GAUGE_VARIANCE = "bay", 100.0, 0.5, 4.0, 9.0
START = {"level": 40.0, "variance": 25.0, "stamp": 0, "gauge": None}
READINGS = (44.0, 37.0, 31.0)
STAMPED = frozenset({"level", "variance", "stamp"})


def carried(x, p, span):
    """The level and variance ``span`` resolutions on: logistic regrowth, the variance through its slope."""
    for _ in range(span):
        x, slope = x + RATE * x * (1 - x / CAPACITY), 1 + RATE * (1 - 2 * x / CAPACITY)
        p = slope * slope * p + NOISE
    return x, p


def spanned(stamp, n):
    """The resolutions from ``stamp`` to ``n``. A stamp is a resolution of this run (``START``'s is 0,
    each update stamps its own), so one before 0 or after ``n`` raises, a code failure (C-B2.5): the
    carry is bounded by the run's resolutions, not by a stamp a request names (O-21, pick (b))."""
    if not 0 <= stamp <= n:
        raise ValueError(f"the stamp {stamp} falls outside the run's resolutions 0 to {n}")
    return n - stamp


def corrected(x, p, stamp, n, z):
    """The observation update: carried from ``stamp`` to the reading's resolution ``n``, then corrected."""
    x, p = carried(x, p, spanned(stamp, n))
    gain = p / (p + GAUGE_VARIANCE)
    return {"level": x + gain * (z - x), "variance": (1 - gain) * p, "stamp": n}


def harvested(state, params, time):
    x, p = carried(state["level"], state["variance"], spanned(state["stamp"], time))
    return {"level": max(0.0, x - params["haul"]), "variance": p, "stamp": time}


def grown(state, interval):
    x, p = carried(state["level"], state["variance"], interval)
    return {"level": x, "variance": p}


def gauged(state, variable, reading):
    if variable != "gauge" or reading.value is None:
        return {}
    return corrected(state["level"], state["variance"], state["stamp"], reading.time, reading.value)


def _have(x, *names):
    got = [x.observation.get((x.case, k)) for k in names]
    return None if any(r is None or r.value is None for r in got) else True


def recovers(x):
    ahead, now = x.forecast.get("level"), x.observation.get((x.case, "level"))
    return None if ahead is None or now is None else ahead > now.value


def _number(v):
    return isinstance(v, int | float) and not isinstance(v, bool)


def declaration():
    """The declarations, as ``gauging()`` builds them under the logistic law."""
    tracked, sighted = frozenset({"level", "variance"}), frozenset({"gauge", *STAMPED})
    return GameDeclaration(
        "stock gauging",
        (
            Action("open_season", at=(None,)),
            Action(
                "harvest",
                frozenset({"haul"}),
                ("open",),
                wr=STAMPED,
                valid=lambda p: _number(p.get("haul")) and p["haul"] > 0,
                guards=(("MUST", "tracked"),),
                update="harvest",
            ),
            Action(
                "record",
                STAMPED,
                ("open",),
                wr=STAMPED,
                valid=lambda p: all(_number(p.get(k)) for k in STAMPED),
                update="record",
            ),
            Action("survey", at=("open",), kind="read", guards=(("MUST", "sighted"),)),
            Action("check", at=("open",), kind="read", guards=(("SHOULD", "recovers"),)),
        ),
        lambda action, at, p: Pos("open"),
        {"open": set(STAMPED)},
        (
            Condition("tracked", lambda x: _have(x, "level", "variance"), tracked),
            Condition("sighted", lambda x: _have(x, *sighted), sighted),
            Condition("recovers", recovers, tracked, forecast=tracked, over=1),
        ),
        sigma_reads="case",
        updates=Updates(
            {"harvest": harvested, "record": lambda s, p, t: {k: p[k] for k in STAMPED}},
            grown,
            gauged,
            {"harvest": STAMPED, "record": STAMPED},
            {"harvest": STAMPED, "record": frozenset()},
        ),
    )


def identify(i):
    if stop := ex.ended(i["after"]):
        return {"actor": None, "verdict": stop}
    return {"actor": Who("warden"), "verdict": ex.ALLOWED}


class Run:
    """One run: the emulated bay, the gauge and the tally read apart, the game bound to them."""

    def __init__(self):
        self.decl, self.readings = declaration(), iter(READINGS)
        self.world = EmulatedWorld({(CASE, k): v for k, v in START.items()})
        sensors = [
            Sensor("gauge", self.world, {"gauge": "gauge"}, procedure="gauge reading"),
            Sensor("tally", self.world, {k: k for k in STAMPED}, procedure="stock ledger"),
        ]
        binding = emulated_bind(
            self.decl,
            sensors,
            Actuator(self.decl, self.world),
            components.Custodian(identify, None),
        )
        self.ev = Evaluator(binding, **BASE)
        self.x = {"world": {}, "held": ex.HeldState({CASE: None})}

    def grow(self):
        """The gauge's next reading, set in the outside world."""
        self.world.apply(ex.Shock({(CASE, "gauge"): next(self.readings)}))


def reading(v):
    """The level the resolution shows: corrected (a survey), forecast (a check) or written (a move)."""
    action = v["request.draft"].action
    if action == "survey":
        seen = [r for r in v["observation.reports"] or () if r.kind == "observation"]
        return seen[0].change["level"] if seen else None
    reads = getattr(v["decide.decision"], "reads", None) or {}
    if action == "check" and (ahead := reads.get("forecasts")):
        return ahead["recovers"].facts["level"]
    moved = getattr(v["actuate.move_result"], "changes", None)
    return moved[0].facts["level"] if moved and moved[0].kind == "move" else None


def _readings():
    """The example's events from resolution 2 on, each record given the posterior before it."""
    steps, (x, p, stamp), n = [], (START["level"], START["variance"], 0), 2
    for z, haul in zip(READINGS, (6.0, 5.0, None), strict=True):
        post = corrected(x, p, stamp, n, z)
        steps += [("grow", {}), ("survey", {}), ("record", {"params": post})]
        x, p, stamp, n = post["level"], post["variance"], post["stamp"], n + 2
        if haul is not None:
            moved = harvested({"level": x, "variance": p, "stamp": stamp}, {"haul": haul}, n)
            steps += [("harvest", {"params": {"haul": haul}}), ("check", {})]
            x, p, stamp, n = moved["level"], moved["variance"], moved["stamp"], n + 2
    return steps


GAME = Game("stock gauging", CASE, Run, reading)
SEQUENCES = {
    "readings": [
        ("open_season", {}),
        ("survey", {}),
        *_readings(),
        ("record", {"params": {"level": 120.0, "variance": 1.0, "stamp": 12}}),
        ("check", {}),
    ],
    "unrecorded": [("open_season", {}), ("grow", {}), ("survey", {}), ("grow", {}), ("survey", {})],
}
