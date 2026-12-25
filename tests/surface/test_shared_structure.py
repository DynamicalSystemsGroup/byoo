"""A value whose parts are shared (one list held fifty times over thirty levels, a mapping of mappings that hold
one mapping) is read as a tree by a walker that follows every place a part sits, and the walk grows as the
width to the power of the depth: a call a library caller makes with a value of that shape never returns.

The walkers of a caller's value (`forms.terms_problem`, `forms.same`, the JSON check of a record, `forms.plain`)
and the request an operation builds from it meet each part once, and answer as the walk that follows every
place would: the same first problem at the same path (the path of the part's first place in the walk), the same
answer on a small value, and the same answer on a cycle. A value whose sharing would make the copy of it hold
more than `forms.NODES` values beyond what it holds once is refused before the step, with one line, and a value
with no part held twice is never refused for its size.

Every call that may not return is run in a child process that may hold 1 GiB and is given ten seconds, and
is killed when they pass, so that a walk that does not return fails an assertion and neither holds the suite nor
fills the machine.
"""

from __future__ import annotations

import copy
import pickle
import random
import subprocess
import sys
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest
from byoo_surface import forms
from byoo_surface.layer import bulk
from byoo_surface.layer import operations as ops
from byoo_surface.layer.refusals import BAD_ARGUMENTS, SurfaceError
from support import budgets
from support.sizes import SHARED_PARTS_SEEDS
from surface_kit import ANA, crate, started

SECONDS = 10
BAD = {"@value": 3}  # a value object whose `@value` is no text: an ill-formed RDF term
GOOD = {"@id": "http://example.test/a"}


CHILD = """
import os, pickle, sys
sys.path.insert(0, sys.argv[1])
sys.path.append(os.path.dirname(sys.argv[1]))  # tests/, for `support`
import test_shared_structure as m
sys.stdout.buffer.write(pickle.dumps(m.resolved(*pickle.loads(sys.stdin.buffer.read()))))
"""
HERE = str(Path(__file__).resolve().parent)


@dataclass(frozen=True)
class Shape:
    """A value with shared parts, named by its kind and size and built where it is used (the child process):
    a failure shows the name, never the value, whose text would be as large as the walk of every place."""

    kind: str  # list, dict, fan, bad_first, loop
    levels: int = 0
    width: int = 0
    bottom: Any = None

    def build(self) -> Any:
        if self.kind == "list":
            return dag(self.levels, self.width, self.bottom)
        if self.kind == "dict":
            return dict_dag(self.levels, self.width, self.bottom)
        if self.kind == "fan":  # `width` places of one list of `levels` values
            return [list(range(self.levels))] * self.width
        if (
            self.kind == "walls"
        ):  # `levels` lists, each of the list inside it and one list of `width` values
            part = list(range(self.width))
            cur: list = [part]
            for _ in range(self.levels):
                cur = [cur, part]
            return cur
        if self.kind == "ladder":  # `levels` lists, each holding the one inside it `width` times
            cur2: list = [0]
            for _ in range(self.levels):
                cur2 = [cur2] * self.width
            return cur2
        if (
            self.kind == "wrappers"
        ):  # `levels` lists, each the list inside it and one list of `width` values
            part = list(range(self.width))
            cur3: list = [part]
            for _ in range(self.levels):
                cur3 = [cur3, part]
            return cur3
        if self.kind == "late":  # the list met at depth 5, then in `levels` other places at depth 7
            part = list(range(self.width))
            return [[[[[[part]]]]] for _ in range(self.levels)] + [[[[part]]]]
        if self.kind == "bad_first":
            return [BAD, dag(self.levels, self.width)]
        assert self.kind == "loop"
        loop: list = []
        loop.extend([loop] * max(self.width, 1))
        return loop


def resolved(call, args, kwargs):
    """`call` of `args` and `kwargs` in which each `Shape` (the same one wherever it is repeated) is built."""
    made: dict[int, Any] = {}

    def one(x):
        return made.setdefault(id(x), x.build()) if isinstance(x, Shape) else x

    return call(*[one(x) for x in args], **{k: one(v) for k, v in kwargs.items()})


