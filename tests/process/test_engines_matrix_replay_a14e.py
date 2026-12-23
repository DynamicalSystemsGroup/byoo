"""The parent is the oracle (the ACE's method of 23 Dec): the shape matrix of the engines, every public entry of the
unit handed every shape an honest caller could hand it and the hostile ones (`engine_matrix_a14e.py`, 4685 calls),
was run on the parent (dev at 5e403b7e) and its outcomes recorded (`engine_matrix_a14e_parent.json`). At the head:

- what the parent accepted gives the same result, apart from the `intended` rows, each a value the parent took as no
  wrong kind and the head refuses by its kind (a role, an action or an actor of no str kind is not permitted; a
  text is not a collection of record types): their outcomes are pinned;
- where the parent raised, the head raises an exception of a subclass of what the parent raised (so every old
  `except` catches it), or answers with a reason or a value.

A case is a name; the cases run in groups by the first words of the name, so that a difference names its case.
"""

from __future__ import annotations

import builtins
import json
import sys
from collections import defaultdict
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, "tests/process")
import engine_matrix_a14e as matrix

RECORDED = json.loads((HERE / "engine_matrix_a14e_parent.json").read_text())
GROUPS: dict[str, list[str]] = defaultdict(list)
for _name in RECORDED["parent"]:
    GROUPS[" ".join(_name.split()[:2])].append(_name)


def compact(sig):
    return sig[:2] if sig[0] == "raise" else sig


def differs(name: str, parent: list, head: list) -> str | None:
    if name in RECORDED["intended"]:
        return (
            None if compact(head) == RECORDED["intended"][name] else "an intended outcome changed"
        )
    if parent[0] == "raise":
        if head[0] != "raise":
            return None  # the parent's raise became a reason or a value
        old = getattr(builtins, parent[1], None)
        mro = head[2]
        return (
            None
            if parent[1] in mro or old is None and head[1] == parent[1]
            else "the exception class changed"
        )
    return None if compact(head) == compact(parent) else "an accepted input gives another result"


@pytest.mark.parametrize("group", sorted(GROUPS))
def test_the_head_gives_what_the_parent_gave_over_the_matrix(group):
    wrong = []
    for name in GROUPS[group]:
        head = matrix.CASES[name]()
        why = differs(name, RECORDED["parent"][name], head)
        if why:
            wrong.append(f"{name}: {why}: parent {RECORDED['parent'][name]}, head {compact(head)}")
    assert not wrong, f"{len(wrong)} of {len(GROUPS[group])}: " + "; ".join(wrong[:4])


def test_the_matrix_is_whole():
    assert set(matrix.CASES) == set(RECORDED["parent"])
    assert len(RECORDED["parent"]) > 4000
