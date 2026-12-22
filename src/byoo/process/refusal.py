"""Typed refusals (PC-25): a closed set of kinds, each carrying what was found, where, and what is required.

The base refuses with these values and never with free text; a pairing turns one into its own words.
"""

from __future__ import annotations

import dataclasses
from dataclasses import dataclass
from enum import StrEnum
from typing import Any

REFUSAL_TEXT_BOUND = 4000
"""The most characters any string in a refusal holds (its found, where, required and cause, and every string in
its detail). A longer one is cut at construction to its first `REFUSAL_TEXT_BOUND - 100` characters and its
length, so no refusal, built anywhere now or later, carries an unbounded text. The bound is about fifteen times
the longest real refusal text measured (260 characters) and real names pass intact (docs/records-store.md)."""
_SHOWN = REFUSAL_TEXT_BOUND - 100
NAME_SHOWN = 1000
"""The most characters of a request's name (an action, an attachment, a parameter, a rule, a record) a refusal
shows: about fifteen times the longest real name measured (66 characters)."""
_DETAIL_DEPTH = 100


def bounded_text(text: str) -> str:
    """`text` itself when it is at most `REFUSAL_TEXT_BOUND` characters, else its first ones and its length."""
    n = str.__len__(text)
    if n <= REFUSAL_TEXT_BOUND:
        return text
    return f"{str.__getitem__(text, slice(0, _SHOWN))}... (first {_SHOWN} shown, {n} characters)"


def shown_name(name: str) -> str:
    """A name as a refusal shows it: whole up to `NAME_SHOWN` characters, else its first ones and its length."""
    n = str.__len__(name)
    if n <= NAME_SHOWN:
        return name
    return f"{str.__getitem__(name, slice(0, NAME_SHOWN))}... ({n} characters)"


def _bounded(value: Any, depth: int, path: frozenset[int]) -> Any:
    """`value` with every string in it bounded (dict keys and values, elements, a dataclass's fields), the same
    object when nothing in it changes; deeper than `_DETAIL_DEPTH`, or holding itself, it is named instead."""
    t = type(value)
    if issubclass(t, str):
        return bounded_text(value)
    if depth > _DETAIL_DEPTH or id(value) in path:
        return "a value nested too deeply, or holding itself, not shown"
    inner = path | {id(value)}
    if issubclass(t, dict):
        pairs = [
            (_bounded(k, depth + 1, inner), _bounded(v, depth + 1, inner))
            for k, v in dict.items(value)
        ]
        if all(a is k and b is v for (a, b), (k, v) in zip(pairs, dict.items(value), strict=True)):
            return value
        return dict(pairs)
    if issubclass(t, (list, tuple, set, frozenset)):
        base = next(b for b in (list, tuple, frozenset, set) if issubclass(t, b))
        items = list(base.__iter__(value))
        new = [_bounded(x, depth + 1, inner) for x in items]
        if all(a is b for a, b in zip(new, items, strict=True)):
            return value
        make = getattr(t, "_make", None)
        return make(new) if base is tuple and make is not None else base(new)
    if dataclasses.is_dataclass(t):
        changed = {}
        for f in dataclasses.fields(value):
            old = getattr(value, f.name, None)
            new = _bounded(old, depth + 1, inner)
            if new is not old:
                changed[f.name] = new
        if not changed:
            return value
        try:
            return dataclasses.replace(value, **changed)
        except Exception:  # noqa: BLE001 (a dataclass that will not be rebuilt is shown by its fields)
            return {
                f.name: _bounded(getattr(value, f.name, None), depth + 1, inner)
                for f in dataclasses.fields(value)
            }
    return value


class RefusalKind(StrEnum):
    """PC-25: the ten kinds of refusal the base issues on behalf of a process ontology."""

    NOT_ADMISSIBLE = "not-admissible"  # PC-14
    NOT_PERMITTED = "not-permitted"  # PC-22
    GUARD_FAILED = "guard-failed"  # PC-17
    DECIDER_NOT_ALLOWED = "decider-not-allowed"  # PC-12
    NOT_WAIVABLE = "not-waivable"  # PC-29
    UNDECLARED_MOVE = "undeclared-move"  # PC-8
    MACHINE_DECIDES_PERSON = "machine-decides-person"  # PC-10, PC-21
    ACTOR_MISSING = "actor-missing"  # PC-23
    PLAN_WITHOUT_PERSON = "plan-without-person"  # PC-30
    DECLARATION_UNMET = "declaration-unmet"  # PC-13, PC-30, PC-32


@dataclass(frozen=True)
class Refusal:
    """What was found, where, and what is required. `cause` refines a kind for a pairing's wording.

    `detail` carries the evidence the refusal rests on (the permission rule that refused, or what a guard
    function returned) so that a pairing can word the refusal from it; the base never reads it.
    """

    kind: RefusalKind
    found: str
    where: str
    required: str
    cause: str | None = None
    detail: Any = None

    def __post_init__(self) -> None:
        """The one choke point: every string in the refusal is bounded here (`REFUSAL_TEXT_BOUND`)."""
        for name in ("found", "where", "required", "cause", "detail"):
            value = getattr(self, name)
            bounded = _bounded(value, 0, frozenset())
            if bounded is not value:
                object.__setattr__(self, name, bounded)
