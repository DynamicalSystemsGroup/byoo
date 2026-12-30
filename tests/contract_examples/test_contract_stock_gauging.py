"""The stock kept by a scalar predict and correct, built over the world model's three updates.

The game's facts are a level and its variance. Over a fixed run of events the facts after each move and observation,
and each forecast on a check's reads, equal a recursion written out here in plain arithmetic, and the records carry
each change's kind in order. Nothing in the declarations or the base names it: it is only what the three updates
declare. Setting the gauge in the emulated world is the outside world changing, which a sensor then reads; it is not
a write to a game fact: no level or variance is written outside an actuation.
"""

from __future__ import annotations

import math

from functional.base import Change

from contract_examples.stock_gauging import CASE, Run, at_rest

R, K, Q, V = (
    0.5,
    100.0,
    4.0,
    9.0,
)  # growth rate, capacity, process noise, gauge variance (the test's own copy)


def close(a: float, b: float) -> bool:
    return math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12)


def regrow(x: float, p: float) -> tuple[float, float]:
    """One regrow of the law of motion: the logistic regrowth, the variance grown by slope squared and the noise."""
    slope = 1 + R * (1 - 2 * x / K)
    return x + R * x * (1 - x / K), slope * slope * p + Q


def carry(x: float, p: float, span: int) -> tuple[float, float]:
    for _ in range(span):
        x, p = regrow(x, p)
    return x, p


def correct(x: float, p: float, z: float) -> tuple[float, float]:
    gain = p / (p + V)
    return x + gain * (z - x), (1 - gain) * p


def predict_then_correct(x: float, p: float, stamp: int, n: int, z: float) -> tuple[float, float]:
    """Carry the facts held at ``stamp`` to resolution ``n`` (the reading's time), then correct with ``z``."""
    return correct(*carry(x, p, n - stamp), z)


predict = regrow  # a forecast over one regrow


# (event, argument): readings, records of the latest posterior, harvest hauls and checks, in the order played.
EVENTS = [
    ("read", 44.0),
    ("record", None),
    ("harvest", 6.0),
    ("check", None),
    ("read", 37.0),
    ("record", None),
    ("harvest", 5.0),
    ("check", None),
    ("read", 31.0),
    ("record", None),
]


def held(run: Run) -> dict:
    return {k: v for (_, k), v in run.world.values().items()}


def test_the_stock_kept_equals_a_predict_then_correct_recursion_and_the_records_carry_each_kind():
    run = Run()
    run.do("open_season")  # resolution 0
    x, p, stamp = (
        40.0,
        25.0,
        0,
    )  # the facts held by their authority, in the recursion written out here
    post = (x, p, stamp)  # the posterior of the latest reading, held by nothing until a record move
    seen = []
    for n, (event, arg) in enumerate(EVENTS, start=1):  # each event is one resolution
        if event == "read":
            v = run.read_gauge(arg)
            post = (*predict_then_correct(x, p, stamp, n, arg), n)
            facts = {k: r.value for (_, k), r in v["observation.observation"].items()}
            assert v["observation.observation"][(CASE, "gauge")].time == n
            assert close(facts["level"], post[0]) and close(facts["variance"], post[1])
            assert facts["stamp"] == n
            (report,) = [r for r in v["observation.reports"] if r.kind == "observation"]
            assert close(report.change["level"], post[0])
            assert close(report.change["variance"], post[1])
            assert close(held(run)["level"], x) and close(held(run)["variance"], p)  # not written
            seen.append(report.kind)
        elif event == "record":
            level, variance, at = post
            v = run.do("record", params={"level": level, "variance": variance, "stamp": at})
            x, p, stamp = post
            assert close(held(run)["level"], x) and close(held(run)["variance"], p)
            assert held(run)["stamp"] == stamp
            (change,) = v["actuate.move_result"].changes
            assert isinstance(change, Change) and close(change.facts["level"], x)
            assert close(change.facts["variance"], p)
            seen.append(change.kind)
        elif event == "harvest":
            v = run.do("harvest", params={"haul": arg})
            x, p = carry(x, p, n - stamp)  # to the harvest's own time, then the haul, then stamped
            x, stamp = max(0.0, x - arg), n
            assert close(held(run)["level"], x) and close(held(run)["variance"], p)
            assert held(run)["stamp"] == n
            (change,) = v["actuate.move_result"].changes
            assert isinstance(change, Change) and close(change.facts["level"], x)
            seen.append(change.kind)
        else:
            v = run.do("check")
            ahead = v["decide.decision"].reads["forecasts"]["recovers"]
            ex_x, ex_p = predict(x, p)
            assert ahead.kind == "forecast" and ahead.case == CASE and ahead.when == 1
            assert close(ahead.facts["level"], ex_x) and close(ahead.facts["variance"], ex_p)
            seen.append(ahead.kind)
            assert close(held(run)["level"], x) and close(held(run)["variance"], p)  # no fact
    assert seen == [
        "observation",
        "move",
        "move",
        "forecast",
        "observation",
        "move",
        "move",
        "forecast",
        "observation",
        "move",
    ]
    assert len(EVENTS) >= 6


