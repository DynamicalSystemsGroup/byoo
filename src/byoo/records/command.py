"""The command: a Python API over the store, and `python -m byoo.records` as a thin shell over it.

TS-5 decision I4 (WP5d-decisions, 17:55): the API is the contract and the command is a shim, so an in-process
caller (a pairing's write path) and a person at a shell go through the same functions and meet the same
typed refusals. The command adds what only a shell has: the flags, the environment, the git configuration and
the operating-system user as sources of the actor, the printed line, and the exit code.

The subcommands are `init`, `check`, and one per kind of the kind registry, named from the kind (`StatusChange`
is `status-change`) and with one flag per field of the kind, so a kind a pairing adds has its subcommand and its
flags with no code here. Two fields are not flags: `via` (the actor's source, which the command records, not
the caller) and a status change's `after` (the store computes it from the heads, so that a change never forks).

This module reads no page. `check` judges what the records alone decide (the store's integrity, and forks) and,
when a pairing's wrapper hands it a page port, the pages against the records as `reconcile` does.
"""

from __future__ import annotations

import argparse
import contextlib
import getpass
import os
import re
import subprocess
import sys
import tempfile
from collections.abc import Callable, Iterator, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import IO, Any, NoReturn

from byoo.records.hooks import Actor, ActorSource, AppendHook, Clock, resolve_actor
from byoo.records.kinds import (
    KINDS,
    LISTED,
    Declaration,
    FieldType,
    KindRegistry,
    Record,
    Refused,
    StoreError,
)
from byoo.records.reconcile import (
    Finding,
    Initial,
    Names,
    Pages,
    reconcile_records,
)
from byoo.records.store import SUFFIX, Problem, RecordStore, default_directory
from byoo.shown import bounded_text, joined, shown_name, shown_repr, sorted_names

EMPTY_STORE_MARKER = ".byoo-store"
"""The file `init` writes in the store's directory. It is no record (the store reads only `*.ttl`). Git does
not track an empty directory, so this file is what lets an empty store be told from no store in a clone."""
_MARKER_TEXT = (
    "This file marks the directory as a records store, so that an empty store is told from no store.\n"
    "It is not a record.\n"
)

ACTOR_SOURCES = ("flag", "env", "git", "os")
"""Where the actor comes from, in order. The name is what a record's `via` holds."""
ACTOR_ENVIRONMENT = "BYOO_ACTOR"
TIME_ENVIRONMENT = "BYOO_NOW"

EXIT_OK = 0
EXIT_FINDING = 1
"""`check` found something: a problem in the store, a finding, or a record gone or changed since."""
EXIT_USAGE = 2
"""The command line is wrong (the exit status argparse itself uses)."""
EXIT_REFUSED = 3
"""A typed refusal: the append was not made."""
EXIT_STORE = 4
"""The store holds something it should not (an altered, unreadable or colliding file), or cannot be made."""
EXIT_NO_STORE = 5
"""`check` on a vault that has no store: nothing was initialised there (an empty store is not this)."""
EXIT_SINCE = 6
"""`--since` names no usable earlier copy: no such ref, no git repository, or git cannot be run."""

STATUS_CHANGE = "StatusChange"
_COMPUTED: Mapping[str, frozenset[str]] = {STATUS_CHANGE: frozenset({"after"})}
"""Fields that are not flags because the store computes them (a status change follows the heads)."""
_NOT_FLAGS = frozenset({"via"})

_METAVARS = {"by": "ACTOR", "at": "TIME"}
"""How the usage text names the value of a flag whose name is not its field's (`--actor` for `by`)."""

_EXIT_TEXT = f"""exit statuses:
  {EXIT_OK}  ok: appended, initialised, or `check` found nothing
  {EXIT_FINDING}  `check` found a problem in the store, a finding, or a record removed or changed since
  {EXIT_USAGE}  usage error
  {EXIT_REFUSED}  refused: a typed refusal; nothing was written
  {EXIT_STORE}  store error: an altered, unreadable or colliding file, or a store that cannot be made
  {EXIT_NO_STORE}  `check`: no store has been initialised in the vault (`init` makes one)
  {EXIT_SINCE}  `check --since`: no usable earlier copy (no such ref, no git repository, git cannot run)
"""

