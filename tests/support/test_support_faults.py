"""The faults and the drift, as things in themselves: each fault kind, its seed, ``drifting`` and ``departing``.

What each test asserts is of ``support.faults`` read through a kit sensor (a stuck, biased, dropped-out or noisy
reading, and that a seed makes a run reproducible), and of the two functions that make an emulated world drift and depart from
the declared writes. No test here binds, takes an observation or lists.
"""

from __future__ import annotations

import pytest
from functional.base import Read
from logical.examples import tuning as tu

from support.faults import Bias, Dropout, Noise, Stuck, departing, drifting
from support.world import EmulatedWorld, Sensor

KEY = (tu.CASE, "setting")


# A sensor faulted alone.


def test_a_sensor_faulted_alone_other_sensors_keep_reading_the_truth():
    world = EmulatedWorld(
        {("c1", "level"): 10.0}, dynamics=lambda v, t: {("c1", "level"): 10.0 + t}
    )
    a = Sensor("sensor a", world, {"reading_a": "level"}, procedure="emulated read")
    b = Sensor("sensor b", world, {"reading_b": "level"}, procedure="emulated read")
    bad = b.faulted(Bias(3.0))
    assert b.fault is None and bad.fault is not None  # the fault is a copy: b is not changed
    for _ in range(3):
        world.apply(world.disturbance())  # the emulated world drifts on its own
    truth = world.values()[("c1", "level")]
    assert truth == 13.0
    assert a.read(("c1", "reading_a"), 1).value == truth
    assert bad.read(("c1", "reading_b"), 1).value == truth + 3.0
    assert (
        b.read(("c1", "reading_b"), 1).value == truth
    )  # the unfaulted original still reads the truth
    assert (
        world.values()[("c1", "level")] == truth
    )  # a sensor's fault never reaches the emulated world
    # two sensors read one variable of the emulated world from different sources, and each keeps its own source
    assert a.read(("c1", "reading_a"), 1).source == "sensor a"
    assert bad.read(("c1", "reading_b"), 1).source == "sensor b"


# The fault kinds and their seeds.


def test_the_fault_kinds():
    world = EmulatedWorld({("c1", "v"): 1.0})
    key = ("c1", "v")
    fixed = Sensor("s", world, procedure="emulated read").faulted(Stuck())
    assert fixed.read(key, 0).value == 1.0
    world.put(key, 5.0)
    held = fixed.read(key, 1)
    assert (
        held.value == 1.0 and held.token == 1
    )  # a stuck sensor keeps its old record, token and all
    pinned = Sensor("s", world, procedure="emulated read").faulted(Stuck(at=7.0))
    assert pinned.read(key, 2).value == 7.0
    assert Sensor("s", world, procedure="emulated read").faulted(Dropout()).read(key, 0) is None
    assert (
        Sensor("s", world, procedure="emulated read").faulted(Dropout(rate=0.0)).read(key, 0).value
        == 5.0
    )
    with pytest.raises(ValueError):
        Dropout(rate=1.5)
    with pytest.raises(TypeError):
        Sensor("s", EmulatedWorld({key: "text"}), procedure="emulated read").faulted(
            Bias(1.0)
        ).read(key, 0)


def test_noise_is_seeded_and_reproducible():
    world = EmulatedWorld({("c1", "v"): 1.0})
    key = ("c1", "v")

    def draws(seed):
        s = Sensor("s", world, procedure="emulated read").faulted(Noise(0.5, seed=seed))
        return [s.read(key, n).value for n in range(4)]

    assert draws(3) == draws(3) and draws(3) != draws(4)
    assert all(v != 1.0 for v in draws(3))
    assert Noise(0.0, seed=1).apply(key, Read(2.0, 1, "s", 0)).value == 2.0


# The drift and the departure.


def test_drifting_is_seeded_moves_numbers_by_rate_and_noise_and_respects_the_floor():
    a, b = (drifting({KEY: -1.0}, noise=0.3, seed=4) for _ in range(2))
    values = {
        KEY: 5.0,
        (tu.CASE, "label"): "text",
        (tu.CASE, "flag"): True,
        (tu.CASE, "other"): 1.0,
    }
    one = a(values, 1)
    assert one == b(values, 1) and set(one) == {KEY}  # seeded; only the named numeric record moves
    assert one != drifting({KEY: -1.0}, noise=0.3, seed=5)(values, 1)
    assert a(values, 2) != one  # a new draw at each advance
    assert drifting({KEY: -1.0}, noise=0.0)(values, 1) == {KEY: 4.0}
    assert drifting({KEY: -9.0}, noise=0.0, lo=0.0)(values, 1) == {KEY: 0.0}
    every = drifting(0.5, noise=0.0)(values, 1)
    assert set(every) == {KEY, (tu.CASE, "other")} and every[KEY] == 5.5  # one rate, every number


def test_departing_is_bounded_seeded_and_leaves_what_is_not_a_number_as_declared():
    dev = departing(0.1, seed=3)
    got = [dev(KEY, 10.0, None) for _ in range(200)]
    assert (
        all(9.0 <= g <= 11.0 for g in got)
        and len(set(got)) > 100
        and min(got) < 9.5
        and max(got) > 10.5
    )
    again = departing(0.1, seed=3)
    assert got[:5] == [again(KEY, 10.0, None) for _ in range(5)]  # seeded
    assert dev(KEY, "text", None) == "text" and dev(KEY, True, None) is True
    only = departing(0.5, variables={"other"})
    assert only(KEY, 10.0, None) == 10.0
    with pytest.raises(ValueError):
        departing(-0.1)