def guarded(call, *args: Any, **kwargs: Any) -> Any:
    """`call(*args, **kwargs)` run in a child process (each `Shape` among the arguments built there) that is
    given `SECONDS` and killed when they pass. `call` is a function of a module on the path of the tests,
    and the value it answers can be pickled."""
    try:
        done = subprocess.run(
            [sys.executable, "-c", CHILD, HERE],
            input=pickle.dumps((call, args, kwargs)),
            capture_output=True,
            check=False,
            timeout=SECONDS,
        )
    except subprocess.TimeoutExpired:
        raise AssertionError(f"{call.__name__} was still running after {SECONDS} s") from None
    assert done.returncode == 0, done.stderr.decode(errors="replace")[-600:]
    return pickle.loads(done.stdout)


def raised(call, *args: Any) -> tuple[str, str]:
    """What `call(*args)` raised: the name of the kind and its text."""
    try:
        call(*args)
    except Exception as exc:  # noqa: BLE001
        return type(exc).__name__, str(exc)
    return "", ""


def dag(levels: int, width: int, bottom: Any = None) -> list:
    """A list of `width` places of one list, itself of `width` places of one list, and so on `levels` deep."""
    cur: list = [] if bottom is None else [bottom]
    for _ in range(levels):
        cur = [cur] * width
    return cur


def dict_dag(levels: int, width: int, bottom: Any = None) -> dict:
    """The same of mappings: `width` keys of one mapping, `levels` deep."""
    cur: dict = {} if bottom is None else {"bottom": bottom}
    for _ in range(levels):
        cur = {str(i): cur for i in range(width)}
    return cur


# ---- the walks that follow every place of a value (what each walker answered before, kept as the oracle) -----


def tree_terms_problem(value: Any) -> str | None:
    stack: list[tuple[Any, str, int]] = [(value, "", 0)]
    while stack:
        item, at, depth = stack.pop()
        if depth > forms.DEPTH:
            continue
        if isinstance(item, Mapping):
            problem = forms.term_problem(item)
            if problem is not None:
                return forms.bounded(f"{problem}, at {at}" if at else problem)
            children = [
                (v, f"{at}.{forms._segment(k)}" if at else forms._segment(k))
                for k, v in item.items()
            ]
        elif isinstance(item, list | tuple):
            children = [(v, f"{at}[{i}]") for i, v in enumerate(item)]
        else:
            continue
        stack.extend((v, where, depth + 1) for v, where in reversed(children))
    return None


def tree_same(a: Any, b: Any) -> bool:
    stack = [(a, b)]
    while stack:
        x, y = stack.pop()
        if type(x) is not type(y):
            return False
        if type(x) is float:
            if repr(x) != repr(y):
                return False
        elif type(x) is dict:
            if len(x) != len(y):
                return False
            kinds = {(type(k), k) for k in y}
            for k, v in x.items():
                if (type(k), k) not in kinds:
                    return False
                stack.append((v, y[k]))
        elif type(x) in (list, tuple):
            if len(x) != len(y):
                return False
            stack.extend(zip(x, y, strict=True))
        elif x != y:
            return False
    return True


def tree_json_problem(value: Any) -> str | None:
    stack: list[tuple[Any, str]] = [(value, "")]
    while stack:
        item, at = stack.pop()
        kind = type(item)
        if item is None or kind in (bool, int, float, str):
            continue
        if kind is list:
            stack.extend((v, f"{at}[{i}]") for i, v in enumerate(item))
        elif kind is dict:
            for k, v in item.items():
                if type(k) is not str:
                    return forms.bounded(
                        f"a mapping key that is a {type(k).__name__}, not a text, at {at}"
                    )
                stack.append((v, f"{at}.{forms._segment(k)}" if at else forms._segment(k)))
        else:
            return forms.bounded(
                f"a {kind.__name__}, which JSON has no form for, at {at or 'the record'}"
            )
    return None


# ---- random small values with shared parts -----------------------------------------------------------------

LEAVES = (
    1,
    "a",
    None,
    2.5,
    GOOD,
    {"plain": "x"},
    BAD,
    {"@value": "t", "@language": "en"},
    {"k": BAD},
)


