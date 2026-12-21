"""SCAT's side of the process records: where a vault's store is, who acts, which statuses a page may hold, how a
record names a page, and how a vault is adopted.

The base (`byoo.records`) holds the mechanism and no vault: a store of one Turtle file per record under a
directory, kinds, an append check, reconciliation. This module is the pairing's adapter. It knows SCAT
and gives the base what is SCAT's to give; nothing here is in the base, and the base imports nothing from here.

- **Location.** `<vault root>/.byoo/records/`, one store per vault root (one `scat.toml`; the three sub-vaults of
  `node-pages` have three). A dot directory, which the vault reader skips (`vault.py`), so `read_vault` gives the
  same answer with or without it. A vault with no such directory has no store and every function here leaves it
  as it is: nothing is read, written or created.
- **Status set and initial status.** Read from the process instance's declaration (`process.status.STATUS_SCHEME`):
  a `to` outside the set is refused by the store, and a page with no record is at the initial status.
- **Names.** A record's subject is the page's name (the file name without `.md`); the export's node of a page is
  joined to it by `node_name`. A page of a type the export writes no node for (a contributor page) is not joined;
  see `docs/records-store.md` for the decision.
- **The actor** is the first of the sources the command reads (`byoo.records.command`): the environment variable
  `BYOO_ACTOR`, the git configuration of the vault's folder, the operating-system user. `use(actor=, clock=, env=)`
  injects them for a test. The time is `BYOO_NOW` or the machine clock.
- **The write path.** `status_changed`, `renamed` and `merged` are called by `set_status`, `rename` and `merge`
  after the page is written. They append one record and return a refusal, never an exception, when the append
  fails: the operation then reports it and the page and the store disagree in a way `reconcile` names.
- **Adoption.** `adopt` makes the store and records, for each page not at the initial status, one baseline status
  change (no `from`, reason `adopted`); it rewrites no page and is idempotent.

A person runs adoption as `python -m scat_tools.records init --vault <vault>` (`main` below); there is no `scat`
subcommand for records: the base's command is the one command, and SCAT's write path calls the API.
"""

from __future__ import annotations

import argparse
import contextlib
import os
import re
import sys
from collections.abc import Callable, Iterator, Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import IO, Any

from byoo.process import Attribution
from byoo.records import (
    CARRIES,
    RETIRES,
    Actor,
    Declaration,
    Finding,
    Fix,
    Names,
    Record,
    RecordStore,
    Refused,
    StoreError,
    append_kind,
    check,
    check_store,
    default_directory,
    heads_of,
    init_store,
)
from byoo.records import command as _command
from byoo.records import has_store as _has_store

from scat_tools.ops.result import Refusal
from scat_tools.process.status import NO_STATUS_TYPES, STATUS_SCHEME
from scat_tools.vault import read_vault

ADOPTED = "adopted"
"""The reason of a baseline status change."""

CONFLICT_MARKERS = "conflict-markers"
RESOLVE_CONFLICT = "resolve-conflict"
"""The finding (and its fix) for a page whose frontmatter holds git conflict markers."""

_NODE_NAME = re.compile(r"^urn:scat:.*?:(?P<kind>[a-z]+)/(?P<name>[^/]+)$")
_MARKER_OPEN = re.compile(r"^<{7}(?: |$)")
_MARKER_MID = re.compile(r"^={7}$")
_MARKER_CLOSE = re.compile(r"^>{7}(?: |$)")


# ------------------------------------------------------------------------------------ what SCAT declares


def initial_status() -> str:
    """The status a page holds when it has no record: the process instance's initial status (PC-5)."""
    return STATUS_SCHEME.initial


def status_set() -> tuple[str, ...]:
    """The statuses of a page, from the process instance (PC-4), least first."""
    return STATUS_SCHEME.values


def declaration() -> Declaration:
    """What SCAT declares to the store: a `to` must be in the status set, and a status change and a renaming
    are attributed (the history says who changed what)."""
    values = status_set()
    return Declaration(
        attribution={
            "StatusChange": Attribution.REQUIRED,
            "Renaming": Attribution.REQUIRED,
        },
        default_attribution=Attribution.OPTIONAL,
        statuses=lambda _subject: values,
    )


