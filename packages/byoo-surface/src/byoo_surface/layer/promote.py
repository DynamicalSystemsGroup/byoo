"""Promotion from working material to the deliverable (F-7, R-12), and the deliverable as the product presents it.

How working material is told apart from the deliverable is the installed pairing's: its marks part
(`flags.Marks`). The promotion itself is the pairing's declared action, run through the base's step.

- `trial` names the declared promotion action and the records to promote. The records the marks part makes
  working material are left out, each with the reason the marks part gives; the rest are trialled by the base
  (`params["records"]`) on the state at one version. The result shows what would enter the deliverable (each
  record the trial would write that the marks part counts as deliverable), the findings the state would have,
  what was left out and, when the base refuses the trial, its refusal whole. Nothing is changed; the trial is
  kept under a handle.
- `land` lands a kept promotion trial as its second act, through the base's step: whether that act needs a
  person, and whether an agent's attempt is refused, is the base's own check (PC-30, PC-21). A trial that names
  a record which is working material on the state as it now stands is not landed by the promotion
  (`surface:working-material`), whoever made it. That refusal holds only on `land`: the same trial can be
  landed directly as the declared action (`operations.act`), which the surface does not stop, since a
  promotion is offered, not forced, unless the process itself declares a gate. The landing's findings are the
  base's judgement of the state after it.

`deliverable` is the deliverable at one version, as the product presents it: the records the marks part counts
as deliverable, without flags or working material, each marked current or not, with the reason; a stale
interpretation (`staleness`) is never presented as current. An installed pairing with no marks part presents
its whole state, all of it current. Telling drift needs the store's states by version: on a store that keeps
none, `deliverable` answers `surface:no-past` whenever the marks part gives any record grounds.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any

from byoo.process import Refusal
from byoo.step import Finding, Trial
from byoo_surface import forms
from byoo_surface.layer import operations as ops
from byoo_surface.layer import trials
from byoo_surface.layer.catalogue import GENERIC, Parameter, Spec
from byoo_surface.layer.flags import Marks, marks_of
from byoo_surface.layer.refusals import Refused, answers, stop
from byoo_surface.layer.session import Session, refuse_kinds
from byoo_surface.layer.staleness import stale_of

WORKING = "surface:working-material"


@dataclass(frozen=True)
class PromotionTrial:
    """A promotion trialled at `version`: what would enter the deliverable, the findings, what was left out
    (each with its reason), the base's trial and its handle, or the base's refusal of the trial."""

    version: str
    entering: Mapping[str, Any]
    findings: tuple[Finding, ...]
    left_out: tuple[tuple[str, str], ...]
    trial: Trial | None = None
    handle: str | None = None
    refused: Refused | None = None


@dataclass(frozen=True)
class Presented:
    """One record of the deliverable as the product presents it: current or not, and why not."""

    name: str
    record: Any
    current: bool
    why: str | None = None


@dataclass(frozen=True)
class Deliverable:
    version: str
    records: tuple[Presented, ...]


def _working(marks: Marks | None, records: Mapping[str, Any], names: Sequence[str]):
    if marks is None:
        return ()
    out = []
    for name in names:
        rec = records.get(name)
        reason = None if rec is None else marks.working(name, rec)
        if reason is not None:
            out.append((name, reason))
    return tuple(out)


def _in_deliverable(marks: Marks | None, name: str, record: Any) -> bool:
    if marks is None:
        return True
    return (
        isinstance(record, Mapping)
        and marks.deliverable(name, record)
        and marks.flag(name, record) is None
        and marks.working(name, record) is None
    )


@answers
def trial(
    session: Session,
    action: str,
    records: Sequence[str],
    attachments: Mapping[str, Any] | None = None,
) -> PromotionTrial:
    """Trial the promotion of `records` by the declared action `action` (see the module note)."""
    refuse_kinds(
        {"records": records}, "parameter", f"action {forms.shown(action, forms.NAME_SHOWN)}"
    )
    entry = session.entry()
    marks = marks_of(entry)
    view = session.view()
    version = view.version()
    left_out = _working(marks, view.copy().records, list(records))
    out = {name for name, _ in left_out}
    taken = [n for n in records if n not in out]
    if not taken:
        return PromotionTrial(version, {}, (), left_out)
    request = session.request(action, attachments or {}, {"records": taken})
    got = session.step(view, entry).trial(request)
    if isinstance(got, Refusal):
        return PromotionTrial(version, {}, (), left_out, refused=Refused(got))
    entering = {
        name: after
        for name, (_, after) in got.changes.items()
        if after is not None and _in_deliverable(marks, name, after)
    }
    bound = session.bound
    kept = trials.keep(
        session.surface.store, session.instance, bound.actor, bound.role, session.surface.now(), got
    )
    return PromotionTrial(version, entering, got.findings, left_out, got, kept.handle)


@answers
def land(
    session: Session, handle: str, attachments: Mapping[str, Any] | None = None
) -> ops.Landed | Refused:
    """Land the promotion trial kept under `handle`, as its second act, through the base's step."""
    entry = session.entry()
    kept = trials.kept(session.surface.store, session.instance, handle)
    named = kept.trial.params.get("records") or []
    working = _working(marks_of(entry), session.view().copy().records, list(named))
    if working:
        raise stop(
            WORKING,
            forms.bounded(
                "; ".join(
                    f"{forms.shown(name, forms.NAME_SHOWN)}: {reason}" for name, reason in working
                )
            ),
            f"the promotion {forms.shown(kept.trial.action, forms.NAME_SHOWN)} on instance {forms.shown(session.instance, forms.NAME_SHOWN)}",
            "a promotion of material that is not working material",
            detail={forms.bounded(name): reason for name, reason in working},
        )
    return ops.act(session, kept.trial.action, ops.LAND, trial=handle, attachments=attachments)


