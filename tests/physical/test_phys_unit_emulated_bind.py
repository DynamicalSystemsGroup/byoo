"""The physical kit's ``emulated_bind`` binds the kit's own fillings and refuses any other.

``bind`` checks no filling's type or origin, so the guarantee that no case reaches a real system of record lives in the
kit's helper: it asserts every sensor is the kit's ``Sensor`` or ``ClockSensor`` and the actuator the kit's
``Actuator`` with its own ``actuate``.
"""

from __future__ import annotations

from types import SimpleNamespace

import phys_kit as kit
import pytest
from functional.base import Read
from functional.examples import sensing as sx
from logical import binding as bd
from logical import components
from logical.examples import sensing as ls
from support.world import Actuator, EmulatedWorld, Sensor, resolution_instant


def _custodian():
    post = sx.Post()
    return components.Custodian(post.identify, None, post.ledger_pipeline)


def test_the_kits_emulated_bind_refuses_a_stand_in_and_binds_the_kits_own():
    decl, world = ls.watch(), EmulatedWorld({("c1", "level"): 1.0})
    sensor, actuator = Sensor("s", world, procedure="emulated read"), Actuator(decl, world)
    assert isinstance(kit.emulated_bind(decl, [sensor], actuator, _custodian()), bd.Bound)
    stand_in_sensor = SimpleNamespace(
        name="x",
        procedure="x",
        claims=None,
        reports=None,
        sense=lambda k, n: Read(1, 1, "x", n, "x", resolution_instant(n)),
        news=lambda n: [],
    )
    stand_in_actuator = SimpleNamespace(actuate=lambda i: {"move_result": None, "world": {}})

    class Faking(Sensor):
        pass

    class Overriding(Actuator):
        def actuate(self, i):
            return {"move_result": None, "world": {}}

    for sensors, filling in (
        ([stand_in_sensor], actuator),
        ([sensor], stand_in_actuator),
        (
            [Faking("s", world, procedure="emulated read")],
            actuator,
        ),  # a subclass of the kit's sensor
        ([sensor], Overriding(decl, world)),  # an actuate method that is not the kit's
    ):
        with pytest.raises(AssertionError):
            kit.emulated_bind(decl, sensors, filling, _custodian())
