"""The MCP entry point's settings: every option has an environment variable (design 12.1, the environment
reference).

The hosted form is configured by environment alone; the options are for local use and for tests. Each setting
is its option when given, else its environment variable, else its default. `OPTIONS` is the one table: the
parser is built from it and the design's environment reference states it. A switch (`--http`,
`--test-identities`) is on when its option is given or its variable is `1`, `true`, `yes` or `on`; any other
value but empty, `0`, `false`, `no` or `off` is refused.

`resolve` checks the settings together and refuses, with one line naming the setting, what cannot start
safely (fail closed): the hosted form needs the resource URL, the issuer, a store root and a binding file
(unless an operator's surface reference supplies the surface), every URL https (or http on the local host),
test identities only on a resource whose host is a name reserved for tests or the local machine, and the
full log detail only with the resource and the bind address on the local machine, and a published URL (the
resource, the issuer) with no user name, password, query or fragment.
"""

from __future__ import annotations

import argparse
import ipaddress
import os
import re
import unicodedata
from collections.abc import Iterator, Mapping, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from urllib.parse import urlsplit

from pydantic import AnyHttpUrl, ValidationError

from byoo_surface.mcp import lines
from byoo_surface.mcp.identity import ACTOR_VARIABLE
from byoo_surface.mcp.oidc import KEY_GRACE, loopback, secure_url, url_host

SURFACE_VARIABLE = "BYOO_SURFACE_OPERATOR"
INSTALLED_VARIABLE = "BYOO_SURFACE_INSTALLED"
STORE_VARIABLE = "BYOO_SURFACE_STORE"
EXPORT_VARIABLE = "BYOO_SURFACE_EXPORT"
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

NUMBER_TEXT_LIMIT = 16
"""The longest text a number setting (a port, the key grace) may have, however many leading zeros: a longer
text is refused as too long before it is read as a number."""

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
        "the installed pairings, each the name of an installed entry or a `module:attribute` reference, comma-separated",
    ),
    Option("--store", STORE_VARIABLE, None, "the git store's root directory (hosted: required)"),
    Option(
        "--export",
        EXPORT_VARIABLE,
        None,
        "the folder the data product is kept in, rebuilt after every landing; none: the folder next to "
        "the store root, named after it with `-products` added",
    ),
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


PORT_TEXT = f"{PORT_VARIABLE} (--port) is a port number from 0 to 65535"


class _Parser(argparse.ArgumentParser):
    def error(self, message: str):
        """A refusal of the command line, naming at most an option of the service: what was typed is never
        repeated (argparse's own text carries it), so a value given by mistake is not shown."""
        for fixed in (PORT_TEXT, _unusable(PORT_VARIABLE)):
            if fixed in message:
                raise SettingsError(fixed)
        known = self._option_string_actions
        named = sorted(
            {t for t in re.findall(r"--[A-Za-z0-9][A-Za-z0-9_-]*", message) if t in known}
        )
        shown = f" ({', '.join(named)})" if named else ""
        raise SettingsError(f"the command line is not understood{shown}: see --help")


def _unusable(variable: str) -> str:
    return f"{variable} holds a character that cannot be printed or used"


def _number_text(text: str) -> str | None:
    """`text` without the spaces around it if it is a run of ASCII digits within `NUMBER_TEXT_LIMIT` (a
    leading zero counts as a digit), else `None`: the one rule for the text of a number setting."""
    t = text.strip(" ")
    if len(t) > NUMBER_TEXT_LIMIT or not (t.isascii() and t.isdigit()):
        return None
    return t


def _port_number(text: str) -> int:
    if not _usable(text):
        raise argparse.ArgumentTypeError(_unusable(PORT_VARIABLE))
    t = _number_text(text)
    if t is None or int(t) > 65535:
        raise argparse.ArgumentTypeError(PORT_TEXT)
    return int(t)


def _switch(option: Option, environ: Mapping[str, str]) -> bool:
    raw = environ.get(option.variable, "")
    if not _usable(raw):
        raise SettingsError(_unusable(option.variable))
    value = raw.strip(" ").lower()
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
        allow_abbrev=False,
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
    export: str | None = None