_CAMEL = re.compile(r"(?<=[a-z0-9])(?=[A-Z])")


# ------------------------------------------------------------------------------------ names and flags


def subcommand_name(kind: str) -> str:
    """The subcommand that appends a kind: its name in lower case, split at capitals with hyphens."""
    return _CAMEL.sub("-", kind).lower()


def subcommand_names(registry: KindRegistry | None = None) -> tuple[str, ...]:
    """Every subcommand: `init`, `check`, then one per kind of the registry (the base's kinds when None)."""
    reg = registry if registry is not None else KINDS
    return ("init", "check", *(subcommand_name(n) for n in reg.names()))


def _flag(field_name: str) -> str:
    return {"by": "--actor"}.get(field_name, f"--{field_name.replace('_', '-')}")


def _kind_fields(kind: str, registry: KindRegistry) -> dict[str, Any]:
    """The fields of a kind that are flags, the common ones included: name to its `Field`."""
    skip = _NOT_FLAGS | _COMPUTED.get(kind, frozenset())
    return {n: f for n, f in registry.field_types(kind).items() if n not in skip}


def flags_of(kind: str, registry: KindRegistry | None = None) -> tuple[str, ...]:
    """The flags of a kind's subcommand, sorted: one per field, `--actor` for `by`, and `--vault`."""
    reg = registry if registry is not None else KINDS
    return tuple(sorted({"--vault", *(_flag(n) for n in _kind_fields(kind, reg))}))


# ------------------------------------------------------------------------------------ the store


def store_directory(vault: Path | str) -> Path:
    return default_directory(vault)


_UNUSABLE = (OSError, ValueError)
"""What the file system or the process raises for a name it cannot hold or pass on: a component too long, a NUL, a
lone surrogate."""


def _holds(test: Callable[[Path], bool], path: Path) -> bool:
    """`test(path)` (`Path.is_dir`, `Path.exists`), false for a name that cannot be held: it is no directory."""
    try:
        return test(path)
    except _UNUSABLE:
        return False


def has_store(vault: Path | str) -> bool:
    """A store is its directory: no directory is no store (and `check` says nothing); an empty one is a store."""
    return _holds(Path.is_dir, store_directory(vault))


@dataclass(frozen=True)
class InitResult:
    directory: Path
    created: bool
    """The directory did not exist."""
    marker_added: bool

    @property
    def changed(self) -> bool:
        return self.created or self.marker_added


def init_store(vault: Path | str) -> InitResult:
    """Make `<vault>/.byoo/records/` and the empty-store marker in it. Idempotent: a second call changes nothing."""
    directory = store_directory(vault)
    created = not _holds(Path.is_dir, directory)
    marker = directory / EMPTY_STORE_MARKER
    added = not _holds(Path.exists, marker)
    try:
        directory.mkdir(parents=True, exist_ok=True)
        if added:
            marker.write_text(_MARKER_TEXT, encoding="utf-8")
    except _UNUSABLE as err:
        raise StoreError(
            f"cannot make the store at {shown_name(str(directory))}: {shown_name(str(err))}"
        ) from None
    return InitResult(directory, created, added)


def _held(directory: Path) -> set[str]:
    return (
        {p.name for p in directory.glob(f"*{SUFFIX}")} if _holds(Path.is_dir, directory) else set()
    )


@dataclass(frozen=True)
class Appended:
    record: Record
    new: bool
    """False when a byte-identical record was already held."""


