"""Bulk trial and land (F-5, R-12): a prepared set brought in as one act, checked before any write.

**Trial.** The candidates are trialled in the order given by the base's step, on a batch view (`Batch`) over
the instance pinned at version `P`. When a candidate is not refused, its trial's changes and stage are applied
to the batch view's overlay, outside `replace()` (the overlay is not the store: nothing is written and no
version moves), and the overlay moves to the version `<P>+1`, a value no act of the store can have. The next
candidate is trialled on the overlay as it now stands, and so on, so each trial carries exactly the version it
will meet at landing. Every candidate is trialled: a refused candidate is not applied to the overlay, so each
later candidate is judged on the state with the earlier accepted candidates applied and no refused one, and
every refusal is listed with the base's refusal, unchanged (what was found, where, what is required). A set
with any refused candidate would not land: nothing is kept for it, and it has no handles. Every trial of a set
that would land is kept, in trial order, under its handle.

**Land.** The landings run in trial order on a fresh batch view pinned at `P` whose overlay starts empty. Each
`Step.land` meets the version its trial carries; its `replace()` applies the copy, the process records and the
entry to the overlay and moves it on by one. The last `replace()` of the set makes the one write: the store's
whole write of the overlay's state with every landing's records and entries, conditional on `P`. If the store
moved since `P`, that write raises `VersionMoved` and nothing is written; the whole set is then run again on a
fresh batch view, and the base itself refuses its first landing as `STATE_CHANGED`. A candidate refused at
landing drops the overlay, and nothing is written. So the set lands whole or is refused whole.

A trial made outside a set never carries a batch-local version, so it cannot land inside one, and a trial of
a set cannot land on its own. The process's own refusals (admissibility, permissions, the attachments, the
person's act on a trial, the domain's hard findings) are the base's, unchanged: the surface adds none.

A store offers the whole write through its view's `replace_whole(copy, records, entries)`; a store that does
not offer it cannot land a set, and says so before anything runs.
"""

from __future__ import annotations

import copy as _copy
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

from byoo.process import Refusal
from byoo.shown import plain_text
from byoo.step import (
    Finding,
    Landing,
    ProcessRecord,
    StepRefusalKind,
    TrajectoryEntry,
    Trial,
    TrialCopy,
)
from byoo_surface import forms
from byoo_surface.layer import trials
from byoo_surface.layer.catalogue import GENERIC, Parameter, Spec
from byoo_surface.layer.refusals import BAD_ARGUMENTS, BUSY, NotCurrent, Refused, answers, stop
from byoo_surface.layer.session import Session, refuse_kinds
from byoo_surface.layer.store import Act, Intent, VersionMoved, View

NO_WHOLE = "surface:no-whole-write"
WOULD_LAND = "would land"
REFUSED = "refused"
RETRIES = 3


