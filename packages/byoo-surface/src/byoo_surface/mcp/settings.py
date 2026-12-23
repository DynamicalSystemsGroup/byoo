"""The MCP entry point's settings: every option has an environment variable (design 12.4). Checks not yet built."""

from __future__ import annotations

import argparse
import os
from collections.abc import Iterator, Mapping, Sequence
from contextlib import contextmanager
from dataclasses import dataclass

from pydantic import AnyHttpUrl, ValidationError

from byoo_surface.mcp import lines
from byoo_surface.mcp.identity import ACTOR_VARIABLE
from byoo_surface.mcp.oidc import KEY_GRACE

SURFACE_VARIABLE = "BYOO_SURFACE_OPERATOR"
INSTALLED_VARIABLE = "BYOO_SURFACE_INSTALLED"
STORE_VARIABLE = "BYOO_SURFACE_STORE"
BINDINGS_VARIABLE = "BYOO_SURFACE_BINDINGS"
INSTANCE_VARIABLE = "BYOO_SURFACE_INSTANCE"
ENTRY_VARIABLE = "BYOO_SURFACE_ENTRY"
HTTP_VARIABLE = "BYOO_SURFACE_HTTP"
RESOURCE_VARIABLE = "BYOO_SURFACE_RESOURCE"
ISSUER_VARIABLE = "BYOO_SURFACE_ISSUER"
JWKS_VARIABLE = "BYOO_SURFACE_JWKS_URL"
TOKEN_HOOK_VARIABLE = "BYOO_SURFACE_TOKEN_HOOK"
HOST_VARIABLE = "BYOO_SURFACE_HOST"
PORT_VARIABLE = "BYOO_SURFACE_PORT"
ALLOWED_HOSTS_VARIABLE = "BYOO_SURFACE_ALLOWED_HOSTS"
ALLOWED_ORIGINS_VARIABLE = "BYOO_SURFACE_ALLOWED_ORIGINS"
TEST_IDENTITIES_VARIABLE = "BYOO_SURFACE_TEST_IDENTITIES"
KEY_GRACE_VARIABLE = "BYOO_SURFACE_KEY_GRACE_SECONDS"
LOG_DETAIL_VARIABLE = "BYOO_SURFACE_LOG_DETAIL"

KEY_GRACE_CAP = 86400
"""The largest key grace taken, in seconds (one day); a larger one stops the service."""

KEY_GRACE_WARNING = 3600
"""A key grace above this many seconds starts the service with a warning line."""

ON = frozenset({"1", "true", "yes", "on"})
OFF = frozenset({"", "0", "false", "no", "off"})

RESERVED_SUFFIXES = (".test", ".localhost", ".invalid", ".example")
"""Top-level names reserved for tests and the local machine (RFC 2606, RFC 6761): never a hosted service's."""

EXAMPLE_DOMAINS = ("example.com", "example.net", "example.org")
"""Second-level names reserved for examples (RFC 2606): a placeholder for an operator, never for tests."""

JOINERS = frozenset("\u200c\u200d")
"""The joiners IDNA2008 allows in a host label in some contexts; the URL parser the service runs with (the
SDK's, pydantic's) decides where, so a host it would refuse later is refused at start, by name."""


@dataclass(frozen=True)
class Option:
    """One setting: its option, its environment variable, its default, whether a switch, and its meaning."""

    flag: str
    variable: str
    default: str | None
    meaning: str
    switch: bool = False


OPTIONS: tuple[Option, ...] = (
    Option(
        "--surface",
        SURFACE_VARIABLE,
        None,
        "the operator's surface as `module:attribute` (a `Surface`, or a callable returning one); "
        "when given, the store, installed pairings and binding file are not read",
    ),
    Option(
        "--installed",
        INSTALLED_VARIABLE,
        None,
        "the installed pairings, `module:attribute` references, comma-separated",
    ),
    Option("--store", STORE_VARIABLE, None, "the git store's root directory (hosted: required)"),
    Option(
        "--bindings",
        BINDINGS_VARIABLE,
        None,
        "the operator's binding file, JSON (hosted: required)",
    ),
    Option("--instance", INSTANCE_VARIABLE, None, "the instance served (required)"),
    Option("--entry", ENTRY_VARIABLE, None, "the installed pairing of an instance not yet started"),
    Option("--actor", ACTOR_VARIABLE, None, "the local actor (stdio only; never read hosted)"),
    Option("--http", HTTP_VARIABLE, None, "serve the hosted form (streamable HTTP)", switch=True),
    Option(
        "--resource",
        RESOURCE_VARIABLE,
        None,
        "the service's own URL: the audience a token must name (hosted: required)",
    ),
    Option(
        "--issuer",
        ISSUER_VARIABLE,
        None,
        "the OpenID Connect provider's issuer URL (hosted: required)",
    ),
    Option(
        "--jwks-url",
        JWKS_VARIABLE,
        None,
        "the provider's key set URL; unset, read from the issuer's discovery document",
    ),
    Option(
        "--token-hook",
        TOKEN_HOOK_VARIABLE,
        None,
        "an operator's own token hook, `module:attribute`, in place of the built-in verifier",
    ),
    Option(
        "--key-grace-seconds",
        KEY_GRACE_VARIABLE,
        str(KEY_GRACE),
        "seconds past the key set's time to live (600 s, fixed) that held keys still verify while the "
        "issuer cannot be reached; 0 fails closed at once; a whole number from 0 to 86400, "
        "warned above 3600",
    ),
    Option("--host", HOST_VARIABLE, "127.0.0.1", "the address the service binds"),
    Option("--port", PORT_VARIABLE, "8000", "the port the service binds"),
    Option(
        "--allowed-hosts",
        ALLOWED_HOSTS_VARIABLE,
        None,
        "the Host header values answered, comma-separated; unset, the resource URL's own host only",
    ),
    Option(
        "--allowed-origins",
        ALLOWED_ORIGINS_VARIABLE,
        None,
        "the Origin header values answered, comma-separated; unset, the resource URL's own origin only",
    ),
    Option(
        "--test-identities",
        TEST_IDENTITIES_VARIABLE,
        None,
        "accept tokens marked as test identities: disposable environments only, on a resource whose "
        "host is reserved for tests",
        switch=True,
    ),
    Option(
        "--log-detail",
        LOG_DETAIL_VARIABLE,
        lines.FIXED,
        "what a log record shows: `fixed` (the default: the service's own fixed messages, and for any other "
        "logger an event name and exception class names, never a value a request carried) or `full` "
        "(every record, bounded; a loopback resource only, announced at start)",
    ),
)
"""Every option of the entry point, with its environment variable: the one table (the design states it)."""