def append_kind(
    vault: Path | str,
    kind: str,
    fields: Mapping[str, Any],
    *,
    declaration: Declaration | None = None,
    actor: ActorSource | None = None,
    clock: Clock | None = None,
    hooks: Sequence[AppendHook] = (),
) -> Appended:
    """Append one record of `kind` to the vault's store; the store's own append, so its refusals are typed.

    A vault with no store is refused (a vault opts in by `init`, not by its first append). A status change
    that gives no `after` follows the heads of its subject's history, as `RecordStore.status_change` does.
    A name ending in an underscore stands for the name without it (`from_` is `from`).
    """
    directory = store_directory(vault)
    if not _holds(Path.is_dir, directory):
        raise Refused(
            f"no store at {shown_name(str(directory))}",
            "the vault",
            "a store: run `init` on the vault first",
        )
    store = RecordStore(directory, declaration, actor=actor, clock=clock, hooks=hooks)
    given = {k.removesuffix("_"): v for k, v in fields.items() if v is not None}
    before = _held(directory)
    plain = {"subject", "to", "from", "reason", "note", "role", "by", "at"}
    if kind == STATUS_CHANGE and {"subject", "to"} <= given.keys() and given.keys() <= plain:
        rest = {k: v for k, v in given.items() if k not in ("subject", "to", "from")}
        record = store.status_change(
            str(given["subject"]), str(given["to"]), from_=given.get("from"), **rest
        )
    else:
        record = store.append(kind, **given)
    return Appended(record, f"{record.id}{SUFFIX}" not in before)


# ------------------------------------------------------------------------------------ check


@dataclass(frozen=True)
class CheckResult:
    has_store: bool
    records: int | None
    """How many records the store holds; None when there is no store or it could not be read."""
    problems: tuple[Problem, ...]
    """Files of the store that are altered, unreadable or foreign."""
    findings: tuple[Finding, ...]
    since: tuple[Problem, ...]
    """Records of an earlier copy that are removed or changed now."""

    @property
    def ok(self) -> bool:
        return not (self.problems or self.findings or self.since)


def _records_only(records: Sequence[Record]) -> dict[str, str | None]:
    """A page set that judges nothing: every name the records give, with no status, so that only what the
    records alone decide (a fork) is reported."""
    names = Names(records)
    return {names.resolve(str(r["subject"])): None for r in records if r.kind == STATUS_CHANGE}


def check_store(
    vault: Path | str,
    *,
    since: Path | str | None = None,
    pages: Pages | None = None,
    initial: Initial = None,
    declaration: Declaration | None = None,
    env: Mapping[str, str] | None = None,
) -> CheckResult:
    """The store's integrity, the findings of reconciliation, and (with `since`) what went missing.

    No store gives no findings and no records. All records are loaded once. Without `pages` only the findings
    the records decide alone (forks) are made. `since` is a directory holding an earlier copy of the store,
    or a git ref of the vault's repository whose committed store is that copy.
    """
    directory = store_directory(vault)
    store = RecordStore(directory, declaration)
    problems: tuple[Problem, ...] = ()
    findings: tuple[Finding, ...] = ()
    count: int | None = None
    exists = _holds(Path.is_dir, directory)
    if exists:
        problems = store.verify()
        if not problems:
            records = store.records()
            count = len(records)
            judged = pages if pages is not None else _records_only(records)
            findings = reconcile_records(records, judged, initial)
    gone: tuple[Problem, ...] = ()
    if since is not None:
        with _earlier_copy(Path(vault), str(since), env if env is not None else {}) as earlier:
            gone = store.check_since(earlier)
    return CheckResult(exists, count, problems, findings, gone)


class SinceError(Refused):
    """`--since` names no usable earlier copy. Typed by its `cause`: `no-such-ref`, `not-a-git-repository`,
    `git-unavailable` or `git-failed`. A refusal of its own kind, so the command gives it its own exit status."""


_SINCE_REQUIRED = (
    "a directory holding an earlier copy of the store, or a git ref of the vault's repository"
)
NO_SUCH_REF = "no-such-ref"
NOT_A_REPOSITORY = "not-a-git-repository"
GIT_UNAVAILABLE = "git-unavailable"
GIT_FAILED = "git-failed"


@contextlib.contextmanager
def _earlier_copy(vault: Path, since: str, env: Mapping[str, str]) -> Iterator[Path]:
    path = Path(since)
    if _holds(Path.is_dir, path):
        yield path
        return
    with tempfile.TemporaryDirectory(prefix="byoo-since-") as scratch:
        _extract_store_at(vault, since, env, Path(scratch))
        yield Path(scratch)


