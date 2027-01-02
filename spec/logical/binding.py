"""The binding seam: one game, bound to whatever fills its sensor and actuator slots (D-4).

A game's declarations are the same whatever they are bound to. :func:`bind` assembles
:func:`logical.components.board` from the declarations, the sensors, the actuators and the custodian, builds the
:func:`observation` filling over the sensors and takes the actuator's ``actuate`` as actuate's; it checks no filling's type or
origin, so any object that offers what the slot's contract asks of it is bound.

A sensor offers ``claims`` (the declared variables it gives, none for every variable), ``name``, ``news(n)``,
``sense(key, n)`` and ``reports`` (the E_D kind it reports a change as, or none); an actuator offers ``actuate(i)``.
Two capabilities are optional, and a filling without one is bound as it is:

- ``apart()`` on a sensor returns an independent copy of it with its own memory. :func:`observation` offers its own
  ``apart`` when every sensor does, and the listing then reads through it, so that looking leaves every memory
  as it was; with no ``apart`` the listing reads the filling as given (:mod:`logical.listing`).
- ``clocks`` on an actuator names the variables whose tokens count reads and so take no part in its stale test:
  :func:`bind` sets it, on a copy, from the claims of the :class:`ClockSensor` objects.

The clock sensor, the custodian's stamper and the duration form are in :mod:`logical.clock`; this module
re-exports them. The emulated world and its faults are test support and are not part of the specification.
"""

from __future__ import annotations

import copy
from collections.abc import Callable, Collection, Iterable, Mapping

from functional import base as ex

from logical import components
from logical.clock import (
    ClockSensor,
    Stamper,
    TimedEnvelope,
    clock_sensor,
    duration_iso,
    parse_duration,
)
from logical.declarations import GameDeclaration

__all__ = [
    "Bound",
    "ClockSensor",
    "Stamper",
    "TimedEnvelope",
    "bind",
    "clock_sensor",
    "duration_iso",
    "observation",
    "parse_duration",
]

Fill = Callable[[Mapping[str, object]], dict]

# The seam.


class Bound(components.Declared):
    """A declared binding: the board of a game's declarations with its sensors, actuators and custodian filled."""


def observation(
    decl: GameDeclaration, sensors: Collection, afforded: Callable[[ex.Act], bool] | None
) -> Fill:
    """observation's filling over the sensors: each record of ``decl.records`` from the sensor that claims its variable."""
    free = [s for s in sensors if s.claims is None]
    taken: dict[str, object] = {}
    for s in sensors:
        if not getattr(s, "procedure", None):
            raise ValueError(f"sensor {s.name!r} declares no procedure (C-B1.13)")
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

    def complete(s: object, r: ex.Read) -> ex.Read:
        """The reading as the sensor returned it; one without its time or procedure is a code failure (C-B1.5)."""
        for what, got in (("the time it took it", r.taken_at), ("its procedure", r.procedure)):
            if not got:
                raise ValueError(f"sensor {s.name!r} returned a reading without {what} (C-B1.5)")
        return r

    def apart() -> Fill:
        """An equivalent observation fill over copies of the sensors: reading it changes no memory of the originals."""
        return observation(decl, [s.apart() for s in sensors], afforded)

    def fill(i: Mapping[str, object]) -> dict:
        u, (held, stray) = (
            i["move"],
            ex.settle(i["held"], i.get("receipts", ())),
        )  # a late receipt settles first
        if u is None or ex.ended(i["after"]):
            none = dict.fromkeys(("positions", "observation", "last", "afforded")) | {"status": {}}
            return none | {"reports": ex.unmatched(stray) or None}
        news = [(s, k) for s in sensors for k in s.news(held.n)]
        keys = {*decl.records(u.action, u.case, u.params, held.sigma), *(k for _, k in news)}
        reads = {
            k: complete(s, r)
            for k in sorted(keys)
            if (s := sensor_of(k[1])) and (r := s.sense(k, held.n))
        }
        reports = tuple(
            ex.Report(s.reports, c, {v: reads[c, v].value}) for s, (c, v) in news if (c, v) in reads
        )
        reads, changes = decl.bearing(reads)  # the world model's observation update (C-P1.9)
        reports += changes + ex.unmatched(stray)
        return {
            "positions": dict(held.sigma),
            "observation": reads,
            "afforded": afforded(u) if afforded else True,
            "last": held.y,
            "reports": reports,
            "status": ex.status_of(held),
        }

    if all(callable(getattr(s, "apart", None)) for s in sensors):
        fill.apart = apart  # the optional capability: offered only when every sensor has it
    return fill


def bind(
    decl: GameDeclaration,
    sensors: Iterable,
    actuators: object,
    custodian: components.Custodian,
    *,
    oracle_calls: Fill | None = None,
    afforded: Callable[[ex.Act], bool] | None = None,
    handler: Callable | None = None,
) -> Bound:
    """The game's declarations bound to a world: the board with its sensors, actuators and custodian.

    ``sensors`` is any collection of objects that offer ``claims``, ``name``, ``news``, ``sense`` and ``reports``
    (see the module's docstring); ``actuators`` is any object that offers ``actuate``. No filling's type or origin is
    checked: the claim checks of :func:`observation` are about the declarations. ``afforded`` is the Aff_S of the systems of record,
    which observation reports. ``handler`` is the binding's handler of a guard that cannot be determined (C-B5.24),
    which :func:`logical.components.state_check` asks; the declarations name none, and with none a MUST refuses and
    a SHOULD warns.

    The clock exclusion is set from the sensors' claims: when the actuator has a ``clocks`` attribute, ``bind``
    sets it, on a copy so that the caller's actuator keeps its own, to the variables the :class:`ClockSensor`
    objects claim. An actuator without one is neither copied nor touched.

    Raises
    ------
    ValueError
        For a reading returned without its time or procedure (C-B1.5, at the read) and for a sensor that declares no procedure (C-B1.13), a sensor that claims every variable beside another
        sensor, and two sensors that claim a variable.
    """
    sensors = tuple(sensors)
    if hasattr(actuators, "clocks"):
        actuators = copy.copy(actuators)  # the caller's actuator keeps its own clocks
        actuators.clocks = frozenset().union(
            *(s.claims for s in sensors if isinstance(s, ClockSensor))
        )
    b = components.board(
        decl,
        sensors=observation(decl, sensors, afforded),
        actuators=actuators.actuate,  # type: ignore[attr-defined]
        oracle_calls=oracle_calls,
        custodian=custodian,
        handler=handler,
    )
    return Bound(b.filling, b.by, b.binds, decl=b.decl)
