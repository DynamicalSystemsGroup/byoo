"""Helpers the listing tests share (WP14d-U31): sensor memory, and the cases whose sensors a test keeps.

A listing evaluation must leave every sensor's memory as it found it (I-5). A test compares that memory through
sensors it builds and keeps, never by reading them out of a binding's closure.
"""

from __future__ import annotations

import types
from random import Random

from functional.base import HeldState, Pos
from functional.evaluate import Evaluator
from functional.examples import sensing as sx
from logical import binding as bd
from logical import components
from logical.components import BASE
from logical.examples import sensing as ls
from logical.examples import tuning as tu
from logical_emulated_bind import emulated_bind
from test_logical_binding import JUMP, ask
from test_logical_fa1_crew_loop import Rig
from test_logical_fa1_crew_loop import world as tuning_world


def memory(obj, _seen=None):
    """Everything an object keeps, read generically: its attributes, recursively; a generator by its state.

    Functions, classes and modules are compared by identity (what they are, not what they hold).
    """
    seen = _seen if _seen is not None else set()
    if isinstance(obj, Random):
        return obj.getstate()
    if isinstance(obj, int | float | str | bytes | bool | type(None)):
        return obj
    if isinstance(obj, types.FunctionType | types.MethodType | types.BuiltinFunctionType | type):
        return ("callable", id(obj))
    if id(obj) in seen:
        return ("cycle", id(obj))
    seen = seen | {id(obj)}
    if isinstance(obj, dict):
        return {k: memory(v, seen) for k, v in obj.items()}
    if isinstance(obj, list | tuple | set | frozenset):
        return (type(obj).__name__, [memory(v, seen) for v in obj])
    if hasattr(obj, "__dict__"):
        return (type(obj).__name__, {k: memory(v, seen) for k, v in vars(obj).items()})
    return repr(obj)


def sensing_kept():
    """The sensing class bound over sensors the test keeps: (plant, binding, sensors)."""
    plant = bd.Plant({("c1", "level"): 10.0, ("c1", "accepted"): 10.0})
    a = bd.Sensor("sensor a", plant, {"reading_a": "level"}, reports="reading reported")
    b = bd.Sensor("sensor b", plant, {"reading_b": "level"}, reports="reading reported")
    record = bd.Sensor("watch record", plant, {"accepted": "accepted"})
    decl = ls.watch()
    act = bd.Actuator(
        decl,
        plant,
        alias={"reading_a": "level", "reading_b": "level"},
        supply=lambda p, case, action, params: {"accepted": p.values()[(case, "level")]},
    )
    post = sx.Post()
    custodian = components.Custodian(post.identify, None, post.logging_pipeline)
    sensors = [a, b, record]
    return plant, emulated_bind(decl, sensors, act, custodian), sensors


def sensing_to_flag():
    plant, binding, sensors = sensing_kept()
    ev = Evaluator(binding, **BASE)
    x = {"world": plant.snapshot(), "held": HeldState({"c1": Pos("monitoring")})}
    x, _ = ev.step(x, ask("accept", plant.disturbance(outside=JUMP)))
    return plant, binding, ev, x, sensors


def sensing_case():
    """(binding, state, credential, sensors): news pending that no sensor has looked at."""
    plant, binding, _, x, sensors = sensing_to_flag()
    plant.put(("c1", "level"), 99.0)
    return binding, x, "tok-wes", sensors


def tuning_kept(*make):
    """The tuning rig bound over sensors the test makes and keeps: ``make(plant)`` each; (binding, state, token, sensors)."""
    plant = tuning_world(seed=3)
    sensors = [m(plant) for m in make]
    decl = tu.tuning()
    binding = emulated_bind(
        decl,
        sensors,
        bd.Actuator(decl, plant),
        components.Custodian(Rig().identify),
        processors=components.oracle_calls(tu.ORACLES),
    )
    x = {"world": plant.snapshot(), "held": HeldState({tu.CASE: Pos("holding")})}
    return binding, x, "tok-operator", sensors
