"""Changes made to the stored content outside the surface (F-12, R-17; MX-8, PH-18).

Every surface write moves the surface's own last-written ref with the version ref, in one transaction. So
when a view first reads, `examine` compares what the repository holds with what the surface last left:

- **the version ref moved** (it is not at the last-written version): commits were made, or the ref was moved
  or removed, outside the surface; the report names the commits and their claimed authors, and the record
  files of `records/` that were added, removed, changed or are no longer named by their record's id;
- **a snapshot tag moved, was removed or was added** (each snapshot the surface takes is also noted beside
  the state, under its own ref);
- **the local form's copy of the state files was edited** (when the store keeps one).

Any of these makes the read end with the surface's error `surface:outside-change`, carrying the report: the
change is reported as made outside the step, and no operation writes on top of it. It enters the trajectory
only through the layer's admission routine (MX-8), by one of two acts:

- `admit_outside` admits the outside X_D and stage as the instance's state, if they are in X (the routine's
  judgement refuses them otherwise, and nothing is written); X_P and the trajectory stay as the surface wrote
  them, and record files touched outside are named in the admission's facts, never taken in;
- `return_to_written` returns the state to the last version the surface wrote.

Either is one admission: one trajectory entry with the actor, role and justification, landed by the same
conditional write as any landing, on top of the outside commit, so the history keeps what was done outside.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any

from byoo.step import TrialCopy
from byoo_surface import forms
from byoo_surface.forms import bounded
from byoo_surface.layer.admission import Admitted, admit
from byoo_surface.layer.refusals import (
    BAD_ARGUMENTS,
    NOT_IN_STATE_SPACE,
    NOT_INSTALLED,
    Refused,
    SurfaceError,
    answers,
    stop,
)
from byoo_surface.layer.registry import Entry
from byoo_surface.layer.session import ENTRY, Session
from byoo_surface.layer.store import Intent, digest
from byoo_surface.stores.git import (
    CHECKOUT_REF,
    FORM,
    RECORDS,
    SNAPSHOT_REF,
    STAGE,
    TAKEN_REF,
    ZERO,
    GitStore,
    Pinned,
)

OUTSIDE_CHANGE = "surface:outside-change"
NOTHING_OUTSIDE = "surface:nothing-outside"

ADMIT_OUTSIDE = "admit-outside"
RETURN = "return"

FILES_SHOWN = 10
"""How many of the files, commits, tags or lines of a change made outside a refusal names; then how many more."""
PATH_SHOWN = 200
"""The most characters of a path, an author's name or a tag's name a refusal shows whole."""


@dataclass
class Accept(Intent):
    """The intent of an admission of an outside change: the last version the surface wrote (the write
    lands only if that is still so), and the moves of the surface's own snapshot notes that bring them in
    line with the tags as found."""

    written: str = ZERO
    ref_lines: tuple[str, ...] = field(default=())
    files: tuple[tuple[str, bytes], ...] | None = None
    """The state's files as found outside (under the form's folder), which the form keeps what it does not
    write of; None to keep what the last version the surface wrote holds."""


@dataclass(frozen=True)
class Change:
    """A change made outside the surface: the version found and the last version the surface wrote, one
    line per change, the commits made outside with their claimed authors, the record files touched, the
    snapshot tags out of line, and the paths of the local copy edited."""

    version: str
    written: str
    changes: tuple[str, ...]
    commits: tuple[tuple[str, str], ...] = ()
    records: tuple[tuple[str, str], ...] = ()
    tags: tuple[tuple[str, str, str | None, str | None], ...] = ()
    edited: tuple[str, ...] = ()

    def plain(self) -> dict[str, Any]:
        return {
            "version": self.version,
            "written": self.written,
            "changes": list(self.changes),
            "commits": [list(c) for c in self.commits],
            "records": [list(r) for r in self.records],
            "tags": [list(t) for t in self.tags],
            "edited": list(self.edited),
        }

    def brief(self) -> dict[str, Any]:
        """`plain`, as a refusal shows it: each path, author's name and tag's name an outsider chose as one
        bounded printable line (`PATH_SHOWN`), and the first `FILES_SHOWN` of each list, then how many more."""

        def few(items, show):
            out = [show(i) for i in items[:FILES_SHOWN]]
            if len(items) > FILES_SHOWN:
                out.append(f"and {len(items) - FILES_SHOWN} more")
            return out

        def line(text):
            return bounded(text, PATH_SHOWN) if isinstance(text, str) else text

        return {
            "version": line(self.version),
            "written": line(self.written),
            "changes": few(self.changes, lambda c: bounded(c, 2 * PATH_SHOWN)),
            "commits": few(self.commits, lambda c: [line(x) for x in c]),
            "records": few(self.records, lambda r: [line(x) for x in r]),
            "tags": few(self.tags, lambda t: [line(x) for x in t]),
            "edited": few(self.edited, line),
        }

    def ref_lines(self) -> tuple[str, ...]:
        """The moves of the surface's snapshot notes that bring them in line with the tags as found."""
        out = []
        for name, _, tag, taken in self.tags:
            if tag is None and taken is not None:
                out.append(f"delete {TAKEN_REF}{name} {taken}")
            elif tag is not None and taken is None:
                out.append(f"create {TAKEN_REF}{name} {tag}")
            elif tag is not None and taken is not None:
                out.append(f"update {TAKEN_REF}{name} {tag} {taken}")
        return tuple(out)


