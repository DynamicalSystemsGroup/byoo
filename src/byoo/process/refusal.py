"""Typed refusals (PC-25): a closed set of kinds, each carrying what was found, where, and what is required.

The base refuses with these values and never with free text; a pairing turns one into its own words.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Any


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
