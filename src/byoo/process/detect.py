"""The registry of reader functions for detect predicates (PC-9, PC-11).

A pairing registers a reader under a name; a detect predicate names it. A reader reads the state it
is given and answers whether the condition holds, with a detail. It writes nothing: a detect is advice.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any, NamedTuple

from byoo.shown import shown_name, shown_repr


class Advice(NamedTuple):
    """What a reader answers: whether the condition holds, and a detail that says why."""

    holds: bool
    detail: str


Reader = Callable[[Any], tuple[bool, str]]


class DetectRegistry:
    """Readers by name. `readers` is the live mapping, so a pairing may expose it as it likes."""

    def __init__(self, readers: Mapping[str, Reader] | None = None):
        self.readers: dict[str, Reader] = dict(readers or {})

    def register(self, name: str, reader: Reader) -> None:
        if name in self.readers:
            raise ValueError(f"a reader named {shown_repr(name)} is already registered")
        self.readers[name] = reader

    def names(self) -> tuple[str, ...]:
        return tuple(self.readers)

    def __contains__(self, name: object) -> bool:
        return name in self.readers

    def evaluate(self, name: str, subject: Any) -> Advice:
        """Run the reader `name` on `subject`; an unregistered name is a KeyError."""
        try:
            reader = self.readers[name]
        except KeyError:
            # not the key as it came (it may be of any length), but as a name is shown
            raise KeyError(shown_name(name)) from None
        holds, detail = reader(subject)
        return Advice(holds, detail)
