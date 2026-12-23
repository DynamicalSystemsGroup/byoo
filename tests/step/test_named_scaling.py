"""The names a request names, and the statuses they are asked at, are read in time that grows with the
request, not with its square, and each name (and each status) is taken once, in the order it was first seen.

`_named` gives the records a request names: `params["record"]` first, then the names in `params["records"]`,
a name once however often it is given. `_named_statuses` gives each named record's status, once each, in
order. A request of 100,000 names is read in under a second.

The measured cases run in a child process killed on a time limit (and by itself above 1 GB): a case that is
too slow is a failure of the test, never a hang. The small cases are compared with a plain list-walking
reference of the same rule.
"""

import json
import math
import random
import subprocess
import sys
from collections import OrderedDict

import pytest

from byoo.process import (
    Action,
    AdmissibilityEntry,
    Effect,
    ProcessOntology,
    Role,
    RoleKind,
    StatusScheme,
)
from byoo.step import InMemoryTrialPort, Request, Step, Trial
from byoo.step.state import TrialCopy
from byoo.step.step import _named, _named_statuses

LIMIT_S = 10
BIG = 100_000
SECOND = 1.0

_PRELUDE = """
import json, os, resource, sys, threading, time
def _guard():
    while True:
        rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        if sys.platform != "darwin":
            rss *= 1024
        if rss > 1 << 30:
            os._exit(97)
        time.sleep(0.05)
threading.Thread(target=_guard, daemon=True).start()
"""


def _child(body: str) -> dict:
    """Run `body` in a child process (a limit of 10 s, a self-kill above 1 GB); its last printed line is
    JSON. A timeout is a failure of the test."""
    try:
        done = subprocess.run(
            [sys.executable, "-c", _PRELUDE + body],
            check=False,
            capture_output=True,
            text=True,
            timeout=LIMIT_S,
        )
    except subprocess.TimeoutExpired:
        pytest.fail(f"the case did not finish in {LIMIT_S} s (the child was killed)")
    if done.returncode == 97:
        pytest.fail("the case grew past 1 GB (the child stopped itself)")
    assert done.returncode == 0, done.stderr[-2000:]
    return json.loads(done.stdout.strip().splitlines()[-1])


def _named_case(names: str, params: str, expected: str) -> dict:
    return _child(
        f"""
from byoo.step.step import _named
names = {names}
expected = {expected}
params = {params}
t0 = time.perf_counter()
got = _named(params)
dt = time.perf_counter() - t0
print(json.dumps({{"dt": dt, "ok": got == expected, "n": len(got)}}))
"""
    )


# ---- the scale of `_named`


def test_100000_distinct_names_come_back_in_the_same_order_in_under_a_second():
    got = _named_case(f'[f"r{{i}}" for i in range({BIG})]', '{"records": names}', "names")
    assert got["ok"] and got["n"] == BIG
    assert got["dt"] < SECOND, got


def test_100000_names_of_1000_distinct_ones_give_each_once_in_first_seen_order():
    got = _named_case(
        f'[f"r{{i % 1000}}" for i in range({BIG})]',
        '{"records": names}',
        '[f"r{i}" for i in range(1000)]',
    )
    assert got["ok"] and got["n"] == 1000, got
    assert got["dt"] < SECOND, got


def test_one_name_given_100000_times_comes_back_once():
    got = _named_case(f'["x"] * {BIG}', '{"records": names}', '["x"]')
    assert got["ok"] and got["n"] == 1, got
    assert got["dt"] < SECOND, got


def test_a_name_given_again_far_down_a_long_list_is_taken_at_its_first_place():
    got = _named_case(
        f'[f"r{{i}}" for i in range({BIG})] + ["r0", "r77", f"r{{{BIG} - 1}}"]',
        '{"records": names}',
        f'[f"r{{i}}" for i in range({BIG})]',
    )
    assert got["ok"] and got["n"] == BIG, got
    assert got["dt"] < SECOND, got


def test_the_single_record_comes_first_and_once_among_100000():
    got = _named_case(
        f'[f"r{{i}}" for i in range({BIG})]',
        '{"record": "r5", "records": names}',
        '["r5"] + [n for n in names if n != "r5"]',
    )
    assert got["ok"] and got["n"] == BIG, got
    assert got["dt"] < SECOND, got


# ---- `_named` on small requests


def test_the_single_record_that_the_several_repeat_appears_once_first():
    assert _named({"record": "b", "records": ["a", "b", "c", "a"]}) == ["b", "a", "c"]


