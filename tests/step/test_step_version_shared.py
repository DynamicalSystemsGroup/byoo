"""The version of a state in which one part is held in many places is written in time and space linear in its size.

A part of a state held in two places by one object (`x = [..]; state = {"a": x, "b": x}`) is written wherever it is
held. A state that holds such parts one inside the other has a text that doubles with every level (a list of two
references to a list of two references ... 40 levels is 2**40 elements), whether or not JSON could write the state: with a
tuple key in it the version took 3.1 s at 20 levels and about 26 minutes at 26 (the probe `dag.py` of the A18b review),
without one `json.dumps` wrote 2**24 elements in 2.5 s and 280 MB. The version of such a state is the same function of
what it holds: a part that is held in more than one place and whose text is long (over a thousand characters) is
written once, as the hash of its text, so that the text and the work are linear in the number of parts and places;
a part held in more than one place whose text is short is written where it is held, as ever, so that the version of a
state with a small shared part is that of the state that holds a copy of it in each place.

A case that blows up unfixed runs in a child process stopped on a time limit (the child reports its resident size),
never in this process (ACE rule of 23 Dec).
"""

from __future__ import annotations

import copy
import json
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest
from support import budgets

from byoo.step.state import plain_copy, state_version

LIMIT_SECONDS = 10
RSS_LIMIT_MB = budgets.held_under(250 * 10**6) / 10**6
"""Megabytes a case may hold at its peak (a budget under the one ceiling, `budgets.held_under`)."""
SUPPORT = str(Path(__file__).resolve().parent.parent / "support")


def is_version(text):
    return isinstance(text, str) and len(text) == 64 and set(text) <= set("0123456789abcdef")


HEAD = textwrap.dedent(
    f"""
    import json, os, sys, threading, time
    sys.path.insert(0, {SUPPORT!r})
    from budgets import held_under
    from own_peak import own_peak_bytes
    from byoo.step.state import state_version

    def rss_mb():
        return own_peak_bytes() / 1e6

    def watch():
        while True:  # the child stops itself above a gigabyte (a thread runs only while Python code does)
            if own_peak_bytes() > held_under(1000 * 10**6):
                os._exit(3)
            time.sleep(0.05)

    threading.Thread(target=watch, daemon=True).start()

    def dag(depth, leaf=1):
        x = [leaf]
        for _ in range(depth):
            x = [x, x]
        return x
    """
)
TAIL = 'print(json.dumps({"versions": out, "rss_mb": rss_mb()}))\n'


def in_child(body):
    """Run `body` (it sets `out`, a list of versions) in a child process: (versions, peak MB), or why it was stopped."""
    code = HEAD + textwrap.dedent(body).strip("\n") + "\n" + TAIL
    try:
        done = subprocess.run(
            [sys.executable, "-c", code],
            check=False,
            capture_output=True,
            text=True,
            timeout=LIMIT_SECONDS,
        )
    except subprocess.TimeoutExpired:
        return f"stopped after {LIMIT_SECONDS} s"
    if done.returncode != 0:
        return f"the child failed ({done.returncode}): {done.stderr[-300:]}"
    got = json.loads(done.stdout.strip().splitlines()[-1])
    return got["versions"], got["rss_mb"]


# ---- a deep shared structure is written in linear space and time

SHARED_CASES = {
    "a list of two references, 25 levels": "out = [state_version('', {'b': {'x': dag(25)}})]",
    "40 levels with a tuple key": "out = [state_version('', {'b': {'x': dag(40), (1, 2): 0}})]",
    "200 levels with a tuple key": "out = [state_version('', {'b': {'x': dag(200), (1, 2): 0}})]",
    "200 levels with a set beside it": "out = [state_version('', {'b': {'x': dag(200), 's': {1, (2, 3)}}})]",
    "a mapping of two references, 25 levels": """
        x = {"leaf": 1}
        for _ in range(25):
            x = {"a": x, "b": x}
        out = [state_version('', {'b': x})]
    """,
    "a tuple of two references, 25 levels": """
        x = (1,)
        for _ in range(25):
            x = (x, x)
        out = [state_version('', {'b': {'x': x}})]
    """,
    "a tuple of two references, 200 levels with a tuple key": """
        x = (1,)
        for _ in range(200):
            x = (x, x)
        out = [state_version('', {'b': {'x': x, (1, 2): 0}})]
    """,
    "a deque of two references, 200 levels": """
        from collections import deque
        x = deque([1])
        for _ in range(200):
            x = deque([x, x])
        out = [state_version('', {'b': {'x': x}})]
    """,
    "a mapping of two references, 200 levels with a tuple key": """
        x = {"leaf": 1}
        for _ in range(200):
            x = {"a": x, "b": x}
        out = [state_version('', {'b': {'x': x, (1, 2): 0}})]
    """,
}


@pytest.mark.parametrize("name", SHARED_CASES)
def test_the_version_of_a_deep_shared_structure_is_written_at_once(name):
    got = in_child(SHARED_CASES[name])
    assert isinstance(got, tuple), got
    versions, rss = got
    assert all(is_version(v) for v in versions), versions
    assert rss < RSS_LIMIT_MB, rss


