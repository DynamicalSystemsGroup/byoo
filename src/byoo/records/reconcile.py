"""Reconciliation: where a vault's pages and its records disagree (R-7), as data.

A vault is two things, the pages (X_D, which carry a `status` line a hand can edit) and the records (X_P, the
append-only history of who changed what). The two can part: a hand edit moves a page's status with no record
behind it, a page file is renamed with nothing said, two clones change one status and leave two heads. This
module compares them and reports three kinds of finding, each naming the page or the records, what was found,
what is required, and the fix options as data (never applied here: the command and the pairing apply a fix):

- `unrecorded-status` (a): a page `status` that matches no record. The page's status is not the `to` of the
  head status change of its name; for a page with no status change, it is not the initial status the pairing
  declares (PC-5). A page whose status equals its head's `to` is not reported.
- `orphan-record` (b): status changes of a name that is no page of the vault, after renamings are resolved.
- `fork` (c): two or more heads in the history of one name, reported even when the page agrees with one head.

Renamings. A `Renaming` record that `carries` makes records of the old name read as the new name's, and a chain
(`a` to `b` to `c`) is followed: renamings are applied in `(at, id)` order to a table of names, so a rename back
and forth terminates. A `Renaming` that `retires` leaves the old name's records as its own history (not an
orphan) and the surviving name reads only its own. Records are never rewritten. A status change made under
the new name must list the old head in `after` (see `heads_of`), or it forks.

The one-load rule. `check` loads ALL the records ONCE per run (one call to `store.records()`), builds no index
and keeps nothing between runs; every finding is computed from that one tuple. A vault with no store (no
store, or a directory that does not exist) reports nothing and writes nothing, not even the directory. The pure
form, `reconcile_records`, takes records and pages as data, so it runs on any source and in any order: a result
is a function of the sets of records and of pages, sorted by `(subject, kind)`.

This module reads no page and imports nothing of a pairing: the pages come through a `PagePort` (or as a plain
mapping of page name to status), and the initial status is the pairing's to declare.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any, Protocol

from byoo.bounded import bound_fields
from byoo.records.history import Fork
from byoo.records.kinds import LISTED, RETIRES, Record, holds
from byoo.shown import bounded_text, shown_list, shown_name

if TYPE_CHECKING:
    from byoo.records.store import RecordStore

UNRECORDED_STATUS = "unrecorded-status"
ORPHAN_RECORD = "orphan-record"
FORK = "fork"

RECORD_STATUS = "record-status"
RESTORE_PAGE_STATUS = "restore-page-status"
APPEND_RENAMING = "append-renaming"
RESTORE_PAGE = "restore-page"
APPEND_STATUS_CHANGE_AFTER_HEADS = "append-status-change-after-heads"


class PagePort(Protocol):
    """How the base reads a vault's pages: each page's name and its `status` (None when it has none)."""

    def pages(self) -> Mapping[str, str | None]: ...


Pages = PagePort | Mapping[str, str | None]
Initial = str | Callable[[str], str | None] | None
"""The initial status the pairing declares (PC-5): one status, a function of the page's name, or None."""


@dataclass(frozen=True)
class Fix:
    """One way to clear a finding, as data: what to do (`action`), to which name, and to which status."""

    action: str
    subject: str
    to: str | None = None

    def as_data(self) -> dict[str, Any]:
        return {"action": self.action, "subject": self.subject, "to": self.to}


@dataclass(frozen=True)
class Finding:
    """One disagreement: its `kind`, the page or name (`subject`), the `records` involved (their ids, sorted),
    what was `found`, `where`, what is `required`, and the fix options."""

    kind: str
    subject: str
    records: tuple[str, ...]
    found: str
    where: str
    required: str
    fix: tuple[Fix, ...]

    def __post_init__(self) -> None:
        # the three texts are at most the bound of a text, on one printable line, whoever builds the finding
        bound_fields(self, "found", "where", "required")

    @property
    def message(self) -> str:
        return bounded_text(
            f"{self.kind}: {shown_name(self.subject)}: found: {self.found}; where: {self.where}; "
            f"required: {self.required}"
        )

    def as_data(self) -> dict[str, Any]:
        return {
            "kind": self.kind,
            "subject": self.subject,
            "records": list(self.records),
            "found": self.found,
            "where": self.where,
            "required": self.required,
            "fix": [f.as_data() for f in self.fix],
        }


# ---------------------------------------------------------------- renamings


def _ordered(records: Iterable[Record]) -> list[Record]:
    return sorted(records, key=lambda r: (r["at"], r.id))


class Names:
    """Names through the chain of `Renaming` records, applied in `(at, id)` order.

    `carries`: every name that read as the old name now reads as the new. `retires`: the old name keeps its
    own records and the new name reads only its own.
    """

    def __init__(self, records: Iterable[Record]):
        self._alias: dict[str, str] = {}
        self._retired: set[str] = set()
        for r in _ordered(x for x in records if x.kind == "Renaming"):
            old, new = str(r["from"]), str(r["to"])
            if r["how"] == RETIRES:
                self._retired.add(old)
                continue
            for name in [n for n, a in self._alias.items() if a == old] + [old]:
                self._alias[name] = new
            self._alias[new] = new
            self._retired.discard(new)

    def resolve(self, name: str) -> str:
        if not issubclass(type(name), str):  # no text is no name of a history: it is not hashed
            return name
        name = str.__getitem__(name, slice(None))
        return self._alias.get(name, name)

    def is_retired(self, name: str) -> bool:
        """True for a name a `retires` renaming left as history (and that no later renaming carries to)."""
        if not issubclass(type(name), str):
            return False
        name = str.__getitem__(name, slice(None))
        return name in self._retired and self.resolve(name) == name


