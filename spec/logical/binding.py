"""The binding seam: one class, bound to an emulated world in testing and to real sensors and actuators (WP14d-U9, G4, D-4).

A class's declarations are unchanged by what they are bound to. In testing the instance's slots are filled by

- a :class:`Plant`, the emulated world: it holds the true state of the domain's variables (each with a token),
  steps by a declared dynamics, supplies the disturbance (the outside change w and the systems' disposition, as
  :class:`~functional.base.Shock`) to the disturbance input, and applies landed writes as declared, or, by option,
  departs from them;
- :class:`Sensor` objects, bound apart from the plant: each reads the plant through a view and returns the
  records observe asks for. A fault (:class:`Stuck`, :class:`Bias`, :class:`Dropout`, :class:`Noise`) is put on one
  sensor alone; the others keep reading the truth. Two sensors may read one plant variable from different sources;
- an :class:`Actuator`: land, bound to the plant, which stale-tests by tokens (spec 4.2, 4.9) and writes.

:func:`bind` assembles :func:`logical.components.board` with them and marks the binding ``simulator``; a binding of
``flight`` is constructible only with an explicit mode and a :class:`RealSource` marker, and takes real fillings.

:class:`Plant` itself is exact (still, and landing writes as declared). The ready-made options are :func:`drifting`
(a seeded dynamics) and :func:`departing` (a seeded, bounded deviation of landed writes), and
:func:`emulated_world` makes a plant with both, ON by default (D-4); the crew-in-the-loop battery uses it.

Time is a sensor: :class:`ClockSensor` reads an injectable source (byoo holds no clock of its own) as an ISO 8601
instant with offset. The custodian's :class:`Stamper` stamps each persisted entry's envelope with that time. The
functional :class:`~functional.base.Envelope` has no time field (its index ``n`` is the time of spec 2.4), so the
stamp is a copy of the envelope as a :class:`TimedEnvelope` (one more field) whose hash and id are recomputed over
it; functional is not edited.

The stale test is spec 4.2's land, written out here: the functional examples keep theirs private.
"""

from __future__ import annotations

import hashlib
import json
import random
from collections.abc import Callable, Collection, Iterable, Mapping
from dataclasses import dataclass, field, fields, replace
from datetime import datetime
from typing import Protocol

from functional import base as ex
from functional.base import HeldState, Outcome, Permit, Read, Shock

from logical import components
from logical.declarations import A_Y, ClassDecl

Key = tuple[str, str]
"""A record's key: the case and the variable."""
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


# Ready-made options of the emulated world: drift and departure (D-4).


def _numeric(value: object) -> bool:
    return isinstance(value, int | float) and not isinstance(value, bool)


def drifting(
    rates: Mapping[Key, float] | float = 0.0,
    *,
    noise: float = 0.05,
    seed: int = 0,
    lo: float | None = None,
) -> Callable[[Mapping[Key, object], int], dict[Key, object]]:
    """A dynamics that moves domain values each time the world is stepped: a rate and seeded noise.

    Parameters
    ----------
    rates
        The change per step by ``(case, variable)``; or one rate for every numeric record held.
    noise
        The standard deviation of a Gaussian added to each moved value, from a generator seeded by ``seed``.
    lo
        A floor the moved value does not go below, none for no floor.

    Returns
    -------
    Callable
        ``dynamics(values, t) -> changes``, for :class:`Plant`'s ``dynamics``: the moved values of the records
        that move; a record that is not a number does not move.
    """
    rng = random.Random(seed)

    def dynamics(values: Mapping[Key, object], t: int) -> dict[Key, object]:
        moving = {k: r for k, r in rates.items()} if isinstance(rates, Mapping) else None
        out: dict[Key, object] = {}
        for key, value in values.items():
            if not _numeric(value) or (moving is not None and key not in moving):
                continue
            rate = moving[key] if moving is not None else rates
            moved = value + rate + (rng.gauss(0.0, noise) if noise else 0.0)
            out[key] = moved if lo is None else max(lo, moved)
        return out

    return dynamics


def departing(
    fraction: float = 0.05, *, seed: int = 0, variables: Collection[str] | None = None
) -> Callable[[Key, object, object], object]:
    """A deviation by which a landed write departs from the declared one by a bounded fraction, seeded.

    A declared number ``v`` lands as ``v * (1 + e)`` with ``e`` uniform on ``[-fraction, fraction]``; a value
    that is not a number, and a variable outside ``variables`` (when given), lands as declared.

    Raises
    ------
    ValueError
        For a ``fraction`` that is negative.
    """
    if fraction < 0:
        raise ValueError(f"a departure is a non-negative fraction, not {fraction}")
    rng = random.Random(seed)

    def deviation(key: Key, declared: object, current: object) -> object:
        if not _numeric(declared) or (variables is not None and key[1] not in variables):
            return declared
        return declared * (1.0 + rng.uniform(-fraction, fraction))

    return deviation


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