def spec_of(seed: int, bad: bool = True) -> list[tuple[str, list]]:
    """Nodes, each of kind list, tuple or dict, whose children are a leaf or an earlier node (the last is the
    root): small enough that the walk of every place ends."""
    rng = random.Random(seed)
    nodes: list[tuple[str, list]] = []
    for n in range(rng.randint(3, 7)):
        kids: list = []
        for _ in range(rng.randint(1, 3)):
            if n and rng.random() < 0.6:
                kids.append(("node", rng.randrange(n)))
            else:
                leaf = rng.choice(LEAVES if bad else LEAVES[:6])
                kids.append(("leaf", leaf))
        nodes.append((rng.choice(("list", "tuple", "dict")), kids))
    return nodes


def build(
    spec: list[tuple[str, list]], shared: bool = True, change: tuple[int, int] | None = None
) -> Any:
    """The value `spec` describes: a node met in several places is one object when `shared`, and an object
    for each place when not; `change` makes the child `(node, place)` another value."""
    made: dict[int, Any] = {}

    def make(n: int) -> Any:
        if shared and n in made:
            return made[n]
        kind, kids = spec[n]
        parts = []
        for i, (what, ref) in enumerate(kids):
            if what == "node":
                parts.append(make(ref))
            else:
                parts.append(copy.deepcopy(ref) if change != (n, i) else [ref, "changed"])
        out = (
            parts
            if kind == "list"
            else tuple(parts)
            if kind == "tuple"
            else {f"k{i}": p for i, p in enumerate(parts)}
        )
        made[n] = out
        return out

    return make(len(spec) - 1)


SEEDS = range(SHARED_PARTS_SEEDS)
NESTED_MORE_THAN_FOUR = (81,)
"""The first seed whose small value is nested more than four levels: no seed of `SEEDS` reaches the refusal at a
`deepest` of 4, so this one is kept by name beside them."""


# ---- forms.terms_problem -------------------------------------------------------------------------------------


def test_R9_a_list_that_holds_one_list_fifty_times_over_thirty_levels_is_walked_in_time():
    assert guarded(forms.terms_problem, Shape("list", 30, 50)) is None


def test_R9_a_mapping_of_mappings_that_hold_one_mapping_fifty_times_over_a_hundred_levels_is_walked_in_time():
    assert guarded(forms.terms_problem, Shape("dict", 100, 50)) is None


def test_R9_a_problem_at_the_bottom_of_shared_parts_is_found_at_the_path_of_its_first_place():
    problem = forms.term_problem(BAD)
    assert (
        guarded(forms.terms_problem, Shape("list", 30, 50, BAD)) == f"{problem}, at " + "[0]" * 31
    )
    assert tree_terms_problem(dag(3, 2, BAD)) == f"{problem}, at " + "[0]" * 4
    path = ".".join(["0"] * 100 + ["bottom"])
    assert guarded(forms.terms_problem, Shape("dict", 100, 50, BAD)) == f"{problem}, at {path}"


@pytest.mark.parametrize("seed", SEEDS)
def test_R9_a_small_value_with_shared_parts_gets_the_answer_of_the_walk_of_every_place(seed):
    value = build(spec_of(seed))
    assert forms.terms_problem(value) == tree_terms_problem(value)


@pytest.mark.parametrize("seed", SEEDS)
def test_R9_a_small_value_with_no_term_problem_in_it_is_found_clean(seed):
    value = build(spec_of(seed, bad=False))
    assert forms.terms_problem(value) is None
    assert forms.terms_problem(build(spec_of(seed, bad=False), shared=False)) is None


@pytest.mark.parametrize("length", range(190, 206))
def test_R9_a_part_met_first_too_deep_to_show_its_problem_is_walked_again_where_it_is_met_nearer_the_top(
    length,
):
    """`root = [chain, part]`: the chain of `length` lists ends in `part`, so `part` is met first at depth
    `length + 1`, and its term (one level below) is past the bound of `forms.DEPTH` when `length` is 199 or
    more; the second place of `part` is at depth 1, where the term is within the bound."""
    part = [BAD]
    chain: Any = part
    for _ in range(length):
        chain = [chain]
    root = [chain, part]
    path = "[0]" * (length + 2) if length + 2 <= forms.DEPTH else "[1][0]"
    assert tree_terms_problem(root) == f"{forms.term_problem(BAD)}, at {path}"
    assert forms.terms_problem(root) == tree_terms_problem(root)


