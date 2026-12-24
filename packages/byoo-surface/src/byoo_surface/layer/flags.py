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
every record of the batch, and none outside it. A status change names the one record it moves
(`params["record"]`), so a batch of one record signs it, with the action's other parameters (`to`) as given.
An action whose default is a trial lands only on a person's act on a trial of it: `signoff` given the trial's
handle lands that trial, with the parameters it was made with. Who may sign is the base's to decide: a machine
role signing a person's attestation, or acting second on a trial, is the base's refusal, unchanged.

The arguments are checked for their kinds first, before the state is read; the base's own order follows
unchanged, so a request whose parameters do not say which record moves where is refused before its
attachments are judged.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any

from byoo.process import Effect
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
    params: Mapping[str, Any] | None = None,
    trial: str | None = None,
) -> Signed | Refused:
    """Land the declared action `action` once over the batch, as the bound identity.

    The batch is `batch` when given; with a trial (`trial`) and neither `batch` nor `params`, the records
    the trial names, landed with its own parameters; else every flag of the state as it now stands. The
    batch goes in `params.record` for a status change over one record, else in `params.records`, beside the
    other parameters `params` gives."""
    where = f"action {forms.shown(action, forms.NAME_SHOWN)}"
    refuse_kinds({"batch": batch, "params": params}, "argument", where)
    if trial is not None and batch is None and params is None:
        got = ops.act(session, action, ops.LAND, trial=trial, attachments=attachments)
        if isinstance(got, ops.Landed):
            return Signed(_named(got.landing.entry.parameters), got)
        return got  # the base's refusal, or the surface's own error, unchanged
    entry = session.entry()
    if batch is None:
        batch = [f.name for f in flags_of(marks_of(entry), session.view().copy())]
    names = list(batch)
    given = {**(params or {}), **_batch_params(entry, action, names)}
    got = ops.act(session, action, ops.LAND, trial, attachments, given)
    if isinstance(got, ops.Landed):
        return Signed(tuple(names), got)
    return got  # the base's refusal, or the surface's own error, unchanged


def _batch_params(entry: Entry, action: str, names: list[str]) -> dict[str, Any]:
    """The parameter that carries the batch: `record` for a status change over one record, else `records`."""
    declared = entry.installed.pairing.process.actions
    status = type(action) is str and any(
        a.name == action and a.effect is Effect.STATUS for a in declared
    )
    return {"record": names[0]} if status and len(names) == 1 else {"records": names}


def _named(params: Mapping[str, Any]) -> tuple[str, ...]:
    """The records a landing's parameters name: `record`, then the names in `records`, as texts."""
    several = params.get("records")
    walk = several if isinstance(several, list) else []
    return tuple(n for n in (params.get("record"), *walk) if isinstance(n, str))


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
        "Land a declared action once over a batch of records (`params.records`, or `params.record` for a "
        "status change over one record), through the base's step: one landing, its attestation naming the "
        "batch. Given a trial's handle, it lands that trial with the parameters it was made with.",
        (
            Parameter("action", "text", True, "the declared action that signs over the batch"),
            Parameter(
                "attachments", "object", False, "the declared action's attachments, as given"
            ),
            Parameter(
                "batch", "list", False, "the records of the batch; every flag when not given"
            ),
            Parameter(
                "params", "object", False, "the declared action's other parameters, as given (`to`)"
            ),
            Parameter("trial", "handle", False, "the handle of a trial of the action, to land it"),
        ),
        "the batch and the landing, or the base's refusal",
        True,
        ("generic", "signoff"),
    ),
)
"""The generic operations of flags and sign-off by batch, the same for every pairing."""

CALLS: dict[str, Callable[[Session, Mapping[str, Any]], Any]] = {
    "flags": lambda s, a: listed(s),
    "signoff": lambda s, a: signoff(
        s, a["action"], a.get("attachments") or {}, a.get("batch"), a.get("params"), a.get("trial")
    ),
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
