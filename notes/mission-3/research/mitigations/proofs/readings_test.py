"""The proof of ``../readings.md`` on WP33's harness (WP35-M4; F-5, P-4; G-F1 to G-F3).

A fusion the game declares (the fact, the variable, the sensors, the combining) is checked at assembly
and run at each reading's index in ``FinalizeBlock``; the readings stay held apart by sensor; the fused
fact carries its inputs; a sensor dropped by the custodian is read by no fusion after its index; and a
replay of the stored blocks rebuilds all of it. The node tests run the cached CometBFT v0.38.17 on
127.0.0.1, one validator, each node started and stopped by its own PID (``compare.started``), and wait
on the node's state, never on a fixed sleep. Run from the repository's root:

    uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \\
        pytest notes/mission-3/research/mitigations/proofs/readings_test.py -q
"""

from statistics import fmean

import pytest
import readings_app as ra
from readings_app import compare, configure

needs_node = pytest.mark.skipif(
    not compare.BINARY.is_file(),
    reason="the pinned CometBFT binary is not fetched: run WP33's node/fetch.py first",
)


def both(r):
    """The game's combining: the mean once both gauges have read, else no fact."""
    return fmean(h["value"] for h in r.values()) if len(r) == 2 else None


def any_bound(r):
    """The game's combining: the mean of the readings present."""
    return fmean(h["value"] for h in r.values()) if r else None


def fresh(r):
    """The game's combining: the mean of the readings taken within 10 of the newest (G-F2)."""
    newest = max(h["taken_at"] for h in r.values())
    return fmean(h["value"] for h in r.values() if newest - h["taken_at"] <= 10)


STOCK = ra.Fusion("stock", "stock", ("sonar", "trawl"), both)
BOUND = {"stock": ("sonar", "trawl"), "depth": ("sonar", "lead")}
FACTS = ("stock", "depth")


def test_assembly_refuses_a_fusion_naming_an_unbound_sensor_or_an_undeclared_fact():
    with pytest.raises(ValueError, match="'stock' names the sensor 'lead', not bound to 'stock'"):
        ra.assemble([ra.Fusion("stock", "stock", ("sonar", "lead"), both)], BOUND, FACTS)
    with pytest.raises(ValueError, match="'biomass' is no declared fact"):
        ra.assemble([ra.Fusion("biomass", "stock", ("sonar", "trawl"), both)], BOUND, FACTS)


def test_assembly_refuses_two_fusions_writing_one_fact():
    twice = [STOCK, ra.Fusion("stock", "stock", ("sonar",), any_bound)]
    with pytest.raises(ValueError, match="the fact 'stock' is written by two fusions"):
        ra.assemble(twice, BOUND, FACTS)


def test_the_combining_reads_in_the_declared_order_whatever_the_arrival_order():
    seen = []
    fusion = ra.Fusion("stock", "stock", ("sonar", "trawl"), lambda r: seen.append(list(r)) or 1.0)
    app = ra.Fused([fusion], BOUND, FACTS)
    app.take(ra.reading("trawl", "stock", 34.0, 2))
    app.take(ra.reading("sonar", "stock", 30.0, 1))
    assert seen == [["trawl"], ["sonar", "trawl"]]  # by declaration, not by arrival


def test_a_fused_fact_carries_the_fusion_and_each_input_with_its_instant_and_index():
    app = ra.Fused([STOCK], BOUND, FACTS)
    app.take(ra.reading("sonar", "stock", 30.0, 101))
    assert app.facts == {}  # the combining writes nothing until both have read: no fact, none stale
    app.take(ra.reading("trawl", "stock", 34.0, 102))
    assert app.facts["stock"] == {
        "value": 32.0,
        "fusion": "stock",
        "inputs": [["sonar", 101, 0], ["trawl", 102, 1]],
    }  # G-F1: not the last reading's source alone


def test_the_game_s_combining_may_leave_out_a_stale_reading_by_the_source_instants():
    app = ra.Fused([ra.Fusion("stock", "stock", ("sonar", "trawl"), fresh)], BOUND, FACTS)
    for t in (ra.reading("trawl", "stock", 34.0, 100), ra.reading("sonar", "stock", 30.0, 105)):
        app.take(t)
    assert app.facts["stock"]["value"] == 32.0
    app.take(ra.reading("sonar", "stock", 40.0, 130))  # trawl's reading is 30 behind: left out
    assert app.facts["stock"]["value"] == 40.0
    assert app.held[("stock", "trawl")]["value"] == 34.0  # and still held apart


@needs_node
def test_through_the_node_readings_stay_apart_a_dropped_sensor_is_not_read_and_a_replay_rebuilds():
    declared = ([ra.Fusion("stock", "stock", ("sonar", "trawl"), any_bound)], BOUND, FACTS)
    with configure.node_home(compare.BINARY) as home:
        first = ra.Fused(*declared)
        with compare.started(first, home):
            for t in (
                ra.reading("sonar", "stock", 30.0, 1),
                ra.reading("trawl", "stock", 34.0, 2),
                ra.reading("sonar", "depth", 8.0, 3),
                ra.reading("lead", "depth", 9.0, 4),
            ):
                ra.committed(home, t)
            assert first.facts["stock"]["value"] == 32.0 and "depth" not in first.facts
            ra.committed(home, ra.binding("trawl", "stock", False))  # the custodian drops trawl
            dropped = ra.reading("trawl", "stock", 50.0, 5)
            assert ra.entry_code(home, dropped) != 0  # refused at entry: no longer bound
            last = ra.committed(home, ra.reading("sonar", "stock", 40.0, 6))
        assert first.held[("stock", "trawl")]["value"] == 34.0  # held apart, for the record
        assert first.facts["stock"]["value"] == 40.0  # but read by no fusion after the drop
        assert first.facts["stock"]["inputs"] == [["sonar", 6, 4]]
        again = ra.Fused(*declared)  # a fresh application: the node replays its stored blocks to it
        with compare.started(again, home, ready=lambda: again.height >= last):
            pass
    assert (again.held, again.facts, again.bound) == (first.held, first.facts, first.bound)
    assert again.app_hash() == first.app_hash()
