"""WP6b-1 unit A13 (ACE ruling, scope +1): `canonical` copies the parts a value holds in several places once.

A value with shared parts (one list held in many places, `levels` deep, `width` places at each level) is a tree
of `width ** levels` places to a walker that follows every place, and the base's copy was such a walker: `act`
on a value of depth 200 and width 2 never returned (the 13 GB incident). `byoo.step.canonical` now copies each
container once, by identity, and answers as the walk of every place answers:

- the same copy where the walk finishes (and the sharing kept), and the same first problem, in the same order,
  where it does not (a kind, a cycle through a shared part, a part met again deeper than the bound, keys that
  collide, a NaN key);
- a value whose copy would hold more than `SHARING_EXTRA` values beyond those it holds once is refused, after
  the walk found no other problem, with `SHARING_TOO_WIDE` (`DECLARATION_UNMET` at the step): everything after
  the boundary (canonical JSON of the parameters, the tagged JSON of a landed content, the equality of records,
  a key's hash) reads a value as a tree, and cannot be made linear. A value with no part held twice is never
  refused for its size.

Every call that may not return runs in a child process (`subprocess.run(..., timeout=10)`, killed on expiry),
and the value is built there and never shown: its text would be as large as the walk of every place. The oracle
below is the walk of every place as it was before this unit, kept verbatim.
"""

from __future__ import annotations

import enum
import json
import math
import os
import random
import subprocess
import sys
import time
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import pytest
from step_kit import SEED, book, make, put
from support import budgets

from byoo.process import RefusalKind
from byoo.records import Declaration, RecordStore
from byoo.step import STEP_KINDS, InMemoryTrialPort, Landing, RecordsTrialPort
from byoo.step import canonical as C
from byoo.step.canonical import (
    CONTENT_DEPTH,
    HOLDS_ITSELF,
    SHARING_EXTRA,
    SHARING_TOO_WIDE,
    TOO_DEEP,
    Uncopyable,
    canonical,
)

HERE = str(Path(__file__).resolve().parent)
sys.path.insert(0, str(Path(HERE).parent / "support"))  # tests/ is not a package

from platform_probes import rss_bytes

SECONDS = 6  # an unfixed copy has grown to about 450 MB by then (about 700 MB at 10 s)
FULL = os.environ.get("BYOO_FULL") == "1"

# ---- the child: builds the value there, answers in a few small facts ------------------------------------

