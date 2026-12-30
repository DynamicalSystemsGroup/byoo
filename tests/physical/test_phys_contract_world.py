"""CT-WO-1 and CT-WO-2 (test design 3.1): the world's boundary.

* CT-WO-1 (WB-3, affordance 2): a permissible write on a record whose token an outside change has since moved actuates as
  stale, writes nothing, and the outside change stands: byoo never overwrites an outside change. A record the permissible decision
  did not rely on does not stale it.
* CT-WO-2 (P-3 of PD-6): a listing evaluation is a read that starts nothing. Repeated, it returns the same rows, values
  and tokens, and leaves every sensor's report memory (``seen``) and a clock sensor's token where they were; the news of
  an outside change is the next resolution's alone, and a resolution consumes it once.

Written against the kit, so an adapter bound to the same game passes the same cases.
"""

from __future__ import annotations

from datetime import datetime, timedelta

import phys_kit as kit
from functional.base import Pos, Who
from functional.examples import sensing as fx
from logical import binding as bd
from logical.examples import minimal, sensing, tank
from support.world import Actuator, EmulatedWorld, Sensor

# CT-WO-1

D1 = "d1"
ANA = {"tok-ana": Who("ana", ())}


def desk() -> kit.Run:
    world = EmulatedWorld({(D1, "text"): "first", (D1, "note"): "n0"})
    return kit.Run(minimal.review(), world, None, ANA, {D1: Pos("drafting")})


def test_a_permissible_write_on_a_record_an_outside_change_has_moved_actuates_as_stale_and_the_outside_change_stands():
    run = desk()
    v = run.resolve("ana", "write", D1, {"text": "mine"}, outside={(D1, "text"): "theirs"})
    assert kit.permissible(v)  # the check at the time of check allows
    assert kit.actuated(v) == "stale" and v["actuate.move_result"].written == ()
    assert run.world.values() == {
        (D1, "text"): "theirs",
        (D1, "note"): "n0",
    }  # nothing of byoo's was written
    assert run.world.record((D1, "text"))[1] == 2  # the token is the outside change's alone
    assert run.position(D1) == Pos("drafting")
    assert kit.event_kinds(v) == [
        "decision",
        "refusal",
    ]  # stale is told as a refusal, not an actuation


def test_the_same_write_actuates_once_the_actor_has_seen_the_outside_change_and_never_before():
    run = desk()
    run.resolve("ana", "write", D1, {"text": "mine"}, outside={(D1, "text"): "theirs"})
    retried = run.resolve("ana", "write", D1, {"text": "mine"})
    assert kit.actuated(retried) == "applied" and retried["actuate.move_result"].written
    assert run.world.values()[(D1, "text")] == "mine"


def test_an_outside_change_to_a_record_the_permissible_decision_did_not_rely_on_does_not_stale_it_and_stands():
    run = desk()
    v = run.resolve("ana", "write", D1, {"text": "mine"}, outside={(D1, "note"): "theirs"})
    assert kit.actuated(v) == "applied" and v["actuate.move_result"].written
    assert run.world.values() == {(D1, "text"): "mine", (D1, "note"): "theirs"}


def test_an_outside_rewrite_of_the_same_value_moves_the_token_and_so_stales_the_write():
    run = desk()
    v = run.resolve("ana", "write", D1, {"text": "mine"}, outside={(D1, "text"): "first"})
    assert kit.actuated(v) == "stale" and run.world.values()[(D1, "text")] == "first"


# CT-WO-2

CASE = "c1"


def watch() -> tuple[kit.Run, Sensor, Sensor]:
    world = EmulatedWorld({(CASE, "level"): 10.0, (CASE, "accepted"): 10.0})
    a = Sensor(
        "sensor a",
        world,
        {"reading_a": "level"},
        reports="reading reported",
        procedure="emulated read",
    )
    b = Sensor(
        "sensor b",
        world,
        {"reading_b": "level"},
        reports="reading reported",
        procedure="emulated read",
    )
    record = Sensor("watch record", world, {"accepted": "accepted"}, procedure="emulated read")
    decl = sensing.watch()
    actuator = Actuator(
        decl,
        world,
        alias={"reading_a": "level", "reading_b": "level"},
        supply=lambda p, case, action, params: {"accepted": p.values()[(case, "level")]},
    )
    run = kit.Run(
        decl,
        world,
        [a, b, record],
        fx.TOKENS,
        {CASE: Pos("monitoring")},
        actuator=actuator,
        log=True,
    )
    return run, a, b


