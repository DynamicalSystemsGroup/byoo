"""A value of a kind the step copies without running its own code (a subclass of a list, a tuple, a set, a
frozenset or a dict) or refuses (a mapping that is no dict) is not read by the walks of shared parts through
the kind's own methods: a class whose `items` or `__iter__` raises, or never ends, answers as it did before
those walks (the same outcome, the same text), in a request (`ops.act`, `bulk.trial`), `forms.plain` and
`forms.sharing_problem`, whether it is the value or a part of one with shared parts.

`PINNED` holds what the code before the walks answered for each case (run on the tree they were cut from);
a case whose answer there was to run without end is left out.
"""

from __future__ import annotations

import itertools
from collections.abc import Mapping
from typing import Any

import pytest
from byoo_surface import forms
from byoo_surface.layer import bulk
from byoo_surface.layer import operations as ops
from test_shared_structure import _outcome, _pack, _sess, dag, guarded


class RaisingMapping(Mapping):
    def __getitem__(self, key: Any) -> Any:
        raise RuntimeError("getitem")

    def __iter__(self):
        raise RuntimeError("iter")

    def __len__(self) -> int:
        return 1


class RaisingDict(dict):
    def items(self):
        raise RuntimeError("items")

    def __iter__(self):
        raise RuntimeError("iter")


class RaisingList(list):
    def __iter__(self):
        raise RuntimeError("iter")


class RaisingTuple(tuple):
    __slots__ = ()

    def __iter__(self):
        raise RuntimeError("iter")


class RaisingSet(set):
    def __iter__(self):
        raise RuntimeError("iter")


class RaisingFrozenset(frozenset):
    def __iter__(self):
        raise RuntimeError("iter")


class EndlessList(list):
    def __iter__(self):
        return itertools.count()


KINDS = {
    "mapping": lambda: RaisingMapping(),
    "dict": lambda: RaisingDict({"a": 1}),
    "list": lambda: RaisingList([1]),
    "tuple": lambda: RaisingTuple((1,)),
    "set": lambda: RaisingSet({1}),
    "frozenset": lambda: RaisingFrozenset({1}),
    "endless": lambda: EndlessList([1]),
}
PLACES = ("direct", "in_shared_parts")
ROUTES = ("act_trial", "act_land", "bulk", "plain")


def value_of(kind: str, place: str) -> Any:
    inst = KINDS[kind]()
    return inst if place == "direct" else dag(4, 3, inst)


def outcome(route: str, kind: str, place: str) -> Any:
    """What `route` came to for the value `kind` and `place` name, as a short text."""
    value = value_of(kind, place)
    try:
        if route == "plain":
            return "value of kind " + type(forms.plain(value)).__name__
        if route == "bulk":
            got = bulk.trial(_sess(), [bulk.Candidate("pack", _pack(value))])
            if not isinstance(got, bulk.SetTrial):
                return _outcome(got)
            what = [(c.outcome, c.refusal.found if c.refusal else None) for c in got.candidates]
            return f"set trial {what} lands {got.lands}"
        mode = route.split("_")[1]
        return repr(_outcome(ops.act(_sess(), "pack", mode, params=_pack(value))))[:300]
    except BaseException as exc:  # noqa: BLE001
        return f"raised {type(exc).__name__}"


def sharing(kind: str, place: str) -> Any:
    try:
        return forms.sharing_problem(_pack(value_of(kind, place)))
    except BaseException as exc:  # noqa: BLE001
        return f"raised {type(exc).__name__}"