def test_a_name_given_twice_in_the_several_is_taken_once():
    assert _named({"records": ["a", "b", "a", "a", "c", "b"]}) == ["a", "b", "c"]


def test_the_texts_of_an_empty_name_and_a_repeat_of_it():
    assert _named({"records": ["", "a", ""]}) == ["", "a"]


# ---- `_named` agrees with a plain walk of the same rule


class Sub(str):
    """A text of a subclass: equal to a plain text with the same characters."""


class Loose(str):
    """A text of a subclass with its own `__eq__` (so no `__hash__`): still a name."""

    def __eq__(self, other):
        return str.__eq__(self, other)

    __hash__ = None  # type: ignore[assignment]


def _reference_named(params):
    """The rule, walked over a list: the single record, then each name of the several that is a text and
    is not yet there (compared with ==), in order."""
    out = []
    one = params.get("record")
    if isinstance(one, str):
        out.append(one)
    several = params.get("records")
    if several is not None and not isinstance(several, str):
        for n in several:
            if isinstance(n, str) and n not in out:
                out.append(n)
    return out


def _same(got, want):
    return len(got) == len(want) and all(a is b for a, b in zip(got, want, strict=True))


def _entries():
    joined = bytes([97, 98]).decode()  # equal to "ab", not the same object
    return [
        "a",
        "b",
        "ab",
        joined,
        "",
        " ",
        "A",
        Sub("a"),
        Sub("ab"),
        Sub(""),
        Loose("c"),
        1,
        0,
        None,
        True,
        1.5,
        b"a",
        ("a",),
        ["a"],
        {"a": 1},
        frozenset({"a"}),
    ]


def _containers():
    return ("list", "tuple", "set", "generator", "dict", "str", "bytes", "none")


class _Gen:
    """Stands for a generator over `picks` (made afresh for each call)."""

    def __init__(self, picks):
        self.picks = picks


def _random_params(rng):
    pool = _entries()
    params = {}
    if rng.random() < 0.7:
        params["record"] = rng.choice(pool)
    kind = rng.choice(_containers())
    picks = [rng.choice(pool) for _ in range(rng.randint(0, 9))]
    if kind == "list":
        params["records"] = picks
    elif kind == "tuple":
        params["records"] = tuple(picks)
    elif kind == "set":
        params["records"] = {p for p in picks if not isinstance(p, (list, dict)) and p.__hash__}
    elif kind == "dict":
        params["records"] = {p: 1 for p in picks if not isinstance(p, (list, dict)) and p.__hash__}
    elif kind == "str":
        params["records"] = "abc"
    elif kind == "bytes":
        params["records"] = b"ab"
    elif kind == "generator":
        params["records"] = _Gen(picks)
    return params


def _both(params):
    """The answers of `_named` and of the reference on the same request (a generator is made afresh for
    each)."""

    def fresh():
        made = dict(params)
        if isinstance(made.get("records"), _Gen):
            made["records"] = (n for n in made["records"].picks)
        return made

    return _named(fresh()), _reference_named(fresh())


@pytest.mark.parametrize("seed", range(300))
def test_small_random_requests_give_what_a_list_walk_of_the_rule_gives(seed):
    params = _random_params(random.Random(seed))
    got, want = _both(params)
    assert _same(got, want), (params, got, want)


def test_a_text_of_a_subclass_and_a_plain_text_with_the_same_characters_are_one_name():
    first = Sub("a")
    got = _named({"records": [first, "a", Sub("a")]})
    assert len(got) == 1 and got[0] is first
    got = _named({"records": ["a", first]})
    assert got == ["a"] and type(got[0]) is str
    got = _named({"record": first, "records": ["a"]})
    assert len(got) == 1 and got[0] is first


def test_names_equal_and_distinct_objects_keep_the_first_object():
    one, two = bytes([120, 121]).decode(), bytes([120, 121]).decode()
    assert one is not two and one == two
    got = _named({"records": [one, two]})
    assert len(got) == 1 and got[0] is one


def test_a_text_with_its_own_eq_is_still_a_name_and_nothing_is_raised():
    got = _named({"records": [Loose("a"), "b", Loose("a")]})
    assert got == ["a", "b"]


@pytest.mark.parametrize(
    "records",
    ["abc", b"ab", None, (), [], [1, None, b"x", ("a",), ["a"], {"a": 1}]],
)
def test_what_is_not_walked_or_not_a_name_gives_no_names(records):
    assert _named({"records": records}) == []


