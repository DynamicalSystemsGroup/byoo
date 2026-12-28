"""The binding seam: one class, bound to whatever fills its sensor and actuator slots (D-4).

A class's declarations are the same whatever they are bound to. :func:`bind` assembles
:func:`logical.components.board` from the declarations, the sensors, the actuators and the custodian, builds the
:func:`observe` filling over the sensors and takes the actuator's ``land`` as land's; it checks no filling's type or
origin, so any object that offers what the slot's contract asks of it is bound.

A sensor offers ``claims`` (the declared variables it gives, none for every variable), ``name``, ``news(n)``,
``sense(key, n)`` and ``reports`` (the E_D kind it reports a change as, or none); an actuator offers ``land(i)``.
Two capabilities are optional, and a filling without one is bound as it is:

- ``apart()`` on a sensor returns an independent copy of it with its own memory. :func:`observe` offers its own
  ``apart`` when every sensor does, and the listing then reads through it, so that looking leaves every memory
  as it was; with no ``apart`` the listing reads the filling as given (:mod:`logical.listing`).
- ``clocks`` on an actuator names the variables whose tokens count reads and so take no part in its stale test:
  :func:`bind` sets it, on a copy, from the claims of the :class:`ClockSensor` objects.

The emulated world below is a test aid, bound like any other filling:

- a :class:`Plant`: it holds the true state of the domain's variables (each with a token), steps by a declared
  dynamics, supplies the disturbance (the outside change w and the systems' disposition, as
  :class:`~functional.base.Shock`) to the disturbance input, and applies landed writes as declared, or, by option,
  departs from them;
- :class:`Sensor` objects, bound apart from the plant: each reads the plant through a view and returns the
  records observe asks for. A fault (:mod:`logical.faults`) is put on one sensor alone; the others keep reading
  the truth. Two sensors may read one plant variable from different sources;
- an :class:`Actuator`: land, bound to the plant, which stale-tests by tokens (spec 4.2, 4.9) and writes.

:class:`Plant` itself is exact (still, and landing writes as declared), as the R-2 equivalence runs need it.
:func:`emulated_world` is the emulated world of the battery: a plant that drifts (a seeded dynamics) and whose
landed writes depart from the declared ones (a seeded, bounded deviation), both ON by default (D-4).

The faults, drift and departure are in :mod:`logical.faults`, the clock sensor, the custodian's stamper and the
duration form in :mod:`logical.clock`; this module re-exports them.

The stale test is spec 4.2's land, written out here: the functional examples keep theirs private.
"""

from __future__ import annotations

import copy
from collections.abc import Callable, Collection, Iterable, Mapping
from dataclasses import dataclass, field, replace

from functional import base as ex
from functional.base import HeldState, Outcome, Permit, Read, Shock

from logical import components
from logical.clock import (
    ClockSensor,
    Stamper,
    TimedEnvelope,
    clock_sensor,
    duration_iso,
    parse_duration,
)
from logical.declarations import A_Y, ClassDecl
from logical.faults import (
    Bias,
    Dropout,
    Fault,
    Key,
    Noise,
    Stuck,
    departing,
    drifting,
)

__all__ = [
    "NOT_WRITTEN",
    "Actuator",
    "Bias",
    "Bound",
    "ClockSensor",
    "Dropout",
    "Fault",
    "Key",
    "Noise",
    "Plant",
    "Sensor",
    "Stamper",
    "Stuck",
    "TimedEnvelope",
    "bind",
    "clock_sensor",
    "departing",
    "drifting",
    "duration_iso",
    "emulated_world",
    "observe",
    "parse_duration",
]

Fill = Callable[[Mapping[str, object]], dict]
NOT_WRITTEN = object()
"""A deviation's answer for a write that never reached the plant."""

# The emulated world.


