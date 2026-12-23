"""Snapshot and return (F-8, R-13): generic surface operations, the same for every pairing.

Both are acts no process declares, so both are admissions: each goes through the layer's one routine,
`admission.admit` (MX-8), and is recorded in the trajectory as `@snapshot` or `@return` with its actor, role,
time and justification. Who may make them is the operator's grant (by default a snapshot by any bound
identity, a return by an identity bound in a person role).

- **Snapshot.** The current state is admitted unchanged, as it is: a state that was really reached may hold
  hard findings that stand (the step refuses only those a landing introduces), and a snapshot is never refused
  for them; the routine is told to tolerate every finding the state has. The admission's facts keep what the
  snapshot holds: its name, the version it was taken at, the digest, the stage and X_D, the pairing version
  (the entry and its versions) and the findings the state had when it was taken, hard ones included. Those
  facts are a process record, so X_P's append-only rule keeps a snapshot from being moved or edited, and every
  store holds it the same way. Each snapshot therefore copies the whole of X_D into X_P: a large instance pays
  that size per snapshot. A store that can also mark the version (a tag) reads the snapshot's name from the
  view's intent (`Tagged`).
- **Read.** `snapshots` lists them in the order taken; `snapshot_read` reads one by name.
- **Return.** The candidate is the snapshot's state: its X_D and stage, and its pairing version, which must
  still be installed at the same versions. Every X_P record and trajectory entry is kept, and the return adds
  its own entry and records (a return compares on state, never on trajectory). It is admitted when the state
  has no hard finding beyond those the snapshot recorded when it was taken, findings being named as the base
  names them (DC-16: kind, rule id and record): the routine tolerates the recorded ones, and any other hard
  finding is refused by the base's own `not-in-state-space` refusal, its findings passed through unchanged.

A snapshot or a return whose state was read at one version lands only at that version: the routine is given
it as the version looked at. When the caller named no version, a move under the act re-reads and runs it
again, at most three times, then `surface:busy`; when the caller named one, a move is `surface:version-moved`.
"""

from __future__ import annotations

import copy as _copy
import json
import re
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from typing import Any

from byoo.step import Finding, TrialCopy
from byoo_surface import forms
from byoo_surface.layer.admission import ADMISSION, JUSTIFICATION, MARK, RETRIES, Admitted, admit
from byoo_surface.layer.catalogue import GENERIC, Parameter, Spec
from byoo_surface.layer.refusals import (
    BAD_ARGUMENTS,
    BUSY,
    NOT_INSTALLED,
    SNAPSHOT_EXISTS,
    VERSION_MOVED,
    Refused,
    Stop,
    answers,
    stop,
)
from byoo_surface.layer.registry import Entry
from byoo_surface.layer.session import CURRENT, ENTRY, MADE_UNDER, Session
from byoo_surface.layer.store import Intent, View, digest

SNAPSHOT = "snapshot"
RETURN = "return"

NO_SNAPSHOT = "surface:unknown-snapshot"

NAME_RULE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,99}")
"""A snapshot's name: a letter or digit, then letters, digits, `.`, `_` or `-`, at most 100 in all, so that
any store can use it as the name of a mark (a git tag among them)."""


@dataclass
class Tagged(Intent):
    """The intent of a snapshot's admission: beside any settings, the name of the snapshot, for a store that
    marks the version it writes (a tag, created with the write and never moved)."""

    tag: str | None = field(default=None)


@dataclass(frozen=True)
class Kept:
    """A snapshot as kept: its name, the version it was taken at and the digest of that state, the stage and
    X_D, the pairing version, the findings of the state when taken, and who took it, in which role, when and
    why."""

    name: str
    version: str
    digest: str
    stage: str
    records: Mapping[str, Any]
    entry: str
    versions: Mapping[str, str]
    findings: tuple[Finding, ...]
    actor: str | None
    role: str | None
    at: str
    justification: Any

    def copy(self) -> TrialCopy:
        """The snapshot's state, as a fresh copy."""
        return TrialCopy(self.stage, _copy.deepcopy(dict(self.records)))


def _finding(held: Mapping[str, Any]) -> Finding:
    return Finding(**held)