def test_a_several_that_cannot_be_walked_is_the_same_error_as_before():
    with pytest.raises(TypeError):
        _named({"records": 5})


def test_a_set_of_names_is_read_in_its_own_iteration_order():
    names = {f"n{i}" for i in range(50)}
    assert _named({"records": names}) == list(names)


# ---- the statuses a request is asked at


def _reference_statuses(params, state):
    out = []
    for name in _reference_named(params):
        status = state.status_of(name)
        if status not in out:
            out.append(status)
    return out or [None]


def _statuses_case(build: str, expected: str) -> dict:
    return _child(
        f"""
from byoo.step.state import TrialCopy
from byoo.step.step import _named_statuses
{build}
expected = {expected}
t0 = time.perf_counter()
got = _named_statuses({{"records": names}}, state)
dt = time.perf_counter() - t0
print(json.dumps({{"dt": dt, "ok": got == expected, "n": len(got)}}))
"""
    )


def test_100000_records_with_100000_distinct_statuses_are_read_in_under_a_second():
    got = _statuses_case(
        f"""names = [f"r{{i}}" for i in range({BIG})]
state = TrialCopy("", {{n: {{"status": "s" + n}} for n in names}})""",
        '["s" + n for n in names]',
    )
    assert got["ok"] and got["n"] == BIG, got
    assert got["dt"] < SECOND, got


def test_100000_records_of_1000_distinct_statuses_give_each_once_in_first_seen_order():
    got = _statuses_case(
        f"""names = [f"r{{i}}" for i in range({BIG})]
state = TrialCopy("", {{n: {{"status": "s" + str(i % 1000)}} for i, n in enumerate(names)}})""",
        '["s" + str(i) for i in range(1000)]',
    )
    assert got["ok"] and got["n"] == 1000, got
    assert got["dt"] < SECOND, got


def test_100000_records_of_one_status_give_it_once():
    got = _statuses_case(
        f"""names = [f"r{{i}}" for i in range({BIG})]
state = TrialCopy("", {{n: {{"status": "open"}} for n in names}})""",
        '["open"]',
    )
    assert got["ok"] and got["n"] == 1, got
    assert got["dt"] < SECOND, got


def _status_pool():
    nan = float("nan")
    return [
        None,
        "open",
        "locked",
        "",
        1,
        1.0,
        True,
        0,
        False,
        nan,
        nan,
        float("nan"),
        b"x",
        (1, 2),
        (1, [2]),
        (1, [2]),
        [1],
        [1.0],
        [True],
        {"a": 1},
        {"a": 1.0},
        frozenset({1}),
        {1},
        {1.0},
        [float("nan")],
    ]


def _random_state(rng):
    pool = _status_pool()
    held = {}
    for i in range(rng.randint(0, 12)):
        status = rng.choice(pool)
        held[f"r{i}"] = {"status": status} if rng.random() < 0.9 else {}
    return TrialCopy("", held), list(held)


@pytest.mark.parametrize("seed", range(300))
def test_small_random_states_give_the_statuses_a_list_walk_gives(seed):
    rng = random.Random(seed)
    state, held = _random_state(rng)
    asked = [rng.choice(held + ["gone", "gone2"]) for _ in range(rng.randint(0, 14))]
    params = {"records": asked}
    if rng.random() < 0.3 and held:
        params["record"] = rng.choice(held)
    got = _named_statuses(params, state)
    want = _reference_statuses(params, state)
    assert _same(got, want), (params, got, want)


def test_a_set_and_a_frozenset_that_are_equal_are_one_status():
    for first, second in (({1}, frozenset({1})), (frozenset({1}), {1})):
        state = TrialCopy("", {"a": {"status": first}, "b": {"status": second}})
        got = _named_statuses({"records": ["a", "b"]}, state)
        assert len(got) == 1 and got[0] is first


def test_one_nan_object_is_one_status_and_two_are_two():
    nan = float("nan")
    state = TrialCopy(
        "",
        {"a": {"status": nan}, "b": {"status": nan}, "c": {"status": float("nan")}},
    )
    got = _named_statuses({"records": ["a", "b", "c"]}, state)
    assert len(got) == 2 and got[0] is nan and math.isnan(got[1]) and got[1] is not nan


def test_a_request_that_names_nothing_is_asked_at_none_once():
    state = TrialCopy("", {"a": {"status": "open"}})
    assert _named_statuses({}, state) == [None]
    assert _named_statuses({"records": ["gone", "gone2"]}, state) == [None]


