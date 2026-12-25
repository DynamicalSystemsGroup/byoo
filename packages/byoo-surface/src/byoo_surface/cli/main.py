"""The command line: the catalogue's operations rendered as commands, each run through the layer (R-5, R-6).

    byoo-surface [settings] act <action> --mode trial|land [--params JSON] [--<attachment> TEXT] ...
    byoo-surface [settings] read <reader>
    byoo-surface [settings] <generic operation> [--<parameter> VALUE] ...
    byoo-surface [settings] describe --entry <pairing> --json

The commands are built at each invocation from the operations offered, and from nothing else: in local mode
the layer's catalogue for the instance's installed pairing (or for `--pairing` when the instance is not
started yet; only the generic operations when neither is known); in remote mode (`--service URL`) the
operations the hosted service lists. An operation named `<group>.<name>` becomes the command `<group> <name>`,
and one of the generic group becomes `<name>`; each declared parameter becomes the option `--<parameter>`, with
the parameter's description as its help. No command is written per action.

Every command also takes the namespaced forms `--argument NAME=VALUE` (text, repeatable) and
`--arguments-json OBJECT`, which reach any declared name. No declared name collides with the command line's
own options (`--help`, `--json`, `--argument`, `--arguments-json`): the registry refuses a pairing that
declares one (`catalogue.RESERVED`), and assembly refuses an attachment named twice in one action.
When one name is given several ways, the per-name option wins over `--argument`, which wins over
`--arguments-json`; an option given twice keeps its last value. A name the group does not offer
(`act <undeclared>`), or one that starts with `-` (`act -- <name>`), is sent to the layer as it is, with the
namespaced forms and any `--NAME VALUE` taken as text, and the layer answers (an undeclared name with
`surface:unknown-operation`). An unknown command
outside a group is a usage error. Help is printed to the same output as results.

The options describe and never gate. None is required by the parser and none carries a set of allowed values:
a missing argument, a stage or status the pairing did not declare, or a declared attachment left out reaches
the layer and the base, and comes back as their own refusal or error. Text, handle and attachment parameters
take text; every other kind takes JSON, of any shape. A value that starts with `-` (a trial handle may) is
given as `--NAME=VALUE`.

`describe --entry <pairing>` with no instance named reads the installed pairing alone, with no identity, so a
reference can be generated from it; with an instance named it goes through the binding like every command.

Identity: in local mode the actor comes from `--actor`, then `BYOO_ACTOR`, as a claim the layer binds through
the binding file; the role comes only from that binding, never from an option or the environment. In remote
mode the service binds the identity its token carries (the client reads the token from `BYOO_SURFACE_TOKEN`
and runs no flow to get one), and the settings of local mode (`--actor`,
`--instance`, `--installed`, `--bindings`, `--store`, `--export`, `--pairing`) are refused.

Output: the layer's encoded outcome. A refusal or a surface error is printed whole, as JSON, always; a result
is printed as JSON with `--json`, else as indented text. An exception raised outside the layer's dispatcher
(an installed module, a store opener, a remote client) becomes the surface's own error, never a traceback.
Exit statuses: `EXIT_RESULT` 0 for a result (landed, tried, read), `EXIT_REFUSED` 3 for a refusal (also for
a `bulk-land` that refused the set, which landed nothing; its printed body is the same either way),
`EXIT_ERROR` 4 for a surface error, `EXIT_USAGE` 2 for a usage error of the parser.
"""

from __future__ import annotations

import argparse
import contextlib
import json
import os
import sys
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any, TextIO

from byoo_surface import forms
from byoo_surface.cli import local, outside, remote
from byoo_surface.layer import catalogue
from byoo_surface.layer import operations as ops
from byoo_surface.layer.identity import Claim
from byoo_surface.layer.refusals import (
    BAD_ARGUMENTS,
    ERROR,
    RAISED,
    REFUSED,
    RESULT,
    Stop,
    SurfaceError,
    data,
    encode,
)
from byoo_surface.layer.session import Surface

