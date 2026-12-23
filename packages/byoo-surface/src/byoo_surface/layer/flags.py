"""Flags held as instance data, and sign-off by batch (F-6, R-12); the marks part the work on sets reads.

**The marks part** (`registry.Marks`, the installed pairing's `marks`). No declaration of the base marks a record as a flag, as working material, as part of the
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

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any

from byoo.step import TrialCopy
from byoo_surface import forms
from byoo_surface.layer import operations as ops
from byoo_surface.layer.catalogue import GENERIC, Parameter, Spec
from byoo_surface.layer.refusals import NotCurrent, Refused, answers
from byoo_surface.layer.registry import Entry, Marks
from byoo_surface.layer.session import Session, refuse_kinds


def marks_of(entry: Entry) -> Marks | None:
    """The marks part of the installed pairing of `entry`, or None when it has none."""
    return entry.installed.marks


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
    not_current: tuple[NotCurrent, ...] = ()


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
    refuse_kinds({"batch": batch}, "argument", f"action {forms.shown(action, forms.NAME_SHOWN)}")
    names = list(batch)
    got = ops.act(session, action, ops.LAND, attachments=attachments, params={"records": names})
    if isinstance(got, ops.Landed):
        return Signed(tuple(names), got)
    return got  # the base's refusal, or the surface's own error, unchanged


SPECS = (
    Spec(
        GENERIC + "flags",
        "The flags of the state at one version, as the installed pairing marks them: category, the record "
        "each is about, its before and its after.",
        (),
        "the flags",
        False,
        ("generic", "flags"),
    ),
    Spec(
        GENERIC + "signoff",
        "Land a declared action once over a batch of records (`params.records`), through the base's step: "
        "one landing, its attestation naming the batch.",
        (
            Parameter("action", "text", True, "the declared action that signs over the batch"),
            Parameter(
                "attachments", "object", False, "the declared action's attachments, as given"
            ),
            Parameter(
                "batch", "list", False, "the records of the batch; every flag when not given"
            ),
        ),
        "the batch and the landing, or the base's refusal",
        True,
        ("generic", "signoff"),
    ),
)
"""The generic operations of flags and sign-off by batch, the same for every pairing."""

CALLS: dict[str, Callable[[Session, Mapping[str, Any]], Any]] = {
    "flags": lambda s, a: listed(s),
    "signoff": lambda s, a: signoff(s, a["action"], a.get("attachments") or {}, a.get("batch")),
}
"""Each operation of `SPECS`, by its generic name, and the layer call it is."""

__all__ = [
    "CALLS",
    "SPECS",
    "Flag",
    "FlagsRead",
    "Marks",
    "Signed",
    "flags_of",
    "listed",
    "marks_of",
    "signoff",
]