def _listed(value: str | None) -> tuple[str, ...] | None:
    if value is None:
        return None
    got = tuple(v.strip() for v in value.split(",") if v.strip())
    return got or None


DOTS = ("\u3002", "\uff0e", "\uff61")
"""Characters that IDNA reads as a label separator: a name written with them is the dotted name."""


def _name(host: str) -> str:
    name = unicodedata.normalize("NFKC", host).lower()
    for dot in DOTS:
        name = name.replace(dot, ".")
    return name.rstrip(".")


def _local_machine(name: str) -> bool:
    return loopback(name)


def on_local_machine(host: str | None) -> bool:
    """Whether `host` is the local machine itself (`oidc.loopback`, the one test every check uses)."""
    return loopback(host)


def reserved_for_tests(host: str | None) -> bool:
    """Whether `host` is a name reserved for tests or the local machine (never a hosted service's)."""
    if not host:
        return False
    name = _name(host)
    return name.endswith(RESERVED_SUFFIXES) or _local_machine(name)


def placeholder_host(host: str | None) -> bool:
    """Whether `host` is reserved for tests but is not the local machine itself.

    Such a name (under .test, .localhost, .invalid or .example, or example.com, example.net or example.org
    and their subdomains) is never a real service's or a real issuer's: a hosted service that names one
    would start and refuse every token.
    """
    name = _name(host or "")
    if any(name == domain or name.endswith("." + domain) for domain in EXAMPLE_DOMAINS):
        return True
    return reserved_for_tests(host) and not _local_machine(name)


def _carries_more_than_a_place(value: str) -> bool:
    """Whether the URL holds a user name or password (an `@` in its authority), a query or a fragment."""
    parts = urlsplit(value)
    return "@" in parts.netloc or "?" in value or "#" in value


def _url_host(value: str, variable: str) -> str:
    """The host of the URL setting `value`; `SettingsError` naming `variable` if it is not a usable URL."""
    if any(c.isspace() or not (c.isprintable() or c in JOINERS) for c in value):
        raise SettingsError(f"{variable} holds a space or a character that cannot be printed")
    try:
        parts = urlsplit(value)
        port = parts.port
    except ValueError:
        raise SettingsError(f"{variable} is not a URL with a usable host and port") from None
    if parts.netloc.rpartition("@")[2].endswith(":"):
        raise SettingsError(f"{variable} names a port that is not a number")
    if port == 0:
        raise SettingsError(f"{variable} names port 0, which no client can reach")
    host = parts.hostname
    if not host:
        raise SettingsError(f"{variable} names no host")
    if "%" in host:
        raise SettingsError(
            f"{variable} names a host with a percent sign (a zone id or an escaped character): "
            "give the plain host"
        )
    if host.isascii() and any(c in JOINERS for c in value):
        raise SettingsError(f"{variable} holds a joiner outside an internationalised host")
    if "\\" in value:
        raise SettingsError(
            f"{variable} holds a backslash, which URL parsers read differently: give a plain URL"
        )
    try:
        AnyHttpUrl(value)
    except (ValidationError, ValueError):
        kind = "internationalised name" if not host.isascii() else "host name or address"
        raise SettingsError(
            f"{variable} names a host the service's URL parser refuses: not a valid {kind}"
        ) from None
    checked = url_host(value)
    if checked is None:
        raise SettingsError(
            f"{variable} names a host that is not a host name, an address or an internationalised name "
            "as the service's URL parser reads it"
        )
    return checked


UNUSABLE_CATEGORIES = ("Cc", "Cs", "Zl", "Zp")
"""Control characters, lone surrogates, line and paragraph separators: never in a setting's value."""

BIDI_CONTROLS = frozenset("\u200e\u200f\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069")
"""Characters that reorder text as it is shown: never in a setting's value."""


def _usable(value: str) -> bool:
    return not any(
        c in BIDI_CONTROLS or unicodedata.category(c) in UNUSABLE_CATEGORIES for c in value
    )


