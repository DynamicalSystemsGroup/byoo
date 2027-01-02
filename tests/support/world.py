"""The emulated world: its true state, sensors that read it and an actuator that writes it.

A test aid, bound like any other filling (:func:`logical.binding.bind` checks no filling's type or origin):

- an :class:`EmulatedWorld`: it holds the true state of the domain's variables (each with a token), advances by a declared
  dynamics, supplies the disturbance (the outside change w and the disposition of the systems of record, as
  :class:`~functional.base.Shock`) to the disturbance input, and applies actuated writes as declared, or, by option,
  departs from them;
- :class:`Sensor` objects, bound apart from the emulated world: each reads the emulated world through a view and returns the
  records observation asks for. A fault (:mod:`support.faults`) is put on one sensor alone; the others keep reading
  the truth. Two sensors may read one variable of the emulated world from different sources;
- an :class:`Actuator`: actuate, bound to the emulated world, which stale-tests by tokens (spec 4.2, 4.9) and writes.

:class:`EmulatedWorld` itself is exact (still, and actuating writes as declared), as the R-2 equivalence runs need it.
:func:`emulated_world` is the emulated world of the battery: an emulated world that drifts (a seeded dynamics) and whose
actuated writes depart from the declared ones (a seeded, bounded deviation), both ON by default (D-4).

The stale test is spec 4.2's actuate, written out here: the functional examples keep theirs private.
"""

from __future__ import annotations

import copy
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field, replace

from functional import base as ex
from functional.base import HeldState, MoveResult, Permissible, Read, Shock, instant
from logical.declarations import GameDeclaration, Key

from support.faults import Fault, departing, drifting

NOT_WRITTEN = object()
"""A deviation's move result for a write that never reached the emulated world."""

# The emulated world.


class EmulatedWorld:
    """The emulated world: the true state of the domain's variables, each record with a token.

    Parameters
    ----------
    state
        The initial values by ``(case, variable)``; each record starts at token 1.
    dynamics
        ``dynamics(values, t) -> changes``: how the world moves by itself at its ``t``-th disturbance
        (drift); none by default, so the emulated world is still unless a test supplies it.
    deviation
        ``deviation(key, declared, current) -> value``: what the emulated world takes of a declared write, or
        :data:`NOT_WRITTEN`; none by default, so actuated writes are applied as declared.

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
        self, outside: Mapping[Key, object] | None = None, disposition: str = "receipt"
    ) -> Shock:
        """The resolution's disturbance: the dynamics' drift and the test's outside change w, and the disposition of the systems of record.

        The outside change overrides the drift where both name a record. Nothing is applied: the actuator's
        actuate applies the change (w is never overwritten by byoo's write).
        """
        self.t += 1
        drift = dict(self.dynamics(self.values(), self.t)) if self.dynamics else {}
        return Shock({**drift, **(outside or {})}, disposition)

    def apply(self, shock: Shock) -> None:
        """Apply an outside change."""
        for key, value in shock.change.items():
            self.put(key, value)

    def write(self, case: str, writes: Mapping[str, object]) -> None:
        """Apply actuated writes to the case's variables: as declared, or as the deviation departs from them."""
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
) -> EmulatedWorld:
    """The emulated world as a test should have it by default: drifting, and departing from declared writes (D-4).

    Both options are ON unless turned off (``drift=False``, ``depart=False``), or replaced by a dynamics or a
    deviation of the caller's own. ``EmulatedWorld()`` itself stays exact: still, and actuating writes as declared. The
    drift and the departure draw on generators seeded from ``seed`` (apart, so one does not move the other's).
    """
    dynamics = drifting(rates, noise=noise, seed=seed, lo=lo) if drift is True else drift or None
    deviation = departing(fraction, seed=seed + 1) if depart is True else depart or None
    return EmulatedWorld(state, dynamics=dynamics, deviation=deviation)


# Sensors, bound apart from the emulated world.


def _record(world: EmulatedWorld, key: Key) -> tuple[object, int] | None:
    return world.record(key)


resolution_instant = instant
"""The emulated world's instant at resolution ``n``: the spec's own :func:`functional.base.instant`, one for both."""


