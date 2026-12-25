"""Versioned pairings and migrate (F-9, R-14): generic surface operations, the same for every pairing.

An instance states the pairing version it was made under and the one it has (its settings, read by
`operations.pairing_version`). A **revision** is another installed pairing, offered by the registry under its own
name and versions. It may carry a migration part (`Revised.migrations`): from a state under the pairing the
instance has, the state under the revision, with the records the revision cannot take held, each with a named
reason. Without one, records are carried as they are. Every part is the pairing's; the surface interprets none.

- **Look** (`migrate_look`). On a view at one version, and writing nothing: the state the revision would make;
  each record it would change, with before and after; each record it would hold, with its content and reason;
  the records unchanged; the findings under the revision (judged as a model entering, MX-8); the hard findings
  that would refuse it; the count of process records (X_P is never migrated, so every signature and waiver is
  kept), and the waivers in force that name a rule the revision no longer declares, reported as no longer
  applying with the reason.
- **Migrate.** The same look; if it would be refused, the migration is refused whole and nothing is written,
  with its findings listed so the data can be fixed first. Otherwise a snapshot of the state is taken first
  (`snapshot.take`, an admission of its own), and then the revised state is admitted through the one routine,
  `admission.admit`, judged under the revision, at the version the snapshot made, with the instance's settings
  moved to the revision in the same write. The migration's summary (the look's) is kept as the admission's
  facts, beside the held records' content, and the trajectory records `@migrate` with actor, role, time and
  justification. Who may migrate is the operator's grant (by default an identity bound in a person role).

A migration is not run again when the instance moves under it. A write landing between its snapshot and its
admission ends it with `surface:version-moved` and nothing migrated; the snapshot it took stays, harmless. Its
name, `before-<revision>-<version>`, carries the version it was taken at, so a rerun on the moved instance
takes a new snapshot under a new name rather than reusing that one.
"""

from __future__ import annotations

import dataclasses
import hashlib
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from typing import Any

from byoo.process import Refusal
from byoo.step import Finding, TrialCopy
from byoo.step.judge import present, refuse_outside
from byoo_surface import forms
from byoo_surface.layer.admission import MARK, Admitted, admit, canonical
from byoo_surface.layer.catalogue import GENERIC, Parameter, Spec, operation_name
from byoo_surface.layer.refusals import (
    BAD_ARGUMENTS,
    NOT_IN_STATE_SPACE,
    VERSION_MOVED,
    NotCurrent,
    Refused,
    SurfaceError,
    answers,
    data,
    stop,
)
from byoo_surface.layer.registry import Entry, Installed
from byoo_surface.layer.session import CURRENT, ENTRY, MADE_UNDER, Session
from byoo_surface.layer.snapshot import take
from byoo_surface.layer.store import Intent, digest

MIGRATE = "migrate"


