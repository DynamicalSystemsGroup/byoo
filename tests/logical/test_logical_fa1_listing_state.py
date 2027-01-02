"""Listing evaluation changes no state (FA-1, I-5; WP14d-U25).

The listing is evaluated before the resolution on CL-5, so a read of the sensors that consumed their news (W-53) or
advanced any other memory of theirs would take from the resolution what its observation takes in: the outside-change events and the
ledger rules on them. The listing reads the records and leaves every sensor's memory as it found it.
"""

from __future__ import annotations

import threading
from dataclasses import replace

import pytest
from functional.base import Refusal
from functional.evaluate import Evaluator
from logical import listing
from logical.components import BASE
from logical.declarations import SIGMA
from logical_listing_helpers import memory, sensing_case, sensing_to_flag, tuning_kept
from support.faults import Bias, Dropout, Noise, Stuck
from support.world import Sensor
from test_logical_binding import ask
from test_logical_time import Run as TankRun


def events(v):
    return [e.kind for e in v["raise events.events"]]


def test_the_listing_fed_resolution_raises_the_same_events_as_the_resolution_alone():
    """The probe: an outside change reported (W-53) is not swallowed when CL-5 is fed."""
    _, _, ev, x, _ = sensing_to_flag()
    _, alone = ev.resolve(x, ask("flag"))
    _, binding, _, x2, _ = sensing_to_flag()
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
    assert fed["observation.reports"] == alone["observation.reports"]


def tank_case():
    run = TankRun()
    run.start()
    run.elapse(30)
    return run.binding, run.x, "tok-valve_keeper", [run.clock]


def tuning_case():
    binding, x, token, sensors = tuning_kept(
        lambda world: Sensor("rig gauge", world, procedure="emulated read")
    )
    return binding, x, token, sensors


def faulted(fault):
    def case():
        return tuning_kept(
            lambda world: Sensor("rig gauge", world, procedure="emulated read").faulted(fault())
        )

    return case


FAULTS = {
    "stuck": lambda: Stuck(),
    "stuck at": lambda: Stuck(at=9.0),
    "bias": lambda: Bias(1.5),
    "dropout seeded": lambda: Dropout(rate=0.5, seed=4),
    "noise seeded": lambda: Noise(0.3, seed=11),
}
CASES = [sensing_case, tank_case, tuning_case, *(faulted(f) for f in FAULTS.values())]


@pytest.mark.parametrize("case", CASES, ids=lambda c: getattr(c, "__name__", "faulted"))
def test_listing_evaluation_leaves_every_sensors_memory_as_it_found_it(case):
    binding, x, credential, sensors = case()
    before = [memory(s) for s in sensors]
    shown = listing.evaluate(binding, x, credential)
    assert shown.rows
    assert [memory(s) for s in sensors] == before


@pytest.mark.parametrize("fault", FAULTS.values(), ids=list(FAULTS))
def test_a_faulted_sensor_keeps_its_fault_s_state_and_the_listing_still_reads_through_it(fault):
    """The fault's memory (a freeze, a generator) is the resolution's: evaluating twice gives one answer, no draw consumed."""
    binding, x, credential, _ = tuning_kept(
        lambda world: Sensor("rig gauge", world, procedure="emulated read").faulted(fault())
    )
    first = listing.evaluate(binding, x, credential)
    assert listing.evaluate(binding, x, credential) == first
    plain = tuning_kept(
        lambda world: Sensor("rig gauge", world, procedure="emulated read").faulted(fault())
    )
    # the resolution after a listing takes the same observation as a resolution with no listing before it
    _, a = Evaluator(binding, **BASE).resolve(x, ask("inspect", case="rig", who="tuner"))
    _, b = Evaluator(plain[0], **BASE).resolve(plain[1], ask("inspect", case="rig", who="tuner"))
    assert a["observation.observation"] == b["observation.observation"]


STOCHASTIC = {k: FAULTS[k] for k in ("dropout seeded", "noise seeded")}


@pytest.mark.parametrize("fault", STOCHASTIC.values(), ids=list(STOCHASTIC))
def test_every_row_reads_as_the_resolution_s_own_look_does_whatever_the_rows_before_it(
    fault,
):
    """Each row starts from the sensors' original state: its rel and verdict are the resolution's on that move."""

    def twin():
        return tuning_kept(
            lambda world: Sensor("rig gauge", world, procedure="emulated read").faulted(fault())
        )

    binding, x, credential, _ = twin()
    rows = listing.evaluate(binding, x, credential).rows
    assert len(rows) >= 3
    for row in rows:
        b, x2, _, _ = twin()
        given = ask(row.action, case=row.case, who="tuner")
        _, v = Evaluator(b, **BASE).resolve(x2, given)
        resolution_says = v["decide.decision"]
        if isinstance(resolution_says, Refusal) and resolution_says.refusals[0][0] == "intake":
            continue
        assert row.verdict == resolution_says, (row.action, row.case)
        seen = v["observation.observation"] or {}
        for k, got in row.rel.items():
            if k not in ("y", SIGMA):
                assert got == seen.get((row.case, k)), (row.action, k)


def test_the_sensing_case_has_news_pending_so_the_memory_check_is_not_vacuous():
    _, x, _, sensors = sensing_case()
    assert any(s.news(x["held"].n) for s in sensors if isinstance(s, Sensor))


def test_a_clock_whose_source_holds_a_lock_is_listed_without_error():
    """A source is the caller's: a bound method of an object holding a lock cannot be deep-copied, nor need it be."""
    run = TankRun()
    run.start()
    run.elapse(30)
    run.world.lock = threading.Lock()
    assert run.clock.source.__self__ is run.world
    before = memory(run.clock)
    shown = listing.evaluate(run.binding, run.x, "tok-valve_keeper")
    assert shown.rows
    assert memory(run.clock) == before and run.clock.count == before[1]["count"]


def test_an_observation_fill_without_apart_is_read_as_given():
    """A binding's own fill, with no ``apart``, has no copy to read through: the listing reads it as it is, and so looks at it."""
    binding, x, credential, _ = tuning_case()
    seen = []
    inner = binding.binds["observation"]

    def wrapper(i):
        seen.append(i["move"])
        return inner(i)

    assert not hasattr(wrapper, "apart")
    own = replace(binding, binds={**binding.binds, "observation": wrapper})
    shown = listing.evaluate(own, x, credential)
    assert shown.rows and len(seen) >= len(shown.rows)
    plain = listing.evaluate(binding, x, credential)
    assert [(r.action, r.case) for r in shown.rows] == [(r.action, r.case) for r in plain.rows]
