"""The history and fork rule of status changes, and the read interface for waivers and sign-offs.

Every function takes the records (a store, or any iterable of `Record`) and reads nothing else.

The history of a subject is its StatusChange records. Each lists in `after` the status changes of the subject
it follows, as a git commit lists its parents. The **head** of a history is a status change that no other
lists in `after`. One head is a clean history; two or more is a **fork** (two clones changed the status), which
is reported until a later status change lists all the heads in `after`. This module holds no policy: which
status a subject may take, and what a fork means for a page, are the pairing's and reconciliation's.

Waivers are read, not judged: whether a tier allows one, and what an expired one excuses, are part (c)'s.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime

from byoo.records.kinds import LISTED, Record, normalise_instant
from byoo.shown import bounded_text, shown_list, shown_name


def _ordered(records: Iterable[Record]) -> list[Record]:
    return sorted(records, key=lambda r: (r["at"], r.id))


def status_changes(records: Iterable[Record], subject: str) -> tuple[Record, ...]:
    """The StatusChange records of one subject, oldest first (by `at`, then id)."""
    return tuple(
        _ordered(r for r in records if r.kind == "StatusChange" and r["subject"] == subject)
    )


def heads(records: Iterable[Record], subject: str) -> tuple[Record, ...]:
    """The head status changes of a subject: those no other status change of the subject lists in `after`."""
    mine = status_changes(records, subject)
    followed = {i for r in mine for i in r.get("after", ())}
    return tuple(r for r in mine if r.id not in followed)


@dataclass(frozen=True)
class Fork:
    """Two or more heads in the history of one subject."""

    subject: str
    heads: tuple[Record, ...]

    @property
    def ids(self) -> tuple[str, ...]:
        return tuple(sorted(r.id for r in self.heads))


class ForkError(Exception):
    """A status was asked of a subject whose history forks; the answer would be a silent choice."""

    def __init__(self, fork: Fork):
        ids = shown_list(fork.ids, limit=LISTED)
        tos = shown_list([r["to"] for r in fork.heads], limit=LISTED)
        super().__init__(bounded_text(f"{shown_name(fork.subject)}: heads {ids} (to {tos})"))
        self.fork = fork


def forks(records: Iterable[Record]) -> tuple[Fork, ...]:
    """Every fork, by subject name."""
    recs = tuple(records)
    out = []
    for subject in sorted({r["subject"] for r in recs if r.kind == "StatusChange"}):
        h = heads(recs, subject)
        if len(h) > 1:
            out.append(Fork(subject, h))
    return tuple(out)


def current_status(records: Iterable[Record], subject: str) -> str | None:
    """The `to` of the one head, None for a subject with no status change; raises `ForkError` on a fork."""
    h = heads(records, subject)
    if not h:
        return None
    if len(h) > 1:
        raise ForkError(Fork(subject, h))
    return str(h[0]["to"])


@dataclass(frozen=True)
class WaiverView:
    """A waiver record as read at a time: `expired` is true when its expiry is at or before that time."""

    record: Record
    expired: bool

    @property
    def id(self) -> str:
        return self.record.id

    @property
    def constraint(self) -> str:
        return str(self.record["constraint"])

    @property
    def subject(self) -> str:
        return str(self.record["subject"])

    @property
    def justification(self) -> str:
        return str(self.record["justification"])

    @property
    def by(self) -> str | None:
        return self.record.get("by")

    @property
    def given(self) -> str:
        return str(self.record["at"])

    @property
    def expires(self) -> str | None:
        return self.record.get("expires")


def waivers_applying(
    records: Iterable[Record], constraint: str, subject: str, at: str | datetime
) -> tuple[WaiverView, ...]:
    """The waivers of a constraint on a subject that were given at or before `at`, oldest first.

    An expired waiver is marked and kept. A waiver given after `at` is not yet one.
    """
    now = datetime.fromisoformat(normalise_instant(at))
    out = []
    for r in _ordered(records):
        if r.kind != "Waiver" or r["constraint"] != constraint or r["subject"] != subject:
            continue
        if datetime.fromisoformat(str(r["at"])) > now:
            continue
        expires = r.get("expires")
        out.append(WaiverView(r, expires is not None and datetime.fromisoformat(expires) <= now))
    return tuple(out)


@dataclass(frozen=True)
class Participant:
    """One participation in a sign-off: who took part, in which role."""

    record: Record

    @property
    def who(self) -> str:
        return str(self.record["who"])

    @property
    def role(self) -> str:
        return str(self.record["role"])


@dataclass(frozen=True)
class SignOffView:
    """A sign-off with the participations appended to it, oldest first."""

    record: Record
    participations: tuple[Participant, ...]

    def who_as(self, role: str) -> tuple[str, ...]:
        return tuple(p.who for p in self.participations if p.role == role)


def signoffs(records: Iterable[Record], over: str | None = None) -> tuple[SignOffView, ...]:
    """The sign-offs (those over `over` when given), each with its participations that are held."""
    recs = _ordered(records)
    parts: dict[str, list[Participant]] = {}
    for r in recs:
        if r.kind == "Participation":
            parts.setdefault(str(r["signoff"]), []).append(Participant(r))
    return tuple(
        SignOffView(r, tuple(parts.get(r.id, ())))
        for r in recs
        if r.kind == "SignOff" and (over is None or r["over"] == over)
    )