PROG = "byoo-surface"

EXIT_RESULT = 0
EXIT_USAGE = 2
EXIT_REFUSED = 3
EXIT_ERROR = 4
EXIT = {RESULT: EXIT_RESULT, REFUSED: EXIT_REFUSED, ERROR: EXIT_ERROR}
"""The exit status of each kind of outcome."""

TEXT_KINDS = frozenset({"text", "handle", catalogue.ATTACHMENT})
"""Parameter kinds whose option takes text; every other kind takes JSON."""

FURTHER = "arguments-json"
OPERATION = "_operation"
DESTS = "_dests"
FURTHER_DEST = "_further"
PAIRS = "argument"
DASHED = (
    "A name or value that starts with `-` is given with `=`: `--argument=-x=v`, "
    "`--NAME=-value`; `--argument -x=v` is a usage error."
)
PAIRS_DEST = "_pairs"
JSON_HERE = "_json_here"


@dataclass(frozen=True)
class Offer:
    """The operations offered, as data, and the surface error that kept a pairing's own from being offered
    (an unbound identity, an instance never started), shown when a command outside the offer is asked for."""

    operations: tuple[Mapping[str, Any], ...]
    blocked: Mapping[str, Any] | None = None


def _plain(value: Any) -> Any:
    return json.loads(json.dumps(value, default=str))


def _generic(name: str) -> str:
    """The catalogue's name of the generic operation whose source is `name`."""
    return next(s.name for s in catalogue.GENERIC_SPECS if s.source == ("generic", name))


def offer(
    surface: Surface, claim: Claim | None, instance: str | None, pairing: str | None = None
) -> Offer:
    """The operations offered on `instance` in local mode, from the layer's catalogue."""
    entry, blocked = pairing, None
    if entry is None:
        got = ops.call(surface, claim, instance or "", _generic("pairing-version"), {})
        if isinstance(got, SurfaceError):
            blocked = encode(got)
        else:
            entry = got.entry
    specs: Sequence[catalogue.Spec] = catalogue.GENERIC_SPECS
    if entry is not None:
        described = ops.describe(surface, entry)
        if isinstance(described, SurfaceError):
            blocked = encode(described)
        else:
            specs = described.operations
    return Offer(tuple(_plain(data(s)) for s in specs), _plain(blocked) if blocked else None)


# ---- the parser


ERROR_LIMIT = 4000
"""The most characters a usage error prints in all: the usage, the program's name and the message."""
PROG_SHOWN = 200
"""The most characters of an operation's name the program's name of its parser holds."""
_MARK = 60
"""What `forms.bounded` adds after a head: how many of the characters were shown and how many there were."""


class _Parser(argparse.ArgumentParser):
    """An argument parser whose usage error is one bounded text: the usage, then the message as one
    printable line of what is left of `ERROR_LIMIT` (the program's name is bounded where the parser is made)."""

    def error(self, message: str):
        usage = self.format_usage()
        head = f"{self.prog}: error: "
        room = max(_MARK, ERROR_LIMIT - len(usage) - len(head) - 1 - _MARK)
        self.print_usage(sys.stderr)
        self.exit(2, f"{head}{forms.bounded(message, room - _MARK)}\n")


