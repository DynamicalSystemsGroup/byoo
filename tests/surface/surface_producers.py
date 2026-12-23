"""The surface's text producers in the registry of the bounded-text property test, and their drivers.

Not a test module. `byoo.shown_registry` holds every place that builds a text a person reads; this module adds
those of `byoo_surface` (`register_rows`) and the drivers that run them (`tests/shown/shown_drivers.py`). A
driver is one per ENTRY POINT family: it calls a real entry point of the surface with a hostile value placed
where the producer echoes it, and returns every text that came out, the errors it caught among them.

The drivers: `layer-call-names` and `layer-call-data` (the layer's one dispatcher, with the value as a name and
as data), `layer-session` (the identity and the registry), `codec-write` and `codec-read` (the forms' codecs),
`forms-settings` (the forms' helpers and the store's settings), `cli-main` (the command line), `mcp-start` (the
service's start and its operator, OIDC and identity paths), `mcp-lines` (the log lines), `git-store` (the git
store and the outside-change check) and `export-build` (the exporter).
"""

from __future__ import annotations

import asyncio
import contextlib
import dataclasses
import errno
import http.server
import io
import ipaddress
import logging
import os
import socket
import subprocess
import sys
import tempfile
import threading
from collections.abc import Callable, Iterable
from pathlib import Path
from typing import Any
from unittest import mock

HERE = Path(__file__).resolve().parent
for folder in (HERE, HERE.parent / "shown"):
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))

import byoo_surface  # noqa: E402
from byoo_surface import forms  # noqa: E402
from byoo_surface.cli import local  # noqa: E402
from byoo_surface.export import manifest  # noqa: E402
from byoo_surface.export.build import Exporter, Further  # noqa: E402
from byoo_surface.export.reading import ExportFault, take  # noqa: E402
from byoo_surface.cli import main as cli_main  # noqa: E402
from byoo_surface.layer import catalogue, wiring  # noqa: E402
from byoo_surface.layer import operations as ops  # noqa: E402
from byoo_surface.layer import staleness  # noqa: E402
from byoo_surface.layer import store as store_module  # noqa: E402
from byoo_surface.layer.bundle import as_installed, installed_of  # noqa: E402
from byoo_surface.layer.identity import LOCAL, Binding, Bindings, Claim  # noqa: E402
from byoo_surface.layer.memory import MemoryStore  # noqa: E402
from byoo_surface.layer.refusals import Stop, SurfaceError  # noqa: E402
from byoo_surface.layer.store import VersionMoved  # noqa: E402
from byoo_surface.layer.registry import Registry  # noqa: E402
from byoo_surface.mcp import __main__ as entry  # noqa: E402
from byoo_surface.mcp import lines, oidc, operator, sdk, settings, tools  # noqa: E402
from byoo_surface.mcp.server import Service  # noqa: E402
from byoo_surface.stores import outside  # noqa: E402
from byoo_surface.stores import git  # noqa: E402
from byoo_surface.stores.git import GitFailure, GitStore  # noqa: E402
from forms_kit import ANT_FORM, SCAT_FORM  # noqa: E402
from probes_kit import CASE, GRANTS, outsider, write_file  # noqa: E402
from shown_drivers import DRIVERS, code_of, driver  # noqa: E402
from surface_checks import Line, Reply  # noqa: E402
from surface_kit import ANA, ISSUER, bindings_for, kind_installed, surface  # noqa: E402
from test_operator import hosted_env  # noqa: E402

from byoo.process import Attachment, Attribution  # noqa: E402
from byoo.shown_registry import register_rows  # noqa: E402

PACKAGE = "byoo_surface"
ROOT = Path(byoo_surface.__file__).resolve().parent
INSTANCE = "crates-1"


def started_crates():
    """A surface over the synthetic pairing with one instance started by `ana` (a store in memory)."""
    s = surface(kind_installed("crates"), bindings=bindings_for("crates", INSTANCE, ana=GRANTS))
    begun = ops.call(
        s, ANA, INSTANCE, "surface.start", {"entry": "crates", "justification": "j", "seed": "two"}
    )
    assert type(begun).__name__ == "Admitted", begun
    return s


def served(outcome: Any) -> list[Any]:
    """An outcome of the dispatcher and the tool result the MCP adapter serialises from it."""
    return [outcome, tools.result(outcome)]


def call(s, name: Any, arguments: Any = None, *, instance: Any = INSTANCE, claim: Any = ANA):
    return served(ops.call(s, claim, instance, name, arguments))


# ---- the layer's dispatcher: the value as a name -------------------------------------------------------------

TEXT_SLOTS: tuple[tuple[str, str], ...] = (
    ("surface.attributes", "entry"),
    ("surface.describe", "entry"),
    ("surface.start", "entry"),
    ("surface.start", "seed"),
    ("act.weigh", "mode"),
    ("act.weigh", "trial"),
    ("surface.snapshot", "name"),
    ("surface.snapshot-read", "name"),
    ("surface.return", "name"),
    ("surface.migrate-look", "revision"),
    ("surface.migrate", "revision"),
    ("surface.signoff", "action"),
    ("surface.promote-trial", "action"),
    ("surface.promote", "handle"),
)
"""Each operation's text parameter that a refusal names."""
FILLED = {
    "entry": "crates",
    "justification": "a justification",
    "name": "a-name",
    "revision": "r",
    "mode": "trial",
    "action": "weigh",
    "handle": "h",
    "records": ["r"],
}


