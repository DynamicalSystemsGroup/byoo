"""The coupling call values against the parent (WP6b-A14f-1, the method of the A14f re-cut): the parent is the oracle.

`matrix_a14f1_cases.py` is the shape matrix of the whole coupling surface (every public entry point handed every
shape of value an honest caller could hand it, and the hostile ones); `matrix_a14f1_parent.json` holds what the PARENT
(dev at the start of the unit, a6b4dd45) answered for each case: a result, or the class it raised. Two properties:

- every case the parent ACCEPTED gives the same result now (the same value, the same type of value): no check refuses
  what duck typing accepted;
- every case the parent RAISED on raises now an error of the same class (a subclass of it, so that each old `except`
  still catches it), whose text is one printable line of at most the bound: the raise became a bounded reason. A raise
  of a collaborator's own code is the one exception to the text: it passes by as the collaborator wrote it.

The file replays the matrix in process, group by group (a group is an entry point and a shape of one argument). The
shared tool `work-packages/briefs/parent-differential/differential.py` runs the same cases on a scratch copy of the
parent and on the head: `--cases tests/coupling/matrix_a14f1_cases.py`.
"""

from __future__ import annotations

import builtins
import collections
import importlib.util
import json
import unicodedata
from pathlib import Path

import pytest

import byoo.coupling
from byoo.shown import TEXT_BOUND

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("matrix_a14f1_cases", HERE / "matrix_a14f1_cases.py")
matrix = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(matrix)
PARENT = json.loads((HERE / "matrix_a14f1_parent.json").read_text())

BIDI = set("\u200e\u200f\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069")
# a raise of a collaborator's own code passes by with its own text: the `dict.__getitem__` handed as a status source
OWN_TEXT = {"overlay:dict getitem:long"}


def printable_line(text: str) -> bool:
    return not any(unicodedata.category(c) in ("Cc", "Cs", "Zl", "Zp") or c in BIDI for c in text)


def error_class(name: str) -> type:
    import dataclasses

    for place in (builtins, byoo.coupling, dataclasses):
        found = getattr(place, name, None)
        if isinstance(found, type):
            return found
    raise LookupError(name)


def group_of(name: str) -> str:
    return ":".join(name.split(":")[:2])


GROUPS: dict[str, list[str]] = collections.defaultdict(list)
for _name in PARENT:
    GROUPS[group_of(_name)].append(_name)
ACCEPTED = {g: [n for n in names if PARENT[n][0] == "ok"] for g, names in GROUPS.items()}
RAISED = {g: [n for n in names if PARENT[n][0] == "raised"] for g, names in GROUPS.items()}


def test_the_recorded_matrix_is_the_matrix():
    assert sorted(matrix.CASES) == sorted(PARENT)
    assert len(PARENT) > 3500
    assert sum(1 for v in PARENT.values() if v[0] == "ok") > 1500
    assert sum(1 for v in PARENT.values() if v[0] == "raised") > 2000


@pytest.mark.parametrize("group", sorted(g for g, n in ACCEPTED.items() if n))
def test_what_the_parent_accepted_gives_the_same_result(group):
    different = []
    for name in ACCEPTED[group]:
        try:
            got = ["ok", repr(matrix.CASES[name]())]
        except BaseException as error:  # noqa: BLE001 (any raise is a difference)
            got = ["raised", type(error).__name__]
        if got != PARENT[name]:
            different.append((name, PARENT[name], got))
    assert not different, (len(different), different[:3])


@pytest.mark.parametrize("group", sorted(g for g, n in RAISED.items() if n))
def test_what_the_parent_refused_is_refused_by_an_error_of_that_class_in_one_bounded_line(group):
    different = []
    for name in RAISED[group]:
        want = error_class(PARENT[name][1])
        try:
            got = matrix.CASES[name]()
        except BaseException as error:  # noqa: BLE001
            text = str(error)
            if not isinstance(error, want):
                different.append((name, "class", want.__name__, type(error).__name__))
            elif name not in OWN_TEXT and not (len(text) <= TEXT_BOUND and printable_line(text)):
                different.append((name, "text", len(text), text[:60]))
        else:
            different.append((name, "accepted", want.__name__, repr(got)[:60]))
    assert not different, (len(different), different[:3])