def global_options() -> argparse.ArgumentParser:
    """The settings every command takes, before the command."""
    p = _Parser(prog=PROG, add_help=False, allow_abbrev=False)
    p.add_argument("--instance", help=f"the instance (else ${local.INSTANCE_VARIABLE})")
    p.add_argument(
        "--actor",
        help=f"local mode: who acts, bound to a role by the binding file (else ${local.ACTOR_VARIABLE})",
    )
    p.add_argument(
        "--pairing",
        help="local mode: the installed pairing whose operations to offer when the instance is not "
        "started yet",
    )
    p.add_argument(
        "--installed",
        action="append",
        help="local mode: an installed pairing, by the name of an installed entry or as `module:attribute`, repeatable "
        f"(else ${local.INSTALLED_VARIABLE}, comma-separated)",
    )
    p.add_argument(
        "--bindings",
        help=f"local mode: the operator's binding file (else ${local.BINDINGS_VARIABLE})",
    )
    p.add_argument(
        "--store",
        help="local mode: the folder of a git store, made when first written, so state persists across commands "
        f"(else ${local.STORE_VARIABLE}; none: a store in memory, for this process only)",
    )
    p.add_argument(
        "--export",
        help="local mode: the folder the data product is kept in, rebuilt after every landing "
        f"(else ${local.EXPORT_VARIABLE}; none, with a store: the folder next to the store, named after it "
        "with `-products` added; none, with no store: no product is built)",
    )
    p.add_argument("--service", help="remote mode: the URL of a hosted service")
    p.add_argument("--json", action="store_true", dest="as_json", help="print a result as JSON")
    return p


def _words(name: str) -> tuple[str, ...]:
    """The words of the command an operation name forms."""
    group, dot, rest = name.partition(".")
    if not dot:
        return (name,)
    return (rest,) if group + dot == catalogue.GENERIC else (group, rest)


def _escape(text: str) -> str:
    return text.replace("%", "%%")


def _first_sentence(text: str) -> str:
    return _escape(text.split(". ")[0].rstrip("."))


def _json_value(text: str) -> Any:
    try:
        return json.loads(text)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"not JSON: {exc}") from None


def _json_object(text: str) -> Any:
    value = _json_value(text)
    if not isinstance(value, dict):
        raise argparse.ArgumentTypeError("not a JSON object")
    return value


def _help(parameter: Mapping[str, Any]) -> str:
    text = parameter["description"]
    if parameter["required"] and parameter["kind"] != catalogue.ATTACHMENT:
        text += " (required)"
    return _escape(text)


def _pair(text: str) -> tuple[str, str]:
    name, eq, value = text.partition("=")
    if not eq or not name:
        raise argparse.ArgumentTypeError("not NAME=VALUE")
    return name, value


def _namespaced(sub: argparse.ArgumentParser) -> None:
    """The options every command takes: the namespaced forms and `--json`."""
    sub.add_argument(
        f"--{FURTHER}",
        dest=FURTHER_DEST,
        metavar="OBJECT",
        type=_json_object,
        help="arguments as one JSON object (`--argument` and the per-name options take precedence)",
    )
    sub.add_argument(
        f"--{PAIRS}",
        dest=PAIRS_DEST,
        metavar="NAME=VALUE",
        type=_pair,
        action="append",
        help="one argument as text, repeatable; reaches any declared name "
        "(the per-name options take precedence)",
    )
    sub.add_argument("--json", action="store_true", dest=JSON_HERE, help="print a result as JSON")


def _command(holder: Any, word: str, spec: Mapping[str, Any]) -> None:
    sub = holder.add_parser(
        word,
        help=_first_sentence(spec["description"]),
        description=_escape(spec["description"]),
        allow_abbrev=False,
    )
    _namespaced(sub)
    dests = []
    for i, parameter in enumerate(spec["parameters"]):
        dest = f"_p{i}"
        kind = parameter["kind"]
        sub.add_argument(
            f"--{parameter['name']}",
            dest=dest,
            metavar=kind.upper(),
            type=str if kind in TEXT_KINDS else _json_value,
            help=_help(parameter),
        )
        dests.append((dest, parameter["name"]))
    sub.epilog = _escape(f"returns: {spec['returns']}. {DASHED}")
    sub.set_defaults(**{OPERATION: spec["name"], DESTS: tuple(dests)})