def play(run: Run) -> list[tuple[float, float]]:
    """The posteriors of a short run: a reading, its record, a harvest, and a second reading."""
    run.do("open_season")
    first = run.read_gauge(44.0)["observation.reports"]
    (r,) = [r for r in first if r.kind == "observation"]
    run.do("record", params=dict(r.change))
    run.do("harvest", params={"haul": 6.0})
    second = run.read_gauge(37.0)["observation.reports"]
    (r2,) = [r for r in second if r.kind == "observation"]
    return [(r.change["level"], r.change["variance"]), (r2.change["level"], r2.change["variance"])]


def test_a_move_between_two_observations_is_forecast_under_a_drift_that_is_not_the_identity():
    run = Run()
    run.do("open_season")
    (r,) = [r for r in run.read_gauge(44.0)["observation.reports"] if r.kind == "observation"]
    run.do("record", params=dict(r.change))
    run.do("harvest", params={"haul": 6.0})
    level = held(run)["level"]
    ahead = run.do("check")["decide.decision"].reads["forecasts"]["recovers"].facts["level"]
    assert ahead != level and close(ahead, level + R * level * (1 - level / K))
    # the posterior holds at the reading's resolution, 1; the harvest runs at 3
    carried_level, _ = carry(r.change["level"], r.change["variance"], 3 - 1)
    assert close(level, carried_level - 6.0)


def test_a_harvest_runs_in_time_order_between_a_record_and_the_next_reading():
    run = Run()
    run.do("open_season")  # 0
    (r,) = [r for r in run.read_gauge(44.0)["observation.reports"] if r.kind == "observation"]  # 1
    run.do("record", params=dict(r.change))  # 2
    run.do("harvest", params={"haul": 6.0})  # 3
    run.do("check")  # 4
    (r2,) = [r for r in run.read_gauge(37.0)["observation.reports"] if r.kind == "observation"]  # 5
    assert close(r2.change["level"], 57.67523637048035)
    assert close(r2.change["variance"], 5.116936301136982)


def test_the_identity_drift_in_place_of_the_real_one_gives_other_posteriors():
    real, still = play(Run()), play(Run(at_rest))
    assert all(not close(a, b) for (a, _), (b, _) in zip(real, still, strict=True))
    assert all(not close(a, b) for (_, a), (_, b) in zip(real, still, strict=True))
    x, p = predict_then_correct(40.0, 25.0, 0, 1, 44.0)
    assert close(real[0][0], x) and close(real[0][1], p)  # the real run is the recursion
    stood = correct(
        40.0, 25.0 + Q, 44.0
    )  # at rest: the level stays, the variance grows by the noise
    assert close(still[0][0], stood[0]) and close(still[0][1], stood[1])


def test_without_the_recording_move_the_next_prior_is_the_authoritys_old_value_carried_on():
    run = Run()
    run.do("open_season")
    run.read_gauge(44.0)  # n = 1: a correction recorded by no move
    v = run.read_gauge(37.0)  # n = 2: the prior is still (40, 25) held at 0, carried a span of two
    (report,) = [r for r in v["observation.reports"] if r.kind == "observation"]
    old = predict_then_correct(40.0, 25.0, 0, 2, 37.0)
    chained = predict_then_correct(*predict_then_correct(40.0, 25.0, 0, 1, 44.0), 1, 2, 37.0)
    assert close(report.change["level"], old[0]) and close(report.change["variance"], old[1])
    assert not close(report.change["level"], chained[0])
    assert held(run)["level"] == 40.0 and held(run)["variance"] == 25.0 and held(run)["stamp"] == 0
