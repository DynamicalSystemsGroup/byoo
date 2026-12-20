"""The actor, the clock and the append hook: what the caller injects.

The store reads no clock and no environment of its own beyond the two callables it is given. A command
(U6) builds the actor source from its flag, the environment, the git configuration and the operating
system user; a test gives a fixed one. `AppendHook` is where a pairing's refusal attaches: the base applies
a refusal a hook returns and does not interpret it (PC-25 is the form of the refusal).
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass
from datetime import UTC, datetime

from byoo.process import Refusal
from byoo.records.kinds import Record

ActorSource = Callable[[], str | None]
"""Gives an actor's name, or None when it has none to give."""
Clock = Callable[[], datetime]
"""Gives the time to record: aware, and written in UTC to the second."""
AppendHook = Callable[[Record, "object"], Refusal | None]
"""Called with a validated record and the store before it is written; a returned `Refusal` stops the append."""


@dataclass(frozen=True)
class Actor:
    """An actor's name and, when known, where the name came from (`via`, recorded and inside the id)."""

    name: str
    via: str | None = None


def system_clock() -> datetime:
    """The machine clock in UTC, to the second."""
    return datetime.now(UTC).replace(microsecond=0)


def resolve_actor(sources: Iterable[tuple[str, ActorSource]]) -> Actor | None:
    """The first source that gives a non-blank name, named as its `via`; sources after it are not asked."""
    for via, source in sources:
        name = source()
        if name is not None and name.strip():
            return Actor(name, via)
    return None