def _commits(store: GitStore, instance: str, pinned: Pinned) -> tuple[tuple[str, str], ...]:
    repo = store.repository(instance)
    span = [pinned.version] + ([f"^{pinned.written}"] if pinned.written != ZERO else [])
    out = repo.run("log", "--format=%H%x1f%an", *span, "--", check=False).stdout
    return tuple(tuple(line.split("\x1f", 1)) for line in out.splitlines() if "\x1f" in line)  # type: ignore[misc]


def _records(store: GitStore, instance: str, pinned: Pinned) -> tuple[tuple[str, str], ...]:
    now = store.tree(instance, pinned.version)
    before = store.tree(instance, pinned.written).blobs(RECORDS) if pinned.written != ZERO else {}
    after = now.blobs(RECORDS)
    out = [("removed", p) for p in sorted(set(before) - set(after))]
    out += [("changed", p) for p in sorted(set(before) & set(after)) if before[p] != after[p]]
    out += [("added", p) for p in sorted(set(after) - set(before))]
    out += [(kind, p) for kind, p in now.problems() if (kind, p) not in out]
    return tuple(out)


def _tags(pinned: Pinned) -> tuple[tuple[str, str, str | None, str | None], ...]:
    refs = pinned.refs
    names = {r[len(SNAPSHOT_REF) :] for r in refs if r.startswith(SNAPSHOT_REF)}
    names |= {r[len(TAKEN_REF) :] for r in refs if r.startswith(TAKEN_REF)}
    out = []
    for name in sorted(names):
        tag, taken = refs.get(SNAPSHOT_REF + name), refs.get(TAKEN_REF + name)
        if tag != taken:
            kind = "removed" if tag is None else "added" if taken is None else "moved"
            out.append((name, kind, tag, taken))
    return tuple(out)


def _edited(store: GitStore, instance: str, pinned: Pinned) -> tuple[str, ...]:
    """The paths of the local copy that differ from the version it was written from; brings an unedited
    copy up to the pinned version."""
    seen = pinned.refs.get(CHECKOUT_REF)
    if store.checkout is None or seen is None:
        if store.checkout is not None and pinned.version != ZERO:
            store._refresh_checkout(instance, pinned.version)
        return ()
    files = store.checkout_files(instance) or {}
    expected = store.tree(instance, seen).state_files()
    edited = sorted(p for p in set(files) | set(expected) if files.get(p) != expected.get(p))
    if not edited and seen != pinned.version and pinned.version != ZERO:
        store._refresh_checkout(instance, pinned.version)
    return tuple(edited)


def examine(store: GitStore, instance: str, pinned: Pinned) -> Change | None:
    """What was changed outside the surface since its last write, or None when nothing was."""
    changes: list[str] = []
    commits: tuple[tuple[str, str], ...] = ()
    records: tuple[tuple[str, str], ...] = ()
    if pinned.version != pinned.written:
        if pinned.version == ZERO:
            changes.append("the version ref was removed outside the surface")
        else:
            commits = _commits(store, instance, pinned)
            records = _records(store, instance, pinned)
            changes.append(
                f"the version ref is at {pinned.version[:12]}, not at {pinned.written[:12]}, the last "
                f"version the surface wrote ({len(commits)} commit(s) made outside the surface)"
            )
            changes += [
                f"record file {bounded(p, PATH_SHOWN)} {kind} outside the surface"
                for kind, p in records
            ]
    tags = _tags(pinned)
    changes += [
        f"snapshot tag {forms.shown(name, PATH_SHOWN)} {kind} outside the surface"
        for name, kind, *_ in tags
    ]
    edited = _edited(store, instance, pinned) if pinned.version == pinned.written else ()
    changes += [
        f"the local copy's file {bounded(p, PATH_SHOWN)} was edited outside the surface"
        for p in edited
    ]
    if not changes:
        return None
    return Change(pinned.version, pinned.written, tuple(changes), commits, records, tags, edited)


def reported(instance: str, found: Change) -> Exception:
    """The surface's error that reports `found` as made outside the step."""
    return stop(
        OUTSIDE_CHANGE,
        forms.bounded("; ".join(found.brief()["changes"])),
        f"instance {forms.shown(instance, forms.NAME_SHOWN)}",
        f"`{ADMIT_OUTSIDE}` (the outside state admitted through MX-8) or a return to the last version "
        "the surface wrote, before any further act",
        detail=found.brief(),
    )