# Faults, each on one sensor.


class Fault(Protocol):
    """A fault of one sensor: what it makes of a record it read, or none for no read."""

    def apply(self, key: Key, record: Read, n: int) -> Read | None: ...


def _number(value: object) -> float:
    if isinstance(value, bool) or not isinstance(value, int | float):
        raise TypeError(f"a numeric fault cannot act on {value!r}")
    return value


@dataclass
class Stuck:
    """The sensor keeps the first record it read (with its token), or ``at`` where that is given."""

    at: object = None
    held: dict[Key, Read] = field(default_factory=dict)

    def apply(self, key: Key, record: Read, n: int) -> Read:
        if key not in self.held:
            self.held[key] = record if self.at is None else replace(record, value=self.at)
        return replace(self.held[key], time=record.time)


@dataclass
class Bias:
    """The sensor reads ``offset`` too high, with the true token."""

    offset: float

    def apply(self, key: Key, record: Read, n: int) -> Read:
        return replace(record, value=_number(record.value) + self.offset)


@dataclass
class Dropout:
    """The sensor gives no record: always (``rate`` 1), or with that probability, from a seeded generator."""

    rate: float = 1.0
    seed: int = 0

    def __post_init__(self) -> None:
        if not 0.0 <= self.rate <= 1.0:
            raise ValueError(f"a dropout rate is a probability, not {self.rate}")
        self._rng = random.Random(self.seed)

    def apply(self, key: Key, record: Read, n: int) -> Read | None:
        return None if self._rng.random() < self.rate else record


@dataclass
class Noise:
    """The sensor adds Gaussian noise of standard deviation ``sigma``, from a seeded generator."""

    sigma: float
    seed: int = 0

    def __post_init__(self) -> None:
        self._rng = random.Random(self.seed)

    def apply(self, key: Key, record: Read, n: int) -> Read:
        return replace(record, value=_number(record.value) + self._rng.gauss(0.0, self.sigma))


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
        return self.fault.apply(key, record, n) if self.fault else record

    sense = read

    def faulted(self, fault: Fault) -> Sensor:
        """This sensor with a fault: a copy, so no other sensor and not this one is changed."""
        return replace(self, fault=fault, seen=dict(self.seen))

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
        # a clock is no record of the world: its token counts reads, so it takes no part in the stale test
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


# Time is a sensor.


@dataclass
class ClockSensor:
    """A clock read as a sensor: the instant, ISO 8601 with its offset, from a source the caller injects.

    byoo has no clock: ``source`` is the ontologies' (a test's emulated clock, operation's real one). A class
    binds it through observe like any sensor, reading the variable ``variable`` of any case.
    """

    source: Callable[[], datetime]
    variable: str = "clock"
    name: str = "clock"
    plant: None = None
    reports: None = None
    count: int = 0

    @property
    def claims(self) -> frozenset[str]:
        return frozenset({self.variable})

    def instant(self) -> str:
        """The source's instant, ISO 8601 with offset; an instant with none is no instant."""
        at = self.source()
        if at.tzinfo is None or at.utcoffset() is None:
            raise ValueError(f"the clock gave {at!r}, which has no offset: ISO 8601 needs one")
        return at.isoformat()

    def read(self, n: int) -> Read:
        """A read at step ``n``: each read is a new record, so its token advances."""
        self.count += 1
        return Read(self.instant(), self.count, self.name, n)

    def sense(self, key: Key, n: int) -> Read | None:
        """As a sensor of observe: the clock for the declared variable, of any case."""
        return self.read(n) if key[1] == self.variable else None

    def news(self, n: int) -> list[Key]:
        return []


def clock_sensor(source: Callable[[], datetime], variable: str = "clock") -> ClockSensor:
    """The clock sensor over ``source``, which the caller must give."""
    return ClockSensor(source, variable)


@dataclass(frozen=True)
class TimedEnvelope(ex.Envelope):
    """The envelope with the time the custodian's clock sensor stamped (ISO 8601 with offset)."""

    time: str = ""


def _dump(v: object) -> str:
    return json.dumps(v, separators=(",", ":"), allow_nan=False)


