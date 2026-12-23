"""Admission: the acts no process declares (starting an instance, a snapshot, a return, a migration),
admitted by the base's membership check of a model entering it (MX-8) and recorded in the trajectory.

One routine, `admit`, makes every admission:

1. **Grant.** The bound identity must hold the operator's grant for the act on this instance, else
   `surface:not-granted`.
2. **Judge.** The installed pairing's judge runs as the step's judgement does (MX-4), with the state before
   taken as the empty state and the candidate as the state after. A hard finding the candidate introduces is
   refused by the base's own `refuse_outside` (DC-16, `not-in-state-space`, the base's object, unchanged). A
   hard finding the empty state already has is carried by the base as present and does not refuse there, so
   the routine refuses it with the surface's own `surface:not-in-state-space`, listing those findings: MX-8
   admits only a model wholly in X. An act may name hard findings it tolerates (`tolerate`: a return
   tolerates those its snapshot recorded, a snapshot those its state has); they are then the state before
   that `refuse_outside` judges against, so any other hard finding is refused by the base's own object.
   Findings are named as the base names them (DC-16: kind, rule id and record).
3. **Pin.** A view of the store is opened. When the caller looked at a version (`expected_version`) and the
   view's version differs, the admission ends with `surface:version-moved`; that is the surface's error, never
   a base kind, since the base issues `STATE_CHANGED` only from a landing.
4. **Record and replace.** One trajectory entry (the action `@<act>`, the actor and role, no decider, the time,
   the two attachments and the judgement's findings) and two process records of the same action: the
   caller's justification, and the admission's facts as canonical JSON, with the parameters the operation
   was given under `parameters` (PC-29: every landing keeps its parameters; the base's trajectory entry has
   no place for them). `view.replace` makes the candidate the
   state and appends the records and the entry, whole or not at all, under the same conditional write as a
   landing. If the version moved under it, an act with an expected version ends as in step 3, and one with
   none re-pins and re-runs, at most three times, then `surface:busy`.

The routine reads no process permission and borrows no process role: who may make an admission is the
operator's grant, held with the binding (MX-2).
"""

from __future__ import annotations

import dataclasses
import json
from collections.abc import Collection, Mapping
from dataclasses import dataclass
from typing import Any

from byoo.step import Finding, ProcessRecord, TrajectoryEntry, TrialCopy
from byoo.step.judge import Judgement, present, refuse_outside
from byoo_surface import forms
from byoo_surface.layer.refusals import (
    BUSY,
    NOT_GRANTED,
    NOT_IN_STATE_SPACE,
    VERSION_MOVED,
    NotCurrent,
    Refused,
    data,
    stop,
)
from byoo_surface.layer.registry import Entry
from byoo_surface.layer.session import Session
from byoo_surface.layer.store import Intent, VersionMoved

MARK = "@"
JUSTIFICATION = "justification"
ADMISSION = "admission"
PARAMETERS = "parameters"
"""The key of the admission fact under which the operation's parameters are kept, as given."""
RETRIES = 3


@dataclass(frozen=True)
class Admitted:
    """An admission that landed: the act, the version it made, the entry and records appended, and the
    findings of the admitted state."""

    act: str
    version: str
    entry: TrajectoryEntry
    records: tuple[ProcessRecord, ...]
    not_current: tuple[NotCurrent, ...] = ()

    @property
    def findings(self) -> tuple[Finding, ...]:
        return self.entry.findings


def canonical(facts: Mapping[str, Any]) -> str:
    """The admission's facts as canonical JSON."""
    return json.dumps(data(facts), sort_keys=True, separators=(",", ":"))


def admit(
    act: str,
    candidate: TrialCopy,
    facts: Mapping[str, Any],
    justification: str,
    session: Session,
    entry: Entry,
    expected_version: str | None = None,
    intent: Intent | None = None,
    *,
    parameters: Mapping[str, Any] | None = None,
    tolerate: Collection[Finding] = (),
) -> Admitted | Refused:
    """Admit `candidate` as the instance's state by `act`, or refuse it (see the module note). `parameters`
    are the operation's, as given, kept in the admission fact; every operation of the layer gives them."""
    action = MARK + act
    bound = session.bound
    where = f"`{action}` on instance {forms.shown(session.instance, forms.NAME_SHOWN)}"
    if not bound.may(act, entry.installed.pairing.process):
        raise stop(
            NOT_GRANTED,
            f"`{bound.actor}` in role `{bound.role}` holds no grant for `{act}`",
            where,
            f"the operator's grant of `{act}` to this identity on this instance",
        )
    judgement = entry.installed.judge(TrialCopy(stage="", records={}), candidate)
    tolerated = tuple(f for f in tolerate if f.hard)
    judged = Judgement(tolerated, judgement.after) if tolerated else judgement
    refusal = refuse_outside(action, judged)
    if refusal is not None:
        return Refused(refusal)
    standing = tuple(f for f in present(judgement) if f.key not in {t.key for t in tolerated})
    if standing:
        raise stop(
            NOT_IN_STATE_SPACE,
            forms.bounded(
                "; ".join(
                    f"record {forms.shown(f.record, forms.NAME_SHOWN)}: {f.message or 'a hard finding'}"
                    for f in standing
                )
            ),
            where,
            "a model wholly in X: MX-8 admits a model entering the base only with no hard finding",
            detail=tuple(
                dataclasses.replace(
                    f, record=forms.bounded(f.record), message=forms.bounded(f.message)
                )
                for f in standing
            ),
        )
    for _ in range(RETRIES):
        view = session.view()
        view.intent = intent or Intent()
        version = view.version()
        if expected_version is not None and version != expected_version:
            raise stop(
                VERSION_MOVED,
                f"the instance is at {version[:12]}, not at {forms.bounded(expected_version[:12])} as looked at",
                where,
                "a new look, or the act on the current version",
                detail={"looked at": forms.bounded(expected_version), "now": version},
            )
        at = session.surface.now()
        records = (
            ProcessRecord(JUSTIFICATION, justification, action, bound.actor, bound.role, at),
            ProcessRecord(
                ADMISSION,
                canonical({**facts, PARAMETERS: dict(parameters or {})}),
                action,
                bound.actor,
                bound.role,
                at,
            ),
        )
        trajectory_entry = TrajectoryEntry(
            action=action,
            actor=bound.actor,
            role=bound.role,
            decider=None,
            at=at,
            attachments=(JUSTIFICATION, ADMISSION),
            findings=judgement.after,
        )
        try:
            view.replace(candidate, records, trajectory_entry)
        except VersionMoved:
            continue
        assert view.written is not None
        return Admitted(act, view.written, trajectory_entry, records)
    raise stop(
        BUSY,
        f"the instance moved under the act {RETRIES} times",
        where,
        "the act again, when the instance is quieter",
    )
