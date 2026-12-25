"""The version of a state costs time linear in its size, and an ordinary state costs little more than writing it as JSON.

The probes `perf.py` and `perf2.py` of the A18b review measured `state_version` at 20 000 records (0.075 s at A18b's
head) and at 10**6 elements. The text of a state that JSON cannot write as it is (a tuple key, a part held in many places,
a deque, a set) is written by the version's own writer, which has to take time linear in the size of the state as well. The
timings compare one run with another (twice the size: at most three times the time; the ordinary state, which holds a tuple per record: at most nine
times the time of `json.dumps` of it, which the version takes four times, and a state that is written by the version's own
writer nine), never with a number of seconds.
"""

from __future__ import annotations

import json
import os
import time
from collections import deque

import pytest
from support import budgets

from byoo.step.state import state_version

FULL = os.environ.get("BYOO_FULL") == "1"


def records(n):
    return {
        f"r{i}": {
            "type": "book",
            "title": f"T{i}",
            "tags": ["a", "b", {"k": i}],
            "n": (i, i + 1),
            "s": "open",
            "f": 1.5,
        }
        for i in range(n)
    }


def best(fn, runs=3):
    out = float("inf")
    for _ in range(runs):
        start = time.perf_counter()
        fn()
        out = min(out, time.perf_counter() - start)
    return out


def test_the_version_of_20000_ordinary_records_costs_little_more_than_writing_them_as_json():
    state = records(20000)
    version = best(lambda: state_version("", state))
    as_json = best(lambda: json.dumps(["", state], sort_keys=True, default=repr))
    assert version < 9 * as_json + budgets.seconds(0.02), (version, as_json)


SHAPES = {
    "a list of whole numbers": lambda n: {"b": {"x": list(range(n))}},
    "a list of lists": lambda n: {"b": {"x": [[i] for i in range(n)]}},
    "a mapping of mappings": lambda n: {"b": {"x": {f"k{i}": {"v": i} for i in range(n)}}},
    "a tuple key beside a list": lambda n: {"b": {"x": list(range(n)), (1, 2): 0}},
    "a tuple key beside mappings": lambda n: {"b": {"x": [{"v": i} for i in range(n)], (1,): 0}},
    "a deque": lambda n: {"b": {"x": deque(range(n))}},
    "a set of tuples": lambda n: {"b": {"x": {(i, i + 1) for i in range(n)}}},
    "a list of references to a part held in many places": lambda n: {"b": {"x": [[1, 2]] * n}},
    "a list of references to a long text": lambda n: {"b": {"x": ["y" * 2000] * n}},
}


@pytest.mark.parametrize("name", SHAPES)
def test_the_time_of_the_version_grows_linearly_with_the_size_of_the_state(name):
    small, large = SHAPES[name](50_000), SHAPES[name](100_000)
    t_small = best(lambda: state_version("", small), 2)
    t_large = best(lambda: state_version("", large), 2)
    assert t_large < 3.5 * t_small + budgets.seconds(0.05), (t_small, t_large)


@pytest.mark.skipif(not FULL, reason="a million elements, about 20 s: only under BYOO_FULL=1")
@pytest.mark.parametrize(
    "name", [n for n in SHAPES if "text" not in n]
)  # a million long texts written whole is 2 GB
def test_the_version_of_a_million_elements_is_written_at_a_cost_linear_in_it(name):
    half, whole = SHAPES[name](500_000), SHAPES[name](1_000_000)
    t_half = best(lambda: state_version("", half), 1)
    t_whole = best(lambda: state_version("", whole), 1)
    assert t_whole < 3.5 * t_half + budgets.seconds(0.1), (t_half, t_whole)