def kept(view: View) -> tuple[Kept, ...]:
    """The snapshots of the instance `view` reads, in the order taken."""
    action = MARK + SNAPSHOT
    out: list[Kept] = []
    said: Any = None
    for r in view.process_records():
        if r.action != action:
            continue
        if r.name == JUSTIFICATION:
            said = r.content
            continue
        if r.name != ADMISSION:
            continue
        facts = json.loads(r.content)
        out.append(
            Kept(
                name=facts["name"],
                version=facts["version"],
                digest=facts["digest"],
                stage=facts["stage"],
                records=facts["records"],
                entry=facts[ENTRY],
                versions=facts["versions"],
                findings=tuple(_finding(f) for f in facts["findings"]),
                actor=r.actor,
                role=r.role,
                at=r.at,
                justification=said,
            )
        )
        said = None
    return tuple(out)


def _named(session: Session, view: View, name: str) -> Kept:
    for k in kept(view):
        if k.name == name:
            return k
    raise stop(
        NO_SNAPSHOT,
        f"no snapshot called {forms.shown(name, forms.NAME_SHOWN)}",
        f"instance {forms.shown(session.instance, forms.NAME_SHOWN)}",
        "the name of a snapshot of this instance: "
        + forms.bounded(", ".join(k.name for k in kept(view)) or "none taken"),
    )


def _moved(stopped: Stop) -> bool:
    return stopped.error.kind == VERSION_MOVED


def take(
    session: Session,
    entry: Entry,
    name: str,
    justification: str,
    at_version: str | None = None,
) -> Admitted | Refused:
    """Take the snapshot `name` of the state (at `at_version` when given), through the admission routine."""
    where = f"`{MARK}{SNAPSHOT}` {forms.shown(name, forms.NAME_SHOWN)} on instance {forms.shown(session.instance, forms.NAME_SHOWN)}"
    if not isinstance(name, str) or not NAME_RULE.fullmatch(name):
        raise stop(
            BAD_ARGUMENTS,
            f"snapshot name {forms.shown(name, forms.NAME_SHOWN)}",
            where,
            "a name of a letter or digit, then letters, digits, `.`, `_` or `-`, at most 100 in all",
        )
    for _ in range(RETRIES):
        view = session.view()
        version = view.version()
        if at_version is not None and version != at_version:
            raise stop(
                VERSION_MOVED,
                f"the instance is at {version[:12]}, not at {forms.bounded(at_version[:12])} as looked at",
                where,
                "a new look, or the act on the current version",
                detail={"looked at": forms.bounded(at_version), "now": version},
            )
        if any(k.name == name for k in kept(view)):
            raise stop(
                SNAPSHOT_EXISTS,
                f"a snapshot called {forms.shown(name, forms.NAME_SHOWN)} exists",
                where,
                "a name no snapshot of this instance has: a snapshot is never moved",
            )
        candidate = view.copy()
        settings = session.settings()
        found = entry.installed.judge(TrialCopy(stage="", records={}), candidate).after
        facts = {
            "name": name,
            "version": version,
            "digest": digest(candidate),
            "stage": candidate.stage,
            "records": candidate.records,
            ENTRY: settings[ENTRY],
            "versions": dict(settings[CURRENT]),
            "findings": found,
        }
        try:
            return admit(
                SNAPSHOT,
                candidate,
                facts,
                justification,
                session,
                entry,
                expected_version=version,
                intent=Tagged(tag=name),
                parameters={"name": name, "justification": justification},
                tolerate=found,
            )
        except Stop as stopped:
            if at_version is None and _moved(stopped):
                continue
            raise
    raise stop(BUSY, f"the instance moved under the act {RETRIES} times", where, "the act again")


@answers
def snapshot(session: Session, name: str, justification: str) -> Admitted | Refused:
    """Keep a snapshot of the current state under `name`."""
    return take(session, session.entry(), name, justification)


@answers
def snapshots(session: Session) -> tuple[Kept, ...]:
    """The snapshots of the instance, in the order taken."""
    session.settings()
    return kept(session.view())


@answers
def snapshot_read(session: Session, name: str) -> Kept:
    """The snapshot called `name`: the version it holds, its digest, state, pairing version and findings."""
    session.settings()
    return _named(session, session.view(), name)


def _pairing_of(session: Session, k: Kept) -> Entry:
    where = f"`{MARK}{RETURN}` to snapshot {forms.shown(k.name, forms.NAME_SHOWN)} on instance {forms.shown(session.instance, forms.NAME_SHOWN)}"
    required = f"{forms.shown(k.entry, forms.NAME_SHOWN)} installed and offered at the versions the snapshot holds"
    entry = session.surface.registry.lookup(k.entry)
    if not entry.accepted:
        raise stop(
            NOT_INSTALLED,
            f"{forms.shown(k.entry, forms.NAME_SHOWN)} is no longer offered",
            where,
            required,
        )
    if dict(entry.installed.versions) != dict(k.versions):
        raise stop(
            NOT_INSTALLED,
            f"{forms.shown(k.entry, forms.NAME_SHOWN)} is installed at {dict(entry.installed.versions)}, "
            f"and the snapshot holds {dict(k.versions)}",
            where,
            required,
            detail={"installed": dict(entry.installed.versions), "held": dict(k.versions)},
        )
    return entry