@answers
def deliverable(session: Session) -> Deliverable:
    """The deliverable at one version, each record marked current or not (see the module note)."""
    entry = session.entry()
    marks = marks_of(entry)
    view = session.view()
    copy = view.copy()
    stale = stale_of(session, marks, view)
    reasons: dict[str, str] = {}
    for x in stale.orphaned:
        reasons[x.name] = "its ground is gone: " + ", ".join(x.missing)
    for x in stale.drifted:
        reasons.setdefault(x.name, "its ground changed after it: " + ", ".join(x.changed))
    for name in stale.unsupported:
        reasons.setdefault(name, "its claim no longer holds on the state")
    presented = tuple(
        Presented(name, copy.records[name], name not in reasons, reasons.get(name))
        for name in sorted(copy.records)
        if _in_deliverable(marks, name, copy.records[name])
    )
    return Deliverable(stale.version, presented)


SPECS = (
    Spec(
        GENERIC + "promote-trial",
        "Trial the promotion of records by a declared action: what would enter the deliverable, the "
        "findings, and the working material left out with its reason. Nothing is changed.",
        (
            Parameter("action", "text", True, "the declared action that promotes"),
            Parameter("records", "list", True, "the records to promote"),
            Parameter(
                "attachments", "object", False, "the declared action's attachments, as given"
            ),
        ),
        "the promotion trial and its handle, or the base's refusal",
        False,
        ("generic", "promote-trial"),
    ),
    Spec(
        GENERIC + "promote",
        "Land a promotion trial as its second act, through the base's step.",
        (
            Parameter("handle", "handle", True, "the handle of the promotion trial"),
            Parameter(
                "attachments", "object", False, "the declared action's attachments, as given"
            ),
        ),
        "the landing, or the refusal",
        True,
        ("generic", "promote"),
    ),
    Spec(
        GENERIC + "deliverable",
        "The deliverable at one version, as the product presents it, each record marked current or not "
        "with the reason.",
        (),
        "the records of the deliverable",
        False,
        ("generic", "deliverable"),
    ),
)
"""The generic operations of promotion and the deliverable, the same for every pairing."""

CALLS: dict[str, Callable[[Session, Mapping[str, Any]], Any]] = {
    "promote-trial": lambda s, a: trial(s, a["action"], list(a["records"]), a.get("attachments")),
    "promote": lambda s, a: land(s, a["handle"], a.get("attachments")),
    "deliverable": lambda s, a: deliverable(s),
}
"""Each operation of `SPECS`, by its generic name, and the layer call it is."""

__all__ = [
    "CALLS",
    "SPECS",
    "WORKING",
    "Deliverable",
    "Presented",
    "PromotionTrial",
    "deliverable",
    "land",
    "trial",
]