@pytest.mark.parametrize("length", range(190, 206))
def test_R9_a_part_met_first_near_the_top_and_again_deeper_is_not_walked_a_second_time(length):
    part = [BAD]
    chain: Any = part
    for _ in range(length):
        chain = [chain]
    root = [part, chain]  # the term of `part` is found at the first place, whatever the length
    assert forms.terms_problem(root) == tree_terms_problem(root)
    assert tree_terms_problem(root).endswith("at [0][0]")


def test_R9_a_list_that_holds_itself_twice_is_walked_in_time_and_has_no_problem():
    assert guarded(forms.terms_problem, Shape("loop", width=2)) is None


def test_R9_a_list_that_holds_itself_and_a_bad_term_gives_the_answer_of_the_walk_to_the_bound():
    loop: list = []
    loop.extend([loop, BAD])
    got = forms.terms_problem(loop)
    assert got == tree_terms_problem(loop)
    assert got is not None and got.endswith("at " + "[0]" * (forms.DEPTH - 1) + "[1]")


# ---- forms.same ----------------------------------------------------------------------------------------------


def test_R9_two_values_that_hold_one_part_fifty_times_over_thirty_levels_are_compared_in_time():
    one = Shape("list", 30, 50)
    assert guarded(forms.same, one, one) is True
    assert guarded(forms.same, one, Shape("list", 30, 50)) is True
    assert guarded(forms.same, Shape("dict", 100, 50), Shape("dict", 100, 50)) is True


def test_R9_two_values_that_differ_at_the_bottom_of_shared_parts_are_found_to_differ():
    assert guarded(forms.same, Shape("list", 30, 50, 1), Shape("list", 30, 50, 2)) is False
    assert guarded(forms.same, Shape("list", 30, 50, 1), Shape("list", 30, 50, 1.0)) is False
    assert guarded(forms.same, Shape("dict", 100, 50, "a"), Shape("dict", 100, 50, "b")) is False
    assert guarded(forms.same, Shape("list", 30, 50, 1), Shape("list", 29, 50, 1)) is False


def test_R9_a_part_shared_in_one_value_is_compared_with_each_of_the_parts_it_is_held_against():
    """The one part `s` is compared against `t1`, which equals it, and against `t2`, which does not: a pair
    kept by the first of the two values alone would take the second pair for the first."""
    s = [1, [2]]
    one = [s, s]
    assert guarded(forms.same, one, [[1, [2]], [1, [2]]]) is True
    assert guarded(forms.same, one, [[1, [2]], [1, [3]]]) is False
    assert guarded(forms.same, one, [[1, [3]], [1, [2]]]) is False
    assert guarded(forms.same, {"a": s, "b": s}, {"a": [1, [2]], "b": [1, [9]]}) is False


@pytest.mark.parametrize("seed", SEEDS)
def test_R9_a_small_value_with_shared_parts_is_compared_as_the_walk_of_every_place_does(seed):
    spec = spec_of(seed, bad=False)
    one = build(spec)
    for other in (
        build(spec),
        build(spec, shared=False),
        build(spec, change=(0, 0)),
        build(spec, shared=False, change=(len(spec) - 1, 0)),
        build(spec_of(seed + 1000, bad=False)),
    ):
        assert forms.same(one, other) is tree_same(one, other)
        assert forms.same(other, one) is tree_same(other, one)


def test_R9_a_list_that_holds_itself_is_the_same_as_itself_and_as_a_copy_of_itself():
    loop = Shape("loop", width=1)
    assert guarded(forms.same, loop, loop) is True
    assert guarded(forms.same, loop, Shape("loop", width=1)) is True


# ---- the JSON check of a record --------------------------------------------------------------------------------


def test_R9_a_record_that_holds_one_part_fifty_times_over_thirty_levels_is_checked_in_time():
    assert guarded(forms._json_problem, Shape("list", 30, 50)) is None
    assert guarded(forms._json_problem, Shape("dict", 100, 50)) is None