def build_parser(offered: Offer) -> argparse.ArgumentParser:
    """The parser of every command the offer holds, and no other."""
    parser = _Parser(
        prog=PROG,
        parents=[global_options()],
        allow_abbrev=False,
        description="The operations offered, as commands. Exit statuses: "
        f"{EXIT_RESULT} a result, {EXIT_REFUSED} a refusal, {EXIT_ERROR} a surface error, "
        f"{EXIT_USAGE} usage. {outside.HELP}.",
    )
    top = parser.add_subparsers(dest="_command", metavar="command", required=True)
    groups: dict[str, Any] = {}
    for spec in offered.operations:
        words = _words(spec["name"])
        holder = top
        if len(words) == 2:
            group = words[0]
            if group not in groups:
                members = sum(1 for s in offered.operations if _words(s["name"])[0] == group)
                gp = top.add_parser(
                    group, help=f"{members} operations named `{group}.<name>`", allow_abbrev=False
                )
                groups[group] = gp.add_subparsers(dest=f"_{group}", metavar="name", required=True)
            holder = groups[group]
        _command(holder, words[-1], spec)
    return parser


# ---- output


def _scalar(value: Any) -> str:
    return value if isinstance(value, str) else json.dumps(value, default=str)


def _lines(value: Any, depth: int = 0):
    pad = "  " * depth
    if isinstance(value, dict):
        for k, v in value.items():
            if isinstance(v, dict | list) and v:
                yield f"{pad}{k}:"
                yield from _lines(v, depth + 1)
            else:
                yield f"{pad}{k}: {_scalar(v)}"
    elif isinstance(value, list):
        for v in value:
            if isinstance(v, dict | list) and v:
                yield f"{pad}-"
                yield from _lines(v, depth + 1)
            else:
                yield f"{pad}- {_scalar(v)}"
    else:
        yield pad + _scalar(value)


def emit(out: TextIO, encoded: Mapping[str, Any], as_json: bool) -> int:
    """Print `encoded` (a refusal or an error whole, as JSON, always) and return its exit status."""
    outcome = encoded.get("outcome")
    if outcome != RESULT or as_json:
        out.write(json.dumps(encoded, indent=2, ensure_ascii=False, default=str) + "\n")
    else:
        out.write("\n".join(_lines(_plain(encoded.get("value")))) + "\n")
    return exit_status(encoded)


def exit_status(encoded: Mapping[str, Any]) -> int:
    """The exit status of an encoded outcome: its kind's, except that a set refused whole at landing (a
    result whose value is the candidate's place and the refusal under `refused`) landed nothing, so it
    is a refusal's status; the body printed is the same."""
    outcome = encoded.get("outcome")
    value = encoded.get("value")
    if (
        outcome == RESULT
        and isinstance(value, Mapping)
        and set(value) == {"place", "refused"}
        and isinstance(value["refused"], Mapping)
        and "refusal" in value["refused"]
    ):
        return EXIT_REFUSED
    return EXIT.get(outcome, EXIT_ERROR)


def _error(out: TextIO, error: SurfaceError) -> int:
    return emit(out, encode(error), True)


# ---- the entry


def _split(argv: list[str]) -> tuple[list[str], list[str]]:
    """The settings before the command, and the command with its options."""
    takes = {o for a in global_options()._actions if a.nargs != 0 for o in a.option_strings}
    i = 0
    while i < len(argv) and argv[i].startswith("-") and argv[i] != "--":
        i += 2 if argv[i] in takes else 1
    if argv[i : i + 1] == ["--"]:  # a `--` after the settings only marks where the command starts
        return argv[:i], argv[i + 1 :]
    return argv[:i], argv[i:]


def _arguments(ns: argparse.Namespace) -> dict[str, Any]:
    """The arguments of a parsed command: the object, then the pairs, then the per-name options."""
    arguments: dict[str, Any] = dict(getattr(ns, FURTHER_DEST) or {})
    arguments.update(getattr(ns, PAIRS_DEST) or [])
    for dest, name in getattr(ns, DESTS, ()):
        value = getattr(ns, dest)
        if value is not None:
            arguments[name] = value
    return arguments


def _raised(exc: Exception, where: str) -> SurfaceError:
    return SurfaceError(
        RAISED,
        f"{type(exc).__name__}: {forms.bounded(str(exc))}",
        forms.bounded(where),
        "a command the command line's parts can run",
        detail=type(exc).__name__,
    )


