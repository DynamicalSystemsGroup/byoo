"""The append-only store: one file per record (TS-5 decision L3), in a directory the caller names.

`<directory>/<id>.ttl` holds one record. A record is written once and never rewritten, so two clones that
append different records add different files and git merges them with no conflict and no setting; the same
record appended in both is one file of identical bytes, which git takes once. There is no call that edits or
removes a record. The directory is a parameter: the base knows no vault; `default_directory` gives the
conventional place under a scope's root.

Read order is `(at, id)`: the id derives from content, so the order is total and the same in every clone.
Nothing local (a file's time, which a clone resets) takes part in it.
"""

from __future__ import annotations

import errno
import os
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from pathlib import Path

from byoo.process import Attribution, Refusal, RefusalKind
from byoo.records.hooks import Actor, ActorSource, AppendHook, Clock, system_clock
from byoo.records.kinds import (
    ID_PATTERN,
    LISTED,
    UNUSABLE,
    AlteredRecord,
    Declaration,
    Record,
    Refused,
    StoreError,
    build,
    holds,
)
from byoo.records.reconcile import Names, heads_of
from byoo.records.serialize import from_turtle, to_turtle
from byoo.shown import bounded_text, joined, shown_name, shown_repr, sorted_names

SUFFIX = ".ttl"

SUBJECT_CARRIED_AWAY = "subject-carried-away"
"""`Refused.cause` of a status change under a name a `carries` renaming left (`detail` names the new name).
The refusal's kind is `RefusalKind.NOT_ADMISSIBLE` (PC-14): that name has no subject in the current state."""

FROM_NOT_HEAD = "from-not-head"
"""`Refused.cause` of a status change whose `from` is no current head's `to` (WP5d-F2): `RefusalKind.NOT_ADMISSIBLE`."""

FROM_MISSING = "from-missing"
"""`Refused.cause` of a status change with no `from` on a subject that already has a head (WP5d-F2): `NOT_ADMISSIBLE`."""


def default_directory(scope_root: Path | str) -> Path:
    """Where a scope's records live by default: `<scope root>/.byoo/records`."""
    return Path(scope_root) / ".byoo" / "records"


@dataclass(frozen=True)
class Problem:
    """Something wrong in a store, or between a store and an earlier copy of it."""

    kind: str  # altered, unreadable, foreign, removed, changed
    record_id: str
    detail: str = ""