@driver("layer-call-names", values="names")
def layer_call_names(value: Any) -> Iterable[Any]:
    s = started_crates()
    out: list[Any] = []
    out += call(s, value, {})
    out += call(s, "surface.state", {value: 1})
    out += call(s, "act.weigh", {"mode": "trial", value: 1, "params": {}})
    out += call(s, "surface.state", {}, instance=value)
    out += call(s, "surface.state", {}, claim=Claim(value, "ana", "ana-client"))
    out += call(s, "surface.state", {}, claim=Claim(ISSUER, value, "ana-client"))
    out += call(s, "surface.state", {}, claim=Claim(ISSUER, "ana", value))
    for operation, slot in TEXT_SLOTS:
        arguments = {slot: value}
        for name, filled in FILLED.items():
            arguments.setdefault(name, filled)
        spec_names = {p.name for p in _parameters(s, operation)}
        out += call(s, operation, {k: v for k, v in arguments.items() if k in spec_names})
    out += call(s, "surface.bulk-land", {"handles": [value]})
    out += call(s, "surface.bulk-trial", {"candidates": [{"action": value}]})
    out += call(s, "act.weigh", {"mode": "land", "params": {value: 1}})
    out += _ordinary_flow(s, value)
    return out


def _ordinary_flow(s, value: Any) -> list[Any]:
    """A trial kept and landed, a snapshot taken, read and returned to, and the reads that follow, with the
    value as a record's name and as the name of the snapshot."""
    out: list[Any] = []
    pack = {
        "name": value,
        "crate": {"type": "crate", "status": "open", "weight": 3, "colour": "red"},
    }
    tried = ops.call(s, ANA, INSTANCE, "act.pack", {"mode": "trial", "params": pack})
    out += served(tried)
    handle = getattr(tried, "handle", None)
    if handle is not None:
        out += call(s, "act.pack", {"mode": "land", "trial": handle})
        out += call(s, "act.pack", {"mode": "land", "trial": handle})
    for handles in (None,):
        trial = ops.call(
            s,
            ANA,
            INSTANCE,
            "surface.bulk-trial",
            {"candidates": [{"action": "pack", "params": pack}]},
        )
        out += served(trial)
        kept = [c.handle for c in getattr(trial, "candidates", ()) if c.handle]
        out += call(s, "surface.bulk-land", {"handles": kept})
        out += call(s, "surface.bulk-land", {"handles": [*kept, value]})
    out += call(s, "surface.snapshot", {"name": value, "justification": value})
    out += call(s, "surface.snapshot", {"name": value, "justification": "j"})
    out += call(s, "surface.snapshots")
    out += call(s, "surface.snapshot-read", {"name": value})
    out += call(s, "act.pack", {"mode": "land", "params": {**pack, "name": "another"}})
    out += call(s, "surface.return", {"name": value, "justification": "j"})
    for name in (
        "surface.stale",
        "surface.deliverable",
        "surface.flags",
        "surface.outstanding",
        "surface.findings",
        "surface.trajectory",
        "surface.state",
        "read.tally",
    ):
        out += call(s, name)
    return out


DATA_SLOTS: tuple[tuple[str, str], ...] = (
    ("act.weigh", "params"),
    ("act.weigh", "mode"),
    ("act.weigh", "trial"),
    ("act.load_all", "stamp"),
    ("act.excuse", "words"),
    ("surface.bulk-trial", "candidates"),
    ("surface.bulk-land", "handles"),
    ("surface.bulk-land", "attachments"),
    ("surface.promote-trial", "records"),
    ("surface.promote-trial", "attachments"),
    ("surface.signoff", "attachments"),
    ("surface.signoff", "batch"),
    ("surface.start", "entry"),
    ("surface.start", "justification"),
    ("surface.snapshot", "name"),
    ("surface.migrate", "revision"),
)
"""Each operation's parameter that takes data (an object, a list, an attachment) or a text a caller may give wrongly."""


@driver("layer-call-data", values="data")
def layer_call_data(value: Any) -> Iterable[Any]:
    s = started_crates()
    out: list[Any] = []
    out += call(
        s, "surface.state", value
    )  # the arguments themselves, a container subclass among them
    out += call(s, value, {})
    for operation, slot in DATA_SLOTS:
        arguments = {name: filled for name, filled in FILLED.items() if name != slot}
        arguments[slot] = value
        spec_names = {p.name for p in _parameters(s, operation)}
        out += call(s, operation, {k: v for k, v in arguments.items() if k in spec_names})
    for mode in ("trial", "land"):
        out += call(s, "act.pack", {"mode": mode, "params": {"crate": value}})
        out += call(s, "act.pack", {"mode": mode, "params": {"name": "c", "crate": value}})
        for field in ("weight", "colour", "status", "type"):
            crate = {"type": "crate", "status": "open", "weight": 3, "colour": "red", field: value}
            out += call(s, "act.pack", {"mode": mode, "params": {"name": "c", "crate": crate}})
    out += call(s, "surface.bulk-trial", {"candidates": [{"action": "pack", "params": value}]})
    out += call(s, "surface.bulk-trial", {"candidates": [{"action": "pack", "attachments": value}]})
    out += call(s, "surface.bulk-trial", {"candidates": [value]})
    out += call(s, "surface.bulk-trial", {"candidates": value})
    return out


def _parameters(s, operation: str):
    from byoo_surface.layer import catalogue, wiring

    by_name = {
        c.name: c for c in (*wiring.specs(), *catalogue.catalogue(kind_installed("crates").pairing))
    }
    return by_name[operation].parameters


# ---- the forms' codecs ------------------------------------------------------------------------------------

CODECS = {
    "markdown": (SCAT_FORM, "concerns/a.md", b"---\ntype: concern\n---\nbody\n"),
    "turtle": (ANT_FORM, CASE + "actant/a", None),
}


REFUSALS = (ValueError, Stop, sdk.Unbindable, GitFailure, ExportFault, VersionMoved)
"""The ways the surface refuses outside the layer's own `Stop`: a `ValueError` (a codec's, a setting's), a bind
that cannot be had, a git store's failure, the exporter's fault, a write the instance moved under."""
FETCH = (*REFUSALS, OSError, TypeError)
"""What a fetch of a document refuses with: the network's errors (`OSError`, a deadline included), a status or a
size (`ValueError`), a document that is not an object (`TypeError`)."""
STRICT = [True]
"""A raise that is no documented refusal is a finding: it propagates. Set false (an exploration) it is collected."""
RAISED: list[tuple[str, BaseException]] = []