# ---- statuses that cannot be hashed (lists, mappings, sets): equal ones are one status, in time that grows
# with the request


class _L(list):
    """A list of a subclass (equal to a list with the same entries)."""


def _unhashable_cases():
    """Each case: the statuses of records r0, r1, ... in order."""
    nan = float("nan")
    return {
        "list_int_float": [[1], [1.0]],
        "dict_int_float": [{"a": 1}, {"a": 1.0}],
        "list_bool_int": [[True], [1]],
        "nested_list": [[[1]], [[1.0]]],
        "set_then_frozenset": [{1}, frozenset({1})],
        "frozenset_then_set": [frozenset({1}), {1}],
        "list_in_set_kinds": [[{1}], [frozenset({1})]],
        "list_vs_tuple": [[1], (1,)],
        "list_vs_scalar": [[1], 1, "1", None],
        "list_vs_other_list": [[1], [2], [1, 2], [2, 1], []],
        "dict_vs_dict": [{"a": 1}, {"a": 2}, {"b": 1}, {}, {"a": 1, "b": 2}, {"b": 2, "a": 1}],
        "dict_nested_list": [{"a": [1]}, {"a": [1.0]}, {"a": (1,)}],
        "tuple_with_list": [(1, [2]), (1.0, [2]), (1, (2,)), (1, [3])],
        "list_with_dict_set": [[{"a": 1}, {2}], [{"a": 1.0}, frozenset({2})], [{"a": 1}]],
        "dict_int_keys": [{1: "a"}, {True: "a"}, {1.0: "a"}],
        "nan_same_object": [[nan], [nan]],
        "nan_other_object": [[nan], [float("nan")]],
        "list_subclass": [_L([1]), [1], [1.0]],
        "list_then_subclass": [[1], _L([1]), _L([2])],
        "ordered_dict": [OrderedDict(a=1), {"a": 1}, OrderedDict(a=1)],
        "hashable_mix": [1, 1.0, True, "1", (1, 2), (1.0, 2), None, 0, False],
        "empties": [[], (), {}, set(), frozenset(), "", None],
    }


# The places (in the order of the statuses given) of the statuses kept, read from the answer of the code
# before this change, run on these very cases.
_PARENT_KEPT = {
    "list_int_float": [0],
    "dict_int_float": [0],
    "list_bool_int": [0],
    "nested_list": [0],
    "set_then_frozenset": [0],
    "frozenset_then_set": [0],
    "list_in_set_kinds": [0],
    "list_vs_tuple": [0, 1],
    "list_vs_scalar": [0, 1, 2, 3],
    "list_vs_other_list": [0, 1, 2, 3, 4],
    "dict_vs_dict": [0, 1, 2, 3, 4],
    "dict_nested_list": [0, 2],
    "tuple_with_list": [0, 2, 3],
    "list_with_dict_set": [0, 2],
    "dict_int_keys": [0],
    "nan_same_object": [0],
    "nan_other_object": [0, 1],
    "list_subclass": [0],
    "list_then_subclass": [0, 2],
    "ordered_dict": [0],
    "hashable_mix": [0, 3, 4, 6, 7],
    "empties": [0, 1, 2, 3, 5, 6],
}


@pytest.mark.parametrize("case", sorted(_PARENT_KEPT))
def test_equal_statuses_that_cannot_be_hashed_are_one_status_as_before(case):
    statuses = _unhashable_cases()[case]
    records = {f"r{i}": {"status": s} for i, s in enumerate(statuses)}
    got = _named_statuses({"records": list(records)}, TrialCopy("", records))
    kept = [next(i for i, s in enumerate(statuses) if s is g) for g in got]
    assert kept == _PARENT_KEPT[case], (case, kept)


_UNHASHABLE_BUILD = """
names = [f"r{i}" for i in range(N)]
state = TrialCopy("", {n: {"status": STATUS} for i, n in enumerate(names)})
"""


@pytest.mark.parametrize(
    ("status", "label"),
    [
        ("[i]", "lists"),
        ("([i] if i % 2 else {'k': i})", "lists and mappings"),
    ],
)
def test_100000_records_of_distinct_statuses_that_cannot_be_hashed_are_read_in_under_a_second(
    status, label
):
    got = _statuses_case(
        _UNHASHABLE_BUILD.replace("(N)", f"({BIG})").replace("STATUS", status),
        "[state.records[n]['status'] for n in names]",
    )
    assert got["ok"] and got["n"] == BIG, (label, got)
    assert got["dt"] < SECOND, (label, got)