CASES = [(r, k, p) for r in ROUTES for k in KINDS for p in PLACES]
PINNED: dict[tuple[str, str, str], str] = {
    (
        "act_trial",
        "mapping",
        "direct",
    ): "('error', 'surface:bad-arguments', 'parameter a value of kind RaisingMapping, at crate.extra')",
    (
        "act_trial",
        "mapping",
        "in_shared_parts",
    ): "('error', 'surface:bad-arguments', 'parameter a value of kind RaisingMapping, at crate.extra[0][0][0][0][0]')",
    (
        "act_trial",
        "dict",
        "direct",
    ): "('error', 'surface:bad-arguments', 'parameter a value of kind RaisingDict, at crate.extra')",
    (
        "act_trial",
        "dict",
        "in_shared_parts",
    ): "('error', 'surface:bad-arguments', 'parameter a value of kind RaisingDict, at crate.extra[0][0][0][0][0]')",
    (
        "act_trial",
        "list",
        "direct",
    ): "('error', 'surface:bad-arguments', 'parameter a value of kind RaisingList, at crate.extra')",
    (
        "act_trial",
        "list",
        "in_shared_parts",
    ): "('error', 'surface:bad-arguments', 'parameter a value of kind RaisingList, at crate.extra[0][0][0][0][0]')",
    (
        "act_trial",
        "tuple",
        "direct",
    ): "('error', 'surface:bad-arguments', 'parameter a value of kind RaisingTuple, at crate.extra')",
    (
        "act_trial",
        "tuple",
        "in_shared_parts",
    ): "('error', 'surface:bad-arguments', 'parameter a value of kind RaisingTuple, at crate.extra[0][0][0][0][0]')",
    (
        "act_trial",
        "set",
        "direct",
    ): "('refused', <RefusalKind.DECLARATION_UNMET: 'declaration-unmet'>, 'a value of kind RaisingSet')",
    (
        "act_trial",
        "set",
        "in_shared_parts",
    ): "('refused', <RefusalKind.DECLARATION_UNMET: 'declaration-unmet'>, 'a value of kind RaisingSet')",
    (
        "act_trial",
        "frozenset",
        "direct",
    ): "('refused', <RefusalKind.DECLARATION_UNMET: 'declaration-unmet'>, 'a value of kind RaisingFrozenset')",
    (
        "act_trial",
        "frozenset",
        "in_shared_parts",
    ): "('refused', <RefusalKind.DECLARATION_UNMET: 'declaration-unmet'>, 'a value of kind RaisingFrozenset')",
    (
        "act_land",
        "mapping",
        "direct",
    ): "('error', 'surface:bad-arguments', 'parameter a value of kind RaisingMapping, at crate.extra')",
    (
        "act_land",
        "mapping",
        "in_shared_parts",
    ): "('error', 'surface:bad-arguments', 'parameter a value of kind RaisingMapping, at crate.extra[0][0][0][0][0]')",
    (
        "act_land",
        "dict",
        "direct",
    ): "('error', 'surface:bad-arguments', 'parameter a value of kind RaisingDict, at crate.extra')",
    (
        "act_land",
        "dict",
        "in_shared_parts",
    ): "('error', 'surface:bad-arguments', 'parameter a value of kind RaisingDict, at crate.extra[0][0][0][0][0]')",
    (
        "act_land",
        "list",
        "direct",
    ): "('error', 'surface:bad-arguments', 'parameter a value of kind RaisingList, at crate.extra')",
    (
        "act_land",
        "list",
        "in_shared_parts",
    ): "('error', 'surface:bad-arguments', 'parameter a value of kind RaisingList, at crate.extra[0][0][0][0][0]')",
    (
        "act_land",
        "tuple",
        "direct",
    ): "('error', 'surface:bad-arguments', 'parameter a value of kind RaisingTuple, at crate.extra')",
    (
        "act_land",
        "tuple",
        "in_shared_parts",
    ): "('error', 'surface:bad-arguments', 'parameter a value of kind RaisingTuple, at crate.extra[0][0][0][0][0]')",
    (
        "act_land",
        "set",
        "direct",
    ): "('refused', <RefusalKind.DECLARATION_UNMET: 'declaration-unmet'>, 'a value of kind RaisingSet')",
    (
        "act_land",
        "set",
        "in_shared_parts",
    ): "('refused', <RefusalKind.DECLARATION_UNMET: 'declaration-unmet'>, 'a value of kind RaisingSet')",
    (
        "act_land",
        "frozenset",
        "direct",
    ): "('refused', <RefusalKind.DECLARATION_UNMET: 'declaration-unmet'>, 'a value of kind RaisingFrozenset')",
    (
        "act_land",
        "frozenset",
        "in_shared_parts",
    ): "('refused', <RefusalKind.DECLARATION_UNMET: 'declaration-unmet'>, 'a value of kind RaisingFrozenset')",
    ("bulk", "mapping", "direct"): (
        "error",
        "surface:bad-arguments",
        "parameter a value of kind RaisingMapping, at crate.extra",
    ),
    ("bulk", "mapping", "in_shared_parts"): (
        "error",
        "surface:bad-arguments",
        "parameter a value of kind RaisingMapping, at crate.extra[0][0][0][0][0]",
    ),
    ("bulk", "dict", "direct"): (
        "error",
        "surface:bad-arguments",
        "parameter a value of kind RaisingDict, at crate.extra",
    ),
    ("bulk", "dict", "in_shared_parts"): (
        "error",
        "surface:bad-arguments",
        "parameter a value of kind RaisingDict, at crate.extra[0][0][0][0][0]",
    ),
    ("bulk", "list", "direct"): (
        "error",
        "surface:bad-arguments",
        "parameter a value of kind RaisingList, at crate.extra",
    ),
    ("bulk", "list", "in_shared_parts"): (
        "error",
        "surface:bad-arguments",
        "parameter a value of kind RaisingList, at crate.extra[0][0][0][0][0]",
    ),
    ("bulk", "tuple", "direct"): (
        "error",
        "surface:bad-arguments",
        "parameter a value of kind RaisingTuple, at crate.extra",
    ),
    ("bulk", "tuple", "in_shared_parts"): (
        "error",
        "surface:bad-arguments",
        "parameter a value of kind RaisingTuple, at crate.extra[0][0][0][0][0]",
    ),
    ("bulk", "set", "direct"): "set trial [('refused', 'a value of kind RaisingSet')] lands False",
    (
        "bulk",
        "set",
        "in_shared_parts",
    ): "set trial [('refused', 'a value of kind RaisingSet')] lands False",
    (
        "bulk",
        "frozenset",
        "direct",
    ): "set trial [('refused', 'a value of kind RaisingFrozenset')] lands False",
    (
        "bulk",
        "frozenset",
        "in_shared_parts",
    ): "set trial [('refused', 'a value of kind RaisingFrozenset')] lands False",
    ("bulk", "endless", "direct"): (
        "error",
        "surface:bad-arguments",
        "parameter a value of kind EndlessList, at crate.extra",
    ),
    ("bulk", "endless", "in_shared_parts"): (
        "error",
        "surface:bad-arguments",
        "parameter a value of kind EndlessList, at crate.extra[0][0][0][0][0]",
    ),
    ("plain", "mapping", "direct"): "value of kind RaisingMapping",
    ("plain", "mapping", "in_shared_parts"): "value of kind list",
    ("plain", "dict", "direct"): "value of kind RaisingDict",
    ("plain", "dict", "in_shared_parts"): "value of kind list",
    ("plain", "list", "direct"): "value of kind RaisingList",
    ("plain", "list", "in_shared_parts"): "value of kind list",
    ("plain", "tuple", "direct"): "value of kind RaisingTuple",
    ("plain", "tuple", "in_shared_parts"): "value of kind list",
    ("plain", "set", "direct"): "value of kind RaisingSet",
    ("plain", "set", "in_shared_parts"): "value of kind list",
    ("plain", "frozenset", "direct"): "value of kind RaisingFrozenset",
    ("plain", "frozenset", "in_shared_parts"): "value of kind list",
}


@pytest.mark.parametrize("case", [c for c in CASES if c in PINNED], ids=str)
def test_R9_a_kind_the_step_copies_by_the_base_methods_answers_as_before_the_walks(case):
    assert guarded(outcome, *case) == PINNED[case]


@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize("place", PLACES)
def test_R9_no_walk_of_shared_parts_runs_the_code_of_a_kind_it_does_not_read(kind, place):
    assert guarded(sharing, kind, place) is None