def store_path(root: str | Path) -> Path:
    """Where the vault's store is (it need not exist): `<root>/.byoo/records`."""
    return default_directory(root)


def has_store(root: str | Path) -> bool:
    """Whether the vault has opted in to records. Looks at one directory and nothing else."""
    return _has_store(root)


# ------------------------------------------------------------------------------------ actor and time


@dataclass
class _Injected:
    actor: Any = None
    clock: Callable[[], datetime] | None = None
    env: Mapping[str, str] | None = None


_injected = _Injected()


@contextlib.contextmanager
def use(
    *,
    actor: Any = None,
    clock: Callable[[], datetime] | None = None,
    env: Mapping[str, str] | None = None,
) -> Iterator[None]:
    """Inject the actor (a name, an `Actor` or a callable giving either), the clock and the environment the
    write path reads, for the length of the block. For tests and for a wrapper that holds its own sources."""
    global _injected
    before = _injected
    _injected = _Injected(actor, clock, env)
    try:
        yield
    finally:
        _injected = before


def _environment() -> Mapping[str, str]:
    return _injected.env if _injected.env is not None else os.environ


def actor_source(
    root: str | Path, given: Any = None, env: Mapping[str, str] | None = None
) -> Callable[[], Actor | None]:
    """A source of the actor for a record made in this vault: `given`, else the injected one, else the first
    of the environment, the git configuration of the vault's folder, the operating-system user (the order of
    `python -m byoo.records`)."""
    chosen = given if given is not None else _injected.actor
    if chosen is not None:

        def injected() -> Actor | None:
            value = chosen() if callable(chosen) else chosen
            if isinstance(value, str):
                return Actor(value) if value.strip() else None
            return value

        return injected
    env = env if env is not None else _environment()

    def sources() -> Actor | None:
        return _command.resolve_actor_from(
            None, env, _command.git_config_reader(root, env), _command.system_user
        )

    return sources


def _time() -> str | None:
    """The time to record when the environment gives one (`BYOO_NOW`); None leaves it to the clock."""
    return _command.resolve_time(None, _environment())


# ------------------------------------------------------------------------------------ pages and names


def _statuses(root: str | Path) -> tuple[dict[str, str | None], dict[str, list[str]]]:
    """Each statused page's name to its status (None when it has none readable), and the names that more than
    one page bears (left out: a name must name one page)."""
    vault = read_vault(root)
    by_name: dict[str, list[Any]] = {}
    for page in vault.pages:
        if isinstance(page.type, str) and page.type in NO_STATUS_TYPES:
            continue
        by_name.setdefault(page.name, []).append(page)
    found: dict[str, str | None] = {}
    ambiguous: dict[str, list[str]] = {}
    for name, pages in sorted(by_name.items()):
        if len(pages) > 1:
            ambiguous[name] = sorted(p.path for p in pages)
            continue
        status = pages[0].status
        found[name] = status if isinstance(status, str) else None
    return found, ambiguous


class VaultPages:
    """The page port of a vault: `pages()` is each page's name and its `status` (None when it has none, or the
    frontmatter cannot be read: such a page is not judged). Index and link pages carry no status and are left
    out. Read afresh at each call."""

    def __init__(self, root: str | Path):
        self.root = Path(root)

    def pages(self) -> dict[str, str | None]:
        return _statuses(self.root)[0]


def node_name(node: object) -> str | None:
    """The page name an export node bears (`urn:scat:<vault>:<type>/<name>`), or None for a node that is no
    page: a telling, a statement, the scheme, a node of another vocabulary. A contributor page has no node."""
    match = _NODE_NAME.match(str(node))
    if match is None or match["kind"] in ("telling", "statement"):
        return None
    return match["name"]


# ------------------------------------------------------------------------------------ the store


def _store(root: str | Path, *, actor: Any = None, clock: Any = None) -> RecordStore:
    return RecordStore(
        store_path(root),
        declaration(),
        actor=actor
        if callable(actor) and not isinstance(actor, str)
        else actor_source(root, actor),
        clock=clock if clock is not None else _injected.clock,
    )