class Plant:
    """The emulated world: the true state of the domain's variables, each record with a token.

    Parameters
    ----------
    state
        The initial values by ``(case, variable)``; each record starts at token 1.
    dynamics
        ``dynamics(values, t) -> changes``: how the world moves by itself at its ``t``-th disturbance
        (drift); none by default, so the plant is still unless a test supplies it.
    deviation
        ``deviation(key, declared, current) -> value``: what the plant takes of a declared write, or
        :data:`NOT_WRITTEN`; none by default, so landed writes are applied as declared.

    A subclass is another representation of the same world: it replaces :meth:`record`, :meth:`put` and
    :meth:`held`, and nothing else.
    """

    def __init__(
        self,
        state: Mapping[Key, object] | None = None,
        *,
        dynamics: Callable[[Mapping[Key, object], int], Mapping[Key, object]] | None = None,
        deviation: Callable[[Key, object, object], object] | None = None,
    ) -> None:
        self.dynamics, self.deviation, self.t = dynamics, deviation, 0
        self._rec: dict[Key, tuple[object, int]] = {}
        for key, value in (state or {}).items():
            self.put(key, value)

    def record(self, key: Key) -> tuple[object, int] | None:
        """The record's ``(value, token)``, none for a variable the world does not hold."""
        return self._rec.get(key)

    def put(self, key: Key, value: object) -> None:
        """Change a record: any change, a rewrite of the same value included, moves its token."""
        self._rec[key] = (value, self._rec.get(key, (None, 0))[1] + 1)

    def held(self) -> tuple[Key, ...]:
        """Every record held, in the order first held."""
        return tuple(self._rec)

    def snapshot(self) -> dict[Key, tuple[object, int]]:
        """The true state, each record with its token (the evaluator's ``world``)."""
        return {k: self.record(k) for k in self.held()}  # type: ignore[misc]

    def values(self) -> dict[Key, object]:
        """The true state, the values alone."""
        return {k: v for k, (v, _) in self.snapshot().items()}

    def disturbance(
        self, outside: Mapping[Key, object] | None = None, disposition: str = "answer"
    ) -> Shock:
        """The step's disturbance: the dynamics' drift and the test's outside change w, and the systems' disposition.

        The outside change overrides the drift where both name a record. Nothing is applied: the actuator's
        land applies the change (w is never overwritten by byoo's write).
        """
        self.t += 1
        drift = dict(self.dynamics(self.values(), self.t)) if self.dynamics else {}
        return Shock({**drift, **(outside or {})}, disposition)

    def apply(self, shock: Shock) -> None:
        """Apply an outside change."""
        for key, value in shock.change.items():
            self.put(key, value)

    def write(self, case: str, writes: Mapping[str, object]) -> None:
        """Apply landed writes to the case's variables: as declared, or as the deviation departs from them."""
        for var, declared in writes.items():
            key = (case, var)
            got = self.record(key)
            value = self.deviation(key, declared, got and got[0]) if self.deviation else declared
            if value is not NOT_WRITTEN:
                self.put(key, value)


def emulated_world(
    state: Mapping[Key, object] | None = None,
    *,
    drift: bool | Callable = True,
    depart: bool | Callable = True,
    rates: Mapping[Key, float] | float = 0.0,
    noise: float = 0.05,
    fraction: float = 0.05,
    seed: int = 0,
    lo: float | None = None,
) -> Plant:
    """The emulated world as a test should have it by default: drifting, and departing from declared writes (D-4).

    Both options are ON unless turned off (``drift=False``, ``depart=False``), or replaced by a dynamics or a
    deviation of the caller's own. ``Plant()`` itself stays exact: still, and landing writes as declared. The
    drift and the departure draw on generators seeded from ``seed`` (apart, so one does not move the other's).
    """
    dynamics = drifting(rates, noise=noise, seed=seed, lo=lo) if drift is True else drift or None
    deviation = departing(fraction, seed=seed + 1) if depart is True else depart or None
    return Plant(state, dynamics=dynamics, deviation=deviation)


# Sensors, bound apart from the plant.


def _record(plant: Plant, key: Key) -> tuple[object, int] | None:
    return plant.record(key)