@dataclass(frozen=True)
class Sensor:
    """A sensor: it reads the emulated world through a view and returns the records observation asks for.

    Parameters
    ----------
    name
        The record's source.
    world
        The emulated world it reads.
    reads
        The variables it gives, as the game declares them, each to the variable of the emulated world it reads; none: every
        variable, as itself. Two sensors may read one variable of the emulated world under different declared names.
    view
        ``view(world, key) -> (value, token) | None``: how it looks at the emulated world; by default its record.
    reports
        The E_D kind it reports a changed reading as (W-53), none to report nothing.
    fault
        A fault on this sensor alone (:meth:`faulted`).
    procedure
        The procedure it declares, a name (C-B1.13), required: a sensor made with none is refused, and one set to none
        or empty is refused at assembly. A fixture's procedure is an example's choice.
    clock
        ``clock(n) -> str``: the time it took the reading at resolution ``n``, ISO 8601 with offset. By default the
        time is that of the emulated world's own resolution: the spec's :func:`functional.base.instant`, so every kit sensor
        supplies a time and none is a stub that omits it.
    """

    name: str
    world: EmulatedWorld
    reads: Mapping[str, str] | None = None
    view: Callable[[EmulatedWorld, Key], tuple[object, int] | None] | None = None
    reports: str | None = None
    fault: Fault | None = None
    procedure: str = field(kw_only=True)
    clock: Callable[[int], str] | None = None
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
        """The record of ``(case, declared variable)`` at resolution ``n``, or none: not its variable, not held, dropped."""
        case, var = key
        if self.reads is not None and var not in self.reads:
            return None
        got = (self.view or _record)(
            self.world, (case, var if self.reads is None else self.reads[var])
        )
        if got is None:
            return None
        taken = (self.clock or resolution_instant)(n)
        record = Read(got[0], got[1], self.name, n, self.procedure, taken)
        return self.fault.apply(key, record) if self.fault else record

    sense = read

    def faulted(self, fault: Fault) -> Sensor:
        """This sensor with a fault: a copy, so no other sensor and not this one is changed."""
        return replace(self, fault=fault, seen=dict(self.seen))

    def apart(self) -> Sensor:
        """An independent copy with its own memory (seen, fault state); the emulated world and the view are shared.

        The optional capability that lets a listing read apart: :func:`observation` offers its own ``apart`` when every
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
        for case, pvar in self.world.held():
            for var in (v for v, p in (self.reads or {}).items() if p == pvar):
                if (r := self.read((case, var), n)) is None:
                    continue
                before = self.seen.get((case, var), r.token)
                self.seen[case, var] = r.token
                if before != r.token:
                    out.append((case, var))
        return sorted(out)


# Actuate, bound to the emulated world.


class Actuator:
    """Actuate bound to the emulated world: stale test by tokens, then the declared writes (spec 4.2, 4.9).

    Parameters
    ----------
    decl
        The game's declarations, which say what each action writes (Wr and the declared values).
    world
        The emulated world it writes.
    alias
        The variable of the emulated world that each declared variable reads, where they differ; identity by default.
    supply
        ``supply(world, case, action, params) -> values``: the values of the variables an action writes where the
        systems of record, not the parameters, supply them (the declarations name the variables, not the values).
        One that raises an ``Exception`` or gives no mapping leaves the move queued and the case unwritten (C-B1.14).
    """

    def __init__(
        self,
        decl: GameDeclaration,
        world: EmulatedWorld,
        *,
        alias: Mapping[str, str] | None = None,
        supply: Callable[[EmulatedWorld, str, str, Mapping[str, object]], Mapping[str, object]]
        | None = None,
    ) -> None:
        self.decl, self.world, self.alias, self.supply = (
            decl,
            world,
            dict(alias or {}),
            supply,
        )
        self.clocks: frozenset[str] = (
            frozenset()
        )  # the variables clock sensors claim: bind sets them

    def _key(self, case: str, var: str) -> Key:
        return (case, self.alias.get(var, var))

    def _stale(self, reads: Mapping, held: HeldState) -> bool:
        index = None if held.y is None else held.y[1]
        token = lambda k: (r := self.world.record(self._key(*k))) and r[1] or 0
        # a clock is no record of the world: its token counts reads, so it takes no part in the stale test.
        # So a permissible decision whose guard reads a clock is outside Proposition 3: time of check is not time of use at
        # actuation. A guard monotone in time is safe in one direction only (MUST check_up_due is safe; MUST NOT
        # past_deadline is unsafe). Recorded in boundaries.md section 7 (physical-level list).
        tokens = {k: t for k, t in reads.get("tokens", {}).items() if k[1] not in self.clocks}
        return (
            any(held.sigma.get(c) != at for c, at in reads.get("positions", {}).items())
            or any(token(k) != t for k, t in tokens.items())
            or any(index != v for v in reads.get("index", {}).values())
        )

    def actuate(self, i: Mapping[str, object]) -> dict:
        """Apply the outside change, then, on a permissible decision, give the move result: queued where the systems of record return no receipt, stale, or applied."""
        d, held, shock = i["decision"], i["held"], i["disturbance"]
        self.world.apply(shock)  # w: outside change, never overwritten
        world_state = {"world": self.world.snapshot()}
        if not isinstance(d, Permissible):
            return {"move_result": None, **world_state}
        u = d.move
        names, changes = self._written(u), ()
        before, after = held.sigma.get(u.case), None
        if u.case is not None and (a := self.decl.action(u.action)) and a.kind == "write":
            after = self.decl.tau(u.action, before, u.params)  # τ_a, as advance applies it
        assesses = (
            self.decl.metric is not None and self.decl.action(u.action) is None
        )  # the metric part supplies it
        change = ex.declared_change(dict.fromkeys(names), after, assesses)
        kind = ex.actuation_state(
            bool(change), shock.disposition != "receipt", self._stale(d.reads, held)
        )
        if kind != "applied":
            return {"move_result": MoveResult(kind), **world_state}
        if names:
            state = {k: v for (c, k), v in self.world.values().items() if c == u.case}
            values = dict(self.decl.writes(u.action, u.params, state, held.n))
            if values and self.decl.action(u.action).update:
                changes = (ex.Change("move", u.case, dict(values), held.n),)
            missing = names - values.keys()
            if missing:
                try:
                    supplied = (
                        self.supply(self.world, u.case, u.action, u.params) if self.supply else {}
                    )
                except Exception:  # noqa: BLE001  (no answer: cannot be determined)
                    supplied = None
                if not isinstance(supplied, Mapping):  # no receipt made up, no write (C-B1.14)
                    kind = ex.actuation_state(bool(change), True, False)  # as "no receipt"
                    return {"move_result": MoveResult(kind), "world": self.world.snapshot()}
                if lacking := missing - supplied.keys():
                    raise LookupError(
                        f"nothing supplies the value of {sorted(lacking)} for {u.action!r}"
                    )
                values |= {k: supplied[k] for k in missing}
            self.world.write(u.case, {self.alias.get(k, k): values[k] for k in sorted(names)})
        return {
            "move_result": MoveResult(kind, tuple(sorted(names)), changes),
            "world": self.world.snapshot(),
        }

    def _written(self, u: ex.Act) -> frozenset[str]:
        a = self.decl.action(u.action)
        return a.written(u.params) if a and self.decl.coupled else frozenset()
