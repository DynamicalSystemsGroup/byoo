"""The first problem of a request is the first problem, over the bound or not (a finding of the sharing bound's review).

A request whose values are over the bound is refused for it only when none of them has another problem
(`byoo.step.step._canonical_request`, the contract's "after every value was copied and none had another
problem"). A key whose hashing would read too many places is not hashed, so that the walk goes on past it; but
a container that follows it, and has no excess of its own, is hashed as it was before the bound, so that the
problem it holds (a key that holds a list, keys that become equal) is found. The first problem of every request
is the one the walk of every place finds (the oracle of `test_shared_parts`: the tree walk before this unit).

The bound is lowered to 50 here (a module setting read at each call) so that the shapes are small; two cases
run at the real bound in a child process.

`Budget.hashed` never passes `Budget.extra` (the places hashing reads beyond those a tuple holds once are places
the request's tree holds beyond those it holds once), so the refusal that `extra` gives is also the refusal
that `hashed` gives: the property below pins that.
"""

from __future__ import annotations

import random
from typing import Any

import pytest
from support.sizes import SHARED_PARTS_SEEDS
from test_shared_parts import generate, old_canonical
from test_shared_parts_budget import request as run_request

from byoo.step import Request
from byoo.step import canonical as C
from byoo.step.canonical import SHARING_EXTRA, Budget, Uncopyable, canonical
from byoo.step.step import _canonical_request

BOUND = 50


@pytest.fixture(autouse=True)
def small_bound(monkeypatch):
    monkeypatch.setattr(C, "SHARING_EXTRA", BOUND)


class HK(tuple):
    """A key held cheaply (a constant hash) whose copy is a plain tuple."""

    __hash__ = lambda self: 7


class Tw(tuple):
    """Two of them are distinct in memory and equal once copied."""

    __hash__ = lambda self: 7
    __eq__ = lambda self, other: False


def holding(holder: str, element: Any, two: bool = False) -> Any:
    elements = [element, type(element)(element)] if two else [element]
    if holder == "dict":
        return {e: i for i, e in enumerate(elements)}
    return (set if holder == "set" else frozenset)(elements)


def wide() -> Any:
    return {((0,),) * 120: 1}  # 119 values beyond those it holds once, all of them read by hashing


def unhashable(holder: str) -> Any:
    return holding(holder, HK((["x"],)))


def twins(holder: str) -> Any:
    return holding(holder, Tw((1, 2)), two=True)


def problem_of(shape: str, holder: str) -> tuple[Any, str]:
    if shape == "unhashable":
        return unhashable(holder), C.UNHASHABLE
    return twins(holder), C.KEYS_COLLIDE if holder == "dict" else C.ELEMENTS_COLLIDE


def refusal_found(attachments: dict[str, Any]) -> str | None:
    got = _canonical_request(Request("put", "Kim", "keeper", attachments, {}))
    return getattr(got, "found", None)


@pytest.mark.parametrize("holder", ["set", "frozenset", "dict"])
@pytest.mark.parametrize("shape", ["unhashable", "twins"])
def test_a_problem_after_a_key_that_is_too_wide_to_hash_is_found(holder, shape):
    value, found = problem_of(shape, holder)
    assert refusal_found({"note": [wide(), value]}) == found
    assert (
        refusal_found({"note": [value, wide()]}) == found
    )  # (the reverse order, which always was)
    assert refusal_found({"a": wide(), "b": value}) == found  # in two values of the request
    assert refusal_found({"a": value, "b": wide()}) == found


@pytest.mark.parametrize("first", ["unhashable", "twins"])
@pytest.mark.parametrize("second", ["unhashable", "twins"])
def test_three_containers_the_first_problem_is_the_first_in_the_walk(first, second):
    one, found = problem_of(first, "set")
    two, _ = problem_of(second, "dict")
    assert refusal_found({"note": [wide(), one, two]}) == found
    assert refusal_found({"note": [wide(), wide(), one, two]}) == found
    assert refusal_found({"note": [one, wide(), two]}) == found


