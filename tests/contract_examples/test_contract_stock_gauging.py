"""The stock tracked by a scalar predict and correct: a Kalman-style estimator built over the three updates.

The game's facts are a level and its variance. Over a fixed run of events the facts after each move and observation,
and each forecast on a check's reads, equal a recursion written out here in plain arithmetic, and the records carry
each change's kind in order. Nothing in the declarations or the base names the estimator: it is only what the three
updates declare.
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


# (event, argument): observation readings, harvest hauls and checks, in the order played.
EVENTS = [
    ("read", 44.0),
    ("harvest", 6.0),
    ("check", None),
    ("read", 37.0),
    ("harvest", 5.0),
    ("check", None),
    ("read", 31.0),
]


def test_the_stock_tracked_equals_a_predict_and_correct_recursion_and_the_records_carry_each_kind():
    run = Run()
    run.do("open_season")
    x, p = 40.0, 25.0  # the recursion, written out here
    seen = []
    for event, arg in EVENTS:
        if event == "read":
            v = run.read_gauge(arg)
            x, p = correct(x, p, arg)
            facts = {k: r.value for (_, k), r in v["observation.observation"].items()}
            assert close(facts["level"], x) and close(facts["variance"], p)
            (report,) = [r for r in v["observation.reports"] if r.kind == "observation"]
            assert close(report.change["level"], x) and close(report.change["variance"], p)
            seen.append(report.kind)
        elif event == "harvest":
            v = run.do("harvest", params={"haul": arg})
            x = max(0.0, x - arg)  # the variance is unchanged by a haul
            facts = {k: v for (_, k), v in run.world.values().items()}
            assert close(facts["level"], x) and close(facts["variance"], p)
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
            facts = {k: v for (_, k), v in run.world.values().items()}
            assert close(facts["level"], x) and close(
                facts["variance"], p
            )  # a forecast reaches no fact
    assert seen == [
        "observation",
        "move",
        "forecast",
        "observation",
        "move",
        "forecast",
        "observation",
    ]
    assert len(EVENTS) >= 6


def test_a_move_between_two_observations_is_forecast_under_a_drift_that_is_not_the_identity():
    run = Run()
    run.do("open_season")
    run.read_gauge(44.0)
    run.do("harvest", params={"haul": 6.0})
    level = run.world.values()[(CASE, "level")]
    ahead = run.do("check")["decide.decision"].reads["forecasts"]["recovers"].facts["level"]
    assert ahead != level and close(ahead, level + R * level * (1 - level / K))
