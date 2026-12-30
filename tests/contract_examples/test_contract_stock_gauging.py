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

from contract_examples.stock_gauging import CASE, Run

R, K, Q, V = (
    0.5,
    100.0,
    4.0,
    9.0,
)  # growth rate, capacity, process noise, gauge variance (the test's own copy)


def close(a: float, b: float) -> bool:
    return math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12)


def correct(x: float, p: float, z: float) -> tuple[float, float]:
    gain = p / (p + V)
    return x + gain * (z - x), (1 - gain) * p


def predict(x: float, p: float) -> tuple[float, float]:
    slope = 1 + R * (1 - 2 * x / K)
    return x + R * x * (1 - x / K), slope * slope * p + Q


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


def test_the_stock_tracked_equals_a_predict_and_correct_recursion_and_the_records_carry_each_kind():
    run = Run()
    run.do("open_season")
    x, p = 40.0, 25.0  # the facts held by their authority, in the recursion written out here
    post = (x, p)  # the posterior of the latest reading, held by nothing until a record move
    seen = []
    for event, arg in EVENTS:
        if event == "read":
            v = run.read_gauge(arg)
            post = correct(x, p, arg)
            facts = {k: r.value for (_, k), r in v["observation.observation"].items()}
            assert close(facts["level"], post[0]) and close(facts["variance"], post[1])
            (report,) = [r for r in v["observation.reports"] if r.kind == "observation"]
            assert close(report.change["level"], post[0])
            assert close(report.change["variance"], post[1])
            assert close(held(run)["level"], x) and close(held(run)["variance"], p)  # not written
            seen.append(report.kind)
        elif event == "record":
            v = run.do("record", params={"level": post[0], "variance": post[1]})
            x, p = post
            assert close(held(run)["level"], x) and close(held(run)["variance"], p)
            (change,) = v["actuate.move_result"].changes
            assert isinstance(change, Change) and close(change.facts["level"], x)
            assert close(change.facts["variance"], p)
            seen.append(change.kind)
        elif event == "harvest":
            v = run.do("harvest", params={"haul": arg})
            x = max(0.0, x - arg)  # the variance is unchanged by a haul
            assert close(held(run)["level"], x) and close(held(run)["variance"], p)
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


def test_a_move_between_two_observations_is_forecast_under_a_drift_that_is_not_the_identity():
    run = Run()
    run.do("open_season")
    post = run.read_gauge(44.0)["observation.reports"]
    (r,) = [r for r in post if r.kind == "observation"]
    run.do("record", params={"level": r.change["level"], "variance": r.change["variance"]})
    run.do("harvest", params={"haul": 6.0})
    level = held(run)["level"]
    ahead = run.do("check")["decide.decision"].reads["forecasts"]["recovers"].facts["level"]
    assert ahead != level and close(ahead, level + R * level * (1 - level / K))
    assert close(level, r.change["level"] - 6.0)


def test_without_the_recording_move_the_next_prior_is_the_authoritys_old_value():
    run = Run()
    run.do("open_season")
    run.read_gauge(44.0)  # a correction of (40, 25), recorded by no move
    v = run.read_gauge(37.0)
    (report,) = [r for r in v["observation.reports"] if r.kind == "observation"]
    old, corrected = correct(40.0, 25.0, 37.0), correct(*correct(40.0, 25.0, 44.0), 37.0)
    assert close(report.change["level"], old[0]) and close(report.change["variance"], old[1])
    assert not close(report.change["level"], corrected[0])
    assert held(run)["level"] == 40.0 and held(run)["variance"] == 25.0