def _append(root: str | Path, kind: str, fields: Mapping[str, Any]) -> Record:
    done = append_kind(
        root,
        kind,
        {**fields, "at": _time()},
        declaration=declaration(),
        actor=actor_source(root),
        clock=_injected.clock,
    )
    return done.record


def _refusal(subject: str, why: str, fix: str) -> Refusal:
    return Refusal(subject, why, fix)


def _failed(root: str | Path, done: str, err: Exception, command: str) -> Refusal:
    if isinstance(err, Refused):
        said = f"found: {err.found}; where: {err.where}; required: {err.required}"
    else:
        said = str(err)
    where = store_path(root).as_posix()
    return _refusal(
        where,
        f"{done}, but its record could not be appended ({said}); the page and the store now disagree",
        f"run `python -m scat_tools.records check --vault {root}` to see what is missing, then "
        f"record it: `{command}`",
    )


def status_changed(root: str | Path, page: Any, to: str) -> Refusal | None:
    """After `set_status` wrote `page` (as read before the write) to status `to`: append one StatusChange.

    The change's `from` is the page's earlier status when the subject has a record to follow, and absent for the
    subject's first record (the store refuses any other). A page with no record that was above the initial
    status is not adopted by this call: its first record names `to`, and says in its note which earlier status
    had no record. Returns None when there is no store (nothing is done) or the record is appended, else the
    refusal that reports the failure.
    """
    if not has_store(root):
        return None
    earlier = page.status if isinstance(page.status, str) else None
    fields: dict[str, Any] = {"subject": page.name, "to": to}
    try:
        if heads_of(RecordStore(store_path(root), declaration()).records(), page.name):
            fields["from"] = earlier
        elif earlier is not None and earlier != initial_status():
            fields["note"] = f"the page was at {earlier} before this change, which had no record"
        _append(root, "StatusChange", fields)
    except (Refused, StoreError, OSError) as err:
        detail = getattr(err, "detail", None)
        heads = detail.get("heads") if isinstance(detail, dict) else None
        given = f" --from {min(heads)}" if heads else ""
        return _failed(
            root,
            f"`status` of {page.path} was set to {to}",
            err,
            f"python -m scat_tools.records status-change --vault {root} --subject {page.name}{given} --to {to}",
        )
    return None


def _renamed(root: str | Path, old: str, new: str, how: str, done: str) -> Refusal | None:
    if not has_store(root):
        return None
    try:
        _append(root, "Renaming", {"from": old, "to": new, "how": how})
    except (Refused, StoreError, OSError) as err:
        return _failed(
            root,
            done,
            err,
            f"python -m scat_tools.records renaming --vault {root} --from {old} --to {new} --how {how}",
        )
    return None


def renamed(root: str | Path, old: str, new: str) -> Refusal | None:
    """After `rename` wrote the vault: append a Renaming that `carries` the history of `old` to `new`."""
    return _renamed(root, old, new, CARRIES, f"`{old}` was renamed `{new}`")


def merged(root: str | Path, folded: str, into: str) -> Refusal | None:
    """After `merge` wrote the vault: append a Renaming that `retires` `folded` (its records stay as its own
    history) and leaves `into` reading its own."""
    return _renamed(root, folded, into, RETIRES, f"`{folded}` was merged into `{into}`")


# ------------------------------------------------------------------------------------ adoption


@dataclass(frozen=True)
class Adoption:
    directory: Path
    created: bool
    """The store did not exist before this call."""
    recorded: tuple[str, ...]
    """The pages that got a baseline status change, sorted."""
    already: tuple[str, ...]
    """The pages that already had a record: left as they were."""
    skipped: tuple[tuple[str, str], ...]
    """(page, why) for a page that could not be baselined: a status outside the set, or a name two pages bear."""
    unjudged: tuple[str, ...]
    """The pages with no readable status: nothing to baseline."""


