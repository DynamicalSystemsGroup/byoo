"""The status reader over the records, shaped for `StatePort.read_status` (R-11 a).

`RecordStatusReader.read_status(subject)` answers the `to` of the head status change of the subject (renamings
resolved), or the fallback the pairing declares when the subject has no status change. The answer is marked:
`read_status_marked` says whether it came from a `record` or is a `fallback`, because a bare string cannot say
and a fallback must never pass for a recorded status. A fork is not answered silently: `ForkFound` (a
`ForkError`) is raised and carries the fork's reconciliation finding.

Loading. Given a store, each read loads all its records once; given records (a tuple already loaded) it
loads nothing, so a check run that loaded once passes that tuple. Nothing is cached or indexed here.

`RecordsStatePort` is the full `StatePort`: the status comes from the records, the stage, the records of a
type and the acting role from the port it wraps (the base holds no state of its own, PC-1).
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Literal

from byoo.process import StatePort
from byoo.records.history import Fork, ForkError
from byoo.records.kinds import Record
from byoo.records.reconcile import Finding, Names, fork_finding, heads_of

Fallback = str | Callable[[str], str | None] | None
"""The status a subject with no status change reads as: one status, a function of the name, or None."""


class ForkFound(ForkError):
    """A status was asked of a subject whose history forks; `finding` is the fork's reconciliation finding."""

    def __init__(self, fork: Fork):
        super().__init__(fork)
        self.finding: Finding = fork_finding(fork.subject, fork.heads)


@dataclass(frozen=True)
class StatusRead:
    """A status read, and where it came from: `source` is `record` or `fallback`."""

    status: str | None
    source: Literal["record", "fallback"]

    @property
    def is_fallback(self) -> bool:
        return self.source == "fallback"


class RecordStatusReader:
    def __init__(self, source, fallback: Fallback = None):
        self._source = source
        self._fallback = fallback

    def _records(self) -> tuple[Record, ...]:
        if hasattr(self._source, "records"):
            return tuple(self._source.records())
        return tuple(self._source)

    def read_status_marked(self, subject: str) -> StatusRead:
        records = self._records()
        names = Names(records)
        heads = heads_of(records, subject, names)
        if len(heads) > 1:
            raise ForkFound(Fork(names.resolve(subject), heads))
        if heads:
            return StatusRead(str(heads[0]["to"]), "record")
        fb = self._fallback(subject) if callable(self._fallback) else self._fallback
        return StatusRead(fb, "fallback")

    def read_status(self, record: str) -> str | None:
        return self.read_status_marked(record).status


class RecordsStatePort:
    """A `StatePort` whose `read_status` is the records' and whose other answers are the inner port's."""

    def __init__(self, reader: RecordStatusReader, inner: StatePort):
        self.reader = reader
        self.inner = inner

    def read_status(self, record: str) -> str | None:
        return self.reader.read_status(record)

    def read_status_marked(self, record: str) -> StatusRead:
        return self.reader.read_status_marked(record)

    def read_stage(self) -> str:
        return self.inner.read_stage()

    def write_stage(self, stage: str) -> None:
        self.inner.write_stage(stage)

    def records_of(self, record_type: str) -> tuple[str, ...]:
        return self.inner.records_of(record_type)

    def acting_role(self) -> str:
        return self.inner.acting_role()


__all__ = [
    "ForkFound",
    "RecordStatusReader",
    "RecordsStatePort",
    "StatusRead",
]
