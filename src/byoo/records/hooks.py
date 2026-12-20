"""The actor, time and append hooks (stub)."""

from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass
from datetime import datetime

from byoo.process import Refusal
from byoo.records.kinds import Record

ActorSource = Callable[[], str | None]
Clock = Callable[[], datetime]
AppendHook = Callable[[Record, object], Refusal | None]


@dataclass(frozen=True)
class Actor:
    name: str
    via: str | None = None


def system_clock() -> datetime:
    raise NotImplementedError


def resolve_actor(sources: Iterable[tuple[str, ActorSource]]) -> Actor | None:
    raise NotImplementedError