def adopt(
    root: str | Path,
    *,
    actor: Any = None,
    clock: Callable[[], datetime] | None = None,
    env: Mapping[str, str] | None = None,
) -> Adoption:
    """Adopt a vault: make its store and record, for each page not at the initial status, one baseline status
    change (no `from`, reason `adopted`, the actor and the time given).

    No page is written. A page that has a record is left (so a second call adds nothing); a page at the initial
    status needs none (a page with no record is at the initial status); a page whose status is outside the set
    is listed in `skipped` and stays an unrecorded status for `reconcile`. Adopt once, in one clone, and commit
    the records: two clones that adopt the same page record two baselines, a fork the check reports.
    """
    root = Path(root)
    made = init_store(root)
    environ = env if env is not None else _environment()
    who = actor_source(root, actor, environ)()
    store = _store(root, actor=lambda: who, clock=clock)
    held = {
        Names(store.records()).resolve(str(r["subject"]))
        for r in store.records()
        if r.kind == "StatusChange"
    }
    statuses, ambiguous = _statuses(root)
    at = _command.resolve_time(None, environ)
    values = set(status_set())
    recorded: list[str] = []
    already: list[str] = []
    skipped = [(n, f"{len(p)} pages bear this name: {', '.join(p)}") for n, p in ambiguous.items()]
    unjudged: list[str] = []
    for name, status in sorted(statuses.items()):
        if status is None:
            unjudged.append(name)
        elif name in held:
            already.append(name)
        elif status == initial_status():
            continue
        elif status not in values:
            skipped.append((name, f"its status {status!r} is not one of {', '.join(status_set())}"))
        else:
            store.status_change(name, status, reason=ADOPTED, at=at)
            recorded.append(name)
    return Adoption(
        made.directory,
        made.created,
        tuple(recorded),
        tuple(already),
        tuple(sorted(skipped)),
        tuple(unjudged),
    )


# ------------------------------------------------------------------------------------ reconciliation


def _marker_lines(text: str) -> list[int]:
    """The 1-based lines of git conflict markers in the frontmatter of a page's text (none when it has none)."""
    lines = re.split(r"\r\n|\n", text)
    if not lines or lines[0].removeprefix("\ufeff").rstrip() != "---":
        return []
    found: list[int] = []
    inside = False
    for n, line in enumerate(lines[1:], start=2):
        if _MARKER_OPEN.match(line):
            found.append(n)
            inside = True
        elif _MARKER_MID.match(line.rstrip()):
            found.append(n)
        elif _MARKER_CLOSE.match(line):
            found.append(n)
            inside = False
        elif not inside and line.rstrip() == "---":
            break
    return found


