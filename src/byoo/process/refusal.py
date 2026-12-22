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
DETAIL_ENTRIES = 1000
"""The most entries a container in a refusal keeps (a dict's pairs, a list's, tuple's or set's elements); the
rest are counted in a last entry, ``and <N> more``."""
DETAIL_NODES = 10_000
REFUSAL_BYTES = 52_000
"""What one refusal may hold in all, in UTF-8 bytes as JSON writes it without ASCII escapes (a `"` or `\\` and
the control characters escaped: `\\n` two bytes, `\\u0000` six; a lone surrogate counted as its six-byte
escape): one budget shared, in order, by its found, where, required, cause and detail, with `DETAIL_NODES` nodes.
What is left out is named (``and <N> more``) in at most a few thousand bytes more, so a refusal written as JSON in
UTF-8 is under 64 KiB whatever it was built from. The longest real refusal text measured is 260 characters and
the longest real detail one string of 234 (docs/records-store.md), so real refusals pass unchanged."""
_DETAIL_INT_BITS = 13_288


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


class _Budget:
    """What one refusal may still hold: nodes (strings, other values, containers) and UTF-8 bytes of JSON."""

    __slots__ = ("bytes", "nodes")

    def __init__(self) -> None:
        self.nodes = DETAIL_NODES
        self.bytes = REFUSAL_BYTES

    def spent(self) -> bool:
        return self.nodes <= 0 or self.bytes <= 0

    def take(self, size: int) -> None:
        self.nodes -= 1
        self.bytes -= size


_ESCAPED_SHORT = frozenset('"\\\b\f\n\r\t')


def _cost(ch: str) -> int:
    """The UTF-8 bytes JSON writes for one character (without ASCII escapes)."""
    o = ord(ch)
    if ch in _ESCAPED_SHORT:
        return 2
    if o < 0x20:
        return 6
    if o < 0x80:
        return 1
    if o < 0x800:
        return 2
    if 0xD800 <= o <= 0xDFFF:
        return 6
    return 3 if o < 0x10000 else 4


def _json_bytes(text: str) -> int:
    return 2 + sum(_cost(ch) for ch in str.__iter__(text))


def _more(rest: int) -> str:
    return f"and {rest} more"


def _bounded(value: Any, depth: int, path: frozenset[int], budget: _Budget) -> Any:
    """`value` with every string in it bounded (dict keys and values, elements, a dataclass's fields) and the
    whole within `budget`: a container keeps its first `DETAIL_ENTRIES` entries, and none once the budget is
    spent, and names how many it left out (``and <N> more``); the same object when nothing in it changes;
    deeper than `_DETAIL_DEPTH`, or holding itself, it is named instead. No method of the value runs."""
    t = type(value)
    if issubclass(t, str):
        text = bounded_text(value)
        size = _json_bytes(text)
        if size > budget.bytes:
            room, keep = max(budget.bytes - 80, 0) - 2, 0
            for ch in str.__iter__(text):
                room -= _cost(ch)
                if room < 0:
                    break
                keep += 1
            head = str.__getitem__(text, slice(0, keep))
            text = f"{head}... (first {keep} shown, {str.__len__(value)} characters)"
            size = _json_bytes(text)
        budget.take(size)
        return text
    if depth > _DETAIL_DEPTH or id(value) in path:
        text = "a value nested too deeply, or holding itself, not shown"
        budget.take(len(text) + 2)
        return text
    if issubclass(t, int) and int.bit_length(value) > _DETAIL_INT_BITS:
        text = f"an int of {int.bit_length(value)} bits"
        budget.take(len(text) + 2)
        return text
    inner = path | {id(value)}
    if issubclass(t, dict):
        budget.take(2)
        total = dict.__len__(value)
        pairs: list[tuple[Any, Any]] = []
        changed = False
        for k, v in dict.items(value):
            if len(pairs) >= DETAIL_ENTRIES or budget.spent():
                break
            budget.bytes -= 2  # the pair's colon and comma
            nk = _bounded(k, depth + 1, inner, budget)
            nv = _bounded(v, depth + 1, inner, budget)
            changed = changed or nk is not k or nv is not v
            pairs.append((nk, nv))
        rest = total - len(pairs)
        if not changed and not rest:
            return value
        out = dict(pairs)
        if rest:
            out[_more(rest)] = None
            budget.take(len(_more(rest)) + 8)
        return out
    if issubclass(t, (list, tuple, set, frozenset)):
        budget.take(2)
        base = next(b for b in (list, tuple, frozenset, set) if issubclass(t, b))
        total = base.__len__(value)
        items: list[Any] = []
        new: list[Any] = []
        for x in base.__iter__(value):
            if len(new) >= DETAIL_ENTRIES or budget.spent():
                break
            budget.bytes -= 1  # the element's comma
            items.append(x)
            new.append(_bounded(x, depth + 1, inner, budget))
        rest = total - len(new)
        if not rest and all(a is b for a, b in zip(new, items, strict=True)):
            return value
        if rest:
            new.append(_more(rest))
            budget.take(len(_more(rest)) + 2)
        make = getattr(t, "_make", None)
        return make(new) if base is tuple and make is not None and not rest else base(new)
    if dataclasses.is_dataclass(t):
        budget.take(2)
        changed_fields = {}
        for f in dataclasses.fields(value):
            budget.bytes -= len(f.name) + 3  # the field's name, as a mapping would write it
            old = getattr(value, f.name, None)
            moved = _bounded(old, depth + 1, inner, budget)
            if moved is not old:
                changed_fields[f.name] = moved
        if not changed_fields:
            return value
        try:
            return dataclasses.replace(value, **changed_fields)
        except Exception:  # noqa: BLE001 (a dataclass that will not be rebuilt is shown by its fields)
            return {
                f.name: changed_fields.get(f.name, getattr(value, f.name, None))
                for f in dataclasses.fields(value)
            }
    budget.take(8)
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
        """The one choke point: every string in the refusal is bounded here (`REFUSAL_TEXT_BOUND`), and its
        whole within one budget shared by the texts and the detail (`DETAIL_ENTRIES`, `DETAIL_NODES`,
        `REFUSAL_BYTES`), so a refusal written as JSON in UTF-8 is under 64 KiB."""
        budget = _Budget()
        for name in ("found", "where", "required", "cause", "detail"):
            value = getattr(self, name)
            bounded = _bounded(value, 0, frozenset(), budget)
            if bounded is not value:
                object.__setattr__(self, name, bounded)