CHILD = r"""
import json, os, sys
sys.path.insert(0, sys.argv[2])
sys.path.insert(0, os.path.join(sys.argv[2], os.pardir, "support"))
from byoo.step.canonical import canonical, Uncopyable
from own_peak import own_peak_bytes

import time

spec = json.loads(sys.argv[1])
NAN = float("nan")


def rss():
    return own_peak_bytes() // (1024 * 1024)  # MB


def dag(levels, width, bottom=None):
    cur = [] if bottom is None else [bottom]
    for _ in range(levels):
        cur = [cur] * width
    return cur


def tdag(levels, width, bottom=()):
    cur = bottom
    for _ in range(levels):
        cur = (cur,) * width
    return cur


def loop():
    x = []
    x.append(x)
    return x


def build(s):
    kind, arg = s
    if kind == "dag":
        return dag(*arg)
    if kind == "tdag":
        return tdag(*arg)
    if kind == "tdag_nan":
        return tdag(arg[0], arg[1], (NAN,))
    if kind in ("hdag", "hdag_nan"):  # a tuple subclass whose hash is one number: the caller can hold it as a key
        class H(tuple):
            __hash__ = lambda self: 7  # noqa: E731
        cur = H((NAN,)) if kind == "hdag_nan" else H()
        for _ in range(arg[0]):
            cur = H((cur,) * arg[1])
        return cur
    if kind == "keys_dicts":  # `arg[0]` small mappings holding one key of `arg[1]` elements
        shared = tuple(range(arg[1]))
        return [{shared: 1} for _ in range(arg[0])]
    if kind == "table":  # `arg` rows, each holding the same 5-element tuple
        tags = ("a", "b", "c", "d", "e")
        return [{"id": i, "tags": tags} for i in range(arg)]
    if kind == "twice":  # `arg` places of one list of one element: `arg - 1` values beyond those held once
        return [[0]] * arg
    if kind == "list":
        return [build(x) for x in arg]
    if kind == "key":
        return {build(arg): 1}
    if kind == "frozenset":
        return frozenset([build(arg)])
    if kind == "set":
        return {build(arg)}
    if kind == "object":
        return object()
    if kind == "loop":
        return loop()
    if kind == "big":
        return 2**20000
    if kind == "text":
        return "x"
    if kind == "twin_keys":  # two keys, distinct in memory, equal once copied
        class K(tuple):
            __hash__ = lambda self: 7
            __eq__ = lambda self, other: False
        return {K((1, 2)): 1, K((1, 2)): 2}
    raise SystemExit("unknown " + kind)


def step_case(s):
    from step_kit import book, fingerprint, make, req

    step, port = make()
    before = fingerprint(step, port)
    value = build(s["value"])
    where = s["where"]
    attachments = {"note": value} if where == "note" else {}
    extra = {"extra": value} if where == "param" else {}
    request = req("put", attachments=attachments, books={"b3": book("Three")}, **extra)
    out = {}
    trial = step.trial(request)
    out["trial"] = type(trial).__name__
    if hasattr(trial, "found"):
        out["trial_found"] = trial.found
        out["trial_kind"] = trial.kind.value
        out["trial_texts"] = [trial.found, trial.where, trial.required]
    landing = step.land(request)
    out["land"] = type(landing).__name__
    if hasattr(landing, "found"):
        out["land_found"] = landing.found
        out["land_kind"] = landing.kind.value
    out["state_kept"] = fingerprint(step, port) == before
    if out["land"] == "Landing":
        out["process_records"] = len(step.process_records())
    return out


if "step" in spec:
    print(json.dumps(step_case(spec["step"])))
    raise SystemExit(0)

value = build(spec["value"])
began = time.perf_counter()
try:
    got = canonical(value, params=spec.get("params", False))
except Uncopyable as err:
    out = {"outcome": "refused", "found": err.found, "names_field": err.names_field}
else:
    out = {"outcome": "ok"}
    if isinstance(got, list) and len(got) > 1:
        out["first_is_second"] = got[0] is got[1]
out["seconds"] = time.perf_counter() - began
out["rss_mb"] = rss()
print(json.dumps(out))
"""


def _rss_mb(pid: int) -> int:
    return rss_bytes(pid) // (1024 * 1024)


RSS_LIMIT_MB = budgets.held_under(900 * 1024 * 1024) // (1024 * 1024)
"""Megabytes (of 2**20 bytes) a child may hold before the parent stops it and fails the case."""


