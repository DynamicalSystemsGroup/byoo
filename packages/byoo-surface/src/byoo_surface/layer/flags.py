"""Flags held as instance data, and sign-off by batch (F-6, R-12); the marks part the work on sets reads.

**The marks part.** No declaration of the base marks a record as a flag, as working material, as part of the
deliverable, or as an interpretation resting on other records. The installed pairing says so in its `marks`
part (`Marks`): functions over one record, which the surface calls and never interprets. An installed pairing
with no marks part marks nothing: it has no flags, no working material and no interpretations, and the whole
state is its deliverable. Statuses and marks are offered, never forced: nothing here blocks an act for want of
a flag settled or a batch signed, unless the process itself declares such a gate.

**Flags.** `listed` gives the records the marks part makes flags, each with its category, the record it is
about, and the before and after it carries, read from the state at one version. They stay in the instance's
data and the product leaves them out (`promote.deliverable`).

**Sign-off by batch.** Where the process declares an act that signs over several records (`params["records"]`,
which the base names in the attestation it records), `signoff` lands it once over the whole batch, through the
base's step: one landing, one entry in the trajectory, and the signature's attestation names the action and
every record of the batch, and none outside it. Who may sign is the base's to decide: a machine role signing a
person's attestation is the base's refusal, unchanged.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any, Protocol

from byoo.step import TrialCopy
from byoo_surface.layer import operations as ops
from byoo_surface.layer.refusals import Refused, answers
from byoo_surface.layer.registry import Entry
from byoo_surface.layer.session import Session


class Marks(Protocol):
    """The installed pairing's marks part. Each function reads one record of the state (its name and its
    data) and the surface acts on the answer only.

    `flag`: for a flag, its category, the record it is about, its before and its after; else None.
    `working`: for working material, the reason it is not yet part of the deliverable; else None.
    `deliverable`: whether the record is part of what the product presents.
    `grounds`: for an interpretation, the names of the records it rests on; else None.
    A pairing that states its interpretations' claims also supplies `claim(name, record, copy)`: True when
    the claim holds on the state `copy`, False when it does not, None when the record states no claim."""

    def flag(self, name: str, record: Mapping[str, Any]) -> tuple[str, str, Any, Any] | None: ...

    def working(self, name: str, record: Mapping[str, Any]) -> str | None: ...

    def deliverable(self, name: str, record: Mapping[str, Any]) -> bool: ...

    def grounds(self, name: str, record: Mapping[str, Any]) -> tuple[str, ...] | None: ...


def marks_of(entry: Entry) -> Marks | None:
    """The marks part of the installed pairing of `entry`, or None when it has none."""
    return getattr(entry.installed, "marks", None)


@dataclass(frozen=True)
class Flag:
    """One flag: the record holding it, its category, the record it is about, its before and after."""

    name: str
    category: str
    record: str
    before: Any
    after: Any


@dataclass(frozen=True)
class FlagsRead:
    version: str
    flags: tuple[Flag, ...]


@dataclass(frozen=True)
class Signed:
    """A sign-off landed once over `batch`: the landing, the base's own, and the version it made."""

    batch: tuple[str, ...]
    landed: ops.Landed


def flags_of(marks: Marks | None, copy: TrialCopy) -> tuple[Flag, ...]:
    """The flags of `copy`, in the order of their names."""
    if marks is None:
        return ()
    out = []
    for name in sorted(copy.records):
        got = marks.flag(name, copy.records[name])
        if got is not None:
            out.append(Flag(name, *got))
    return tuple(out)


@answers
def listed(session: Session) -> FlagsRead:
    """The flags of the state at one version, with category, record, before and after."""
    entry = session.entry()
    view = session.view()
    return FlagsRead(view.version(), flags_of(marks_of(entry), view.copy()))


@answers
def signoff(
    session: Session,
    action: str,
    attachments: Mapping[str, Any],
    batch: Sequence[str] | None = None,
) -> Signed | Refused:
    """Land the declared action `action` once over the batch, as the bound identity.

    The batch is `batch` when given, else every flag of the state as it now stands."""
    if batch is None:
        entry = session.entry()
        batch = [f.name for f in flags_of(marks_of(entry), session.view().copy())]
    names = list(batch)
    got = ops.act(session, action, ops.LAND, attachments=attachments, params={"records": names})
    if isinstance(got, ops.Landed):
        return Signed(tuple(names), got)
    return got  # the base's refusal, or the surface's own error, unchanged


__all__ = ["Flag", "FlagsRead", "Marks", "Signed", "flags_of", "listed", "marks_of", "signoff"]