def _refused(
    call_: Callable[[], Any], refusals: tuple[type[BaseException], ...] = REFUSALS
) -> list[Any]:
    """What an entry point returns or refuses with: a refusal is the documented `ValueError` or the layer's
    `Stop`; any other raise is a finding."""
    try:
        call_()
    except refusals as refused:
        return [refused.error if isinstance(refused, Stop) else refused]
    except Exception as raised:
        if STRICT[0]:
            raise
        RAISED.append((getattr(call_, "__qualname__", "?"), raised))
    return []


def _named(value: Any) -> list[Any]:
    """The value where a record's name or a key stands: only a text can (a name is a text, a key is hashable)."""
    return [value] if isinstance(value, str) else []


@driver("codec-write", values="data")
def codec_write(value: Any) -> Iterable[Any]:
    out: list[Any] = []
    for spec, name, _ in CODECS.values():
        form = forms.resolve(spec)
        shapes: list[dict[Any, Any]] = [
            {name: {"type": "concern", "v": value}},
            {name: {"type": "concern", "v": [value, value]}},
        ]
        for key in _named(value):
            shapes += [
                {name: {"type": "concern", key: 1}},
                {name: {key: {"type": "concern"}}},
                {key: {"type": "concern"}},
            ]
        for records in shapes:
            out += _refused(lambda: form.write(records))
        for key in _named(value):
            out += _refused(lambda: form.write({name: {"type": "concern"}}, before={key: b"x"}))
            raw = key.encode("utf-8", "surrogatepass")
            written = form.write({name: {"type": "concern", "v": 1}})
            for path, blob in written.items():
                kept = {path: blob + b"\n" + KEPT[spec is ANT_FORM] + raw + b"\n"}
                out += _refused(
                    lambda: form.write({name: {"type": "concern", "v": 2}}, before=kept)
                )
    return out


KEPT = {False: b"", True: b"# kept as found\n"}


@driver("codec-read", values="names")
def codec_read(value: Any) -> Iterable[Any]:
    out: list[Any] = []
    for spec, name, blob in CODECS.values():
        form = forms.resolve(spec)
        text = value if isinstance(value, str) else "x"
        raw = text.encode("utf-8", "surrogatepass")
        head = b"---\ntype: concern\n" if blob else b"@prefix ant: <https://w3id.org/ant#> .\n"
        for files in (
            {value: blob or b""},
            {name: raw},
            {name: head + raw},
            {name: (head + raw + b"\n---\n") if blob else head + b"<" + raw + b"> a ant:Case .\n"},
            {name: head + b"v: " + raw + b"\n---\nbody\n"},
            {name: b"\xff" * 100 + raw},
        ):
            out += _refused(lambda: form.read(files))
    return out


@driver("forms-settings", values="names")
def forms_settings(value: Any) -> Iterable[Any]:
    out: list[Any] = []
    for spec in (
        {"key": value},
        {"key": forms.MARKDOWN, value: 1},
        {"key": forms.MARKDOWN, "read": value},
        {"key": forms.TURTLE, "graph": value},
    ):
        out += _refused(lambda: forms.resolve(spec))
    out += [forms.shown(value), forms.bounded(value), forms.fitted("a ", value, " b")]
    out += [forms.setting_shown(value), forms.terms_problem({"k": {"@value": value}}) or ""]
    out += [forms.limit_problem("file_bytes", value) or ""]
    return out


# ---- the layer's identity, registry, bundles and settings ---------------------------------------------------


class _Bundle:
    """A bundle (the parts an entry exports) with parts given by name, for a registry or the adapter."""

    def __init__(self, **parts: Any) -> None:
        self.__dict__.update(parts)


def _crates_bundle(**changes: Any) -> Any:
    from entries_kit import crates_bundle

    return dataclasses.replace(crates_bundle(), **changes)


def _hostile_pairing(**changes: Any):
    """The synthetic pairing with its first action replaced by one holding the declaration `changes`."""
    installed = kind_installed("crates")
    pairing = installed.pairing
    first = dataclasses.replace(pairing.process.actions[0], **changes)
    process = dataclasses.replace(pairing.process, actions=(first, *pairing.process.actions[1:]))
    return dataclasses.replace(installed, pairing=dataclasses.replace(pairing, process=process))


@driver("layer-declared", values="declaration")
def layer_declared(value: Any) -> Iterable[Any]:
    """A pairing's declarations (its name, an action's name, an attachment's name, a part of its bundle) hold the value."""
    out: list[Any] = []
    for bundle in (
        _crates_bundle(name=value),
        _Bundle(name=value),
        _crates_bundle(readers=value),
        _crates_bundle(seeds=value),
        _crates_bundle(form=value),
        _crates_bundle(enforce_deciders=value),
        _crates_bundle(attributes=value),
    ):
        out.append(installed_of(bundle))
        out += _refused(lambda: Registry([bundle, bundle]))
        out += _refused(lambda: as_installed(bundle))
    for declared in ({"name": value}, {"attachments": (Attachment(value, Attribution.OPTIONAL),)}):
        out += _refused(
            lambda: out.extend(catalogue.problems(_hostile_pairing(**declared).pairing))
        )
        out += _refused(lambda: Registry([_hostile_pairing(**declared)]))
    registry = Registry([dataclasses.replace(kind_installed("crates"), name=value)])
    s = surface(kind_installed("crates"), bindings=bindings_for("crates", INSTANCE))
    out += call(s, "surface.entries")
    for entry_ in registry.entries():
        out += [entry_.outcome, *entry_.problems]
    out += _refused(lambda: registry.lookup(value))
    out += _refused(lambda: registry.accepted(value))
    return out