def tokens_of(rows) -> dict[tuple, int]:
    return {
        (r.action, r.case, k): x.token
        for r in rows.rows
        for k, x in r.rel.items()
        if hasattr(x, "token")
    }


def test_a_listing_repeated_returns_the_same_rows_values_and_tokens_and_leaves_every_sensors_memory():
    run, a, b = watch()
    run.resolve(
        "wes", "flag", CASE
    )  # the sensors look once, so each holds its memory of the readings
    run.world.put((CASE, "level"), 30.0)  # an outside change no resolution has yet seen
    memory = [dict(s.seen) for s in (a, b)]
    first, again, third = (run.rows("wes") for _ in range(3))
    assert first == again == third and first.rows
    assert tokens_of(first) == tokens_of(third) and tokens_of(first)
    assert {k: x.value for r in first.rows for k, x in r.rel.items() if hasattr(x, "value")}[
        "reading_a"
    ] == 30.0
    assert [dict(s.seen) for s in (a, b)] == memory  # the news was not consumed by looking


def test_the_news_of_an_outside_change_is_the_resolutions_alone_and_a_resolution_consumes_it_once():
    run, a, b = watch()
    run.resolve("wes", "flag", CASE)
    run.world.put((CASE, "level"), 30.0)
    run.rows("wes")
    run.rows("wes")
    reported = run.resolve("wes", "flag", CASE)["observation.reports"]
    assert [(r.kind, r.change) for r in reported] == [
        ("reading reported", {"reading_a": 30.0}),
        ("reading reported", {"reading_b": 30.0}),
    ]
    assert a.seen[(CASE, "reading_a")] == b.seen[(CASE, "reading_b")] == 2
    assert run.resolve("wes", "flag", CASE)["observation.reports"] == ()  # reported once
    run.rows("wes")
    assert run.resolve("wes", "flag", CASE)["observation.reports"] == ()


START = datetime.fromisoformat("2026-12-26T09:00:00-05:00")


def test_a_listing_leaves_a_clock_sensors_token_where_it_was_and_every_listing_reads_the_same_instant():
    now = [START]
    world = EmulatedWorld({("t1", "level"): 10.0, ("t1", "inflow"): 0.5, ("t1", "outflow"): 0.1})
    clock = bd.clock_sensor(lambda: now[0], "now")
    gauge = Sensor("gauge", world, {v: v for v in tank.WORLD_VARIABLES}, procedure="emulated read")
    decl = tank.tank()
    supply = lambda p, case, action, params: {"entered_at": clock.instant()}
    run = kit.Run(
        decl, world, [gauge, clock], {"tok-valve_keeper": Who("valve_keeper", ("valve_keepers",))}, {"t1": None},
        actuator=Actuator(decl, world, supply=supply), measures=tank.MEASURES, log=True,
    )  # fmt: skip
    deadline = (START + timedelta(seconds=120)).isoformat()
    run.resolve("valve_keeper", "start", "t1", {"deadline": deadline, "interval": 60})
    count = clock.count
    first, again = run.rows("valve_keeper"), run.rows("valve_keeper")
    clock_reads = {
        (r.action, x.value, x.token) for r in first.rows for k, x in r.rel.items() if k == "now"
    }
    assert clock_reads and first == again and clock.count == count
    now[0] = START + timedelta(
        seconds=30
    )  # time passes in the world: the next listing reads the new instant
    later = run.rows("valve_keeper")
    assert {x.value for r in later.rows for k, x in r.rel.items() if k == "now"} == {
        now[0].isoformat()
    }
    assert clock.count == count
