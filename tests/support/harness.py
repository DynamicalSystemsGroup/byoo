"""How a test binds and drives the emulated world: the one ``emulated_bind``, and ``actuate`` and ``permissible`` by hand.

``logical.binding.bind`` checks no filling's type or origin, so a test that reaches the real world could be written.
The guarantee that no test does lives here: :func:`emulated_bind` asserts that every sensor is the kit's ``Sensor``
or ``ClockSensor`` and the actuator the kit's ``Actuator`` with its own ``actuate``, then binds. The logical folder's
``conftest.py`` offers it as the fixture of the same name, and the physical folder's kit and the cases that are not
test functions import it from here.

:func:`actuate` and :func:`permissible` call an actuator's ``actuate`` on a decision made by hand, for the tests of the actuator
and of the clock exclusion in its stale test.
"""

from __future__ import annotations

from collections.abc import Collection

from functional.base import Act, HeldState, Permissible, Pos, Shock
from logical import binding as bd
from logical import components
from logical.declarations import GameDeclaration

from support.world import Actuator, Sensor


def emulated_bind(
    decl: GameDeclaration,
    sensors: Collection[object],
    actuators: object,
    custodian: components.Custodian,
    **kwargs: object,
) -> bd.Bound:
    """``bind`` for a test, over the kit's own fillings: any other sensor or actuator is refused.

    Takes the arguments of :func:`logical.binding.bind` (no emulated world: the fillings hold theirs).

    Raises
    ------
    AssertionError
        For a sensor that is not exactly a kit ``Sensor`` or ``ClockSensor``, and for an actuator that is not a kit
        ``Actuator`` whose ``actuate`` is the kit's own (a subclass that overrides it could write to a real world).
    """
    sensors = tuple(sensors)
    if not all(type(s) in (Sensor, bd.ClockSensor) for s in sensors):
        raise AssertionError(
            "a test binds the kit's Sensor or ClockSensor objects, not other sensors"
        )
    if not isinstance(actuators, Actuator) or type(actuators).actuate is not Actuator.actuate:
        raise AssertionError(
            "a test binds the kit's Actuator with its own actuate, not another actuator"
        )
    return bd.bind(decl, sensors, actuators, custodian, **kwargs)  # type: ignore[arg-type]


def actuate(actuator, decision, held=None, shock=None, world=None):
    return actuator.actuate(
        {
            "decision": decision,
            "held": held or HeldState({"c1": Pos("monitoring")}),
            "disturbance": shock or Shock(),
            "world": world or {},
        }
    )


def permissible(action="accept", case="c1", tokens=None, positions=None, index=None):
    reads = {"positions": positions or {case: Pos("monitoring")}, "tokens": tokens or {}}
    if index is not None:
        reads["index"] = index
    return Permissible(Act(action, case, {}), reads)