@dataclass(frozen=True)
class Sensor:
    """A sensor: it reads the plant through a view and returns the records observe asks for.

    Parameters
    ----------
    name
        The record's source.
    plant
        The world it reads.
    reads
        The variables it gives, as the class declares them, each to the plant variable it reads; none: every
        variable, as itself. Two sensors may read one plant variable under different declared names.
    view
        ``view(plant, key) -> (value, token) | None``: how it looks at the plant; by default the plant's record.
    reports
        The E_D kind it reports a changed reading as (W-53), none to report nothing.
    fault
        A fault on this sensor alone (:meth:`faulted`).
    """

    name: str
    plant: Plant
    reads: Mapping[str, str] | None = None
    view: Callable[[Plant, Key], tuple[object, int] | None] | None = None
    reports: str | None = None
    fault: Fault | None = None
    seen: dict[Key, int] = field(default_factory=dict)
    """The adapter's memory: the token each reading had when it last looked."""

    def __post_init__(self) -> None:
        if self.reports and self.reads is None:
            raise ValueError(
                f"sensor {self.name!r} reports readings and so names the variables it reads"
            )

    @property
    def claims(self) -> frozenset[str] | None:
        """The declared variables it gives; none for every variable."""
        return None if self.reads is None else frozenset(self.reads)

    def read(self, key: Key, n: int) -> Read | None:
        """The record of ``(case, declared variable)`` at step ``n``, or none: not its variable, not held, dropped."""
        case, var = key
        if self.reads is not None and var not in self.reads:
            return None
        got = (self.view or _record)(
            self.plant, (case, var if self.reads is None else self.reads[var])
        )
        if got is None:
            return None
        record = Read(got[0], got[1], self.name, n)
        return self.fault.apply(key, record) if self.fault else record

    sense = read

    def faulted(self, fault: Fault) -> Sensor:
        """This sensor with a fault: a copy, so no other sensor and not this one is changed."""
        return replace(self, fault=fault, seen=dict(self.seen))

    def apart(self) -> Sensor:
        """An independent copy with its own memory (seen, fault state); the plant and the view are shared.

        The optional capability that lets a listing read apart: :func:`observe` offers its own ``apart`` when every
        sensor has one.

        Raises
        ------
        ValueError
            For a fault that cannot be deep-copied.
        """
        try:
            fault = copy.deepcopy(self.fault)
        except Exception as err:
            raise ValueError(
                f"sensor {self.name!r}: its fault cannot be deep-copied ({err}); a listing reads through a"
                " copy of the sensor, so a fault must hold nothing that cannot be copied (a lock, a generator)"
            ) from err
        return replace(self, seen=dict(self.seen), fault=fault)

    def news(self, n: int) -> list[Key]:
        """The declared records whose reading changed since the sensor last looked (a first look is no change)."""
        out: list[Key] = []
        for case, pvar in self.plant.held():
            for var in (v for v, p in (self.reads or {}).items() if p == pvar):
                if (r := self.read((case, var), n)) is None:
                    continue
                before = self.seen.get((case, var), r.token)
                self.seen[case, var] = r.token
                if before != r.token:
                    out.append((case, var))
        return sorted(out)


# Land, bound to the plant.


class Actuator:
    """Land bound to the plant: stale test by tokens, then the declared writes (spec 4.2, 4.9).

    Parameters
    ----------
    decl
        The class's declarations, which say what each action writes (Wr and the declared values).
    plant
        The world it writes.
    alias
        Each declared variable's plant variable where they differ (the readings' variable); identity by default.
    supply
        ``supply(plant, case, action, params) -> values``: the values of the variables an action writes where the
        systems, not the parameters, supply them (the declarations name the variables, not the values).
    """

    def __init__(
        self,
        decl: ClassDecl,
        plant: Plant,
        *,
        alias: Mapping[str, str] | None = None,
        supply: Callable[[Plant, str, str, Mapping[str, object]], Mapping[str, object]]
        | None = None,
    ) -> None:
        self.decl, self.plant, self.alias, self.supply = decl, plant, dict(alias or {}), supply
        self.clocks: frozenset[str] = (
            frozenset()
        )  # the variables clock sensors claim: bind sets them

    def _key(self, case: str, var: str) -> Key:
        return (case, self.alias.get(var, var))

    def _stale(self, reads: Mapping, held: HeldState) -> bool:
        index = None if held.y is None else held.y[1]
        token = lambda k: (r := self.plant.record(self._key(*k))) and r[1] or 0
        # a clock is no record of the world: its token counts reads, so it takes no part in the stale test.
        # So a permit whose guard reads a clock is outside Proposition 3: time of check is not time of use at
        # landing. A guard monotone in time is safe in one direction only (MUST check_up_due is safe; MUST NOT
        # past_deadline is unsafe). Recorded in boundaries.md section 7 (physical-level list).
        tokens = {k: t for k, t in reads.get("tokens", {}).items() if k[1] not in self.clocks}
        return (
            any(held.sigma.get(c) != at for c, at in reads.get("positions", {}).items())
            or any(token(k) != t for k, t in tokens.items())
            or any(index != v for v in reads.get("index", {}).values())
        )

    def land(self, i: Mapping[str, object]) -> dict:
        """Apply the outside change, then, on a permit, answer: cannot be determined, stale, or landed."""
        d, held, shock = i["decision"], i["held"], i["disturbance"]
        self.plant.apply(shock)  # w: outside change, never overwritten
        world = {"world": self.plant.snapshot()}
        if not isinstance(d, Permit):
            return {"answer": None, **world}
        if shock.disposition != "answer":
            return {"answer": Outcome("cannot be determined"), **world}
        if self._stale(d.reads, held):
            return {"answer": Outcome("stale"), **world}
        u = d.proposal
        names = self._written(u)
        if names:
            values = dict(self.decl.writes(u.action, u.params))
            missing = names - values.keys()
            if missing:
                supplied = (
                    self.supply(self.plant, u.case, u.action, u.params) if self.supply else {}
                )
                if lacking := missing - supplied.keys():
                    raise LookupError(
                        f"nothing supplies the value of {sorted(lacking)} for {u.action!r}"
                    )
                values |= {k: supplied[k] for k in missing}
            self.plant.write(u.case, {self.alias.get(k, k): values[k] for k in sorted(names)})
        kind = "landed" if names or u.action == A_Y else "no write"
        return {"answer": Outcome(kind, tuple(sorted(names))), "world": self.plant.snapshot()}

    def _written(self, u: ex.Act) -> frozenset[str]:
        a = self.decl.action(u.action)
        return a.written(u.params) if a and self.decl.coupled else frozenset()


