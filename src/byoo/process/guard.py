"""The registry of guard functions (PC-17): the predicate a transition or a status change names.

A pairing registers a guard under a name; a declaration names it. A guard reads the subject it is given
(whatever the pairing hands the engine) and answers with a verdict. It writes nothing. The base turns a
failing verdict into a typed refusal (`RefusalKind.GUARD_FAILED`); it never words one.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any, NamedTuple

from byoo.shown import shown_name, shown_repr


class GuardVerdict(NamedTuple):
    """What a guard answers: whether the change may go on, and, when not, what was found and what is
    required. `account` is the pairing's own record of why (it rides on the refusal as `detail`)."""

    passes: bool
    found: str = ""
    required: str = ""
    account: Any = None


Guard = Callable[[Any], GuardVerdict]


class GuardRegistry:
    """Guards by name."""

    def __init__(self, guards: Mapping[str, Guard] | None = None):
        self.guards: dict[str, Guard] = dict(guards or {})

    def register(self, name: str, guard: Guard) -> None:
        if name in self.guards:
            raise ValueError(f"a guard named {shown_repr(name)} is already registered")
        self.guards[name] = guard

    def names(self) -> tuple[str, ...]:
        return tuple(self.guards)

    def __contains__(self, name: object) -> bool:
        return name in self.guards

    def run(self, name: str, subject: Any) -> GuardVerdict:
        """Run the guard `name` on `subject`; an unregistered name is a KeyError."""
        try:
            guard = self.guards[name]
        except KeyError:
            # not the key as it came (it may be of any length), but as a name is shown
            raise KeyError(shown_name(name)) from None
        return guard(subject)