# ---- the two acts that resolve it -------------------------------------------------------------------


def _found(session: Session) -> tuple[GitStore, Change]:
    store = session.surface.store
    where = f"instance {forms.shown(session.instance, forms.NAME_SHOWN)}"
    if not isinstance(store, GitStore):
        raise stop(BAD_ARGUMENTS, "a store with no outside", where, "an instance in a git store")
    pinned = store._pin(session.instance, Accept())
    found = examine(store, session.instance, pinned)
    if found is None:
        raise stop(
            NOTHING_OUTSIDE,
            "no change made outside the surface is found",
            where,
            "a change made outside the surface",
        )
    return store, found


def _outside_files(store: GitStore, instance: str, found: Change) -> tuple[str, dict[str, bytes]]:
    """The stage and the form's files of the state as found outside: the local copy's, if edited."""
    if found.edited:
        files = store.checkout_files(instance) or {}
    else:
        files = store.tree(instance, found.version).state_files()
    form = {p[len(FORM) + 1 :]: b for p, b in files.items() if p.startswith(FORM + "/")}
    return files.get(STAGE, b"").decode(), form


def _outside_state(
    store: GitStore, instance: str, found: Change
) -> tuple[TrialCopy, dict[str, bytes]]:
    stage, form = _outside_files(store, instance, found)
    settings = _settings(store, instance, found)
    try:
        records = store.read_form(store.form_for(settings), form)
    except ValueError as err:  # a file the form cannot read: refused, naming it
        raise stop(
            NOT_IN_STATE_SPACE,
            bounded(str(err)),
            f"the state of instance {forms.shown(instance, forms.NAME_SHOWN)} as changed outside the surface",
            "state files the instance's form reads",
        ) from None
    return TrialCopy(stage, records), form


def _settings(store: GitStore, instance: str, found: Change) -> Mapping[str, Any] | None:
    return None if found.written == ZERO else store.tree(instance, found.written).settings()


def _entry(session: Session, store: GitStore, found: Change) -> Entry:
    """The installed pairing the instance runs under, as the surface last wrote it (the version ref's own
    settings may be the outside change's, or gone)."""
    settings = _settings(store, session.instance, found)
    if settings is None:
        return session.entry()
    entry = session.surface.registry.lookup(settings[ENTRY])
    if not entry.accepted:
        raise stop(
            NOT_INSTALLED,
            f"instance {forms.shown(session.instance, forms.NAME_SHOWN)} runs under {forms.shown(settings[ENTRY], forms.NAME_SHOWN)}, which is no longer offered",
            f"instance {forms.shown(session.instance, forms.NAME_SHOWN)}",
            "the installed pairing the instance was started from",
        )
    return entry


@answers
def admit_outside(session: Session, justification: str) -> Admitted | Refused | SurfaceError:
    """Admit the state as changed outside the surface, if it is in X (MX-8), with the actor, role and
    justification of the identity that admits it; X_P and the trajectory stay as the surface wrote them."""
    store, found = _found(session)
    entry = _entry(session, store, found)
    candidate, files = _outside_state(store, session.instance, found)
    facts = {"outside": found.plain(), "digest": digest(candidate)}
    intent = Accept(
        _settings(store, session.instance, found),
        found.written,
        found.ref_lines(),
        tuple(sorted(files.items())),
    )
    return admit(
        ADMIT_OUTSIDE,
        candidate,
        facts,
        justification,
        session,
        entry,
        expected_version=found.version,
        intent=intent,
        parameters={"justification": justification},
    )


@answers
def return_to_written(session: Session, justification: str) -> Admitted | Refused | SurfaceError:
    """Return the state to the last version the surface wrote, past a change made outside it."""
    store, found = _found(session)
    entry = _entry(session, store, found)
    if found.written == ZERO:
        raise stop(
            NOTHING_OUTSIDE,
            "the surface has written no version of this instance",
            f"instance {forms.shown(session.instance, forms.NAME_SHOWN)}",
            "a version the surface wrote",
        )
    candidate = store.tree(session.instance, found.written).copy()
    facts = {"to": found.written, "outside": found.plain(), "digest": digest(candidate)}
    intent = Accept(_settings(store, session.instance, found), found.written, found.ref_lines())
    return admit(
        RETURN,
        candidate,
        facts,
        justification,
        session,
        entry,
        expected_version=found.version,
        intent=intent,
        parameters={"justification": justification},
    )


__all__ = [
    "ADMIT_OUTSIDE",
    "NOTHING_OUTSIDE",
    "OUTSIDE_CHANGE",
    "Accept",
    "Change",
    "admit_outside",
    "examine",
    "reported",
    "return_to_written",
]