@driver("layer-named", values="names")
def layer_named(value: Any) -> Iterable[Any]:
    """A name where the layer's identity, registry references and settings take one."""
    out: list[Any] = []
    entry = Binding(value, "i", "s", "a", "r")
    out += _refused(lambda: Bindings([entry, entry]))
    bindings = Bindings([Binding(INSTANCE, "i", "s", "a", "r", clients=frozenset({"c"}))])
    for claim in (Claim("i", "s", value), Claim(value, "s", "c"), Claim("i", value, "c"), None):
        out += _refused(lambda: bindings.bind(claim, value))
        out += _refused(lambda: bindings.bind(claim, INSTANCE))
    out += _refused(lambda: bindings.bind(Claim("i", "s", "c", marked=True), INSTANCE))
    out += _refused(lambda: Registry.load([value]))
    out += _refused(lambda: local.read_registry((value,)))
    out += _refused(lambda: local.read_registry(("surface_kit:" + value,)))
    out += _refused(lambda: store_module.limits_from({"BYOO_SURFACE_FILE_BYTES": value}))
    out += _refused(lambda: store_module.limits_from({"BYOO_SURFACE_GIT_TIMEOUT": value}))
    out += _refused(
        lambda: store_module.apply_limits(MemoryStore(), {"file_bytes": 1}, "the store")
    )
    out += _refused(lambda: wiring.joined(_spec_named(value), {}))
    return out


def _spec_named(name: Any):
    return (catalogue.Spec(name, "d", (), "r", False, ("generic", name)),)


_stopped = _refused


class _NoPast:
    """A store that holds a state's history but not the state at each version."""

    def __init__(self, store: Any) -> None:
        self._store = store

    def __getattr__(self, name: str) -> Any:
        if name == "state_at":
            raise AttributeError(name)
        return getattr(self._store, name)


@driver("layer-memory", values="names")
def layer_memory(value: Any) -> Iterable[Any]:
    """A write on a view the instance moved under, and a store asked about an instance it does not hold."""
    out: list[Any] = []
    s = surface(kind_installed("crates"), bindings=bindings_for("crates", value, ana=GRANTS))
    out += call(s, "surface.start", {"entry": "crates", "justification": "j"}, instance=value)
    store = s.store
    view = store.open(value)
    other = store.open(value)
    for step in range(2):
        copy = other.copy()
        out += _stopped(lambda: store.open(value + "!").copy())
    out += call(s, "surface.snapshot", {"name": "n", "justification": "j"}, instance=value)
    out += call(s, "surface.stale", {}, instance=value)
    out += _refused(lambda: staleness._last_changes(s.session(ANA, value), "v"))
    s.store = _NoPast(s.store)
    out += _refused(lambda: staleness._last_changes(s.session(ANA, value), "v"))
    out += call(s, "surface.snapshots", {}, instance=value)
    out += _refused(lambda: view.copy())
    return out


# ---- the command line ---------------------------------------------------------------------------------------


def _local_surface():
    s = surface(kind_installed("crates"), bindings=[])
    s.bindings = Bindings([Binding(INSTANCE, LOCAL, "ana", actor="Ana", role="keeper")])
    begun = ops.call(
        s, Claim(LOCAL, "ana"), INSTANCE, "surface.start", {"entry": "crates", "justification": "j"}
    )
    assert type(begun).__name__ == "Admitted", begun
    return s


class _Client:
    """A service's client whose answers are given."""

    def __init__(self, value: Any) -> None:
        self.value = value

    def operations(self) -> Any:
        raise RuntimeError(self.value)

    def call(self, name: str, arguments: Any) -> Any:
        raise RuntimeError(self.value)


def _command_line(argv: list[str], environ: dict[str, str] | None = None, **kw: Any) -> list[Any]:
    out, err, loose = io.StringIO(), io.StringIO(), io.StringIO()
    with contextlib.redirect_stderr(err), contextlib.redirect_stdout(loose):
        cli_main.main(argv, environ=environ or {}, out=out, **kw)
    return [Reply(out.getvalue()), Reply(err.getvalue()), Reply(loose.getvalue())]


@driver("cli-main", values="names")
def cli_main_driver(value: Any) -> Iterable[Any]:
    out: list[Any] = []
    build = lambda config, opener: _local_surface()  # noqa: E731
    base = ["--instance", INSTANCE, "--actor", "ana"]
    for argv in (
        [*base, "surface", "state"],
        ["--instance", value, "--actor", "ana", "surface", "state"],
        ["--instance", INSTANCE, "--actor", value, "surface", "state"],
        [*base, value],
        [*base, "surface", value],
        [*base, "act", value, "--mode", "trial"],
        [*base, "surface", "describe", "--entry", value],
        [*base, "surface", "start", "--entry", value, "--justification", "j"],
        [*base, "surface", "state", "--argument", value],
        [*base, "surface", "state", "--argument", value + "=1"],
        [*base, "surface", "state", "--arguments-json", value],
        [*base, "surface", "state", "--" + value, "x"],
        [*base, "--json", "act", "weigh", "--mode", value],
        ["--installed", value, "surface", "state"],
        ["--installed", "surface_kit:" + value, "surface", "state"],
        ["--bindings", value, "--installed", "surface_kit:CRATES", *base, "surface", "state"],
        ["--store", value, "--installed", "surface_kit:CRATES", *base, "surface", "state"],
        ["--pairing", value, "--installed", "surface_kit:CRATES", *base, "surface", "state"],
        ["--service", value, "surface", "state"],
        ["--service", value, "--instance", "x", "surface", "state"],
    ):
        out += _command_line(argv, build=build)
    for argv in (
        ["--installed", "surface_kit:CRATES", *base, "surface", "state"],
        [*base, "surface", "state"],
    ):
        out += _command_line(argv, {"BYOO_SURFACE_FILE_BYTES": value, "BYOO_SURFACE_STORE": "x"})
        out += _command_line(argv, {"BYOO_SURFACE_BINDINGS": value})
        out += _command_line(argv, {"BYOO_SURFACE_INSTALLED": value})
    out += _command_line(
        ["--service", "http://x", "surface", "state"], connect=lambda url: _Client(value)
    )
    out += _command_line(
        ["--service", "http://x", "surface", "state"],
        connect=lambda url: (_ for _ in ()).throw(ImportError(value)),
    )
    return out