@answers
def return_to(
    session: Session, name: str, justification: str, looked_at: str | None = None
) -> Admitted | Refused:
    """Return the instance to the state of the snapshot `name`, keeping every record and trajectory entry."""
    where = f"`{MARK}{RETURN}` to snapshot {forms.shown(name, forms.NAME_SHOWN)} on instance {forms.shown(session.instance, forms.NAME_SHOWN)}"
    for _ in range(RETRIES):
        view = session.view()
        version = view.version()
        k = _named(session, view, name)
        entry = _pairing_of(session, k)
        candidate = k.copy()
        settings = session.settings()
        current = view.copy()
        facts = {
            "snapshot": k.name,
            "holds": k.version,
            "digest before": digest(current),
            "digest after": digest(candidate),
            "pairing version before": {ENTRY: settings[ENTRY], "versions": settings[CURRENT]},
            "pairing version after": {ENTRY: k.entry, "versions": k.versions},
        }
        after = {ENTRY: k.entry, MADE_UNDER: dict(settings[MADE_UNDER]), CURRENT: dict(k.versions)}
        try:
            return admit(
                RETURN,
                candidate,
                facts,
                justification,
                session,
                entry,
                expected_version=looked_at if looked_at is not None else version,
                intent=Intent(after),
                parameters={"name": name, "justification": justification, "looked_at": looked_at},
                tolerate=k.findings,
            )
        except Stop as stopped:
            if looked_at is None and _moved(stopped):
                continue
            raise
    raise stop(BUSY, f"the instance moved under the act {RETRIES} times", where, "the act again")


def _p(name: str, kind: str, required: bool, description: str) -> Parameter:
    return Parameter(name, kind, required, description)


NAME = _p("name", "text", True, "the name of a snapshot")
WORDS = _p("justification", "text", True, "the words recorded with the act")
LOOKED_AT = _p(
    "looked_at", "text", False, "the version the caller looked at; the act lands only there"
)

SPECS = (
    Spec(
        GENERIC + "snapshot",
        "Keep a snapshot of the current state under a name: the state is unchanged, and the snapshot, with "
        "its version, digest, pairing version and findings, is recorded in the trajectory.",
        (NAME, WORDS),
        "the admission, or the refusal",
        True,
        ("generic", "snapshot"),
    ),
    Spec(
        GENERIC + "snapshots",
        "The snapshots of this instance, in the order taken.",
        (),
        "each snapshot's name, version, digest, state, pairing version and findings",
        False,
        ("generic", "snapshots"),
    ),
    Spec(
        GENERIC + "snapshot-read",
        "One snapshot: the version it holds, its digest, state, pairing version and findings.",
        (NAME,),
        "the snapshot",
        False,
        ("generic", "snapshot-read"),
    ),
    Spec(
        GENERIC + "return",
        "Return to a snapshot's state and pairing version, keeping every record and trajectory entry: "
        "admitted when the state has no hard finding beyond those the snapshot recorded, and recorded in "
        "the trajectory.",
        (NAME, WORDS, LOOKED_AT),
        "the admission, or the refusal",
        True,
        ("generic", "return"),
    ),
)
"""The generic operations of snapshot and return, the same for every pairing."""

CALLS: dict[str, Callable[[Session, Mapping[str, Any]], Any]] = {
    "snapshot": lambda s, a: snapshot(s, a["name"], a["justification"]),
    "snapshots": lambda s, a: snapshots(s),
    "snapshot-read": lambda s, a: snapshot_read(s, a["name"]),
    "return": lambda s, a: return_to(s, a["name"], a["justification"], a.get("looked_at")),
}
"""Each operation of `SPECS`, by its generic name, and the layer call it is."""

__all__ = [
    "CALLS",
    "NO_SNAPSHOT",
    "SNAPSHOT_EXISTS",
    "SPECS",
    "Kept",
    "Tagged",
    "kept",
    "return_to",
    "snapshot",
    "snapshot_read",
    "snapshots",
    "take",
]
