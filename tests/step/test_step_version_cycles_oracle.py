"""Two states that hold cycles have one version exactly when they hold the same cycles.

A part that holds one of its ancestors is written as `<a cycle n>`, `n` the number of parts between them (0: its parent).
Before A18f the marker was `<a cycle>`: a mapping that held the mapping that holds it, and one that held itself, had one
version, and so did two states that differ in which ancestor a part holds. This file draws small graphs of lists, mappings
and tuples (a part held in two places, a part that holds an ancestor, a tuple on the way) and compares the version with an
oracle that unfolds the graph to its first repeat on each path, written apart from the version (no memo, no text).
"""

from __future__ import annotations

import random

import pytest

from byoo.step.state import state_version, version_text


def graph(rnd: random.Random):
    """A random graph of lists and mappings (and tuples of one part) with a root; parts are held in many places."""
    n = rnd.randrange(1, 5)
    nodes: list = [rnd.choice([[], {}]) for _ in range(n)]
    for node in nodes:
        for _ in range(rnd.randrange(0, 3)):
            target = rnd.choice([*nodes, 1, "x"])
            if rnd.random() < 0.25 and not isinstance(target, int | str):
                target = (target,)
            if isinstance(node, list):
                node.append(target)
            else:
                node[rnd.choice("abc")] = target
    return nodes[0]


def unfolded(v, path=()):
    """What `v` is, to the first repeat on each path: a repeat is the distance up to the part it holds."""
    t = type(v)
    if t not in (list, dict, tuple):
        return ("leaf", t.__name__, v)
    if id(v) in path:
        return ("cycle", len(path) - 1 - path.index(id(v)))
    path = (*path, id(v))
    if t is dict:
        return ("dict", tuple(sorted((k, unfolded(m, path)) for k, m in v.items())))
    return (t.__name__, tuple(unfolded(m, path) for m in v))


def of(note):
    return state_version("s", {"b": {"type": "book", "note": note}})


def test_the_version_of_a_state_with_cycles_is_that_of_what_it_holds_over_random_graphs():
    rnd = random.Random(2312)
    by_unfolding: dict = {}
    by_version: dict = {}
    for _ in range(4000):
        g = graph(rnd)
        u = repr(unfolded(g))
        v = of(g)
        assert by_unfolding.setdefault(u, v) == v, u
        assert by_version.setdefault(v, u) == u, (v, u)
    assert len(by_unfolding) > 300


@pytest.mark.parametrize("depth", [0, 1, 2, 5])
def test_a_cycle_names_the_ancestor_it_holds_by_the_distance_up(depth):
    top: list = []
    part = top
    for _ in range(depth):
        inner: list = []
        part.append(inner)
        part = inner
    part.append(top)
    assert f"<a cycle {depth}>" in version_text(top)