def _guard[R](where: str, run: Callable[[], R]) -> R:
    """`run()`, with an exception it raises carried out as the surface's own error."""
    try:
        return run()
    except Stop:
        raise
    except Exception as exc:  # noqa: BLE001 (reported whole as a surface error, never a traceback)
        raise Stop(_raised(exc, where)) from None


def _loose(parser: argparse.ArgumentParser, tokens: list[str]) -> dict[str, str]:
    """`--NAME VALUE` or `--NAME=VALUE` tokens, as text arguments, for an operation the offer does not
    hold (the per-name options of an undeclared operation are not known); anything else is a usage error."""
    out: dict[str, str] = {}
    i = 0
    while i < len(tokens):
        token = tokens[i]
        if not token.startswith("--") or len(token) < 3:
            parser.error(f"unrecognized arguments: {' '.join(tokens[i:])}")
        name, eq, value = token[2:].partition("=")
        if not eq:
            if i + 1 >= len(tokens):
                parser.error(f"option --{name} needs a value")
            value = tokens[i + 1]
            i += 1
        out[name] = value
        i += 1
    return out


LOCAL_SETTINGS = ("actor", "instance", "installed", "bindings", "store", "pairing", "export")


def _unoffered(rest: list[str], offered: Offer) -> tuple[str, list[str]] | None:
    """A group's name the offer does not hold, or one after `--`: the operation name and its options."""
    groups: dict[str, set[str]] = {}
    for spec in offered.operations:
        words = _words(spec["name"])
        if len(words) == 2:
            groups.setdefault(words[0], set()).add(words[1])
    if len(rest) < 2 or rest[0] not in groups:
        return None
    second = rest[1]
    if second == "--" and len(rest) > 2:
        return f"{rest[0]}.{rest[2]}", rest[3:]
    if not second.startswith("-") and second not in groups[rest[0]]:
        return f"{rest[0]}.{second}", rest[2:]
    return None