# ---- the service's start: settings, the operator, the identity and the OIDC paths ---------------------------

_START = Path(tempfile.mkdtemp(prefix="byoo-surface-start-"))
VARIABLES = (
    settings.INSTALLED_VARIABLE,
    settings.STORE_VARIABLE,
    settings.BINDINGS_VARIABLE,
    settings.INSTANCE_VARIABLE,
    settings.ENTRY_VARIABLE,
    settings.RESOURCE_VARIABLE,
    settings.ISSUER_VARIABLE,
    settings.JWKS_VARIABLE,
    settings.TOKEN_HOOK_VARIABLE,
    settings.HOST_VARIABLE,
    settings.PORT_VARIABLE,
    settings.ALLOWED_HOSTS_VARIABLE,
    settings.ALLOWED_ORIGINS_VARIABLE,
    settings.TEST_IDENTITIES_VARIABLE,
    settings.KEY_GRACE_VARIABLE,
    settings.LOG_DETAIL_VARIABLE,
    settings.HTTP_VARIABLE,
    settings.SURFACE_VARIABLE,
    "BYOO_SURFACE_FILE_BYTES",
    "BYOO_SURFACE_LOCK_WAIT",
    "BYOO_SURFACE_GIT_TIMEOUT",
)


def _started(
    environ: dict[str, str], argv: list[str] | None = None, *, preflight: bool = False
) -> list[Any]:
    """The start of the service over `environ`, as far as it goes (nothing is served), and what it wrote."""
    err = io.StringIO()
    served: list[Any] = []
    with (
        contextlib.redirect_stderr(err),
        mock.patch.object(sdk, "run_http", lambda *a: served.append(a)),
        mock.patch.object(sdk, "run_stdio", lambda *a: served.append(a)),
    ):
        entry.main(argv or [], environ, preflight=preflight)
    return [Line(line) for line in err.getvalue().splitlines()]


class _Provider(http.server.BaseHTTPRequestHandler):
    """A provider on this machine that answers as it was told: its status and its body."""

    status = 500
    body = b""

    def do_GET(self) -> None:  # noqa: N802 (the method's name is the protocol's)
        self.send_response(type(self).status)
        self.send_header("Content-Length", str(len(type(self).body)))
        self.end_headers()
        self.wfile.write(type(self).body)

    def log_message(self, *args: Any) -> None:
        return


@contextlib.contextmanager
def _provider(status: int, body: bytes):
    handler = type("Answer", (_Provider,), {"status": status, "body": body})
    server = http.server.HTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_address[1]}/keys"
    finally:
        server.shutdown()
        server.server_close()
        thread.join(5)


_RESOLVE = socket.getaddrinfo


def _only_literals(host: Any, *args: Any, **kwargs: Any) -> Any:
    """Name resolution that never asks a resolver: an address written out resolves, any name does not."""
    try:
        ipaddress.ip_address(host.strip("[]") if isinstance(host, str) else host)
    except ValueError:
        raise socket.gaierror(8, "no such host") from None
    return _RESOLVE(host, *args, **kwargs)


def _no_network(error: BaseException):
    async def create_server(self, *args: Any, **kwargs: Any) -> Any:
        raise error

    return mock.patch.object(asyncio.base_events.BaseEventLoop, "create_server", create_server)


def _unhandled(value: Any) -> list[Any]:
    """The line the service writes for a request its app let a failure out of."""
    stream = io.StringIO()
    handler = lines.handler(stream)
    root = logging.getLogger()
    root.addHandler(handler)
    before = logging.getLogRecordFactory()

    async def app(scope: Any, receive: Any, send: Any) -> None:
        raise ValueError(value)

    async def send(message: Any) -> None:
        return None

    try:
        lines.install()
        with contextlib.suppress(BaseException):
            asyncio.run(sdk._Caught(app)({"type": "http"}, None, send))
    finally:
        root.removeHandler(handler)
        logging.setLogRecordFactory(before)
    return [Line(line) for line in stream.getvalue().splitlines()]


@driver("mcp-start", values="names")
def mcp_start(value: Any) -> Iterable[Any]:
    with mock.patch.object(socket, "getaddrinfo", _only_literals):
        return _start_paths(value)


def _start_paths(value: Any) -> list[Any]:
    out: list[Any] = []
    folder = Path(tempfile.mkdtemp(dir=_START))
    for variable in VARIABLES:
        out += _started(hosted_env(folder, 8123, **{variable: value}))
    for flag in (
        "--instance",
        "--store",
        "--installed",
        "--bindings",
        "--entry",
        "--host",
        "--port",
    ):
        out += _started(hosted_env(folder, 8123), [flag, value])
    out += _started(hosted_env(folder, 8123), [value])
    out += _started({}, ["--surface", value, "--instance", value])
    out += _started({}, ["--instance", value])
    out += _started({"BYOO_SURFACE_OPERATOR": value})
    with _no_network(socket.gaierror(8, "no such host")):
        out += _started(hosted_env(folder, 8123, **{settings.HOST_VARIABLE: value}), preflight=True)
        out += _refused(lambda: sdk.bindable(value, 1))
    with _no_network(OSError(errno.EADDRNOTAVAIL, "not an address of this machine")):
        out += _started(hosted_env(folder, 8123, **{settings.HOST_VARIABLE: value}), preflight=True)
        out += _refused(lambda: sdk.bindable(value, 1))
    out += _refused(lambda: operator.read_bindings(value, "https://i"))
    out += _refused(lambda: operator.installed([value]))
    out += _refused(lambda: operator.installed(["surface_kit:" + value]))
    out += _refused(lambda: operator.named(value))
    with _empty_folder():
        out += _refused(lambda: operator.named(value + ":a"))
        out += _refused(lambda: operator.installed([value + ":a"]))
    out += _refused(lambda: oidc.fetch_json(value), FETCH)
    out += _refused(lambda: oidc.fetch_json("https://" + value), FETCH)
    for status, body in ((500, b""), (200, value.encode("utf-8", "surrogatepass")), (200, b"[1]")):
        with _provider(status, body) as url:
            out += _refused(lambda: oidc.fetch_json(url), FETCH)
    out += _refused(lambda: Service(started_crates(), value, value))
    out += _refused(lambda: Service(started_crates(), INSTANCE, value))
    out += _unhandled(value)
    return out


