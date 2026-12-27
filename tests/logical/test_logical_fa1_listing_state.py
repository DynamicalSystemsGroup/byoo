"""Listing evaluation changes no state (FA-1, I-5; WP14d-U25).

The listing is evaluated before the step on CL-5, so a read of the sensors that consumed their news (W-53) or
advanced any other memory of theirs would take from the step what it observes: the outside-change events and the
logging rules on them. The listing reads the records and leaves every sensor's memory as it found it.
"""

from __future__ import annotations

from random import Random

import pytest
from functional.base import HeldState, Pos
from functional.evaluate import Evaluator
from logical import binding as bd
from logical import listing
from logical.components import BASE
from test_logical_binding import JUMP, ask, sensing_parts
from test_logical_fa1_crew_loop import TOKEN as TUNING_TOKEN
from test_logical_fa1_crew_loop import Run as TuningRun
from test_logical_fa1_crew_loop import world as tuning_world
from test_logical_time import Run as TankRun


def memory(sensor) -> dict:
    """Everything a sensor keeps between looks: its tokens seen, its count, and its fault's state."""
    mem = {"seen": dict(getattr(sensor, "seen", {})), "count": getattr(sensor, "count", None)}
    fault = getattr(sensor, "fault", None)
    if fault is not None:
        mem["fault"] = {
            k: v.getstate() if isinstance(v, Random) else repr(v) for k, v in vars(fault).items()
        }
    return mem


def sensors_of(binding):
    """The sensors the binding's observe is filled over."""
    cells = dict(
        zip(
            binding.binds["observe"].__code__.co_freevars,
            (c.cell_contents for c in binding.binds["observe"].__closure__),
            strict=True,
        )
    )
    return cells["sensors"]


def events(v):
    return [e.kind for e in v["raise events.events"]]


def sensing_to_flag():
    plant, _, binding = sensing_parts()
    ev = Evaluator(binding, **BASE)
    x = {"world": plant.snapshot(), "held": HeldState({"c1": Pos("monitoring")})}
    x, _ = ev.step(x, ask("accept", plant.disturbance(outside=JUMP)))
    return plant, binding, ev, x


def test_the_listing_fed_step_raises_the_same_events_as_the_step_alone():
    """The probe: an outside change reported (W-53) is not swallowed when CL-5 is fed."""
    _, _, ev, x = sensing_to_flag()
    _, alone = ev.step(x, ask("flag"))
    _, binding, _, x2 = sensing_to_flag()
    i = ask("flag")
    _, fed = listing.run_with_listing(
        binding,
        x2,
        i["request"]["credential"],
        i["request"]["draft"],
        i["disturbance input"]["disturbance"],
    )
    assert events(fed) == events(alone)
    assert events(alone).count("reading reported") == 2
    assert fed["observe.reports"] == alone["observe.reports"]


def tank_case():
    run = TankRun()
    run.start()
    run.elapse(30)
    return run.binding, run.x, "tok-ops"


def tuning_case():
    run = TuningRun(tuning_world(seed=3))
    return run.binding, run.x, TUNING_TOKEN


def sensing_case():
    plant, binding, _, x = sensing_to_flag()
    plant.put(("c1", "level"), 99.0)  # news the sensors have not yet looked at
    return binding, x, "tok-wes"


@pytest.mark.parametrize("case", [sensing_case, tank_case, tuning_case])
def test_listing_evaluation_leaves_every_sensors_memory_as_it_found_it(case):
    binding, x, credential = case()
    sensors = sensors_of(binding)
    assert sensors
    before = [memory(s) for s in sensors]
    shown = listing.evaluate(binding, x, credential)
    assert shown.rows
    assert [memory(s) for s in sensors] == before


def test_the_sensing_case_has_news_pending_so_the_memory_check_is_not_vacuous():
    binding, x, _ = sensing_case()
    assert any(s.news(x["held"].n) for s in sensors_of(binding) if isinstance(s, bd.Sensor))