def test_R9_a_part_JSON_has_no_form_for_at_the_bottom_of_shared_parts_is_named_at_its_first_place():
    """The walk takes the last place of a list first, so the first place it meets is the last of each."""
    assert tree_json_problem(dag(3, 2, {1, 2})).endswith("at [1][1][1][0]")
    got = guarded(forms._json_problem, Shape("list", 30, 50, {1, 2}))
    assert got == "a set, which JSON has no form for, at " + "[49]" * 30 + "[0]"
    got = guarded(forms._json_problem, Shape("dict", 100, 50, {1: 2}))
    path = ".".join(["49"] * 100 + ["bottom"])
    assert got == f"a mapping key that is a int, not a text, at {path}"


@pytest.mark.parametrize("seed", SEEDS)
def test_R9_a_small_record_with_shared_parts_gets_the_answer_of_the_walk_of_every_place(seed):
    spec = [(("list" if k == "tuple" else k), kids) for k, kids in spec_of(seed)]
    spec = [(k, [("leaf", {1}) if c == ("leaf", BAD) else c for c in kids]) for k, kids in spec]
    value = build(spec)
    assert forms._json_problem(value) == tree_json_problem(value)


# ---- forms.plain -----------------------------------------------------------------------------------------------


def test_R9_a_value_that_holds_one_part_fifty_times_over_thirty_levels_is_refused_by_plain_in_time():
    kind, text = guarded(raised, forms.plain, Shape("list", 30, 50))
    assert kind == "ValueError" and str(forms.NODES) in text, (kind, text)


@pytest.mark.parametrize("seed", SEEDS)
def test_R9_a_small_value_with_shared_parts_is_plain_as_the_same_value_with_none_shared(seed):
    spec = spec_of(seed, bad=False)
    assert forms.plain(build(spec)) == forms.plain(build(spec, shared=False))


def test_R9_a_long_list_of_the_same_small_value_is_plain_and_a_long_list_with_no_part_twice_is_too():
    assert forms.plain([0] * (forms.NODES + 50)) == [0] * (forms.NODES + 50)
    assert len(forms.plain([[i] for i in range(forms.NODES)])) == forms.NODES


# ---- the operations ---------------------------------------------------------------------------------------------


def _sess():
    s, instance = started("crates")
    return s.session(ANA, instance)


def _outcome(got: Any) -> Any:
    """What a call came to, to compare two calls: a surface error by kind and text, a refusal by its kind and
    text, a trial by what it holds."""
    if isinstance(got, SurfaceError):
        return ("error", got.kind, got.found)
    if isinstance(got, ops.Refused):
        return ("refused", got.refusal.kind, got.refusal.found)
    if isinstance(got, ops.Landed):
        return ("landed",)
    assert isinstance(got, ops.Tried), got
    return ("tried", got.trial.params, got.trial.changes)


def _request(slot: str, value: Any) -> dict:
    if slot == "stamp":
        return {"attachments": {"stamp": value}}
    return {"params": _pack(value) if slot == "pack" else value}


def act_fresh(action: str, mode: str, slot: str, value: Any) -> Any:
    """`ops.act` on a session of a new instance with `value` as the stamp (`slot` "stamp"), as the `extra`
    field of a crate to pack ("pack") or as the parameters themselves ("bare"), as `_outcome` shows it."""
    return _outcome(ops.act(_sess(), action, mode, **_request(slot, value)))


def bulk_fresh(value: Any) -> Any:
    return _outcome(bulk.trial(_sess(), [bulk.Candidate("pack", _pack(value))]))


def _pack(extra: Any, **kw: Any) -> dict:
    return {"name": "c9", "crate": {**crate(), "extra": extra}, **kw}


def test_R9_a_stamp_that_holds_one_part_fifty_times_over_thirty_levels_is_answered_in_time():
    got = guarded(act_fresh, "load_all", "trial", "stamp", Shape("list", 30, 50))
    assert got[:2] == ("error", BAD_ARGUMENTS), got
    assert got[2].startswith("attachment ") and str(forms.NODES) in got[2], got[2]
    assert len(got[2]) <= 4000 and got[2].isprintable()


def test_R9_parameters_that_hold_one_part_fifty_times_over_thirty_levels_are_answered_in_time():
    got = guarded(act_fresh, "pack", "trial", "pack", Shape("list", 30, 50))
    assert got[:2] == ("error", BAD_ARGUMENTS), got
    assert got[2].startswith("parameter ") and str(forms.NODES) in got[2], got[2]


