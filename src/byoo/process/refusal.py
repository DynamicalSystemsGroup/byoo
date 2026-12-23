"""Typed refusals (PC-25): a closed set of kinds, each carrying what was found, where, and what is required.

The base refuses with these values and never with free text; a pairing turns one into its own words.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Any

from byoo.bounded import NODES, REFUSAL_BYTES, bound_refusal
from byoo.shown import ENTRIES, NAME_SHOWN, TEXT_BOUND, bounded_text, shown_name, shown_repr

__all__ = [
    "DETAIL_ENTRIES",
    "DETAIL_NODES",
    "NAME_SHOWN",
    "REFUSAL_BYTES",
    "REFUSAL_TEXT_BOUND",
    "Refusal",
    "RefusalKind",
    "bounded_text",
    "shown_name",
]

REFUSAL_TEXT_BOUND = TEXT_BOUND
"""The most characters any string in a refusal holds (its found, where, required and cause, and every string in
its detail): a longer one is cut at construction to its first `REFUSAL_TEXT_BOUND - 100` characters and its
length, so no refusal, built anywhere now or later, carries an unbounded text. The bound is about fifteen times
the longest real refusal text measured (260 characters) and real names pass intact (docs/records-store.md). The
bounds and the one helper that applies them are `byoo.shown` and `byoo.bounded`."""
DETAIL_ENTRIES = ENTRIES
"""The most entries a container in a refusal keeps (a dict's pairs, a list's, tuple's or set's elements); the
rest are counted in a last entry, ``and <N> more``."""
DETAIL_NODES = NODES
"""The most nodes (strings, other values, containers) a refusal's detail holds."""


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
        """The one choke point: its found, where and required are plain texts and its cause a text (or a member
        of a text enumeration, or none), each bounded here (`REFUSAL_TEXT_BOUND`), and its whole within one
        budget shared by the texts and the detail (`byoo.bounded.bound_refusal`: 1000 entries per container,
        10000 nodes, `REFUSAL_BYTES` UTF-8 bytes as JSON writes it), so a refusal written as JSON in UTF-8 is
        under 64 KiB whatever it was built from; no method of any value in it runs. Bounding what is already
        bounded changes nothing, so a refusal rebuilt from its own fields is equal to it."""
        parts = (self.found, self.where, self.required, self.cause, self.detail)
        bounded = bound_refusal(*parts)
        for name, before, after in zip(
            ("found", "where", "required", "cause", "detail"), parts, bounded, strict=True
        ):
            if after is not before:
                object.__setattr__(self, name, after)


STATUS_REQUIRED = "a status that is exactly a str (or none, where the record has none)"


NO_STATUS = object()
"""What a status of no str kind stands for when it is read: some status, no one a declaration names."""


def read_status(value: object) -> object:
    """A status the base is asked at or leaves (a record's own status, the status left of a change) as it is read: a
    text as it is, none as none, a value of a str kind (a subclass of `str`, a member of a str enumeration) as the
    plain characters it holds (`str.__str__`: no method of it runs), and any other value by its kind alone, as
    `NO_STATUS`: never hashed, compared or shown by a method of its own, and matching no status a declaration names,
    only a declaration for any status."""
    if value is None or type(value) is str:
        return value
    if issubclass(type(value), str):
        return str.__str__(value)  # type: ignore[arg-type]
    return NO_STATUS


def status_kind_refusal(
    value: object, what: str, none_ok: bool = True, detail: object = None
) -> Refusal | None:
    """The refusal of a status that is not exactly a `str` (nor none, where `none_ok`), else None: a status is a
    declared name (AX-4), so a value of any other kind (a number, a list, a mapping, a subclass of `str`, a value of
    the author's own kind) is refused for its kind and not judged by a comparison. `what` says which status it is
    (`the status asked`, `the status left`, `the status of record `r``). The value is shown as `byoo.shown` shows any
    value, so no method of it runs. `detail` is what rides on the refusal, for a caller that reads it as it reads
    the detail of another refusal (a tuple, for the refusal of a guard)."""
    if type(value) is str or (none_ok and value is None):
        return None
    return Refusal(
        RefusalKind.DECLARATION_UNMET,
        found=f"{what}: {shown_repr(value)}, which is not exactly a str",
        where=what,
        required=STATUS_REQUIRED,
        detail=detail,
    )