class RecordStore:
    def __init__(
        self,
        directory: Path | str,
        declaration: Declaration | None = None,
        *,
        actor: ActorSource | None = None,
        clock: Clock | None = None,
        hooks: Sequence[AppendHook] = (),
    ):
        self.directory = Path(directory)
        self.declaration = declaration if declaration is not None else Declaration()
        self._actor = actor
        self._clock = clock if clock is not None else system_clock
        self._hooks = tuple(hooks)
        self._cache: dict[str, tuple[tuple[int, int], Record]] = {}

    # ---- append

    def append(self, kind: str, /, **fields) -> Record:
        """Make a record of `kind`, resolving `by`, `via` and `at` from the injected actor and clock when not
        given, and append it. Returns the record (the one already held, if it was). A name ending in an
        underscore stands for the name without it (`from_` is `from`)."""
        given = {k.removesuffix("_"): v for k, v in fields.items()}
        if given.get("at") is None:
            given["at"] = self._clock().replace(microsecond=0)
        record = build(self.declaration.registry, kind, given)
        return self.append_record(self._attributed(record))

    def append_record(self, record: Record) -> Record:
        """Append a record already made (checked as `append` checks, but with no actor or time resolved).

        The store is verified first, whatever the kind (WP5d-F2): one load of every record, which raises
        `StoreError` if a file is altered, unreadable or foreign, before anything is checked or written. The
        checks that read held records use that same load.
        """
        held = self.records()
        registry = self.declaration.registry
        record = build(registry, record.kind, record.fields)
        if self.declaration.attribution_of(record.kind) is Attribution.REQUIRED and not record.get(
            "by"
        ):
            raise self._actor_missing(record.kind)
        text = to_turtle(record, registry)
        path = self.directory / f"{record.id}{SUFFIX}"
        if holds(Path.exists, path):
            if path.read_text(encoding="utf-8") != text:
                raise StoreError(f"{path.name} exists with other bytes than the record to write")
            return record
        try:
            if from_turtle(text, registry) != record:
                raise StoreError("does not read back equal")
        except StoreError:
            raise Refused(
                "a value that does not survive the Turtle round trip",
                f"{shown_name(record.kind)} record",
                "values that read back equal to what was written",
            ) from None
        self._check_against_store(record, held)
        for hook in self._hooks:
            refusal = hook(record, self)
            if refusal is not None:
                if not isinstance(refusal, Refusal):
                    raise TypeError(
                        bounded_text(
                            f"an append hook returns a Refusal or None, not {shown_repr(refusal)}"
                        )
                    )
                raise Refused.of(refusal)
        self._write(path, text)
        return record

    def status_change(
        self,
        subject: str,
        to: str,
        *,
        from_: str | None = None,
        reason: str | None = None,
        note: str | None = None,
        role: str | None = None,
        by: str | None = None,
        at: str | None = None,
    ) -> Record:
        """Append a status change of `subject` that follows every head of its history (so it never forks).

        The history is read through the `carries` renamings (as `reconcile.heads_of` reads it): a change under
        the new name follows the old name's head. `from` is the status moved from and is never filled in: it is
        absent only for the subject's first record, and otherwise the caller names the `to` of one current head
        (any one, for a fork; the change follows every head). A name a `carries` renaming left is refused
        (`SUBJECT_CARRIED_AWAY`). A given `from` that is no head's `to` (`FROM_NOT_HEAD`), and no `from` on a
        subject that has a head (`FROM_MISSING`), are refused: `RefusalKind.NOT_ADMISSIBLE`, nothing written.
        """
        h = heads_of(self.records(), subject)
        return self.append(
            "StatusChange",
            subject=subject,
            to=to,
            from_=from_,
            after=[r.id for r in h],
            reason=reason,
            note=note,
            role=role,
            by=by,
            at=at,
        )

    def _attributed(self, record: Record) -> Record:
        """Add the actor (and where it came from) as the kind's declared attribution says (PC-23)."""
        mode = self.declaration.attribution_of(record.kind)
        fields = dict(record.fields)
        if mode is Attribution.NONE:
            fields.pop("by", None)
            fields.pop("via", None)
            return Record(record.kind, fields)
        if not str(fields.get("by", "")).strip():
            fields.pop("by", None)
            found = self._actor() if self._actor is not None else None
            if isinstance(found, str):
                found = Actor(found) if found.strip() else None
            if found is not None and found.name.strip():
                fields["by"] = found.name
                if found.via and "via" not in fields:
                    fields["via"] = found.via
            elif mode is Attribution.REQUIRED:
                raise self._actor_missing(record.kind)
        return Record(record.kind, fields)

    @staticmethod
    def _actor_missing(kind: str) -> Refused:
        return Refused(
            "no actor",
            f"{shown_name(kind)} record",
            "an actor (`by`) that resolves, as the pairing declares this kind attributed",
            RefusalKind.ACTOR_MISSING,
        )

    def _check_against_store(self, record: Record, records: tuple[Record, ...]) -> None:
        """What a record's references and the pairing's declarations need of what is already held (`records`)."""
        types = self.declaration.registry.field_types(record.kind)
        held = {r.id: r for r in records}
        for name, spec in types.items():
            if spec.refers is None or name not in record.fields:
                continue
            value = record[name]
            for ref in value if isinstance(value, tuple) else (value,):
                target = held.get(ref)
                if target is None or target.kind != spec.refers:
                    raise Refused(
                        f"{ref} is not a held {shown_name(spec.refers)} record",
                        f"{shown_name(record.kind)} field `{shown_name(name)}`",
                        f"the id of a {shown_name(spec.refers)} record held in this store",
                    )
        if record.kind == "StatusChange":
            self._check_status_change(record, records)

    def _check_status_change(self, record: Record, records: tuple[Record, ...]) -> None:
        subject, to = str(record["subject"]), str(record["to"])
        named = shown_name(subject)
        allowed = self.declaration.statuses(subject) if self.declaration.statuses else None
        if allowed is not None and to not in allowed:
            raise Refused(
                f"status {shown_repr(to)}",
                f"StatusChange field `to` of {named}",
                f"one of {joined(sorted_names(allowed), limit=LISTED)}",
            )
        names = Names(records)
        carried_to = names.resolve(subject)
        if carried_to != subject:
            raise Refused(
                f"a status change under {named}, a name the renaming to {shown_name(carried_to)} "
                "carried away",
                f"StatusChange field `subject` of {named}",
                f"the name that carries the history, {shown_name(carried_to)}",
                RefusalKind.NOT_ADMISSIBLE,
                cause=SUBJECT_CARRIED_AWAY,
                detail={"subject": subject, "carried_to": carried_to},
            )
        current = heads_of(records, subject, names)
        after = set(record.get("after", ()))
        by_id = {r.id: r for r in records}
        wrong = [
            i
            for i in after
            if i not in by_id
            or by_id[i].kind != "StatusChange"
            or names.resolve(str(by_id[i]["subject"])) != subject
        ]
        if wrong:
            raise Refused(
                f"`after` names {wrong[0]}, which is no status change of {named}",
                "StatusChange field `after`",
                f"ids of status changes of {named}",
            )
        missing = [h.id for h in current if h.id not in after]
        if missing:
            raise Refused(
                f"`after` does not list the head {missing[0]} of {named}",
                "StatusChange field `after`",
                "every current head of the subject's history (a fork stays until one change follows all heads)",
            )
        self._check_from(record, subject, current)

    @staticmethod
    def _check_from(record: Record, subject: str, current: tuple[Record, ...]) -> None:
        """`from` is absent only for a subject's first record; given, it is the `to` of one of the heads."""
        heads = sorted({str(h["to"]) for h in current})
        named = shown_name(subject)
        given = record.get("from")
        if given is None:
            if current:
                raise Refused(
                    f"a status change of {named} with no `from`, and the subject has a head",
                    f"StatusChange field `from` of {named}",
                    f"the `to` of a current head of {named}: one of {joined(heads, limit=LISTED)} "
                    "(`from` is absent only for the first record of a subject)",
                    RefusalKind.NOT_ADMISSIBLE,
                    cause=FROM_MISSING,
                    detail={"subject": subject, "heads": heads},
                )
        elif str(given) not in heads:
            raise Refused(
                f"`from` {shown_repr(given)}, which is the `to` of no current head of {named}",
                f"StatusChange field `from` of {named}",
                f"the `to` of a current head of {named}: "
                + (
                    joined(heads, limit=LISTED)
                    if heads
                    else "none, the subject has no head (a first record has no `from`)"
                ),
                RefusalKind.NOT_ADMISSIBLE,
                cause=FROM_NOT_HEAD,
                detail={"subject": subject, "from": str(given), "heads": heads},
            )

    # ---- read

    def records(self) -> tuple[Record, ...]:
        """Every record, in `(at, id)` order. Raises `StoreError` if a file is altered or unreadable."""
        found, problems = self._load()
        if problems:
            first = problems[0]
            raise StoreError(
                f"{len(problems)} problem(s) in {shown_name(str(self.directory))}; first: "
                f"{shown_name(first.kind)} {shown_name(first.record_id)} "
                f"{shown_name(first.detail)}".strip()
            )
        return tuple(sorted(found.values(), key=lambda r: (r["at"], r.id)))

    def get(self, record_id: str) -> Record | None:
        for r in self.records():
            if r.id == record_id:
                return r
        return None

    def __iter__(self) -> Iterator[Record]:
        return iter(self.records())

    def __len__(self) -> int:
        return len(self.records())

    def __contains__(self, record_id: object) -> bool:
        return any(r.id == record_id for r in self.records())

    def verify(self) -> tuple[Problem, ...]:
        """Every file that is not a readable record named by its own id, as data (nothing is raised)."""
        return self._load()[1]

    def check_since(self, earlier: RecordStore | Path | str) -> tuple[Problem, ...]:
        """Every record of an earlier copy of the store that is missing here (`removed`) or whose bytes differ (`changed`)."""
        root = earlier.directory if isinstance(earlier, RecordStore) else Path(earlier)
        out = []
        try:
            held = sorted(root.glob(f"*{SUFFIX}"))
        except UNUSABLE:  # a name that cannot be held holds no copy
            held = []
        for old in held:
            now = self.directory / old.name
            if not holds(Path.exists, now):
                out.append(Problem("removed", old.stem))
            elif now.read_bytes() != old.read_bytes():
                out.append(Problem("changed", old.stem))
        return tuple(out)

    # ---- files

    def _files(self) -> list[Path]:
        return (
            sorted(self.directory.glob(f"*{SUFFIX}")) if holds(Path.is_dir, self.directory) else []
        )

    def _load(self) -> tuple[dict[str, Record], tuple[Problem, ...]]:
        registry = self.declaration.registry
        found: dict[str, Record] = {}
        problems: list[Problem] = []
        seen = set()
        for path in self._files():
            seen.add(path.name)
            st = path.stat()
            key = (st.st_mtime_ns, st.st_size)
            cached = self._cache.get(path.name)
            if cached is not None and cached[0] == key:
                found[cached[1].id] = cached[1]
                continue
            if not ID_PATTERN.fullmatch(path.stem):
                problems.append(Problem("foreign", path.stem, "a file not named by a record id"))
                continue
            try:
                record = from_turtle(path.read_text(encoding="utf-8"), registry)
                if record.id != path.stem:
                    raise AlteredRecord(f"the file is named {path.stem} and holds {record.id}")
            except AlteredRecord as err:
                problems.append(Problem("altered", path.stem, str(err)))
            except (StoreError, UnicodeDecodeError) as err:
                problems.append(Problem("unreadable", path.stem, str(err)))
            else:
                self._cache[path.name] = (key, record)
                found[record.id] = record
        for gone in set(self._cache) - seen:
            del self._cache[gone]
        return found, tuple(problems)

    def _write(self, path: Path, text: str) -> None:
        try:
            self.directory.mkdir(parents=True, exist_ok=True)
            tmp = path.with_name(path.name + ".tmp")
            try:
                tmp.write_bytes(text.encode("utf-8"))
                os.replace(tmp, path)
            finally:
                tmp.unlink(missing_ok=True)
        except (ValueError, OSError) as err:
            if isinstance(err, OSError) and err.errno != errno.ENAMETOOLONG:
                raise  # not a name the file system cannot hold: permission, space, a file in the way
            raise StoreError(
                f"cannot make the store at {shown_name(str(self.directory))}: {shown_name(str(err))}"
            ) from None