LABEL = r"[A-Za-z0-9_](?:[A-Za-z0-9_-]{0,61}[A-Za-z0-9_])?"
NAME = rf"(?:\[[0-9A-Fa-f:.]+\]|{LABEL}(?:\.{LABEL})*\.?)"
HOST_ENTRY = re.compile(rf"{NAME}(?::([0-9]{{1,5}}))?")
ORIGIN_ENTRY = re.compile(rf"(https?)://{NAME}(?::([0-9]{{1,5}}))?", re.IGNORECASE)
DEFAULT_PORTS = {"http": "80", "https": "443"}


def _shown_entry(piece: str) -> str:
    """An allowed host or origin as a refusal shows it: never a user name or password, one bounded line."""
    if "@" in piece:
        return "an entry with a user name or password"
    return f"'{lines.one_line(piece, 100)}'"


def _entries(value: str | None, variable: str, origins: bool) -> tuple[str, ...] | None:
    """The allowed hosts or origins of `value`, each checked: a host is `name` or `name:port`, an origin
    `scheme://name[:port]`; an empty entry, a duplicate or anything else is refused naming `variable`."""
    if value is None or not value.strip():
        return None
    form = "each origin is scheme://name[:port]" if origins else "each host is name or name:port"
    pieces = tuple(p.strip() for p in value.split(","))
    _no_wildcard(pieces, variable)
    seen: set[str] = set()
    for piece in pieces:
        if not piece:
            raise SettingsError(f"{variable} holds an empty entry: {form}")
        match = (ORIGIN_ENTRY if origins else HOST_ENTRY).fullmatch(piece)
        port = match.groups()[-1] if match else None
        if match is None or (port is not None and int(port) > 65535):
            raise SettingsError(f"{variable} holds {_shown_entry(piece)}: {form}")
        key = piece.lower()
        if origins:
            scheme = key.split("://", 1)[0]
            default = ":" + DEFAULT_PORTS[scheme]
            key = key.removesuffix(default)
        if key in seen:
            raise SettingsError(f"{variable} holds {_shown_entry(piece)} twice: {form}")
        seen.add(key)
    return pieces


def _bind_host(host: str) -> str:
    """The bind address `host`, checked: an IP address, or a host name of letters, digits, hyphens and
    underscores in labels of 1 to 63 (an internationalised name is taken in its IDNA form)."""
    try:
        ipaddress.ip_address(host)
        return host
    except ValueError:
        pass
    refused = SettingsError(
        f"{HOST_VARIABLE} is not an address or host name the service can bind "
        "(an IP address, or a host name in labels of 1 to 63 letters, digits and hyphens)"
    )
    try:
        name = host.encode("idna").decode("ascii")
    except UnicodeError:
        raise refused from None
    if len(name.rstrip(".")) > 253 or not re.fullmatch(rf"{LABEL}(?:\.{LABEL})*\.?", name):
        raise refused
    if any(label.startswith("-") or label.endswith("-") for label in name.rstrip(".").split(".")):
        raise refused
    return host


def _grace(value: str | None) -> int:
    text = _number_text(value or "")
    if text is None:
        if len((value or "").strip(" ")) > NUMBER_TEXT_LIMIT:
            raise SettingsError(
                f"{KEY_GRACE_VARIABLE} is a number of at most {NUMBER_TEXT_LIMIT} characters"
            )
        raise SettingsError(f"{KEY_GRACE_VARIABLE} is a whole number of seconds, 0 upward")
    if int(text) > KEY_GRACE_CAP:
        raise SettingsError(f"{KEY_GRACE_VARIABLE} is at most {KEY_GRACE_CAP} seconds")
    return int(text)


def _no_wildcard(values: tuple[str, ...] | None, variable: str) -> None:
    if values and any("*" in v for v in values):
        raise SettingsError(
            f"{variable} holds a wildcard: name each host or origin answered, a wildcard is never taken"
        )


def _log_detail(value: str | None) -> str:
    if value not in lines.DETAILS:
        raise SettingsError(f"{LOG_DETAIL_VARIABLE} is `fixed` (the default) or `full`")
    return value