def conflict_findings(root: str | Path) -> tuple[Finding, ...]:
    """A finding for each page whose frontmatter holds git conflict markers (`<<<<<<<`, `=======`, `>>>>>>>`).

    SCAT's own check already stops at such a page (`SCAT-FM-PARSE`), but its message is the YAML parser's and
    does not say what happened; this names it. The page has no readable status, so it is not judged against
    its records; its records are not orphans.
    """
    out = []
    for page in read_vault(root).pages:
        try:
            text = (Path(root) / page.path).read_bytes().decode("utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        lines = _marker_lines(text)
        if lines:
            shown = ", ".join(str(n) for n in lines)
            out.append(
                Finding(
                    CONFLICT_MARKERS,
                    page.name,
                    (),
                    f"git conflict markers at line {shown} of {page.path}",
                    f"page {page.path}, frontmatter",
                    "a frontmatter with the conflict resolved: no `<<<<<<<`, `=======` or `>>>>>>>` line",
                    (Fix(RESOLVE_CONFLICT, page.name),),
                )
            )
    return tuple(out)


def reconcile(root: str | Path) -> tuple[Finding, ...]:
    """Where the vault's pages and its records disagree, as data (the base's reconciliation with SCAT's page
    port and initial status), and the pages whose frontmatter holds conflict markers.

    A vault with no store gives `()` and nothing is read or created. An altered or unreadable store raises
    `StoreError` (its integrity is the store's check, not a finding). Sorted by `(subject, kind)`.
    """
    if not has_store(root):
        return ()
    store = RecordStore(store_path(root), declaration())
    base = check(store, VaultPages(root), initial_status())
    return tuple(sorted((*base, *conflict_findings(root)), key=lambda f: (f.subject, f.kind)))


# ------------------------------------------------------------------------------------ the entry a person runs


def _fix_lines(finding: Finding) -> list[str]:
    return [
        f"  fix: {fix.action} {fix.subject}" + (f" (to {fix.to})" if fix.to is not None else "")
        for fix in finding.fix
    ]


def main(
    argv: Sequence[str] | None = None,
    *,
    env: Mapping[str, str] | None = None,
    clock: Callable[[], datetime] | None = None,
    stdout: IO[str] | None = None,
    stderr: IO[str] | None = None,
) -> int:
    """`python -m scat_tools.records`: the base's command, with SCAT's declaration, page port and initial status.

    `init` is SCAT's adoption (the store and a baseline for each page above the initial status); `check` judges
    the pages against the records and names conflict markers; every other subcommand is the base's (`status-change`,
    `renaming`, `sign-off`, ...) with SCAT's status set. Returns the exit status of `byoo.records.command`.
    """
    out = stdout if stdout is not None else sys.stdout
    err = stderr if stderr is not None else sys.stderr
    args = list(sys.argv[1:] if argv is None else argv)
    pre = argparse.ArgumentParser(add_help=False)
    pre.add_argument("--vault", default=".")
    pre.add_argument("--since")
    known, _ = pre.parse_known_args(args)
    vault = Path(known.vault)
    environ = env if env is not None else os.environ
    first = next((a for a in args if not a.startswith("-")), None)
    if first == "init":
        try:
            done = adopt(vault, env=environ, clock=clock)
        except (Refused, StoreError) as problem:
            print(f"store error: {problem}", file=err)
            return _command.EXIT_STORE
        print(
            f"{'initialised' if done.created else 'found'} the store at {done.directory}: "
            f"{len(done.recorded)} baseline status change(s) recorded, {len(done.already)} page(s) already "
            "had a record",
            file=out,
        )
        for name, why in done.skipped:
            print(f"skipped {name}: {why}", file=out)
        return _command.EXIT_OK
    if first == "check":
        try:
            result = check_store(
                vault,
                since=known.since,
                pages=VaultPages(vault),
                initial=initial_status(),
                declaration=declaration(),
                env=environ,
            )
        except _command.SinceError as refused:
            print(
                f"unusable `--since` [{refused.cause}]: found: {refused.found}; where: {refused.where}; "
                f"required: {refused.required}",
                file=err,
            )
            return _command.EXIT_SINCE
        findings = result.findings
        if result.has_store and not result.problems:
            findings = tuple(
                sorted((*findings, *conflict_findings(vault)), key=lambda f: (f.subject, f.kind))
            )
        lines = [] if result.has_store else [f"no records store has been initialised in {vault}"]
        lines += [
            f"{p.kind}: {p.record_id}: {p.detail}".removesuffix(": ") for p in result.problems
        ]
        for finding in findings:
            lines += [finding.message, *_fix_lines(finding)]
        lines += [f"since: {p.kind}: {p.record_id}" for p in result.since]
        clean = not (result.problems or findings or result.since)
        if clean and result.has_store:
            n = result.records or 0
            lines.append(
                f"ok: {n} record{'' if n == 1 else 's'}" + (" (empty store)" if n == 0 else "")
            )
        for line in lines:
            print(line, file=out)
        if not result.has_store:
            return _command.EXIT_NO_STORE
        return _command.EXIT_OK if clean else _command.EXIT_FINDING
    return _command.main(
        args,
        env=environ,
        clock=clock,
        stdout=out,
        stderr=err,
        declaration=declaration(),
        pages=VaultPages(vault),
        initial=initial_status(),
    )


__all__ = [
    "ADOPTED",
    "CONFLICT_MARKERS",
    "RESOLVE_CONFLICT",
    "Adoption",
    "VaultPages",
    "actor_source",
    "adopt",
    "conflict_findings",
    "declaration",
    "has_store",
    "initial_status",
    "main",
    "merged",
    "node_name",
    "reconcile",
    "renamed",
    "status_changed",
    "status_set",
    "store_path",
    "use",
]


if __name__ == "__main__":
    raise SystemExit(main())