@dataclass(frozen=True)
class Carried:
    """What a revision's migration part makes of a state: the state under the revision, and the records it
    holds (taken out of the state, kept beside it), each with its named reason."""

    state: TrialCopy
    held: Mapping[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class Revised(Installed):
    """An installed pairing with a migration part: from a state under an earlier pairing version, the state
    under this one (`Carried`). Any installed pairing may be a revision; this part is optional."""

    migrations: Callable[[TrialCopy], Carried] | None = None

    @classmethod
    def of(cls, installed: Installed, **changes: Any) -> Revised:
        """A copy of `installed` with `changes` (a revised version, a changed declaration, a migration part)."""
        parts = {f.name: getattr(installed, f.name) for f in dataclasses.fields(installed)}
        return cls(**{**parts, **changes})


@dataclass(frozen=True)
class Change:
    """A record the migration changes: its before and after (None when it is added or removed)."""

    record: str
    before: Any
    after: Any


@dataclass(frozen=True)
class Held:
    """A record the migration holds: its content and the named reason."""

    record: str
    content: Any
    reason: str


@dataclass(frozen=True)
class NotApplying:
    """A waiver in force that names a rule the revision does not declare, and why it no longer applies."""

    constraint: str
    subject: str
    by: str
    at: str
    reason: str


@dataclass(frozen=True)
class Summary:
    """What a migration does or would do: the revision, the entries and versions before and after, the
    version looked at, the digests before and after, each record changed (before and after), held (with its
    reason) or unchanged, the process records kept, the waivers no longer applying, the findings under the
    revision, and the hard findings that refuse it."""

    revision: str
    entry_before: str
    entry_after: str
    versions_before: Mapping[str, str]
    versions_after: Mapping[str, str]
    looked_at: str
    digest_before: str
    digest_after: str
    changed: tuple[Change, ...]
    held: tuple[Held, ...]
    unchanged: tuple[str, ...]
    process_records: int
    not_applying: tuple[NotApplying, ...]
    findings: tuple[Finding, ...]
    refused_by: tuple[Finding, ...]


@dataclass(frozen=True)
class Look:
    """A look at a revision: the summary, and what would refuse it (None when it would land)."""

    summary: Summary
    refusal: Refusal | SurfaceError | None

    @property
    def lands(self) -> bool:
        return self.refusal is None


@dataclass(frozen=True)
class Migrated:
    """A migration that landed: the snapshot taken first (its name), its admission, the migration's
    admission and its summary."""

    snapshot: str
    taken: Admitted
    admitted: Admitted
    summary: Summary
    not_current: tuple[NotCurrent, ...] = ()


def _changes(
    before: Mapping[str, Any], after: Mapping[str, Any], held: Mapping[str, str]
) -> tuple[tuple[Change, ...], tuple[Held, ...], tuple[str, ...]]:
    changed, kept, same = [], [], []
    for name in sorted(set(before) | set(after)):
        if name in held:
            kept.append(Held(name, before.get(name), held[name]))
        elif name not in after or name not in before or before[name] != after[name]:
            changed.append(Change(name, before.get(name), after.get(name)))
        else:
            same.append(name)
    return tuple(changed), tuple(kept), tuple(same)


def _declared(entry: Entry) -> set[str]:
    domain = entry.installed.pairing.domain
    return {c.id for c in domain.constraints} | {c.id for c in domain.completeness}


def _not_applying(now: Entry, revised: Entry, view) -> tuple[NotApplying, ...]:
    from byoo_surface.layer.operations import (
        waivers_landed,  # the one reading of the waivers landed
    )

    ledger = waivers_landed(now, view)
    if ledger is None:
        return ()
    rules = _declared(revised)
    return tuple(
        NotApplying(
            w.constraint,
            w.subject,
            w.by,
            w.at,
            f"`{revised.name}` declares no rule `{w.constraint}`; the waiver is kept as it was",
        )
        for w in ledger
        if w.constraint not in rules
    )


def _look(session: Session, revision: str):
    now = session.entry()
    settings = session.settings()
    revised = session.surface.registry.accepted(revision)
    where = f"`{MARK}{MIGRATE}` to {forms.shown(revision, forms.NAME_SHOWN)} on instance {forms.shown(session.instance, forms.NAME_SHOWN)}"
    if revision == settings[ENTRY] and dict(revised.installed.versions) == dict(settings[CURRENT]):
        raise stop(
            BAD_ARGUMENTS,
            f"instance {forms.shown(session.instance, forms.NAME_SHOWN)} already has {forms.shown(revision, forms.NAME_SHOWN)} at {dict(settings[CURRENT])}",
            where,
            "a revision at a pairing version the instance does not have",
        )
    view = session.view()
    version = view.version()
    state = view.copy()
    part = getattr(revised.installed, "migrations", None)
    carried = (
        Carried(TrialCopy(state.stage, dict(state.records)))
        if part is None
        else part(now.installed.read_as_declared(state))
    )
    candidate = carried.state
    changed, held, same = _changes(state.records, candidate.records, carried.held)
    judgement = revised.installed.judged(candidate)
    refusal: Refusal | SurfaceError | None = refuse_outside(MARK + MIGRATE, judgement)
    standing = present(judgement)
    if refusal is None and standing:
        refusal = SurfaceError(
            NOT_IN_STATE_SPACE,
            forms.bounded(
                "; ".join(
                    f"record {forms.shown(f.record, forms.NAME_SHOWN)}: {f.message or 'a hard finding'}"
                    for f in standing
                )
            ),
            where,
            "a model wholly in X under the revision: fix the data first, or migrate in steps",
            detail=tuple(
                dataclasses.replace(
                    f, record=forms.bounded(f.record), message=forms.bounded(f.message)
                )
                for f in standing
            ),
        )
    records = view.process_records()
    summary = Summary(
        revision=revision,
        entry_before=settings[ENTRY],
        entry_after=revision,
        versions_before=dict(settings[CURRENT]),
        versions_after=dict(revised.installed.versions),
        looked_at=version,
        digest_before=digest(state),
        digest_after=digest(candidate),
        changed=changed,
        held=held,
        unchanged=same,
        process_records=len(records),
        not_applying=_not_applying(now, revised, view),
        findings=judgement.after,
        refused_by=tuple(f for f in judgement.after if f.hard),
    )
    return Look(summary, refusal), candidate, revised, settings


@answers
def migrate_look(session: Session, revision: str) -> Look:
    """What migrating to the installed pairing `revision` would do; nothing is written."""
    return _look(session, revision)[0]


@answers
def migrate(
    session: Session, revision: str, justification: str, looked_at: str | None = None
) -> Migrated | Refused | SurfaceError:
    """Migrate the instance to the installed pairing `revision`: a snapshot first, then the whole revised
    state admitted, or the whole migration refused with nothing written."""
    given = {"revision": revision, "justification": justification, "looked_at": looked_at}
    look, candidate, revised, settings = _look(session, revision)
    m = look.summary
    where = f"`{MARK}{MIGRATE}` to {forms.shown(revision, forms.NAME_SHOWN)} on instance {forms.shown(session.instance, forms.NAME_SHOWN)}"
    if looked_at is not None and looked_at != m.looked_at:
        raise stop(
            VERSION_MOVED,
            f"the instance is at {m.looked_at[:12]}, not at {forms.bounded(looked_at[:12])} as looked at",
            where,
            "a new look, or the migration on the current version",
            detail={"looked at": forms.bounded(looked_at), "now": m.looked_at},
        )
    if not session.bound.may(MIGRATE, revised.installed.pairing.process):
        # Asked of the routine before the snapshot, so that a refused grant writes nothing.
        return admit(MIGRATE, candidate, {}, justification, session, revised, parameters=given)
    if isinstance(look.refusal, SurfaceError):
        return look.refusal
    if look.refusal is not None:
        return Refused(look.refusal)
    name = f"before-{operation_name(revision)[:60]}-{m.looked_at[:12]}"
    taken = take(
        session,
        session.entry(),
        name,
        f"taken before the migration to `{revision}`: {justification}",
        at_version=m.looked_at,
    )
    if not isinstance(taken, Admitted):
        return taken
    body = data(m)
    facts = {
        "revision": revision,
        "snapshot": name,
        "versions before": m.versions_before,
        "versions after": m.versions_after,
        "digest before": m.digest_before,
        "digest after": m.digest_after,
        "changed": body["changed"],
        "held": body["held"],
        "not applying": body["not_applying"],
        "process records kept": m.process_records,
        "summary sha256": hashlib.sha256(canonical(body).encode()).hexdigest(),
    }
    after = {ENTRY: revision, MADE_UNDER: dict(settings[MADE_UNDER]), CURRENT: m.versions_after}
    got = admit(
        MIGRATE,
        candidate,
        facts,
        justification,
        session,
        revised,
        expected_version=taken.version,
        intent=Intent(after),
        parameters=given,
    )
    if not isinstance(got, Admitted):
        return got
    return Migrated(name, taken, got, m)


REVISION = Parameter("revision", "text", True, "the name of the installed pairing to migrate to")

SPECS = (
    Spec(
        GENERIC + "migrate-look",
        "Look at a migration to an installed revision: the records it would change, hold or keep, the "
        "findings under the revision and what would refuse it. Nothing is written.",
        (REVISION,),
        "the summary, and the refusal it would meet if any",
        False,
        ("generic", "migrate-look"),
    ),
    Spec(
        GENERIC + "migrate",
        "Migrate this instance to an installed revision: a snapshot is taken first, then the whole revised "
        "state is admitted only if it is in X under the revision, or the migration is refused whole with its "
        "findings; recorded in the trajectory with its summary.",
        (
            REVISION,
            Parameter("justification", "text", True, "the words recorded with the migration"),
            Parameter(
                "looked_at",
                "text",
                False,
                "the version the look was at; the migration lands only there",
            ),
        ),
        "the snapshot, the admission and the summary, or the refusal",
        True,
        ("generic", "migrate"),
    ),
)
"""The generic operations of versioned pairings, the same for every pairing."""

CALLS: dict[str, Callable[[Session, Mapping[str, Any]], Any]] = {
    "migrate-look": lambda s, a: migrate_look(s, a["revision"]),
    "migrate": lambda s, a: migrate(s, a["revision"], a["justification"], a.get("looked_at")),
}
"""Each operation of `SPECS`, by its generic name, and the layer call it is."""