def test_R9_parameters_that_are_a_mapping_of_mappings_a_hundred_levels_deep_and_fifty_wide_are_answered_in_time():
    for mode in ("trial", "land"):
        got = guarded(act_fresh, "pack", mode, "bare", Shape("dict", 100, 50))
        assert got[:2] == ("error", BAD_ARGUMENTS), got


def test_R9_a_set_of_candidates_with_such_parameters_is_answered_in_time():
    got = guarded(bulk_fresh, Shape("list", 30, 50))
    assert got[:2] == ("error", BAD_ARGUMENTS), got


@pytest.mark.parametrize("seed", SEEDS[:40])
def test_R9_a_request_with_shared_parts_is_answered_as_the_same_request_with_none_shared(seed):
    spec = spec_of(seed)
    shared = act_fresh("pack", "trial", "pack", build(spec))
    tree = act_fresh("pack", "trial", "pack", build(spec, shared=False))
    assert shared == tree


def test_R9_a_term_problem_in_shared_parts_of_a_request_is_named_at_the_path_of_its_first_place():
    small = act_fresh("pack", "trial", "pack", dag(3, 3, BAD))
    assert small[:2] == ("error", BAD_ARGUMENTS) and small[2].endswith("at crate.extra" + "[0]" * 4)
    assert small == act_fresh("pack", "trial", "pack", copy.deepcopy(dag(3, 3, BAD)))
    got = guarded(act_fresh, "pack", "trial", "pack", Shape("list", 30, 50, BAD))
    assert got[:2] == ("error", BAD_ARGUMENTS), got
    assert got[2].startswith("parameter ") and got[2].endswith("at crate.extra" + "[0]" * 31), got[
        2
    ]


def test_R9_a_term_problem_in_shared_parts_of_an_attachment_is_named_as_one_of_the_attachment():
    got = guarded(act_fresh, "load_all", "trial", "stamp", Shape("list", 30, 50, BAD))
    assert got[:2] == ("error", BAD_ARGUMENTS), got
    assert got[2].startswith("attachment ") and got[2].endswith("at stamp" + "[0]" * 31), got[2]


def test_R9_a_term_problem_is_found_before_the_sharing_of_the_value_is_judged():
    got = guarded(act_fresh, "pack", "trial", "pack", Shape("bad_first", 30, 50))
    assert got[:2] == ("error", BAD_ARGUMENTS), got
    assert got[2].endswith("at crate.extra[0]"), got[2]


def test_R9_the_copy_of_a_value_may_hold_a_hundred_thousand_values_beyond_what_the_value_holds():
    """`[part] * k`, `part` a list of `n` values: the value holds `1 + k + n` values once, the copy
    `1 + k + k * n`; the difference is `(k - 1) * n`."""
    n = 1000
    at_the_limit = forms.NODES // n + 1  # (k - 1) * n == forms.NODES
    ok = guarded(act_fresh, "pack", "trial", "pack", Shape("fan", n, at_the_limit))
    assert ok[0] == "tried", ok[:3]
    over = guarded(act_fresh, "pack", "trial", "pack", Shape("fan", n, at_the_limit + 1))
    assert over[:2] == ("error", BAD_ARGUMENTS), over[:3]
    assert f"{forms.NODES}" in over[2] and over[2].startswith("parameter "), over[2]


def test_R9_a_value_with_no_part_held_twice_is_never_refused_for_its_size():
    big = [[i] for i in range(forms.NODES + 5)]
    got = ops.act(_sess(), "pack", "trial", params=_pack(big))
    assert isinstance(got, ops.Tried), got
    assert got.trial.params["crate"]["extra"] == big


def test_R9_a_value_that_holds_itself_is_refused_by_the_step_as_before():
    got = guarded(act_fresh, "pack", "trial", "pack", Shape("loop", width=1))
    assert got[0] == "refused" and "holds itself" in got[2], got