# The seam.


class Bound(components.Declared):
    """A declared binding: the board of a class's declarations with its sensors, actuators and custodian filled."""


def observe(
    decl: ClassDecl, sensors: Collection, afforded: Callable[[ex.Act], bool] | None
) -> Fill:
    """observe's filling over the sensors: each record of ``decl.records`` from the sensor that claims its variable."""
    free = [s for s in sensors if s.claims is None]
    taken: dict[str, object] = {}
    for s in sensors:
        if s.claims is None and len(sensors) > 1:
            raise ValueError(
                f"sensor {s.name!r} claims every variable, and another sensor is bound"
            )
        for v in s.claims or ():
            if v in taken:
                raise ValueError(
                    f"the variable {v!r} is claimed by two sensors, {taken[v].name!r} and {s.name!r}"
                )
            taken[v] = s

    def sensor_of(var: str) -> object | None:
        return taken.get(var) or (free[0] if free else None)

    def apart() -> Fill:
        """An equivalent observe fill over copies of the sensors: reading it changes no memory of the originals."""
        return observe(decl, [s.apart() for s in sensors], afforded)

    def fill(i: Mapping[str, object]) -> dict:
        u, held = i["proposal"], i["held"]
        if u is None or ex.ended(i["after"]):
            return dict.fromkeys(("positions", "observation", "last", "afforded", "reports"))
        news = [(s, k) for s in sensors for k in s.news(held.n)]
        keys = {*decl.records(u.action, u.case, u.params, held.sigma), *(k for _, k in news)}
        reads = {k: r for k in sorted(keys) if (s := sensor_of(k[1])) and (r := s.sense(k, held.n))}
        reports = tuple(
            ex.Report(s.reports, c, {v: reads[c, v].value}) for s, (c, v) in news if (c, v) in reads
        )
        return {
            "positions": dict(held.sigma),
            "observation": reads,
            "afforded": afforded(u) if afforded else True,
            "last": held.y,
            "reports": reports,
        }

    if all(callable(getattr(s, "apart", None)) for s in sensors):
        fill.apart = apart  # the optional capability: offered only when every sensor has it
    return fill


def bind(
    decl: ClassDecl,
    sensors: Iterable,
    actuators: object,
    custodian: components.Custodian,
    *,
    processors: Fill | None = None,
    afforded: Callable[[ex.Act], bool] | None = None,
) -> Bound:
    """The class's declarations bound to a world: the board with its sensors, actuators and custodian.

    ``sensors`` is any collection of objects that offer ``claims``, ``name``, ``news``, ``sense`` and ``reports``
    (see the module's docstring); ``actuators`` is any object that offers ``land``. No filling's type or origin is
    checked: the claim checks of :func:`observe` are about the declarations. ``afforded`` is the systems' Aff_S,
    which observe reports.

    The clock exclusion is set from the sensors' claims: when the actuator has a ``clocks`` attribute, ``bind``
    sets it, on a copy so that the caller's actuator keeps its own, to the variables the :class:`ClockSensor`
    objects claim. An actuator without one is neither copied nor touched.

    Raises
    ------
    ValueError
        For a sensor that claims every variable beside another sensor, and two sensors that claim a variable.
    """
    sensors = tuple(sensors)
    if hasattr(actuators, "clocks"):
        actuators = copy.copy(actuators)  # the caller's actuator keeps its own clocks
        actuators.clocks = frozenset().union(
            *(s.claims for s in sensors if isinstance(s, ClockSensor))
        )
    b = components.board(
        decl,
        sensors=observe(decl, sensors, afforded),
        actuators=actuators.land,  # type: ignore[attr-defined]
        processors=processors,
        custodian=custodian,
    )
    return Bound(b.filling, b.by, b.binds, decl=b.decl)