def test_100000_records_of_a_few_statuses_that_cannot_be_hashed_give_the_few_in_first_seen_order():
    got = _statuses_case(
        f"""names = [f"r{{i}}" for i in range({BIG})]
few = [[3], {{"k": 1}}, [1, 2], {{4}}, [3.0], {{"k": 1.0}}]
state = TrialCopy("", {{n: {{"status": few[i % 6]}} for i, n in enumerate(names)}})""",
        "[few[0], few[1], few[2], few[3]]",
    )
    assert got["ok"] and got["n"] == 4, got
    assert got["dt"] < SECOND, got


def test_a_trial_naming_100000_records_of_distinct_statuses_that_cannot_be_hashed_is_read_in_time():
    got = _child(
        _TRIAL_PRELUDE
        + f"""
recs = {{f"r{{i}}": {{"type": "doc", "status": [i]}} for i in range({BIG})}}
step = Step(ONT, InMemoryTrialPort(stage="", records=recs), operations={{"pair": op}})
req = Request("pair", "Ann", "p", {{}}, {{"records": list(recs)}})
t0 = time.perf_counter()
got = step.trial(req)
dt = time.perf_counter() - t0
print(json.dumps({{"dt": dt, "trial": type(got).__name__}}))
"""
    )
    assert got["trial"] == "Trial", got
    # the rest of a trial of 100,000 records (the copy of the state) takes about a second itself: the
    # bound is a few times that, and far below what a scan of the statuses takes (minutes)
    assert got["dt"] < 5.0, got


# ---- through the entry point

_TRIAL_PRELUDE = """
from byoo.process import *
from byoo.step import InMemoryTrialPort, Request, Step, Trial
ONT = ProcessOntology(
    roles=(Role("p", RoleKind.PERSON),),
    status_schemes=(StatusScheme(("doc",), ("open", "locked"), "open"),),
    actions=(Action("pair", Effect.RECORD, writes=("doc",), supports_trial=True),),
    admissibility=(AdmissibilityEntry("pair"),),
)
def op(copy, params):
    pass
"""


def test_a_trial_naming_100000_records_on_a_small_state_is_read_in_under_a_second():
    got = _child(
        _TRIAL_PRELUDE
        + f"""
port = InMemoryTrialPort(stage="", records={{"a": {{"type": "doc", "status": "open"}}}})
step = Step(ONT, port, operations={{"pair": op}})
names = ["a"] + [f"r{{i}}" for i in range({BIG})] + ["a"]
t0 = time.perf_counter()
got = step.trial(Request("pair", "Ann", "p", {{}}, {{"records": names}}))
dt = time.perf_counter() - t0
print(json.dumps({{"dt": dt, "trial": type(got).__name__}}))
"""
    )
    assert got["trial"] == "Trial", got
    assert got["dt"] < SECOND, got


def test_a_trial_naming_40000_records_of_distinct_statuses_is_read_in_under_a_second():
    got = _child(
        _TRIAL_PRELUDE
        + """
recs = {f"r{i}": {"type": "doc", "status": f"s{i}"} for i in range(40000)}
step = Step(ONT, InMemoryTrialPort(stage="", records=recs), operations={"pair": op})
t0 = time.perf_counter()
got = step.trial(Request("pair", "Ann", "p", {}, {"records": list(recs)}))
dt = time.perf_counter() - t0
print(json.dumps({"dt": dt, "trial": type(got).__name__}))
"""
    )
    assert got["trial"] == "Trial", got
    assert got["dt"] < SECOND, got


def test_a_refusal_names_a_repeated_record_once():
    ontology = ProcessOntology(
        roles=(Role("p", RoleKind.PERSON),),
        status_schemes=(StatusScheme(("doc",), ("open", "locked"), "open"),),
        actions=(Action("pair", Effect.RECORD, writes=("doc",), supports_trial=True),),
        admissibility=(
            AdmissibilityEntry("pair"),
            AdmissibilityEntry(
                "pair", status="locked", admit=False, reason="a locked doc is not paired"
            ),
        ),
    )
    records = {"a": {"type": "doc", "status": "open"}, "b": {"type": "doc", "status": "locked"}}
    step = Step(
        ontology,
        InMemoryTrialPort(stage="", records=records),
        operations={"pair": lambda c, p: None},
    )
    got = step.trial(Request("pair", "Ann", "p", {}, {"records": ["b", "a", "b", "a"]}))
    assert not isinstance(got, Trial)
    assert got.where.count("`b`") <= 1 and got.where.count("`a`") <= 1, got.where