def test_the_version_of_a_shared_structure_tells_a_leaf_deep_in_it():
    got = in_child(
        """
        out = [state_version('', {'b': {'x': dag(60, leaf), (1,): 0}}) for leaf in (1, 2, 1)]
        out += [state_version('', {'b': {'x': dag(60), 'y': dag(30), (1,): 0}})]
        out += [state_version('', {'b': {'x': dag(60), 'y': dag(31), (1,): 0}})]
        """
    )
    assert isinstance(got, tuple), got
    one, two, again, others, others31 = got[0]
    assert one == again
    assert len({one, two, others, others31}) == 4


def test_the_version_of_a_structure_that_shares_a_part_with_a_cycle_is_a_function_of_it():
    got = in_child(
        """
        def build():
            part = {"n": 1, "text": "x" * 3000}
            part["me"] = part
            return {"b": {"x": [part, part], "y": part}}
        out = [state_version('', build()), state_version('', build())]
        """
    )
    assert isinstance(got, tuple), got
    assert is_version(got[0][0]) and got[0][0] == got[0][1]


# ---- a short shared part is written where it is held, as ever


def tree(depth, leaf=1):
    return [leaf] if depth == 0 else [tree(depth - 1, leaf), tree(depth - 1, leaf)]


def dag(depth, leaf=1):
    x = [leaf]
    for _ in range(depth):
        x = [x, x]
    return x


@pytest.mark.parametrize("depth", (1, 2, 3, 5))
def test_the_version_of_a_state_with_a_short_shared_part_is_that_of_the_state_with_a_copy_of_it(
    depth,
):
    shared, separate = {"b": {"x": dag(depth)}}, {"b": {"x": tree(depth)}}
    assert state_version("", shared) == state_version("", separate)
    assert state_version("", {"b": {"x": dag(depth), (1, 2): 0}}) == state_version(
        "", {"b": {"x": tree(depth), (1, 2): 0}}
    )


def test_the_version_of_a_state_with_short_shared_parts_of_each_kind_is_that_of_the_state_with_copies():
    def build(share):
        def part():
            return {"k": [1, {2, 3}, (4, "a")], "d": b"ab"}

        one = part()
        two = one if share else part()
        return {"a": {"x": one, "y": two, "z": [one, two], 5: (one, two)}}

    assert state_version("s", build(True)) == state_version("s", build(False))


def test_a_state_with_a_cycle_has_a_version_that_does_not_depend_on_the_place_it_was_reached_from():
    def build():
        a = [1]
        a.append(a)
        return {"b": {"x": a, "y": [a, a]}}

    first = state_version("s", build())
    assert is_version(first)
    assert state_version("s", build()) == first
    other = build()
    other["b"]["x"][0] = 2
    assert state_version("s", other) != first


@pytest.mark.parametrize("depth", (3, 6, 10, 14))
def test_a_state_that_holds_a_shared_structure_has_the_version_of_its_copy(depth):
    state = {"b": {"x": dag(depth), "k": {(1,): dag(depth)}}}
    version = state_version("", state)
    assert is_version(version)
    assert state_version("", plain_copy(state)) == version
    assert state_version("", copy.deepcopy(state)) == version


# ---- a long text held in many places is written once

LONG = "x" * 5000


def test_a_long_text_held_in_many_places_has_a_version_that_tells_it_from_another_long_text():
    one = {"b": {"p": [LONG] * 3}}
    two = {"b": {"p": [LONG] * 2 + ["y" * 5000]}}
    assert state_version("", one) != state_version("", two)
    assert state_version("", one) == state_version("", copy.deepcopy(one))


def test_the_text_of_a_long_text_held_in_forty_thousand_places_is_not_forty_thousand_texts():
    got = in_child(
        """
        big = "x" * 5000
        out = [state_version('', {'b': {'p': [big] * 40000}})]
        """
    )
    assert isinstance(got, tuple), got
    assert got[1] < RSS_LIMIT_MB, got


# ---- the depth of a nesting the version writes has not fallen


def nest(depth):
    out: list = []
    cur = out
    for _ in range(depth):
        new: list = []
        cur.append(new)
        cur = new
    return out


@pytest.mark.parametrize("depth", (500, 800))
def test_a_nesting_of_hundreds_of_levels_is_written_with_a_tuple_key_beside_it(depth):
    got = state_version("", {"b": {"x": nest(depth), (1, 2): 0}})
    assert is_version(got)


@pytest.mark.parametrize("depth", (500, 800))
def test_a_nesting_of_hundreds_of_levels_of_mappings_is_written_with_a_tuple_key_beside_it(depth):
    x: dict = {}
    cur = x
    for _ in range(depth):
        new: dict = {}
        cur["k"] = new
        cur = new
    assert is_version(state_version("", {"b": {"x": x, (1, 2): 0}}))