def resolve(given: argparse.Namespace) -> Settings:
    """The checked settings of the parsed options `given`; `SettingsError` names the first that fails."""
    for o in OPTIONS:
        value = getattr(given, o.flag[2:].replace("-", "_"), None)
        if isinstance(value, str) and not _usable(value):
            raise SettingsError(_unusable(o.variable))
    s = Settings(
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
        host=_bind_host(given.host),
        port=given.port,
        allowed_hosts=_entries(given.allowed_hosts, ALLOWED_HOSTS_VARIABLE, origins=False),
        allowed_origins=_entries(given.allowed_origins, ALLOWED_ORIGINS_VARIABLE, origins=True),
        test_identities=bool(given.test_identities),
        key_grace=_grace(given.key_grace_seconds),
        log_detail=_log_detail(given.log_detail),
        export=given.export or None,
    )
    if not s.instance:
        raise SettingsError(f"the instance is required: --instance or {INSTANCE_VARIABLE}")
    if s.surface is None and not s.installed:
        raise SettingsError(
            f"name the surface (--surface or {SURFACE_VARIABLE}) or the installed pairings "
            f"(--installed or {INSTALLED_VARIABLE})"
        )
    if not s.http:
        if s.test_identities:
            raise SettingsError(f"{TEST_IDENTITIES_VARIABLE} applies to the hosted form only")
        return s
    if s.actor is not None:
        raise SettingsError(
            f"--actor or {ACTOR_VARIABLE} is the local form's: hosted, each call's identity is its token's"
        )
    urls = (
        (s.resource, "--resource", RESOURCE_VARIABLE),
        (s.issuer, "--issuer", ISSUER_VARIABLE),
        (s.jwks_url, None, JWKS_VARIABLE),
    )
    hosts: list[tuple[str, str]] = []
    for value, flag, variable in urls:
        if value is None:
            if flag is None:
                continue
            raise SettingsError(f"the hosted form needs {flag} or {variable}")
        hosts.append((_url_host(value, variable), variable))
        if not secure_url(value):
            raise SettingsError(f"{variable} must be an https URL (or http on the local host)")
    if s.jwks_url is not None and "@" in urlsplit(s.jwks_url).netloc:
        raise SettingsError(
            f"{JWKS_VARIABLE} holds a user name or password: give the URL with none"
        )
    if s.jwks_url is not None and s.token_hook is not None:
        raise SettingsError(f"give {JWKS_VARIABLE} or {TOKEN_HOOK_VARIABLE}, not both")
    if s.surface is None:
        if s.store is None:
            raise SettingsError(f"the hosted form needs a store root: --store or {STORE_VARIABLE}")
        if s.bindings is None:
            raise SettingsError(
                f"the hosted form needs a binding file: --bindings or {BINDINGS_VARIABLE}"
            )
    if not s.test_identities:
        for host, variable in hosts:
            if placeholder_host(host):
                raise SettingsError(
                    f"{variable} names the host {host!r}, reserved for tests and examples: "
                    f"give the real one (or turn on {TEST_IDENTITIES_VARIABLE} for a disposable test service)"
                )
    for value, variable in ((s.resource, RESOURCE_VARIABLE), (s.issuer, ISSUER_VARIABLE)):
        if value is not None and _carries_more_than_a_place(value):
            raise SettingsError(
                f"{variable} is published to every client: give a URL with no user name, "
                "password, query or fragment"
            )
    if s.test_identities and not reserved_for_tests(url_host(s.resource or "")):
        raise SettingsError(
            f"{TEST_IDENTITIES_VARIABLE} needs a resource whose host is reserved for tests "
            "(localhost, a loopback address, or a name under .test, .localhost, .invalid or .example)"
        )
    if s.log_detail == lines.FULL and not (
        loopback(url_host(s.resource or "")) and loopback(s.host)
    ):
        raise SettingsError(
            f"{LOG_DETAIL_VARIABLE}=full shows what requests carry: only with the resource and the "
            f"bind address ({HOST_VARIABLE}) both on the local machine (localhost or a loopback address)"
        )
    return s


def settings(
    argv: Sequence[str] | None = None, environ: Mapping[str, str] | None = None
) -> Settings:
    """Parse `argv` over `environ` and check the result."""
    return resolve(parser(environ).parse_args(argv))