class Stamper:
    """The custodian's clock sensor, as a fitting: it stamps each entry's envelope with the time and re-hashes.

    The instance's own stores keep the entries it persisted, unstamped; the stamped copies are what the
    persistence and pipeline fills return, and what :attr:`entries` keeps.
    """

    def __init__(self, clock: ClockSensor) -> None:
        self.clock, self._entries = clock, []

    @property
    def entries(self) -> tuple[ex.Entry, ...]:
        """Every entry stamped, in order."""
        return tuple(self._entries)

    def stamp(self, z: ex.Entry) -> ex.Entry:
        """A copy of the entry whose envelope carries the time; its hash and id cover it, so :func:`intact` holds."""
        env = TimedEnvelope(
            **{f.name: getattr(z.env, f.name) for f in fields(ex.Envelope)},
            time=self.clock.instant(),
        )
        covered = [
            [f.name, getattr(env, f.name)] for f in fields(env) if f.name not in ("id", "hash")
        ]
        h = hashlib.sha256(_dump(ex.canonical([covered, z.payload])).encode()).hexdigest()
        out = ex.Entry(replace(env, id=f"z-{h[:16]}", hash=h), z.payload)
        self._entries.append(out)
        return out

    def stamped(self, fill: Fill) -> Fill:
        """A persistence or pipeline fill whose entries come out stamped."""

        def run(i: Mapping[str, object]) -> dict:
            out = fill(i)
            return out | {"entries": tuple(self.stamp(z) for z in out["entries"])}

        return run

    def custodian(self, c: components.Custodian) -> components.Custodian:
        """The custodian with its storage adapters stamping; the authority is as it was."""
        return components.Custodian(
            c.identify,
            c.persist and self.stamped(c.persist),
            c.pipeline and self.stamped(c.pipeline),
        )


# The seam.


@dataclass(frozen=True)
class RealSource:
    """The marker of real sensors and actuators: what they are (a plant, a station), named by the caller."""

    name: str


@dataclass(frozen=True)
class Bound(components.Declared):
    """A declared binding with its mode: ``simulator`` (emulated fittings) or ``flight`` (real ones, marked)."""

    mode: str = "simulator"
    real_source: RealSource | None = None


MODES = ("simulator", "flight")


def assert_simulator(binding: object) -> None:
    """Raise AssertionError unless the binding was made by :func:`bind` as a simulator with no real source."""
    if getattr(binding, "mode", None) != "simulator" or getattr(binding, "real_source", None):
        raise AssertionError(f"not a simulator binding: mode {getattr(binding, 'mode', None)!r}")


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

    return fill


def bind(
    decl: ClassDecl,
    plant: Plant | None,
    sensors: Iterable | Fill,
    actuators: Actuator | Fill,
    custodian: components.Custodian,
    mode: str = "simulator",
    *,
    real_source: RealSource | None = None,
    processors: Fill | None = None,
    afforded: Callable[[ex.Act], bool] | None = None,
) -> Bound:
    """The class's declarations bound to a world: the board with its sensors, actuators and custodian, marked.

    In ``simulator`` (the default, and every battery binding) ``sensors`` are :class:`Sensor` or
    :class:`ClockSensor` objects and ``actuators`` an :class:`Actuator`, all of the one ``plant``; ``afforded`` is
    the systems' Aff_S, which observe reports. In ``flight``, which needs ``mode="flight"`` and a ``real_source``
    marker, there is no plant and ``sensors`` and ``actuators`` are the real fillings of observe and land.

    Raises
    ------
    ValueError
        For a mode that is neither, a flight with no marker or with a plant, a marker in a simulator, a
        simulator given real fillings or a fitting of another plant, and two sensors that claim a variable.
    """
    if mode not in MODES:
        raise ValueError(f"mode {mode!r} is not one of {MODES}")
    if mode == "flight":
        if real_source is None:
            raise ValueError("a flight binding names its real source: pass a RealSource marker")
        if plant is not None:
            raise ValueError("a flight binding has no plant: the world is real")
        observing, landing = sensors, actuators
    else:
        if real_source is not None:
            raise ValueError("a real source marks a flight binding, and this is a simulator")
        if callable(sensors) or not isinstance(actuators, Actuator):
            raise ValueError(
                "a simulator binds emulated sensors and an actuator, not real fillings"
            )
        sensors = tuple(sensors)
        if any(getattr(s, "plant", plant) not in (plant, None) for s in (*sensors, actuators)):
            raise ValueError(
                "a simulator's sensors and actuator read and write one plant, not another plant"
            )
        actuators.clocks = frozenset().union(
            *(s.claims for s in sensors if isinstance(s, ClockSensor))
        )
        observing, landing = observe(decl, sensors, afforded), actuators.land
    b = components.board(
        decl, sensors=observing, actuators=landing, processors=processors, custodian=custodian
    )
    return Bound(b.filling, b.by, b.binds, decl=b.decl, mode=mode, real_source=real_source)