def _extract_store_at(vault: Path, ref: str, env: Mapping[str, str], into: Path) -> None:
    """Write the `*.ttl` files of the store as committed at `ref` into `into`, or raise `SinceError`."""
    environ = {**os.environ, **env}

    def refuse(cause: str, why: str) -> SinceError:
        return SinceError(f"{shown_repr(ref)}: {why}", "`--since`", _SINCE_REQUIRED, cause=cause)

    def git(*args: str) -> subprocess.CompletedProcess[bytes]:
        try:
            return subprocess.run(
                ["git", "-C", str(vault), *args], env=environ, capture_output=True, check=False
            )
        except OSError:
            raise refuse(GIT_UNAVAILABLE, "git cannot be run") from None
        except (
            ValueError
        ):  # a NUL or a lone surrogate cannot be passed on: git is not asked, and fails
            return subprocess.CompletedProcess(args, 1, b"", b"")

    if git("rev-parse", "--git-dir").returncode != 0:
        raise refuse(
            NOT_A_REPOSITORY, f"the vault {shown_name(str(vault))} is in no git repository"
        )
    named = (
        None
        if ref.startswith("-")
        else git("rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}")
    )
    if named is None or named.returncode != 0:
        raise refuse(NO_SUCH_REF, "no such directory, and no commit of that name")
    commit = named.stdout.decode().strip()
    listing = git("ls-tree", "-r", "--name-only", "-z", commit, "--", ".byoo/records")
    if listing.returncode != 0:
        raise refuse(GIT_FAILED, "the store at that commit could not be listed")
    try:
        names = listing.stdout.decode().split("\0")
    except UnicodeDecodeError:
        raise refuse(
            GIT_FAILED, "the store at that commit lists a name that is not UTF-8"
        ) from None
    for name in names:
        if not name.endswith(SUFFIX):
            continue
        shown = git("show", f"{commit}:./{name}")
        if shown.returncode != 0:
            raise refuse(GIT_FAILED, f"{shown_name(name)} could not be read at that commit")
        (into / Path(name).name).write_bytes(shown.stdout)


# ------------------------------------------------------------------------------------ the sources


def system_user() -> str | None:
    """The operating-system user's name, or None when the system gives none."""
    try:
        return getpass.getuser()
    except (OSError, KeyError, ImportError):
        return None


def git_config_reader(
    vault: Path | str, env: Mapping[str, str] | None = None
) -> Callable[[str], str | None]:
    """A reader of the git configuration as the vault's directory sees it (`git config <key>`)."""
    environ = {**os.environ, **(env or {})}

    def read(key: str) -> str | None:
        try:
            done = subprocess.run(
                ["git", "-C", str(vault), "config", key],
                env=environ,
                capture_output=True,
                text=True,
                check=False,
            )
        except _UNUSABLE:
            return None
        value = done.stdout.strip()
        return value if done.returncode == 0 and value else None

    return read


def resolve_actor_from(
    flag: str | None,
    env: Mapping[str, str],
    git_config: Callable[[str], str | None],
    os_user: Callable[[], str | None],
) -> Actor | None:
    """The actor from the first source that gives a name: the flag, the environment, the git configuration
    (`user.name`, with `user.email` when there is one), the operating-system user. Sources after the one that
    answers are not asked. The `via` of the answer is the source's name (`ACTOR_SOURCES`)."""

    def from_git() -> str | None:
        name = (git_config("user.name") or "").strip()
        if not name:
            return None
        email = (git_config("user.email") or "").strip()
        return f"{name} <{email}>" if email else name

    sources: list[ActorSource] = [
        lambda: flag,
        lambda: env.get(ACTOR_ENVIRONMENT),
        from_git,
        os_user,
    ]
    return resolve_actor(zip(ACTOR_SOURCES, sources, strict=True))


def resolve_time(flag: str | None, env: Mapping[str, str]) -> str | None:
    """The time to record from the flag, then the environment; None leaves it to the clock. The store
    writes it in UTC (`+00:00`) and refuses a time below the second or with no offset."""
    for value in (flag, env.get(TIME_ENVIRONMENT)):
        if value is not None and value.strip():
            return value.strip()
    return None