@contextlib.contextmanager
def _empty_folder():
    """The working directory an empty folder, as a container's is when its mount is not shared."""
    here = os.getcwd()
    with tempfile.TemporaryDirectory(prefix="byoo-surface-empty-") as empty:
        os.chdir(empty)
        try:
            yield
        finally:
            os.chdir(here)


# ---- the log lines ------------------------------------------------------------------------------------------


@driver("mcp-lines", values="names")
def mcp_lines(value: Any) -> Iterable[Any]:
    out: list[Any] = [Line(lines.one_line(value)), Line(lines.one_line("a " + value + " b", 100))]
    before = logging.getLogRecordFactory()
    try:
        for detail in (lines.FIXED, lines.FULL):
            lines.install(detail)
            for name in ("byoo_surface.mcp", "mcp.server.lowlevel.server", "uvicorn.error", value):
                for message, args in ((value, None), ("%s", (value,)), ("%d", (value,))):
                    stream = io.StringIO()
                    logging.makeLogRecord({})
                    record = logging.getLogRecordFactory()(
                        name, logging.ERROR, "p", 1, message, args, None
                    )
                    lines.handler(stream).handle(record)
                    out += [Line(line) for line in stream.getvalue().splitlines()]
                stream = io.StringIO()
                lines.handler(stream).handle(_with_exception(name, value))
                out += [Line(line) for line in stream.getvalue().splitlines()]
    finally:
        logging.setLogRecordFactory(before)
    return out


def _with_exception(name: str, value: Any) -> logging.LogRecord:
    try:
        raise ValueError(value)
    except ValueError:
        return logging.getLogRecordFactory()(
            name, logging.ERROR, "p", 1, "failed %s", (value,), sys.exc_info()
        )


# ---- the git store and the check for a change made outside ---------------------------------------------------


def _filename(value: str) -> str:
    """The value as the name of a file: a name takes no `/` or NUL, and at most 255 bytes of UTF-8."""
    name = value.replace("/", "_").replace("\0", "_")
    return name.encode("utf-8", "replace").decode("utf-8")[:60] or "_"


def _hold(root: Path, **settings_: Any):
    store = GitStore(root / "repos", **settings_)
    s = surface(
        kind_installed("crates"),
        bindings=bindings_for("crates", INSTANCE, ana=GRANTS),
        store=store,
    )
    begun = ops.call(s, ANA, INSTANCE, "surface.start", {"entry": "crates", "justification": "j"})
    assert type(begun).__name__ == "Admitted", begun
    return s


@driver("git-store", values="names")
def git_store(value: Any) -> Iterable[Any]:
    out: list[Any] = []
    with tempfile.TemporaryDirectory(prefix="byoo-surface-git-") as tmp:
        root = Path(tmp)
        for setting in ("file_bytes", "expanded_values", "lock_wait", "git_timeout", "checkout"):
            out += _refused(lambda: GitStore(root / "a", **{setting: value}))
        s = _hold(root)
        store = s.store
        for name, arguments in (
            ("surface.snapshot", {"name": value, "justification": "j"}),
            ("surface.snapshot-read", {"name": value}),
            ("surface.return", {"name": value, "justification": "j"}),
        ):
            out += call(s, name, arguments)
        out += _refused(lambda: store.keep_trial(INSTANCE, value, {}))
        out += _refused(lambda: store.kept_trial(INSTANCE, value))
        out += _refused(lambda: store.set_limits(file_bytes=value))
        out += _refused(lambda: store.set_limits(lock_wait=value))
        repo = store.repository(INSTANCE)
        head = str.__getitem__(value, slice(0, 50_000))
        out += _refused(lambda: repo.run("cat-file", "-p", head))
        out += _refused(lambda: repo.run("rev-parse", "--verify", "refs/" + head))
        out += _refused(lambda: repo.listing(head))
        out += _refused(lambda: repo.blobs([head]))
        out += _refused(lambda: repo.refs(head))
        args = ["git", value]
        hung = git._hung(args, 1.0)
        out += [git._flooded(args, 10).error, hung.error, git._made(hung, "a" * 40).error]
        out += [git._locked(Path(value), 1.0).error, git._locked(Path(value), 1.0, False).error]
        out += [git._taken(value, value).error, git._unreadable(Path(value), OSError(value)).error]
        at = repo.refs(git.STATE_REF)[git.STATE_REF]
        out += [git._after_stop(repo, at, hung).error]
        entry = store.open(INSTANCE).trajectory()[0]
        out += _refused(
            lambda: git._grouped([], [dataclasses.replace(entry, action=value, attachments=("a",))])
        )
        out += _refused(lambda: store.held_lock(INSTANCE)) if hasattr(store, "held_lock") else []
        for edit in (
            write_file(_filename(value), value),
            write_file("form/" + _filename(value) + ".md", value),
            write_file("state.json", value),
            write_file("settings.json", value),
        ):
            try:
                outsider(s, INSTANCE, root / "outsider", edit)
            except (OSError, subprocess.CalledProcessError, ValueError):
                continue
            out += call(s, "surface.state")
            session = s.session(ANA, INSTANCE)
            out += [outside.admit_outside(session, "j"), outside.return_to_written(session, "j")]
    return out