class SettingsError(ValueError):
    """A setting the service cannot start with; its text is one line naming the setting."""


@contextmanager
def naming(variable: str) -> Iterator[None]:
    """Any failure inside the block, as one `SettingsError` that names `variable` (if it does not already)."""
    try:
        yield
    except SettingsError as exc:
        if variable in str(exc):
            raise
        raise SettingsError(f"{variable}: {exc}") from None
    except Exception as exc:
        raise SettingsError(f"{variable}: {type(exc).__name__}: {exc}") from exc


class _Parser(argparse.ArgumentParser):
    def error(self, message: str):
        raise SettingsError(message)


def _port_number(text: str) -> int:
    t = text.strip()
    if not (t.isascii() and t.isdigit()) or len(t) > 5 or int(t) > 65535:
        raise argparse.ArgumentTypeError(
            f"{PORT_VARIABLE} (--port) is a port number from 0 to 65535"
        )
    return int(t)


def _switch(option: Option, environ: Mapping[str, str]) -> bool:
    raw = environ.get(option.variable, "")
    value = raw.strip().lower()
    if value in ON:
        return True
    if value in OFF and (value or not raw):
        return False
    raise SettingsError(
        f"{option.variable} is a switch: 1, true, yes or on, or 0, false, no or off"
    )


def parser(environ: Mapping[str, str] | None = None) -> argparse.ArgumentParser:
    """The entry point's options, each defaulting to its environment variable, then to its default."""
    env = os.environ if environ is None else environ
    p = _Parser(
        prog="python -m byoo_surface.mcp",
        description="Serve one instance of a surface over MCP. Every option has an environment "
        "variable (shown); the option wins.",
    )
    for o in OPTIONS:
        dest = o.flag[2:].replace("-", "_")
        if o.switch:
            p.add_argument(
                o.flag, dest=dest, action="store_true", default=_switch(o, env), help=o.variable
            )
            continue
        p.add_argument(
            o.flag,
            dest=dest,
            default=env.get(o.variable) or o.default,
            type=_port_number if o.flag == "--port" else str,
            help=f"{o.meaning} [{o.variable}]",
        )
    return p


@dataclass(frozen=True)
class Settings:
    """The settings of one start of the service, checked together."""

    surface: str | None
    installed: tuple[str, ...]
    store: str | None
    bindings: str | None
    instance: str
    entry: str | None
    actor: str | None
    http: bool
    resource: str | None
    issuer: str | None
    jwks_url: str | None
    token_hook: str | None
    host: str
    port: int
    allowed_hosts: tuple[str, ...] | None
    allowed_origins: tuple[str, ...] | None
    test_identities: bool
    key_grace: int
    log_detail: str = lines.FIXED


def _listed(value: str | None) -> tuple[str, ...] | None:
    if value is None:
        return None
    got = tuple(v.strip() for v in value.split(",") if v.strip())
    return got or None


def on_local_machine(host: str | None) -> bool:
    return False


def reserved_for_tests(host: str | None) -> bool:
    return False


def placeholder_host(host: str | None) -> bool:
    return False


def _grace(value: str | None) -> int:
    text = (value or "").strip()
    return int(text) if text.isdigit() and len(text) < 10 else KEY_GRACE


def resolve(given: argparse.Namespace) -> Settings:
    """The settings of the parsed options `given`, unchecked but for a URL the URL parser cannot read."""
    for variable, value in (
        (RESOURCE_VARIABLE, given.resource),
        (ISSUER_VARIABLE, given.issuer),
        (JWKS_VARIABLE, given.jwks_url),
    ):
        if value:
            if "\\" in value:
                raise SettingsError(f"{variable} is not a URL")
            try:
                AnyHttpUrl(value)
            except (ValidationError, ValueError):
                raise SettingsError(f"{variable} is not a URL") from None
    return Settings(
        surface=given.surface or None,
        installed=_listed(given.installed) or (),
        store=given.store or None,
        bindings=given.bindings or None,
        instance=given.instance or "",
        entry=given.entry or None,
        actor=given.actor or None,
        http=bool(given.http),
        resource=given.resource or None,
        issuer=given.issuer or None,
        jwks_url=given.jwks_url or None,
        token_hook=given.token_hook or None,
        host=given.host,
        port=given.port,
        allowed_hosts=_listed(given.allowed_hosts),
        allowed_origins=_listed(given.allowed_origins),
        test_identities=bool(given.test_identities),
        key_grace=_grace(given.key_grace_seconds),
        log_detail=given.log_detail or lines.FIXED,
    )


def settings(
    argv: Sequence[str] | None = None, environ: Mapping[str, str] | None = None
) -> Settings:
    """Parse `argv` over `environ` and check the result."""
    return resolve(parser(environ).parse_args(argv))
