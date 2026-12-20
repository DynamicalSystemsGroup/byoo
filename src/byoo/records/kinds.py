"""Record kinds, fields and their validation (stub: WP5d-U4 test-first commit)."""

from __future__ import annotations

from collections.abc import Callable, Collection, Mapping
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any

from byoo.process import Attribution, Refusal, RefusalKind

CARRIES = "carries"
RETIRES = "retires"


class Refused(Exception):
    def __init__(
        self,
        found: str,
        where: str,
        required: str,
        kind: RefusalKind | None = None,
        cause: str | None = None,
        detail: Any = None,
    ):
        raise NotImplementedError

    @property
    def refusal(self) -> Refusal | None:
        raise NotImplementedError


class StoreError(Exception):
    pass


class FieldType(StrEnum):
    TEXT = "text"
    ID = "id"
    IDS = "ids"
    INSTANT = "instant"


@dataclass(frozen=True)
class Field:
    type: FieldType
    choices: frozenset[str] | None = None
    refers: str | None = None


@dataclass(frozen=True)
class KindSpec:
    name: str
    required: Mapping[str, Field]
    optional: Mapping[str, Field] = field(default_factory=dict)
    actor_role: bool = True


class KindRegistry:
    def __init__(self, specs: Collection[KindSpec]):
        raise NotImplementedError


KINDS: KindRegistry = None  # type: ignore[assignment]


@dataclass(frozen=True)
class Declaration:
    attribution: Mapping[str, Attribution] = field(default_factory=dict)
    default_attribution: Attribution = Attribution.OPTIONAL
    statuses: Callable[[str], Collection[str] | None] | None = None
    kinds: KindRegistry | None = None


@dataclass(frozen=True)
class Record:
    kind: str
    fields: Mapping[str, Any]

    @property
    def id(self) -> str:
        raise NotImplementedError