# ---- the exporter ---------------------------------------------------------------------------------------------


@driver("export-build", values="names")
def export_build(value: Any) -> Iterable[Any]:
    out: list[Any] = []
    s = started_crates()
    session = s.session(ANA, INSTANCE)
    reading = take(session)
    with tempfile.TemporaryDirectory(prefix="byoo-surface-export-") as tmp:

        def raising(_reading: Any) -> bytes:
            raise ValueError(value)

        def refusing(_session: Any) -> Any:
            raise Stop(SurfaceError("surface:raised", "found", "where", "required"))

        for further in (
            (Further(value, "text/plain", lambda r: b"x"),),
            (Further("again", "text/plain", raising),),
            (Further(manifest.NAME, "text/plain", lambda r: b"x"),),
        ):
            exporter = Exporter(s, ANA, tmp, further=further, wait=1.0)
            out += _refused(lambda: exporter.outputs(reading))
            out.append(exporter.put(reading))
        exporter = Exporter(s, ANA, tmp, wait=1.0)
        out.append(exporter.build(value))
        out.append(exporter.build(INSTANCE, value))
        out.append(exporter.observer(session, value))
        out.append(exporter.observer(s.session(ANA, INSTANCE), reading.version))
        out.append(Exporter(s, ANA, tmp, deliverable=refusing, wait=1.0).build(INSTANCE))
        out += _refused(lambda: take(session, refusing))
    return [x for x in out if x is not None]