def _session(
    args: list[str],
    rest: list[str],
    given: argparse.Namespace,
    config: local.Settings,
    build: Callable[[local.Settings, local.StoreOpener], Surface] | None,
    open_store: local.StoreOpener | None,
    connect: remote.Connect | None,
    out: TextIO,
) -> int:
    describe = _generic("describe")
    if config.service:
        named = [f"--{k}" for k in LOCAL_SETTINGS if getattr(given, k)]
        if named:
            raise Stop(
                SurfaceError(
                    BAD_ARGUMENTS,
                    f"settings of local mode given in remote mode: {', '.join(named)}",
                    f"option --service {forms.shown(config.service, forms.NAME_SHOWN)}",
                    "remote mode with no local setting: the service binds the identity its token "
                    "carries",
                )
            )
        try:
            client = (connect or remote.connect)(config.service)
        except ImportError as exc:
            raise Stop(
                SurfaceError(
                    BAD_ARGUMENTS,
                    f"remote mode, and this build has no client for a service: {forms.bounded(str(exc))}",
                    f"option --service {forms.shown(config.service, forms.NAME_SHOWN)}",
                    "a build with the MCP adapter's client, or local mode",
                )
            ) from None
        where = f"the client of the service {forms.shown(config.service, forms.NAME_SHOWN)}"
        offered = Offer(tuple(_plain(list(_guard(where, client.operations)))))

        def runner(name: str, arguments: Mapping[str, Any]) -> Mapping[str, Any]:
            return _guard(where, lambda: client.call(name, arguments))

    else:
        surface = (build or local.build)(config, open_store or local.git_store_adapter)
        claim = local.claim(config) or local.default_claim(surface)
        instance = config.instance or ""
        try:
            with contextlib.redirect_stdout(out):
                held = outside.asked(rest, _Parser)
        except SystemExit as exc:
            return int(exc.code or 0)
        if held is not None:
            return emit(
                out,
                encode(outside.run(surface, claim, instance, held)),
                bool(given.as_json or held.as_json),
            )
        offered = offer(surface, claim, instance, config.pairing)

        alone = {  # read from the installed pairings alone: no instance, no state, no identity
            _generic("entries"): (set(), lambda a: ops.entries(surface)),
            _generic("attributes"): (
                {"entry"},
                lambda a: (
                    ops.attributes(surface, a["entry"]) if isinstance(a["entry"], str) else None
                ),
            ),
            describe: (
                {"entry"},
                lambda a: (
                    ops.describe(surface, a["entry"]) if isinstance(a["entry"], str) else None
                ),
            ),
        }

        def runner(name: str, arguments: Mapping[str, Any]) -> Mapping[str, Any]:
            if not config.instance and name in alone and set(arguments) == alone[name][0]:
                got = alone[name][1](arguments)
                if got is not None:
                    return encode(got)
            got = _guard(
                "the operations layer", lambda: ops.call(surface, claim, instance, name, arguments)
            )
            return encode(got)

    tops = {_words(s["name"])[0] for s in offered.operations}
    if offered.blocked is not None and rest and rest[0] not in tops and rest[0][:1] != "-":
        return emit(out, offered.blocked, True)
    sent = _unoffered(rest, offered)
    if sent is not None:
        name, tail = sent
        small = _Parser(prog=f"{PROG} {forms.bounded(name, PROG_SHOWN)}", allow_abbrev=False)
        _namespaced(small)
        try:
            with contextlib.redirect_stdout(out):
                ns, extra = small.parse_known_args(tail)
            loose = _loose(small, extra)
        except SystemExit as exc:
            return int(exc.code or 0)
        arguments = {**_arguments(ns), **loose}
        return emit(out, runner(name, arguments), bool(given.as_json or getattr(ns, JSON_HERE)))
    try:
        parser = build_parser(offered)
    except argparse.ArgumentError as exc:
        raise Stop(
            SurfaceError(
                BAD_ARGUMENTS,
                f"the operations offered form no command line: {forms.bounded(str(exc))}",
                "the operations offered",
                "operation names that form distinct commands",
            )
        ) from None
    try:
        with contextlib.redirect_stdout(out):
            ns = parser.parse_args(args)
    except SystemExit as exc:
        return int(exc.code or 0)
    encoded = runner(getattr(ns, OPERATION), _arguments(ns))
    return emit(out, encoded, bool(ns.as_json or getattr(ns, JSON_HERE)))


def main(
    argv: Sequence[str] | None = None,
    *,
    environ: Mapping[str, str] | None = None,
    build: Callable[[local.Settings, local.StoreOpener], Surface] | None = None,
    open_store: local.StoreOpener | None = None,
    connect: remote.Connect | None = None,
    out: TextIO | None = None,
) -> int:
    """Run one command; return its exit status.

    `build` makes the local surface from the settings and the store opener (default: the registry from the
    installed-pairing references, the binding file, and the store); `open_store` opens a store root;
    `connect` makes the remote client of a service URL."""
    args = list(sys.argv[1:] if argv is None else argv)
    environ = os.environ if environ is None else environ
    out = sys.stdout if out is None else out
    head, rest = _split(args)
    args = head + rest
    try:
        given, _ = global_options().parse_known_args(head)
    except SystemExit as exc:
        return int(exc.code or 0)
    config = local.settings(given, environ)
    try:
        return _session(args, rest, given, config, build, open_store, connect, out)
    except Stop as stopped:
        return _error(out, stopped.error)
    except Exception as exc:  # noqa: BLE001 (reported whole as a surface error, never a traceback)
        return _error(out, _raised(exc, "the command line"))


__all__ = [
    "EXIT",
    "EXIT_ERROR",
    "EXIT_REFUSED",
    "EXIT_RESULT",
    "EXIT_USAGE",
    "Offer",
    "build_parser",
    "emit",
    "global_options",
    "main",
    "offer",
]