@dataclass(frozen=True)
class Candidate:
    """One candidate of a set: a declared action with its parameters and attachments."""

    action: str
    params: Mapping[str, Any]
    attachments: Mapping[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class CandidateTrial:
    """What the trial phase found for one candidate: `would land` with its trial (and its handle when the
    whole set would land), or `refused` with the base's refusal."""

    place: int
    candidate: Candidate
    outcome: str
    trial: Trial | None = None
    refusal: Refusal | None = None
    handle: str | None = None


@dataclass(frozen=True)
class SetTrial:
    """A set trialled at `version`: each candidate's outcome, the findings of the state after the whole set
    (empty when a candidate is refused), whether the set would land, and the handles to land it by."""

    version: str
    candidates: tuple[CandidateTrial, ...]
    findings: tuple[Finding, ...]
    lands: bool
    handles: tuple[str, ...]


@dataclass(frozen=True)
class SetLanded:
    """A set landed whole: the version its one write made, and each landing in order."""

    version: str
    landings: tuple[Landing, ...]
    handles: tuple[str, ...]
    not_current: tuple[NotCurrent, ...] = ()


@dataclass(frozen=True)
class SetRefused:
    """A set refused whole at landing: the candidate refused (by its place in the set) and the base's
    refusal, unchanged, with the acts landed since the set's trial beside it; nothing was written."""

    place: int
    refused: Refused


class Batch:
    """A batch view: a trial port over a view of the store, pinned at its first read, whose reads give an
    in-memory overlay and whose versions after `n` applied candidates are `<pinned>+<n>`.

    `apply` takes a trial into the overlay (the trial phase, outside `replace`). `replace` takes a landing
    into the overlay; with `total` given, its `total`-th call makes the set's one write through the store
    view's whole write. A batch view without `total` is never written."""

    def __init__(self, view: View, total: int | None = None):
        self._view = view
        self._total = total
        self._pinned: str | None = None
        self._state: TrialCopy | None = None
        self._records: list[ProcessRecord] = []
        self._entries: list[TrajectoryEntry] = []
        self._n = 0
        self.intent = Intent()
        self.written: str | None = None

    def _pin(self) -> TrialCopy:
        if self._state is None:
            self._pinned = self._view.version()
            got = self._view.copy()
            self._state = TrialCopy(got.stage, _copy.deepcopy(got.records))
        return self._state

    def version(self) -> str:
        self._pin()
        assert self._pinned is not None
        return self._pinned if self._n == 0 else f"{self._pinned}+{self._n}"

    def copy(self) -> TrialCopy:
        state = self._pin()
        return TrialCopy(state.stage, _copy.deepcopy(state.records))

    def trajectory(self) -> tuple[TrajectoryEntry, ...]:
        return (*self._view.trajectory(), *self._entries)

    def process_records(self) -> tuple[ProcessRecord, ...]:
        return (*self._view.process_records(), *self._records)

    def apply(self, trial: Trial) -> None:
        """Take `trial`'s changes and stage into the overlay and move it on by one; nothing is written."""
        state = self._pin()
        for name, (_, after) in trial.changes.items():
            if after is None:
                state.records.pop(name, None)
            else:
                state.records[name] = _copy.deepcopy(after)
        state.stage = trial.stage[1]
        self._n += 1

    def replace(
        self, copy: TrialCopy, records: Sequence[ProcessRecord], entry: TrajectoryEntry
    ) -> None:
        if self._total is None:
            raise VersionMoved("a batch view of a trial is never written")
        self._pin()
        self._state = TrialCopy(copy.stage, _copy.deepcopy(copy.records))
        self._records.extend(records)
        self._entries.append(entry)
        self._n += 1
        if self._n == self._total:
            self._view.replace_whole(  # type: ignore[attr-defined]  (checked before the set runs)
                self.copy(), tuple(self._records), tuple(self._entries)
            )
            self.written = self._view.written


@answers
def trial(session: Session, candidates: Sequence[Candidate]) -> SetTrial:
    """Trial the set in order on one batch view; nothing is written (see the module note)."""
    refuse_kinds({"candidates": candidates}, "argument", "a set")
    entry = session.entry()
    batch = Batch(session.view())
    pinned = batch.version()
    found: list[CandidateTrial] = []
    tried: list[tuple[int, Trial]] = []
    refused = False
    for i, cand in enumerate(candidates):
        request = session.request(cand.action, cand.attachments, cand.params)
        got = session.step(batch, entry).trial(request)
        if isinstance(got, Refusal):
            found.append(CandidateTrial(i, cand, REFUSED, refusal=got))
            refused = True
            continue
        batch.apply(got)
        tried.append((i, got))
        found.append(CandidateTrial(i, cand, WOULD_LAND, trial=got))
    if refused or not tried:
        return SetTrial(pinned, tuple(found), (), False, ())
    store, at = session.surface.store, session.surface.now()
    bound = session.bound
    handles = []
    for i, got in tried:
        kept = trials.keep(store, session.instance, bound.actor, bound.role, at, got)
        handles.append(kept.handle)
        found[i] = CandidateTrial(i, found[i].candidate, WOULD_LAND, trial=got, handle=kept.handle)
    return SetTrial(pinned, tuple(found), tried[-1][1].findings, True, tuple(handles))


def _since(session: Session, version: str) -> tuple[Act, ...]:
    acts = session.surface.store.history(session.instance)
    made = [i for i, a in enumerate(acts) if a.version == version]
    return acts[made[-1] + 1 :] if made else acts


@answers
def land(
    session: Session,
    handles: Sequence[str],
    attachments: Sequence[Mapping[str, Any]] | None = None,
) -> SetLanded | SetRefused:
    """Land the set whose trials are kept under `handles`, in their order, whole or not at all.

    `attachments`, when given, holds one mapping per handle: the attachments its landing carries."""
    where = f"a set on instance {forms.shown(session.instance, forms.NAME_SHOWN)}"
    refuse_kinds({"handles": handles, "attachments": attachments}, "argument", where)
    if not handles:
        raise stop(
            BAD_ARGUMENTS, "a set of no candidates", where, "the handles a set trial returned"
        )
    given = list(attachments) if attachments is not None else [{} for _ in handles]
    if len(given) != len(handles):
        raise stop(
            BAD_ARGUMENTS,
            f"{len(given)} sets of attachments for {len(handles)} candidates",
            where,
            "one mapping of attachments per handle, in the same order",
        )
    entry = session.entry()
    store = session.surface.store
    kept = [trials.kept(store, session.instance, h) for h in handles]
    if not callable(getattr(session.view(), "replace_whole", None)):
        raise stop(
            NO_WHOLE,
            "the store offers no whole write of a set",
            where,
            "a store whose view writes a whole set in one conditional write",
        )
    for _ in range(RETRIES):
        batch = Batch(session.view(), total=len(kept))
        landings: list[Landing] = []
        try:
            for i, (k, extra) in enumerate(zip(kept, given, strict=True)):
                request = session.request(k.trial.action, extra, k.trial.params)
                got = session.step(batch, entry).land(request, k.trial)
                if isinstance(got, Refusal):
                    moved = got.kind == StepRefusalKind.STATE_CHANGED
                    since = _since(session, kept[0].trial.version) if moved else ()
                    return SetRefused(i, Refused(got, since))
                landings.append(got)
        except VersionMoved:
            continue
        assert batch.written is not None
        for k in kept:
            trials.mark_landed(store, session.instance, k.handle, batch.written)
        return SetLanded(batch.written, tuple(landings), tuple(handles))
    raise stop(
        BUSY,
        f"the instance moved under the set {RETRIES} times",
        where,
        "the set again, when the instance is quieter",
    )


def _candidates(given: Any) -> tuple[Candidate, ...]:
    """The candidates of a set as a call carries them: a list of objects, each with its `action`, and its
    `params` and `attachments` when it has any."""
    required = "a list of objects, each with a text `action`, and optional `params` and `attachments` objects"
    if not issubclass(type(given), list | tuple):
        raise stop(
            BAD_ARGUMENTS, f"candidates {forms.bounded(plain_text(given))}", "a set", required
        )
    out = []
    for i, c in enumerate(given):
        ok = (
            issubclass(type(c), Mapping)
            and issubclass(type(c.get("action")), str)
            and issubclass(type(c.get("params", {})), Mapping)
            and issubclass(type(c.get("attachments", {})), Mapping)
        )
        if not ok:
            raise stop(
                BAD_ARGUMENTS, f"candidate {i}: {forms.bounded(plain_text(c))}", "a set", required
            )
        out.append(
            Candidate(c["action"], dict(c.get("params", {})), dict(c.get("attachments", {})))
        )
    return tuple(out)


SPECS = (
    Spec(
        GENERIC + "bulk-trial",
        "Trial a set of candidates, each a declared action with its parameters and attachments, in order on "
        "the state at one version: which would land and which are refused, with the base's refusal. "
        "Nothing is written.",
        (
            Parameter(
                "candidates", "list", True, "the candidates: each `action`, `params`, `attachments`"
            ),
        ),
        "each candidate's outcome, the findings after the set, whether it would land, and its handles",
        False,
        ("generic", "bulk-trial"),
    ),
    Spec(
        GENERIC + "bulk-land",
        "Land a trialled set whole, in one write, or refuse it whole.",
        (
            Parameter("handles", "list", True, "the handles the set's trial returned, in order"),
            Parameter(
                "attachments", "list", False, "one object of attachments per handle, in order"
            ),
        ),
        "the set landed, or the candidate refused with the base's refusal",
        True,
        ("generic", "bulk-land"),
    ),
)
"""The generic operations of bulk trial and land, the same for every pairing."""

CALLS: dict[str, Callable[[Session, Mapping[str, Any]], Any]] = {
    "bulk-trial": lambda s, a: trial(s, _candidates(a["candidates"])),
    "bulk-land": lambda s, a: land(s, list(a["handles"]), a.get("attachments")),
}
"""Each operation of `SPECS`, by its generic name, and the layer call it is."""

__all__ = [
    "CALLS",
    "NO_WHOLE",
    "REFUSED",
    "SPECS",
    "WOULD_LAND",
    "Batch",
    "Candidate",
    "CandidateTrial",
    "SetLanded",
    "SetRefused",
    "SetTrial",
    "land",
    "trial",
]