def _histories(records: Iterable[Record], names: Names) -> dict[str, tuple[Record, ...]]:
    """The status changes of each resolved name, oldest first."""
    groups: dict[str, list[Record]] = {}
    for r in _ordered(x for x in records if x.kind == "StatusChange"):
        groups.setdefault(names.resolve(str(r["subject"])), []).append(r)
    return {name: tuple(rs) for name, rs in groups.items()}


def _heads(history: tuple[Record, ...]) -> tuple[Record, ...]:
    followed = {i for r in history for i in r.get("after", ())}
    return tuple(r for r in history if r.id not in followed)


def heads_of(
    records: Iterable[Record], name: str, names: Names | None = None
) -> tuple[Record, ...]:
    """The head status changes of `name` with renamings resolved (what `after` of a new change must list)."""
    recs = tuple(records)
    resolver = names if names is not None else Names(recs)
    if not issubclass(type(name), str):  # no text is the name of no history: it is not hashed
        return ()
    return _heads(_histories(recs, resolver).get(resolver.resolve(name), ()))


# ---------------------------------------------------------------- findings


def fork_finding(subject: str, heads: Iterable[Record]) -> Finding:
    """The finding for two or more heads in the history of `subject`."""
    hs = sorted(heads, key=lambda r: r.id)
    tos = sorted({str(r["to"]) for r in hs})
    return Finding(
        FORK,
        subject,
        tuple(r.id for r in hs),
        f"{len(hs)} heads, to {shown_list(tos, limit=LISTED)}",
        f"history of {shown_name(subject)}",
        "one head",
        (Fix(APPEND_STATUS_CHANGE_AFTER_HEADS, subject),),
    )


def _initial_of(initial: Initial, name: str) -> str | None:
    return initial(name) if callable(initial) else initial


def _pages_of(pages: Pages) -> Mapping[str, str | None]:
    return pages.pages() if hasattr(pages, "pages") else pages  # type: ignore[union-attr,return-value]


def reconcile_records(
    records: Iterable[Record], pages: Pages, initial: Initial = None
) -> tuple[Finding, ...]:
    """The findings for these records and these pages, sorted by `(subject, kind)`. Pure: reads nothing else."""
    recs = tuple(records)
    page_status = dict(_pages_of(pages))
    names = Names(recs)
    histories = _histories(recs, names)
    out: list[Finding] = []
    for name, history in histories.items():
        heads = _heads(history)
        if len(heads) > 1:
            out.append(fork_finding(name, heads))
        if name not in page_status and not names.is_retired(name):
            out.append(
                Finding(
                    ORPHAN_RECORD,
                    name,
                    tuple(sorted(r.id for r in history)),
                    f"status changes of {shown_name(name)}, which is no page of the vault",
                    f"records of {shown_name(name)}",
                    f"a page named {shown_name(name)}, or a Renaming of {shown_name(name)} to the "
                    "page's name",
                    (Fix(APPEND_RENAMING, name), Fix(RESTORE_PAGE, name)),
                )
            )
    for name, status in page_status.items():
        if status is None:
            continue
        heads = _heads(histories.get(name, ()))
        if len(heads) > 1:
            continue  # reported as a fork
        if heads:
            required, ids = str(heads[0]["to"]), (heads[0].id,)
            if status == required:
                continue
            said = f"the `to` of the head status change, {shown_name(required)}"
        else:
            required, ids = _initial_of(initial, name), ()
            if required is None or status == required:
                continue
            said = f"{shown_name(required)}, the initial status (no status change is held)"
        out.append(
            Finding(
                UNRECORDED_STATUS,
                name,
                ids,
                f"page status {shown_name(status)}, which matches no record",
                f"page {shown_name(name)}, field `status`",
                f"{said}, or a status change to {shown_name(status)}",
                (Fix(RECORD_STATUS, name, status), Fix(RESTORE_PAGE_STATUS, name, required)),
            )
        )
    return tuple(sorted(out, key=lambda f: (f.subject, f.kind)))


def check(store: RecordStore | None, pages: Pages, initial: Initial = None) -> tuple[Finding, ...]:
    """The reconciliation of a vault with its store, loading all records once (the one-load rule).

    No store, or a store whose directory does not exist, gives `()` and creates nothing. A store with a
    file that is altered or unreadable raises `StoreError`: that is the store's integrity (`verify`), not a
    finding of this module.
    """
    if store is None or not holds(Path.is_dir, store.directory):
        return ()
    return reconcile_records(store.records(), pages, initial)


__all__ = [
    "APPEND_RENAMING",
    "APPEND_STATUS_CHANGE_AFTER_HEADS",
    "FORK",
    "ORPHAN_RECORD",
    "RECORD_STATUS",
    "RESTORE_PAGE",
    "RESTORE_PAGE_STATUS",
    "UNRECORDED_STATUS",
    "Finding",
    "Fix",
    "Fork",
    "Names",
    "PagePort",
    "check",
    "fork_finding",
    "heads_of",
    "reconcile_records",
]
