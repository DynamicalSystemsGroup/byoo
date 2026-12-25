"""The state port: how the base reaches X_P, and the in-memory port for tests.

Holds PC-1 (the process-state factor is reached only through a port, never stored by the base),
PC-7 (read and write the stage) and PC-20 (the acting identity bound to a role outside the base).
The port is a small interface; a pairing implements it over its own storage, and the base holds no
storage of its own.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol, runtime_checkable

from byoo.shown import shown_repr


@runtime_checkable
class StatePort(Protocol):
    """What the engine needs of the process state."""

    def read_stage(self) -> str: ...

    def write_stage(self, stage: str) -> None: ...

    def read_status(self, record: str) -> str | None: ...

    def records_of(self, record_type: str) -> tuple[str, ...]: ...

    def acting_role(self) -> str: ...


@dataclass
class InMemoryPort:
    """A port over plain Python values: `records` maps a record name to (type, status or None)."""

    stage: str
    records: dict[str, tuple[str, str | None]] = field(default_factory=dict)
    role: str = ""

    def read_stage(self) -> str:
        return self.stage

    def write_stage(self, stage: str) -> None:
        self.stage = stage

    def read_status(self, record: str) -> str | None:
        try:
            return self.records[record][1]
        except KeyError:
            raise KeyError(f"record {shown_repr(record)} is not in the state") from None

    def records_of(self, record_type: str) -> tuple[str, ...]:
        return tuple(name for name, (kind, _) in self.records.items() if kind == record_type)

    def acting_role(self) -> str:
        return self.role