# ------------------------------------------------------------------------------------ the command line


class _Parser(argparse.ArgumentParser):
    """The command's parser: what it prints of what a person typed is bounded and on one printable line, and the
    names an invalid choice offers are capped."""

    def error(self, message: str) -> NoReturn:
        self.print_usage(sys.stderr)
        self.exit(EXIT_USAGE, f"{self.prog}: error: {bounded_text(message)}\n")

    def _check_value(self, action: argparse.Action, value: Any) -> None:
        if action.choices is not None and not isinstance(action.choices, str):
            if value not in action.choices:
                offered = joined(list(action.choices), limit=LISTED)
                raise argparse.ArgumentError(
                    action, f"invalid choice: {shown_repr(value)} (choose from {offered})"
                )
        else:
            super()._check_value(action, value)


def _parser(registry: KindRegistry) -> argparse.ArgumentParser:
    parser = _Parser(
        prog="python -m byoo.records",
        description="Append process records to a vault's store and check the store.",
        epilog=_EXIT_TEXT,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    names = subcommand_names(registry)
    # the usage line lists every subcommand; a registry of thousands lists the first few and counts the rest
    metavar = "{" + joined(names, ",", LISTED) + "}" if len(names) > LISTED else None
    sub = parser.add_subparsers(dest="subcommand", required=True, metavar=metavar)

    def with_vault(p: argparse.ArgumentParser) -> argparse.ArgumentParser:
        p.add_argument("--vault", default=".", help="the vault's directory (default: here)")
        return p

    with_vault(
        sub.add_parser("init", help="make the store and its empty-store marker (idempotent)")
    )
    checker = with_vault(
        sub.add_parser("check", help="check the store; exit 1 on a problem or a finding")
    )
    checker.add_argument(
        "--since",
        metavar="SOURCE",
        help="an earlier copy of the store (a directory) or a git ref; names records removed or changed",
    )
    for spec in registry:
        p = with_vault(
            sub.add_parser(subcommand_name(spec.name), help=f"append a {spec.name} record")
        )
        for name, field in _kind_fields(spec.name, registry).items():
            options: dict[str, Any] = {
                "dest": f"field_{name}",
                "required": name in spec.required,
                "metavar": _METAVARS.get(name, name.upper()),
            }
            if field.type is FieldType.IDS:
                options["action"] = "append"
            text = _help(spec.name, name)
            if field.choices is not None:
                options["choices"] = sorted(field.choices)
                text += f" (one of {joined(sorted_names(field.choices), limit=LISTED)})"
            p.add_argument(_flag(name), help=text, **options)
    return parser


def _help(kind: str, name: str) -> str:
    if kind == STATUS_CHANGE and name == "from":
        return "the status moved from: required unless this is the subject's first record"
    if name == "by":
        return "who acts (default: the environment, the git configuration, the system user)"
    if name == "at":
        return "when, in UTC to the second (default: the environment, then the clock)"
    return f"the record's `{name}`"


def refusal_line(refused: Refused) -> str:
    """A refusal as one line: its kind (the closed set of PC-25, or `record` for a malformed field), its
    cause when it has one, and found, where, required."""
    label = ", ".join(
        [str(refused.kind) if refused.kind else "record"]
        + ([refused.cause] if refused.cause else [])
    )
    return bounded_text(f"refused [{label}]: {_found_where_required(refused)}")


def _found_where_required(refused: Refused) -> str:
    return f"found: {refused.found}; where: {refused.where}; required: {refused.required}"


def _fix_line(finding: Finding) -> list[str]:
    lines = []
    for fix in finding.fix:
        to = f" (to {shown_name(fix.to)})" if fix.to is not None else ""
        lines.append(f"  fix: {fix.action} {shown_name(fix.subject)}{to}")
    return lines


def _check_lines(result: CheckResult, vault: Path) -> list[str]:
    lines = []
    if not result.has_store:
        lines.append(f"no records store has been initialised in {shown_name(str(vault))}")
    for p in result.problems:
        problem = f"{p.kind}: {shown_name(p.record_id)}: {shown_name(p.detail)}"
        lines.append(problem.removesuffix(": "))
    if result.problems:
        lines.append(f"{len(result.problems)} problem(s) in the store; its records were not read")
    for finding in result.findings:
        lines.append(finding.message)
        lines.extend(_fix_line(finding))
    lines.extend(f"since: {p.kind}: {shown_name(p.record_id)}" for p in result.since)
    if result.ok and result.has_store:
        n = result.records or 0
        noun = "record" if n == 1 else "records"
        lines.append(f"ok: {n} {noun}" + (" (empty store)" if n == 0 else ""))
    return lines


def main(
    argv: Sequence[str] | None = None,
    *,
    env: Mapping[str, str] | None = None,
    git_config: Callable[[str], str | None] | None = None,
    os_user: Callable[[], str | None] | None = None,
    clock: Clock | None = None,
    stdout: IO[str] | None = None,
    stderr: IO[str] | None = None,
    declaration: Declaration | None = None,
    pages: Pages | None = None,
    initial: Initial = None,
) -> int:
    """Run the command and return its exit code (`EXIT_*`). Every source is injectable: the environment, the
    git configuration reader, the system user, the clock, the streams. A pairing's wrapper may pass its own
    `declaration` (its kinds, attribution and status sets) and, for `check`, a `pages` port and `initial`."""
    out = stdout if stdout is not None else sys.stdout
    err = stderr if stderr is not None else sys.stderr
    environ: Mapping[str, str] = os.environ if env is None else env
    decl = declaration if declaration is not None else Declaration()
    parser = _parser(decl.registry)
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            args = parser.parse_args(None if argv is None else list(argv))
        except SystemExit as stop:
            return stop.code if isinstance(stop.code, int) else EXIT_USAGE
    vault = Path(args.vault)
    try:
        if args.subcommand == "init":
            done = init_store(vault)
            if done.created:
                print(f"initialised an empty store at {shown_name(str(done.directory))}", file=out)
            elif done.marker_added:
                print(
                    f"added the empty-store marker to the store at {shown_name(str(done.directory))}",
                    file=out,
                )
            else:
                print(
                    f"store already at {shown_name(str(done.directory))}; nothing changed", file=out
                )
            return EXIT_OK
        if args.subcommand == "check":
            result = check_store(
                vault,
                since=args.since,
                pages=pages,
                initial=initial,
                declaration=decl,
                env=environ,
            )
            for line in _check_lines(result, vault):
                print(line, file=out)
            if not result.has_store:
                return EXIT_NO_STORE
            return EXIT_OK if result.ok else EXIT_FINDING
        kind = next(n for n in decl.registry.names() if subcommand_name(n) == args.subcommand)
        fields = {
            name.removeprefix("field_"): value
            for name, value in vars(args).items()
            if name.startswith("field_") and value is not None
        }
        flag_actor = fields.pop("by", None)
        at = resolve_time(fields.pop("at", None), environ)
        reader = git_config if git_config is not None else git_config_reader(vault, environ)
        users = os_user if os_user is not None else system_user

        def actor() -> Any:
            return resolve_actor_from(flag_actor, environ, reader, users)

        done = append_kind(
            vault, kind, {**fields, "at": at}, declaration=decl, actor=actor, clock=clock
        )
        record = done.record
        who = ""
        if "by" in record.fields:
            who = f" by {shown_name(record['by'])}"
            if "via" in record.fields:
                who += f" via {shown_name(record['via'])}"
        verb = "appended" if done.new else "already held"
        print(f"{verb} {record.kind} {record.id}{who} at {record['at']}", file=out)
        return EXIT_OK
    except SinceError as refused:
        line = f"unusable `--since` [{refused.cause}]: {_found_where_required(refused)}"
        print(bounded_text(line), file=err)
        return EXIT_SINCE
    except Refused as refused:
        print(refusal_line(refused), file=err)
        return EXIT_REFUSED
    except StoreError as problem:
        print(f"store error: {problem}", file=err)
        return EXIT_STORE