def run_child(script: str, spec: dict[str, Any], seconds: float = 0) -> dict[str, Any]:
    """`script` run in a child process given `spec` (and the directory of the tests) and `seconds` (`SECONDS`
    when 0), killed when they pass or when it holds more than `RSS_LIMIT_MB` (polled every 0.2 s): an
    assertion says which. The child's one line of JSON is the answer."""
    limit = seconds or SECONDS
    proc = subprocess.Popen(
        [sys.executable, "-c", script, json.dumps(spec), HERE],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    began = time.monotonic()
    try:
        while proc.poll() is None:
            if time.monotonic() - began > limit:
                proc.kill()
                raise AssertionError(f"the call was still running after {limit} s")
            if _rss_mb(proc.pid) > RSS_LIMIT_MB:
                proc.kill()
                raise AssertionError(f"the call held more than {RSS_LIMIT_MB} MB")
            time.sleep(0.2)
        out, err = proc.communicate()
    finally:
        if proc.poll() is None:
            proc.kill()
        proc.wait()
    assert proc.returncode == 0, err.decode(errors="replace")[-600:]
    return json.loads(out)


def child(spec: dict[str, Any], seconds: float = 0) -> dict[str, Any]:
    """What the child answered for the value `spec` names (built there), or an assertion if it did not return."""
    return run_child(CHILD, spec, seconds)


def refused(spec: dict[str, Any]) -> str:
    got = child(spec)
    assert got["outcome"] == "refused", "the value was copied"
    return got["found"]


# ---- the oracle: the walk of every place, as it was before this unit (kept verbatim) --------------------

_LIST, _TUPLE, _SET, _FROZENSET, _DICT = range(5)


def old_holds_nan(value: Any) -> bool:
    stack = [value]
    while stack:
        x = stack.pop()
        t = type(x)
        if t is float and math.isnan(x):
            return True
        if t is tuple or t is frozenset:
            stack.extend(x)
    return False


def old_built(shape: int, items: list[Any], params: bool) -> Any:
    if shape == _LIST:
        return items
    if shape == _TUPLE:
        return tuple(items)
    try:
        if shape == _DICT:
            keys = items[0::2]
            if any(old_holds_nan(k) for k in keys):
                raise Uncopyable(C.NAN_KEY)
            if params and any(type(k) is not str for k in keys):
                raise Uncopyable(C.KEY_NOT_TEXT)
            out = dict(zip(keys, items[1::2], strict=True))
            if len(out) != len(keys):
                raise Uncopyable(C.KEYS_COLLIDE)
            return out
        if any(old_holds_nan(x) for x in items):
            raise Uncopyable(C.NAN_KEY)
        made = frozenset(items) if shape == _FROZENSET else set(items)
    except TypeError:
        raise Uncopyable(C.UNHASHABLE) from None
    if len(made) != len(items):
        raise Uncopyable(C.ELEMENTS_COLLIDE)
    return made


def old_copy(root: Any, params: bool) -> Any:
    bits = C.PARAM_INT_BITS if params else C.INT_BITS
    holder: list[Any] = [None]
    path: set[int] = set()
    stack: list[tuple[bool, Any, int, list[Any], int]] = [(False, root, 1, holder, 0)]
    while stack:
        build, value, depth, sink, index = stack.pop()
        if build:
            shape, items, ident = value
            path.discard(ident)
            sink[index] = old_built(shape, items, params)
            continue
        t = type(value)
        if value is None or t is bool:
            sink[index] = value
            continue
        scalar = C._scalar_base(t, params)
        if scalar is not None:
            plain = value if t is scalar else C._scalar_subclass(value, t, scalar)
            if scalar is int and plain.bit_length() > bits:
                raise Uncopyable(C.TOO_LONG)
            sink[index] = plain
            continue
        if issubclass(t, dict):
            shape = _DICT
            elements = [x for pair in dict.items(value) for x in pair]
        elif issubclass(t, list):
            shape, elements = _LIST, list(list.__iter__(value))
        elif issubclass(t, tuple):
            shape, elements = _TUPLE, list(tuple.__iter__(value))
        elif not params and issubclass(t, frozenset):
            shape, elements = _FROZENSET, list(frozenset.__iter__(value))
        elif not params and issubclass(t, set):
            shape, elements = _SET, list(set.__iter__(value))
        elif issubclass(t, Mapping):
            raise Uncopyable(f"a mapping that is not a dict (kind {C._kind_name(t)}): pass a dict")
        else:
            raise Uncopyable(f"a value of kind {C._kind_name(t)}")
        ident = id(value)
        if ident in path:
            raise Uncopyable(C.HOLDS_ITSELF)
        if depth > CONTENT_DEPTH:
            raise Uncopyable(C.TOO_DEEP)
        path.add(ident)
        items: list[Any] = [None] * len(elements)
        stack.append((True, (shape, items, ident), depth, sink, index))
        for i in range(len(elements) - 1, -1, -1):
            stack.append((False, elements[i], depth + 1, items, i))
    return holder[0]


def old_canonical(value: Any, *, params: bool = False) -> Any:
    try:
        return old_copy(value, params)
    except Uncopyable:
        raise
    except Exception:  # noqa: BLE001
        raise Uncopyable(C.RAISED) from None


# ---- what a copy is, without showing it ------------------------------------------------------------------


def shape(x: Any) -> Any:
    """A copy as a hashable tree of kinds and values (a float by its text, so that a NaN is itself)."""
    t = type(x)
    if t is float:
        return ("float", repr(x))
    if t in (list, tuple):
        return (t.__name__, tuple(shape(v) for v in x))
    if t is dict:
        return ("dict", tuple((shape(k), shape(v)) for k, v in x.items()))
    if t in (set, frozenset):
        return (t.__name__, frozenset(shape(v) for v in x))
    return (t.__name__, x)


def answer(call, value: Any, params: bool) -> tuple:
    """The copy's shape, or the refusal's text: what a caller can tell apart."""
    try:
        return ("ok", shape(call(value, params=params)))
    except Uncopyable as err:
        return ("refused", err.found, err.names_field)


def same_answer(value: Any, params: bool) -> bool:
    return answer(old_canonical, value, params) == answer(canonical, value, params)


def dag(levels: int, width: int, bottom: Any = None) -> list:
    cur: list = [] if bottom is None else [bottom]
    for _ in range(levels):
        cur = [cur] * width
    return cur


# ---- 1: a value of depth 200 and width 2 -----------------------------------------------------------------


@pytest.mark.parametrize("params", [False, True])
def test_a_dag_of_depth_200_and_width_2_is_answered_with_the_bound(params):
    assert refused({"value": ["dag", [199, 2]], "params": params}) == SHARING_TOO_WIDE


@pytest.mark.parametrize("params", [False, True])
def test_a_small_dag_is_copied_as_the_walk_copies_it_and_keeps_its_sharing(params):
    value = dag(6, 2)
    assert same_answer(value, params)
    got = canonical(value, params=params)
    once = got[0] is got[1]
    fresh = got is not value and got[0] is not value[0]
    assert once, "the copy holds the shared part once"
    assert fresh, "the copy is not the value"


def test_the_sharing_is_kept_in_the_child_too():
    got = child({"value": ["dag", [8, 2]]})
    assert got["outcome"] == "ok" and got["first_is_second"] is True


def test_a_dag_of_tuples_a_mapping_key_a_set_element_are_answered_with_the_bound():
    # a key is hashed where the caller builds the mapping: the one that can be built is of 2 ** 22 places
    key = ["tdag", [21, 2]]
    assert refused({"value": ["key", key]}) == SHARING_TOO_WIDE
    assert refused({"value": ["frozenset", key]}) == SHARING_TOO_WIDE
    assert refused({"value": ["set", key]}) == SHARING_TOO_WIDE
    deep = ["tdag", [197, 2]]  # one level for the holder
    assert refused({"value": ["list", [deep]]}) == SHARING_TOO_WIDE
    assert refused({"value": ["tdag", [199, 2]]}) == SHARING_TOO_WIDE


@pytest.mark.parametrize("holder", ["key", "set", "frozenset"])
def test_a_key_the_caller_holds_cheaply_but_whose_copy_hashes_every_place_is_answered_with_the_bound(
    holder,
):
    """A tuple subclass with a hash of its own is a key the caller builds in no time, and the copy of it is a
    plain tuple that hashes every place: 2 ** 198 of them."""
    assert refused({"value": [holder, ["hdag", [197, 2]]]}) == SHARING_TOO_WIDE


@pytest.mark.parametrize("holder", ["key", "set", "frozenset"])
def test_a_nan_at_the_foot_of_such_a_key_is_found_without_reading_every_place(holder):
    assert refused({"value": [holder, ["hdag_nan", [197, 2]]]}) == C.NAN_KEY


def test_a_problem_after_a_key_that_is_too_wide_to_hash_is_still_the_first_problem():
    wide = ["key", ["tdag", [21, 2]]]
    assert refused({"value": ["list", [wide, ["object", 0]]]}) == "a value of kind object"
    assert refused({"value": ["list", [["object", 0], wide]]}) == "a value of kind object"


def test_a_nan_deep_in_a_shared_key_is_found_where_the_walk_would_find_it():
    assert refused({"value": ["key", ["tdag_nan", [21, 2]]]}) == C.NAN_KEY


@pytest.mark.parametrize(
    ("then", "found"),
    [
        (["object", 0], "a value of kind object"),
        (["big", 0], C.TOO_LONG),
        (["loop", 0], HOLDS_ITSELF),
        (["twin_keys", 0], C.KEYS_COLLIDE),
    ],
)
def test_a_problem_after_a_shared_part_comes_before_the_bound(then, found):
    assert refused({"value": ["list", [["dag", [198, 2]], then]]}) == found


@pytest.mark.parametrize(
    ("first", "found"),
    [
        (["object", 0], "a value of kind object"),
        (["loop", 0], HOLDS_ITSELF),
        (["dag", [199, 2]], TOO_DEEP),  # one level too many under the holder
    ],
)
def test_a_problem_before_a_shared_part_is_the_first_problem(first, found):
    assert refused({"value": ["list", [first, ["dag", [198, 2]]]]}) == found


def test_a_cycle_through_a_shared_part_still_holds_itself():
    shared: list = []
    top = [shared, shared]
    shared.append(top)
    assert answer(canonical, top, False) == ("refused", HOLDS_ITSELF, False)
    assert answer(old_canonical, top, False) == ("refused", HOLDS_ITSELF, False)
    cycle = [dag(5, 2), [shared]]
    assert answer(canonical, cycle, True) == answer(old_canonical, cycle, True)


# ---- 2: through the step, with the base alone --------------------------------------------------------------


@pytest.mark.parametrize("where", ["note", "param"])
def test_the_step_refuses_a_dag_on_a_trial_and_a_landing_and_changes_nothing(where):
    got = child({"step": {"value": ["dag", [199, 2]], "where": where}})
    assert got["trial"] == "Refusal" and got["land"] == "Refusal"
    assert got["trial_kind"] == got["land_kind"] == RefusalKind.DECLARATION_UNMET.value
    assert SHARING_TOO_WIDE in got["trial_found"] and SHARING_TOO_WIDE in got["land_found"]
    assert got["state_kept"] is True


def test_the_step_lands_a_small_dag_as_a_content():
    got = child({"step": {"value": ["dag", [5, 2]], "where": "note"}})
    assert got["trial"] == "Trial" and got["land"] == "Landing"
    assert got["process_records"] == 1


def test_a_shared_value_within_the_bound_lands_on_both_ports_and_reads_back_as_the_tree(tmp_path):
    """The consumers after the boundary read the copy as a tree (tagged JSON, canonical JSON of the parameters,
    equality of records): at 2 ** 16 places they land, and a fresh port reads back the value of every place."""
    seed = json.loads(json.dumps(SEED))
    ports = {
        "memory": InMemoryTrialPort(stage="", records=json.loads(json.dumps(seed))),
        "records": RecordsTrialPort(
            RecordStore(tmp_path / "r", Declaration(kinds=STEP_KINDS)), stage="", records=seed
        ),
    }
    for kind, port in ports.items():
        step, _ = make(port=port)
        got = step.land(
            put({"b3": book("Three")}, attachments={"note": dag(15, 2)}, shared=dag(15, 2))
        )
        assert isinstance(got, Landing), (kind, type(got).__name__)
        (landed,) = [r for r in port.process_records() if r.name == "note"]
        equal = landed.content == dag(15, 2)
        assert equal, kind
    fresh = RecordsTrialPort(RecordStore(tmp_path / "r", Declaration(kinds=STEP_KINDS)), stage="")
    (read,) = [r for r in fresh.process_records() if r.name == "note"]
    equal = read.content == dag(15, 2)
    assert equal


# ---- 3 and 4: the refusal is one short line ---------------------------------------------------------------


def test_the_bound_refusal_is_one_line_of_at_most_4000_characters():
    assert "\n" not in SHARING_TOO_WIDE and len(SHARING_TOO_WIDE) <= 4000
    got = child({"step": {"value": ["dag", [199, 2]], "where": "note"}})
    for text in got["trial_texts"]:
        assert "\n" not in text and len(text) <= 4000


# ---- the bound: exact, and never for a value with no shared part ------------------------------------------


def verdict(value: Any, params: bool = False) -> str:
    """ "ok", or what the copy refused, without the walk of every place over the copy."""
    try:
        canonical(value, params=params)
    except Uncopyable as err:
        return err.found
    return "ok"


def test_the_bound_is_exact_in_values_beyond_those_held_once():
    held = [0]
    ok = [held] * (SHARING_EXTRA + 1)  # SHARING_EXTRA more places than the one list holds
    assert verdict(ok) == "ok"
    over = [held] * (SHARING_EXTRA + 2)
    assert verdict(over) == SHARING_TOO_WIDE
    assert verdict(over, True) == SHARING_TOO_WIDE


def test_a_value_with_no_part_held_twice_is_never_refused_for_its_size():
    assert verdict(list(range(SHARING_EXTRA + 50_000))) == "ok"
    assert verdict([[i] for i in range(SHARING_EXTRA // 4)]) == "ok"
    nested = {str(i): {"k": [i, (i,)]} for i in range(60_000)}
    assert verdict(nested, True) == "ok"
    empties = [()] * (
        SHARING_EXTRA + 50_000
    )  # the one empty tuple holds nothing, so shares nothing
    assert verdict(empties) == "ok"


def test_scalars_and_empty_parts_held_many_times_are_not_a_shared_part():
    empty: list = []
    assert verdict([empty] * (SHARING_EXTRA + 50_000)) == "ok"
    assert verdict(["same text"] * (SHARING_EXTRA + 50_000)) == "ok"


# ---- the depth bound is read where the part is met, not where it was first met ----------------------------


def chain(height: int, bottom: Any = 0) -> list:
    x: Any = [bottom]
    for _ in range(height - 1):
        x = [x]
    return x


def over(levels: int, inner: Any) -> list:
    for _ in range(levels):
        inner = [inner]
    return inner


DEPTHS = [
    # (levels above the part at its first place, at its second, the part's height); the deepest container is
    # at depth 1 + levels + height
    (10, 150, 40),  # 51 then 191: both within the bound
    (10, 150, 49),  # 60 then 200
    (10, 150, 50),  # 61 then 201: the second place is too deep
    (150, 10, 50),  # the deep place first
    (149, 10, 50),
    (10, 148, 51),
    (190, 0, 9),
    (190, 0, 10),
    (0, 190, 9),
    (0, 190, 10),
    (60, 60, 140),
    (60, 60, 139),
]


@pytest.mark.parametrize("params", [False, True])
@pytest.mark.parametrize(("first", "second", "height"), DEPTHS)
def test_a_part_met_again_at_another_depth_is_walked_for_that_depth(first, second, height, params):
    part = chain(height)
    for value in (
        [over(first, part), over(second, part)],
        [over(second, part), over(first, part), over(first, part)],
        [over(first, part), {"k": over(second, part)}],
    ):
        assert same_answer(value, params)


def test_a_part_met_deeper_the_second_time_is_too_deep_though_the_first_place_was_fine():
    part = chain(60)
    value = [over(10, part), over(135, part)]  # 1 + 10 + 60 = 71 ; 1 + 135 + 60 = 196 fine
    assert answer(canonical, value, False)[0] == "ok"
    value = [over(10, part), over(140, part)]  # 201
    assert answer(canonical, value, False) == ("refused", TOO_DEEP, False)
    assert answer(old_canonical, value, False) == ("refused", TOO_DEEP, False)


# ---- the differential: random small trees and DAGs, the walk of every place as the oracle ------------------


class Tup(tuple):
    __slots__ = ()


class Lst(list):
    def __iter__(self):
        raise RuntimeError("a method of the subclass ran")


class Dct(dict):
    pass


class Num(int):
    pass


class Level(enum.IntEnum):
    LOW = 1
    HIGH = 2


class Twin(tuple):
    """Two of them are distinct in memory and equal once copied to the plain tuple."""

    __slots__ = ()

    def __hash__(self):
        return 7

    def __eq__(self, other):
        return False


class Odd(Mapping):
    def __getitem__(self, key):
        raise KeyError(key)

    def __iter__(self):
        return iter(())

    def __len__(self):
        return 0


SCALARS = [None, True, False, 0, 1, 2, -3, 1.5, 0.0, "a", "b", "", b"x", 2**70, Level.LOW, "key"]


def generate(rng: random.Random) -> Any:
    """A random value whose walk of every place is small: containers built from earlier ones (shared parts),
    chains of single-element lists (depth), and now and then a refusal's cause."""
    pool: list[tuple[Any, bool, int]] = [(s, True, 1) for s in SCALARS]  # (value, hashable, places)
    pool += [(float("nan"), True, 1)]
    lists: list[list] = []

    def pick(hashable: bool = False):
        choices = [p for p in pool if p[1]] if hashable else pool
        if not hashable and rng.random() < 0.6 and len(pool) > len(SCALARS) + 1:
            choices = pool[len(SCALARS) + 1 :]
        return rng.choice(choices)

    for _ in range(rng.randint(2, 14)):
        kind = rng.choice(
            ["list", "list", "tuple", "tuple", "dict", "set", "frozenset", "chain", "sub", "bad"]
        )
        if kind in ("list", "tuple", "sub"):
            kids = [pick() for _ in range(rng.randint(0, 4))]
            items = [k[0] for k in kids]
            places = 1 + sum(k[2] for k in kids)
            hashable = all(k[1] for k in kids)
            if kind == "list":
                node, hashable = items, False
                lists.append(node)
            elif kind == "tuple":
                node = tuple(items)
            else:
                which = rng.choice(["tup", "dct", "lst"])
                if which == "tup":
                    node = Tup(items)
                elif which == "dct":
                    node, hashable = Dct((str(i), x) for i, x in enumerate(items)), False
                    places += len(items)
                else:
                    node, hashable = Lst(items), False
        elif kind == "dict":
            n = rng.randint(0, 3)
            keys = [pick(True) for _ in range(n)]
            vals = [pick() for _ in range(n)]
            node = {}
            for k, v in zip(keys, vals, strict=True):
                node[k[0]] = v[0]
            places = 1 + sum(k[2] + v[2] for k, v in zip(keys, vals, strict=True))
            hashable = False
        elif kind in ("set", "frozenset"):
            kids = [pick(True) for _ in range(rng.randint(0, 3))]
            made = set()
            for k in kids:
                made.add(k[0])
            node = frozenset(made) if kind == "frozenset" else made
            places = 1 + sum(k[2] for k in kids)
            hashable = kind == "frozenset"
        elif kind == "chain":
            kid = pick()
            node, hashable, places = kid[0], kid[1], kid[2]
            for _ in range(rng.choice([1, 5, 40, 150, 190, 199, 200, 201])):
                node = [node]
                places += 1
            hashable = False
            lists.append(node)
        else:
            node = rng.choice(
                [object(), Num(5), Odd(), Twin((1, 2)), {Twin((1, 2)): 1, Twin((1, 2)): 2}]
            )
            hashable, places = False, 1
        if places <= 3000:
            pool.append((node, hashable, places))
    members = pool[len(SCALARS) + 1 :] or [([], False, 1)]
    root = [m[0] for m in rng.sample(members, k=min(len(members), rng.randint(1, 3)))]
    total = 1 + sum(m[2] for m in members if any(m[0] is r for r in root))
    if rng.random() < 0.15 and total < 3000:
        x = rng.choice([r for r in root if isinstance(r, list)] or [root])
        x.append(x if rng.random() < 0.5 else root)
    return root if rng.random() < 0.8 else root[0]


SEEDS = range(3000 if FULL else 400)


@pytest.mark.parametrize("params", [False, True])
def test_the_copy_answers_as_the_walk_of_every_place_on_random_values(params):
    differing = []
    for seed in SEEDS:
        value = generate(random.Random(seed))
        if not same_answer(value, params):
            differing.append(seed)
    assert not differing, f"seeds that answer differently: {differing[:10]}"


def held_twice(value: Any) -> bool:
    """Whether some container of `value` (not a cycle) is held in two places."""
    ids: set[int] = set()
    stack = [value]
    while stack:
        x = stack.pop()
        if type(x) in (list, tuple, dict, set, frozenset) and len(x):
            if id(x) in ids:
                return True
            ids.add(id(x))
            stack.extend([y for kv in x.items() for y in kv] if type(x) is dict else list(x))
    return False


def test_the_random_values_cover_both_answers_and_shared_parts():
    kinds: dict[str, int] = {}
    shared = 0
    for seed in SEEDS:
        value = generate(random.Random(seed))
        got = answer(old_canonical, value, False)
        name = "ok" if got[0] == "ok" else got[1][:30]
        kinds[name] = kinds.get(name, 0) + 1
        if got[0] == "ok" and held_twice(value):
            shared += 1
    assert kinds.get("ok", 0) > 40, sorted(kinds)
    assert shared > 20, shared
    assert len(kinds) >= 6, sorted(kinds)
    assert HOLDS_ITSELF[:30] in kinds and TOO_DEEP[:30] in kinds, sorted(kinds)