def test_R9_a_value_of_shared_parts_that_the_copy_may_hold_lands_and_reads_back_whole():
    s, instance = started("crates")
    value = dag(4, 3, 7)  # 3 ** 4 places of the bottom
    got = ops.act(s.session(ANA, instance), "pack", "land", params=_pack(value))
    assert isinstance(got, ops.Landed), got
    state = ops.state(s.session(ANA, instance))
    assert state.records["c9"]["extra"] == copy.deepcopy(value)


# ---- the order of the checks, the exact limit and the action a refusal names ---------------------------------


def test_R9_a_value_the_sharing_of_which_refuses_it_is_answered_without_walking_it_at_every_depth():
    """`part` is met at the deepest place first and then at each place above it: a walk that meets it again
    at each shallower depth walks its 120000 values 190 times, where the sharing alone refuses the value."""
    got = guarded(act_fresh, "pack", "trial", "pack", Shape("walls", 190, 120000))
    assert got[:2] == ("error", BAD_ARGUMENTS), got
    assert got[2].startswith("parameter ") and str(forms.NODES) in got[2], got[2]


def test_R9_a_term_problem_in_a_value_the_sharing_of_which_refuses_is_named_when_it_is_met_first():
    got = guarded(act_fresh, "pack", "trial", "pack", Shape("bad_first", 30, 50))
    assert got[:2] == ("error", BAD_ARGUMENTS), got
    assert got[2].endswith("at crate.extra[0]"), got[2]


def _spread(places: int) -> list:
    return [
        [0]
    ] * places  # holds 1 + places + 1 values once, its copy 1 + 2 * places: `places - 1` more


@pytest.mark.parametrize("beyond", [4, 5, 6])
def test_R9_the_limit_is_exact_at_the_value_that_holds_exactly_that_many_more_values(
    monkeypatch, beyond
):
    monkeypatch.setattr(forms, "NODES", 5)
    got = forms.sharing_problem(_spread(beyond + 1))
    if beyond <= 5:
        assert got is None
    else:
        assert got is not None and "more than 5 values" in got
        assert f"beyond the {beyond + 3} it holds" in got


@pytest.mark.parametrize(
    ("value", "once"),
    [
        (_spread(2), 4),
        (_spread(3), 5),
        ({"a": [1, 2], "b": "x"}, None),
        ([[1, 2]] * 2, 5),
        ({"a": [1, 2], "b": [1, 2]}, None),
    ],
)
def test_R9_the_values_a_value_holds_once_are_counted_by_each_place_of_each_container_once(
    monkeypatch, value, once
):
    monkeypatch.setattr(forms, "NODES", 0)
    got = forms.sharing_problem(value)
    if once is None:
        assert got is None
    else:
        assert got is not None and f"beyond the {once} it holds" in got, got


def test_R9_the_values_of_a_mapping_that_holds_one_part_twice_are_its_keys_and_its_values(
    monkeypatch,
):
    monkeypatch.setattr(forms, "NODES", 0)
    part = [1, 2]
    got = forms.sharing_problem(
        {"a": part, "b": part}
    )  # the root, its 4 places, the part's 2 places
    assert got is not None and "beyond the 7 it holds" in got, got


def test_R9_a_refusal_for_shared_parts_or_a_term_names_a_long_action_in_a_bounded_line():
    name = "x" * 10**6
    for params in ({"a": BAD}, _pack([list(range(1000))] * 102)):
        got = ops.act(_sess(), name, "trial", params=params)
        assert isinstance(got, SurfaceError) and got.kind == BAD_ARGUMENTS, got
        assert len(got.where) <= 4000 and got.where.startswith("action `xxx"), got.where[:80]
    short = ops.act(_sess(), "pack", "trial", params={"a": BAD})
    assert isinstance(short, SurfaceError) and short.where == "action `pack`"
    short = ops.act(_sess(), "pack", "trial", params=_pack([list(range(1000))] * 102))
    assert isinstance(short, SurfaceError) and short.where == "action `pack`"


# ---- the walk that tells a record's shape (a value that holds itself, or nests too deeply) ---------------------


