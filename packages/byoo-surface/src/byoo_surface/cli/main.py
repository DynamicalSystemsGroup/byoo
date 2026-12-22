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

The options describe and never gate. None is required by the parser and none carries a set of allowed values:
a missing argument, a stage or status the pairing did not declare, or a declared attachment left out reaches
the layer and the base, and comes back as their own refusal or error. Text, handle and attachment parameters
take text; every other kind takes JSON. `--arguments-json` gives further arguments as one JSON object.

Identity: in local mode the actor comes from `--actor`, then `BYOO_ACTOR`, as a claim the layer binds through
the operator's binding file; the role comes only from that binding. In remote mode the service binds the
identity its client signed in with. No option names a role.

Output: the layer's encoded outcome. A refusal or a surface error is printed whole, as JSON, always; a result
is printed as JSON with `--json`, else as indented text. Exit statuses: `EXIT_RESULT` 0 for a result
(landed, tried, read), `EXIT_REFUSED` 3 for a refusal, `EXIT_ERROR` 4 for a surface error, `EXIT_USAGE` 2 for
a usage error of the parser.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any, TextIO

from byoo_surface.cli import local, remote
from byoo_surface.layer import catalogue
from byoo_surface.layer import operations as ops
from byoo_surface.layer.identity import Claim
from byoo_surface.layer.refusals import (
    BAD_ARGUMENTS,
    ERROR,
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
JSON_HERE = "_json_here"

Runner = Callable[[str, Mapping[str, Any]], Mapping[str, Any]]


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


def global_options() -> argparse.ArgumentParser:
    """The settings every command takes, before the command."""
    p = argparse.ArgumentParser(prog=PROG, add_help=False, allow_abbrev=False)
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
        help="local mode: an installed pairing as `module:attribute`, repeatable "
        f"(else ${local.INSTALLED_VARIABLE}, comma-separated)",
    )
    p.add_argument(
        "--bindings",
        help=f"local mode: the operator's binding file (else ${local.BINDINGS_VARIABLE})",
    )
    p.add_argument(
        "--store",
        help="local mode: the store root, opened by the store opener "
        f"(else ${local.STORE_VARIABLE}; none: a store in memory, for this process only)",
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


def _command(holder: Any, word: str, spec: Mapping[str, Any]) -> None:
    sub = holder.add_parser(
        word,
        help=_first_sentence(spec["description"]),
        description=_escape(spec["description"]),
        epilog=_escape(f"returns: {spec['returns']}"),
        allow_abbrev=False,
    )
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
    sub.add_argument(
        f"--{FURTHER}",
        dest=FURTHER_DEST,
        metavar="OBJECT",
        type=_json_object,
        help="further arguments, as one JSON object (the options above take precedence)",
    )
    sub.add_argument("--json", action="store_true", dest=JSON_HERE, help="print a result as JSON")
    sub.set_defaults(**{OPERATION: spec["name"], DESTS: tuple(dests)})


def build_parser(offered: Offer) -> argparse.ArgumentParser:
    """The parser of every command the offer holds, and no other."""
    parser = argparse.ArgumentParser(
        prog=PROG,
        parents=[global_options()],
        allow_abbrev=False,
        description="The operations offered, as commands. Exit statuses: "
        f"{EXIT_RESULT} a result, {EXIT_REFUSED} a refusal, {EXIT_ERROR} a surface error, "
        f"{EXIT_USAGE} usage.",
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
    return argv[:i], argv[i:]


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
    try:
        given, _ = global_options().parse_known_args(head)
    except SystemExit as exc:
        return int(exc.code or 0)
    config = local.settings(given, environ)
    try:
        if config.service:
            try:
                client = (connect or remote.connect)(config.service)
            except ImportError as exc:
                return _error(
                    out,
                    SurfaceError(
                        BAD_ARGUMENTS,
                        f"remote mode, and this build has no client for a service: {exc}",
                        f"option --service `{config.service}`",
                        "a build with the MCP adapter's client, or local mode",
                    ),
                )
            offered = Offer(tuple(_plain(list(client.operations()))))
            runner: Runner = client.call
        else:
            surface = (build or local.build)(config, open_store or local.no_store_adapter)
            claim = local.claim(config)
            instance = config.instance or ""
            offered = offer(surface, claim, instance, config.pairing)

            def runner(name: str, arguments: Mapping[str, Any]) -> Mapping[str, Any]:
                return encode(ops.call(surface, claim, instance, name, arguments))

        tops = {_words(s["name"])[0] for s in offered.operations}
        if offered.blocked is not None and rest and rest[0] not in tops and rest[0][:1] != "-":
            return emit(out, offered.blocked, True)
        try:
            parser = build_parser(offered)
        except argparse.ArgumentError as exc:
            return _error(
                out,
                SurfaceError(
                    BAD_ARGUMENTS,
                    f"the operations offered form no command line: {exc}",
                    "the operations offered",
                    "operation and parameter names that form distinct commands and options",
                ),
            )
        try:
            ns = parser.parse_args(args)
        except SystemExit as exc:
            return int(exc.code or 0)
        arguments: dict[str, Any] = dict(getattr(ns, FURTHER_DEST) or {})
        for dest, name in getattr(ns, DESTS):
            value = getattr(ns, dest)
            if value is not None:
                arguments[name] = value
        encoded = runner(getattr(ns, OPERATION), arguments)
        return emit(out, encoded, bool(ns.as_json or getattr(ns, JSON_HERE)))
    except Stop as stopped:
        return _error(out, stopped.error)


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
