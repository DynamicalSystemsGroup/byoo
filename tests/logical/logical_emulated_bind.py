"""The one way the battery binds a class: over the kit's own emulated fillings, and only those.

``logical.binding.bind`` checks no filling's type or origin, so a test that reaches the real world could be
written. The guarantee that no battery test does lives here: :func:`emulated_bind` asserts that every sensor is the
kit's ``Sensor`` or ``ClockSensor`` and the actuator the kit's ``Actuator`` with its own ``land``, then binds.
``conftest.py`` offers it as the fixture of the same name; a case that is not a test function (a class that builds a
run) imports it from here.
"""

from __future__ import annotations

from logical import binding as bd
from support.world import Actuator, Sensor


def emulated_bind(decl, sensors, actuators, custodian, **kwargs) -> bd.Bound:
    """``bind`` for a battery test: the arguments of :func:`logical.binding.bind`, over the kit's fillings only.

    Raises
    ------
    AssertionError
        For a sensor that is not exactly a kit ``Sensor`` or ``ClockSensor``, and for an actuator that is not a kit
        ``Actuator`` whose ``land`` is the kit's own (a subclass that overrides it could write to a real world).
    """
    sensors = tuple(sensors)
    if not all(type(s) in (Sensor, bd.ClockSensor) for s in sensors):
        raise AssertionError(
            "the battery binds the kit's Sensor or ClockSensor objects, not other sensors"
        )
    if not isinstance(actuators, Actuator) or type(actuators).land is not Actuator.land:
        raise AssertionError(
            "the battery binds the kit's Actuator with its own land, not another actuator"
        )
    return bd.bind(decl, sensors, actuators, custodian, **kwargs)