ROWS: dict[str, list[tuple[str, str, str]]] = {
    "byoo_surface.cli.__main__": [
        ("<module>", "exception", "cli-main"),
    ],
    "byoo_surface.cli.local": [
        ("build", "refusal", "cli-main"),
        ("no_store_adapter", "refusal", "cli-main"),
        ("read_bindings", "refusal", "cli-main"),
        ("read_registry", "refusal", "cli-main"),
    ],
    "byoo_surface.cli.main": [
        ("_guard", "refusal", "cli-main"),
        ("_json_value", "exception", "cli-main"),
        ("_raised", "refusal", "cli-main"),
        ("_session", "refusal", "cli-main"),
    ],
    "byoo_surface.export.build": [
        ("Exporter._build", "reason", "export-build"),
        ("Exporter._put", "reason", "export-build"),
        ("Exporter.build", "reason", "export-build"),
        ("Exporter.observer", "reason", "export-build"),
        ("Exporter.outputs", "exception", "export-build"),
        ("_Held.__enter__", "exception", "export-build"),
    ],
    "byoo_surface.export.reading": [
        ("_got", "exception", "export-build"),
        ("take", "exception", "export-build"),
    ],
    "byoo_surface.forms": [
        ("MarkdownFrontMatter._file", "exception", "codec-write"),
        ("MarkdownFrontMatter._front_lines", "exception", "codec-write"),
        ("MarkdownFrontMatter._kept", "exception", "codec-write"),
        ("MarkdownFrontMatter._read", "exception", "codec-read"),
        ("MarkdownFrontMatter._write", "exception", "codec-write"),
        ("RdfTurtle._conflict", "exception", "codec-write"),
        ("RdfTurtle._grouped", "exception", "codec-write"),
        ("RdfTurtle._held", "exception", "codec-write"),
        ("RdfTurtle._parse", "exception", "codec-write"),
        ("RdfTurtle._parsed", "exception", "codec-read"),
        ("RdfTurtle._seen", "exception", "codec-read"),
        ("RdfTurtle._write", "exception", "codec-write"),
        ("_guard", "exception", "codec-write"),
        ("_plain", "exception", "codec-write"),
        ("_read_bounded", "exception", "codec-read"),
        ("_yaml", "exception", "codec-write"),
        ("plain", "exception", "codec-write"),
        ("resolve", "exception", "forms-settings"),
    ],
    "byoo_surface.layer.admission": [
        ("admit", "refusal", "layer-call-names"),
    ],
    "byoo_surface.layer.bulk": [
        ("_candidates", "refusal", "layer-call-data"),
        ("land", "refusal", "layer-call-data"),
    ],
    "byoo_surface.layer.bundle": [
        ("as_installed", "refusal", "layer-declared"),
        ("installed_of", "refusal", "layer-declared"),
    ],
    "byoo_surface.layer.catalogue": [
        ("problems", "refusal", "layer-declared"),
    ],
    "byoo_surface.layer.identity": [
        ("Bindings.__init__", "exception", "layer-named"),
        ("Bindings.bind", "refusal", "layer-named"),
    ],
    "byoo_surface.layer.memory": [
        ("MemoryStore._write", "exception", "layer-call-names"),
        ("MemoryStore._write_whole", "exception", "layer-call-names"),
    ],
    "byoo_surface.layer.migrate": [
        ("_look", "refusal", "layer-call-names"),
        ("migrate", "refusal", "layer-call-names"),
    ],
    "byoo_surface.layer.operations": [
        ("_kinds", "refusal", "layer-call-names"),
        ("_land", "refusal", "layer-call-names"),
        ("_need", "refusal", "layer-call-names"),
        ("_spec", "refusal", "layer-call-names"),
        ("act", "refusal", "layer-call-names"),
        ("call", "refusal", "layer-call-names"),
        ("read", "refusal", "layer-call-names"),
        ("start", "refusal", "layer-call-names"),
    ],
    "byoo_surface.layer.promote": [
        ("land", "refusal", "layer-call-data"),
    ],
    "byoo_surface.layer.refusals": [
        ("stop", "refusal", "layer-call-names"),
    ],
    "byoo_surface.layer.registry": [
        ("Registry.__init__", "exception", "layer-declared"),
        ("Registry.accepted", "refusal", "layer-declared"),
        ("Registry.load", "exception", "layer-named"),
        ("Registry.lookup", "refusal", "layer-declared"),
        ("_formed", "refusal", "layer-declared"),
        ("_problems", "refusal", "layer-declared"),
    ],
    "byoo_surface.layer.session": [
        ("Session.entry", "refusal", "layer-call-names"),
        ("Session.request", "refusal", "layer-call-names"),
        ("Session.settings", "refusal", "layer-call-names"),
        ("Surface.after_write", "reason", "layer-call-names"),
        ("refuse_kinds", "refusal", "layer-call-names"),
    ],
    "byoo_surface.layer.snapshot": [
        ("_finding", "exception", "layer-call-names"),
        ("_named", "refusal", "layer-call-names"),
        ("_pairing_of", "refusal", "layer-call-names"),
        ("return_to", "refusal", "layer-call-names"),
        ("take", "refusal", "layer-call-names"),
    ],
    "byoo_surface.layer.staleness": [
        ("_last_changes", "refusal", "layer-memory"),
    ],
    "byoo_surface.layer.store": [
        ("apply_limits", "refusal", "layer-named"),
        ("limits_from", "refusal", "layer-named"),
    ],
    "byoo_surface.layer.trials": [
        ("_trial", "exception", "layer-call-names"),
        ("kept", "refusal", "layer-call-names"),
    ],
    "byoo_surface.layer.wiring": [
        ("joined", "exception", "layer-named"),
    ],
    "byoo_surface.mcp.__main__": [
        ("_bindable", "exception", "mcp-start"),
        ("_refused", "reply", "mcp-start"),
        ("_start_failures", "exception", "mcp-start"),
        ("main", "reply", "mcp-start"),
        ("store_limits", "exception", "mcp-start"),
    ],
    "byoo_surface.mcp.lines": [
        ("_Line.format", "reply", "mcp-lines"),
        ("_shown", "reply", "mcp-lines"),
        ("bounded", "reply", "mcp-lines"),
    ],
    "byoo_surface.mcp.oidc": [
        ("_fetch_once", "exception", "mcp-start"),
        ("fetch_json", "exception", "mcp-start"),
    ],
    "byoo_surface.mcp.operator": [
        ("_in_empty_folder", "reply", "mcp-start"),
        ("installed", "exception", "mcp-start"),
        ("named", "exception", "mcp-start"),
        ("read_bindings", "exception", "mcp-start"),
        ("token_hook", "exception", "mcp-start"),
    ],
    "byoo_surface.mcp.sdk": [
        ("_Caught.__call__", "exception", "mcp-start"),
        ("bindable", "exception", "mcp-start"),
    ],
    "byoo_surface.mcp.server": [
        ("Service.__init__", "exception", "mcp-start"),
        ("Service._found", "exception", "mcp-start"),
    ],
    "byoo_surface.mcp.settings": [
        ("_Parser.error", "exception", "mcp-start"),
        ("_bind_host", "exception", "mcp-start"),
        ("_entries", "exception", "mcp-start"),
        ("_grace", "exception", "mcp-start"),
        ("_log_detail", "exception", "mcp-start"),
        ("_no_wildcard", "exception", "mcp-start"),
        ("_port_number", "exception", "mcp-start"),
        ("_shown_entry", "reply", "mcp-start"),
        ("_switch", "exception", "mcp-start"),
        ("_url_host", "exception", "mcp-start"),
        ("naming", "exception", "mcp-start"),
        ("resolve", "exception", "mcp-start"),
    ],
    "byoo_surface.stores.git": [
        ("GitStore._check_tag", "refusal", "git-store"),
        ("GitStore._commit", "refusal", "git-store"),
        ("GitStore._move", "exception", "git-store"),
        ("GitStore._pin", "exception", "git-store"),
        ("GitStore._stable_refs", "exception", "git-store"),
        ("GitStore.held_lock", "exception", "git-store"),
        ("GitStore.keep_trial", "exception", "git-store"),
        ("GitStore.set_limits", "refusal", "git-store"),
        ("GitStore.settings", "exception", "git-store"),
        ("GitStore.use_forms", "refusal", "git-store"),
        ("Repository.blobs", "exception", "git-store"),
        ("Repository.ensure", "exception", "git-store"),
        ("Repository.listing", "exception", "git-store"),
        ("Repository.raw", "exception", "git-store"),
        ("Repository.run", "exception", "git-store"),
        ("_after_stop", "refusal", "git-store"),
        ("_flooded", "refusal", "git-store"),
        ("_grouped", "exception", "git-store"),
        ("_hung", "refusal", "git-store"),
        ("_limited", "exception", "git-store"),
        ("_lock_under", "exception", "git-store"),
        ("_locked", "refusal", "git-store"),
        ("_made", "refusal", "git-store"),
        ("_ref_lock", "exception", "git-store"),
        ("_taken", "refusal", "git-store"),
        ("_unreadable", "refusal", "git-store"),
    ],
    "byoo_surface.stores.outside": [
        ("_entry", "refusal", "git-store"),
        ("_found", "refusal", "git-store"),
        ("_outside_state", "refusal", "git-store"),
        ("reported", "refusal", "git-store"),
        ("return_to_written", "refusal", "git-store"),
    ],
}
"""Every place of the surface that builds a text, by module: its function (or `Class.method`), the kind of text it
builds and the driver that reaches it. A new producer in the source that is not here fails
`test_surface_bounded.py::test_every_producer_of_the_surface_is_registered`."""

MERGED = {
    ("byoo_surface.layer.operations", "_kinds"),
    ("byoo_surface.layer.session", "Session.request"),
    ("byoo_surface.layer.session", "refuse_kinds"),
    ("byoo_surface.stores.git", "GitStore.held_lock"),
}
"""Producers of the surface at the head of the integration branch that an older tree does not have yet: a row for
one is registered only where the function exists, so the table fits both."""


def register_all() -> None:
    for module, rows in ROWS.items():
        keep = [r for r in rows if (module, r[0]) not in MERGED or code_of(module, r[0])]
        register_rows(PACKAGE, module, keep)


register_all()