def tree_shape_problem(value: Any, deepest: int | None = None) -> str | None:
    on_path: set[int] = set()
    stack: list[tuple[Any, str, int, bool]] = [(value, "", 0, False)]
    while stack:
        item, at, depth, leaving = stack.pop()
        if leaving:
            on_path.discard(id(item))
            continue
        if not isinstance(item, list | tuple | dict):
            continue
        where = at or "the record"
        if id(item) in on_path:
            return forms.bounded(f"a value that contains itself, at {where}")
        if deepest is not None and depth > deepest:
            return forms.bounded(f"a value nested more than {deepest} levels, at {where}")
        on_path.add(id(item))
        stack.append((item, at, depth, True))
        if isinstance(item, dict):
            for k, v in item.items():
                key = forms._segment(k) if type(k) is str else "?"
                stack.append((v, f"{at}.{key}" if at else key, depth + 1, False))
        else:
            stack.extend((v, f"{at}[{i}]", depth + 1, False) for i, v in enumerate(item))
    return None


@pytest.mark.parametrize("deepest", [None, 1, 2, 3, 4, 5])
@pytest.mark.parametrize("seed", [*SEEDS, *NESTED_MORE_THAN_FOUR])
def test_R9_a_small_value_with_shared_parts_gets_the_shape_answer_of_the_walk_of_every_place(
    seed, deepest
):
    """What varies: the random small value (`spec_of(seed)`, one of `SEEDS` or `NESTED_MORE_THAN_FOUR`) and the
    deepest level a value may reach (`None`, no limit, and 1 to 5). Each level is needed: the walk that meets a
    part once must answer at that level as the walk of every place does."""
    value = build(spec_of(seed, bad=False))
    assert forms._shape_problem(value, deepest) == tree_shape_problem(value, deepest)


@pytest.mark.parametrize(
    ("deepest", "where"),
    [(3, "[0][0][0][0]"), (4, None), (2, "[0][0][0]")],
)
def test_R9_a_part_met_first_where_it_fits_is_met_again_deeper_where_it_may_not(deepest, where):
    """`part` holds a list: it is met at depth 1 (the last place, which the walk takes first) and at depth 3."""
    part = [[]]
    value = [[[part]], part]
    got = forms._shape_problem(value, deepest)
    assert got == tree_shape_problem(value, deepest)
    if where is None:
        assert got is None
    else:
        assert got == f"a value nested more than {deepest} levels, at {where}"


@pytest.mark.parametrize("deepest", [3, 4, 5])
def test_R9_a_part_met_first_deep_and_again_nearer_the_top_is_refused_where_it_does_not_fit(
    deepest,
):
    part = [[]]
    value = [part, [[part]]]  # the deep place is met first
    assert forms._shape_problem(value, deepest) == tree_shape_problem(value, deepest)
    assert (forms._shape_problem(value, deepest) is None) == (deepest >= 4)


@pytest.mark.parametrize("deepest", [None, 250])
@pytest.mark.parametrize("kind", ["wrappers", "ladder"])
def test_R9_a_hundred_and_ninety_levels_of_shared_parts_are_told_their_shape_in_under_a_second(
    kind, deepest
):
    shape = Shape(kind, 190, 1000 if kind == "wrappers" else 2)
    seconds, shape_got, json_got = guarded(timed_shapes, shape, deepest)
    assert seconds < budgets.seconds(1), seconds
    assert shape_got is None and json_got is None


@pytest.mark.parametrize("levels", range(1, 11))
@pytest.mark.parametrize("deepest", [None, 5, 8])
def test_R9_a_small_ladder_gets_the_shape_answer_of_the_walk_of_every_place(levels, deepest):
    value = Shape("ladder", levels, 2).build()
    assert forms._shape_problem(value, deepest) == tree_shape_problem(value, deepest)


def test_R9_a_part_met_deeper_than_it_first_was_is_walked_once_there_and_not_again_at_each_place():
    shape = Shape("late", 300, 20000)  # 300 places at depth 7 after the one at depth 5
    seconds, shape_got, _ = guarded(timed_shapes, shape, 250)
    assert seconds < budgets.seconds(1), seconds
    assert shape_got is None


def timed_shapes(value: Any, deepest: int | None) -> tuple[float, Any, Any]:
    """The seconds the shape walk and the JSON check of `value` took, and their answers."""
    import time

    start = time.perf_counter()
    got = forms._shape_problem(value, deepest)
    json_got = forms._json_problem(value)
    return time.perf_counter() - start, got, json_got