def test_a_request_over_the_bound_with_no_other_problem_is_refused_for_it():
    assert refusal_found({"note": [wide(), {1, 2}, frozenset({(1,)})]}) == C.SHARING_TOO_WIDE


@pytest.mark.parametrize("holder", ["set", "frozenset"])
@pytest.mark.parametrize("shape", ["unhashable", "twins"])
@pytest.mark.parametrize("act", ["trial", "land"])
def test_the_same_at_the_real_bound_through_the_step(holder, shape, act):
    value = {"unhashable": ["unhash", holder], "twins": ["twins", holder]}[shape]
    expected = {"unhashable": C.UNHASHABLE, "twins": C.ELEMENTS_COLLIDE}[shape]
    wide_key = SHARING_EXTRA + SHARING_EXTRA // 10  # a key past the bound by a tenth of it
    for order in ([["widekey", wide_key], value], [value, ["widekey", wide_key]]):
        got = run_request({"request": {"note": ["list", order]}, "act": act}, seconds=30)
        assert got["type"] == "Refusal" and got["found"] == expected


# ---- the first problem equals the walk of every place's, on requests of several values ------------------------


def shapes(rng: random.Random) -> tuple[str, Any]:
    kind = rng.choice(
        ["ok", "wide", "unhashable", "twins", "twins", "nan", "object", "loop", "text", "tuplekey"]
    )
    holder = rng.choice(["set", "frozenset", "dict"])
    if kind == "wide":
        return kind, wide()
    if kind == "unhashable":
        return kind, unhashable(holder)
    if kind == "twins":
        return kind, twins(holder)
    if kind == "nan":
        return kind, {float("nan"): 1}
    if kind == "object":
        return kind, object()
    if kind == "loop":
        x: list = []
        x.append(x)
        return kind, x
    if kind == "tuplekey":
        return kind, {(1, (2, 3)): [1, 2], (4,): {5}}
    return kind, [1, {"k": (2, "x")}]


def expected(values: list[tuple[str, Any]], params_from: int) -> str | None:
    """What the walk of every place says of the values in order (the first problem), the bound aside."""
    for i, (_, value) in enumerate(values):
        try:
            old_canonical(value, params=i >= params_from)
        except Uncopyable as err:
            return err.found
    return C.SHARING_TOO_WIDE if any(kind == "wide" for kind, _ in values) else None


TOO_WIDE_ALONE = (176,)
"""The first seed of the sequence whose request is refused for its width alone (`step._too_wide`, after every value
was copied): no seed under `SHARED_PARTS_SEEDS` reaches that refusal, so this one is kept by name."""


@pytest.mark.parametrize("seed", [*range(SHARED_PARTS_SEEDS), *TOO_WIDE_ALONE])
def test_the_first_problem_of_a_request_is_the_walks_over_the_bound_or_not(seed):
    rng = random.Random(seed)
    values = [shapes(rng) for _ in range(rng.randint(2, 4))]
    split = rng.randint(0, len(values))  # the first `split` are attachments, the rest parameters
    attachments = {f"n{i}": v for i, (_, v) in enumerate(values[:split])}
    params = {f"p{i}": v for i, (_, v) in enumerate(values[split:])}
    got = _canonical_request(Request("put", "Kim", "keeper", attachments, params))
    want = expected(values, split)
    assert getattr(got, "found", None) == want, seed


def test_what_hashing_reads_beyond_a_tuple_never_passes_what_the_tree_holds_beyond():
    values = [generate(random.Random(s)) for s in range(300)]
    values += [wide(), unhashable("set"), twins("dict"), [wide()] * 3, {((0,),) * 30: 1}]
    for value in values:
        budget = Budget()
        try:
            canonical(value, budget=budget)
        except Uncopyable:
            continue
        assert budget.hashed <= budget.extra
