"""Start an MCP service over one instance of a surface, from its settings (design 12.1).

    python -m byoo_surface.mcp                                  every setting from the environment
    python -m byoo_surface.mcp --surface MODULE:ATTRIBUTE --instance NAME [--actor NAME]      local, stdio
    python -m byoo_surface.mcp --http --installed MODULE:ATTRIBUTE --store DIR --bindings FILE
        --instance NAME --resource URL --issuer URL [--jwks-url URL] [--host HOST] [--port PORT]

Every option has an environment variable (`settings.OPTIONS`; `--help` shows them), and the option wins over
the variable, the variable over the default. The hosted form (`--http`, `BYOO_SURFACE_HTTP=1`) is meant to be
configured by environment alone: the store root, the installed pairings, the binding file, the resource URL
(the audience a token must name), the issuer; each call's identity comes from its bearer token, verified
against the issuer's published keys (`oidc.Verifier`) or by an operator's own `--token-hook`. Over stdio (the
local form, the default) the actor is `--actor`, then `BYOO_SURFACE_ACTOR`. In both forms the store's read
limits come from the variables `BYOO_SURFACE_FILE_BYTES`, `BYOO_SURFACE_EXPANDED_VALUES`,
`BYOO_SURFACE_LOCK_WAIT` and `BYOO_SURFACE_GIT_TIMEOUT` (the wall-clock limit of each git process) when set
(`store_limits`).

A setting the service cannot start with stops it before it serves, with one line naming the setting and exit
status 2. The line written at start names what is served and never a token or credential (`operator`). A
server that cannot take its address ends with `cannot serve on <address>`, and one whose application failed
to start (its lifespan raised) with `cannot start: the application's startup failed`: each one line, exit
status 2, nothing of what failed.
"""

from __future__ import annotations

import os
import sys
from collections.abc import Iterator, Mapping, Sequence
from contextlib import contextmanager

from byoo_surface.layer.refusals import Stop
from byoo_surface.layer.session import Surface
from byoo_surface.layer.store import apply_limits, limits_from
from byoo_surface.mcp import lines, operator, sdk, server
from byoo_surface.mcp.lines import one_line
from byoo_surface.mcp.settings import (
    ENTRY_VARIABLE,
    HOST_VARIABLE,
    INSTANCE_VARIABLE,
    ISSUER_VARIABLE,
    PORT_VARIABLE,
    RESOURCE_VARIABLE,
    TOKEN_HOOK_VARIABLE,
    Settings,
    SettingsError,
    naming,
    parser,
    resolve,
)

__all__ = ["main", "parser"]

PROGRAM = "byoo_surface.mcp"

REFUSED = 2
"""The exit status of every start the settings stop: one line, naming the setting, no traceback."""


@contextmanager
def _start_failures() -> Iterator[None]:
    """Any other failure before serving, as a `SettingsError`: so it is written as one line too."""
    try:
        yield
    except SettingsError:
        raise
    except Exception as exc:
        raise SettingsError(f"cannot start: {type(exc).__name__}: {exc}") from exc


def _refused(message: str) -> int:
    print(one_line(f"{PROGRAM}: {message}"), file=sys.stderr, flush=True)
    return REFUSED


def store_limits(surface: Surface, environ: Mapping[str, str]) -> None:
    """Give the surface's store the read limits the environment sets; an invalid variable, or one set for a
    store that takes no limits, stops the entry point with one line naming the variable."""
    try:
        apply_limits(surface.store, limits_from(environ), "the surface's store")
    except Stop as stopped:
        raise SystemExit(
            f"{stopped.error.found} ({stopped.error.where})"
        ) from None  # shown by its producer


def main(
    argv: Sequence[str] | None = None,
    environ: Mapping[str, str] | None = None,
    *,
    preflight: bool = False,
) -> int:
    """Start the service; `REFUSED` with one line if a setting stops it. With `preflight`, as the program
    runs, the bind address is resolved and bound once before the start line is written, so that a host or
    port it cannot serve on is refused like any other setting."""
    lines.install()
    try:
        with _start_failures():
            s = resolve(parser(environ).parse_args(argv))
            lines.install(s.log_detail)
            hook = None
            if s.http:
                with naming(TOKEN_HOOK_VARIABLE if s.token_hook else ISSUER_VARIABLE):
                    hook = operator.token_hook(s)
            surface = operator.surface(s)
            try:
                if environ is None:
                    store_limits(surface, os.environ)
                else:
                    store_limits(surface, environ)
            except SystemExit as stopped:  # one line naming the variable, like every other refusal
                raise SettingsError(str(stopped.code)) from None
            service = _service(s, surface)
            if s.http:
                if s.resource is None or s.issuer is None or hook is None:
                    raise SettingsError(
                        f"the hosted form needs {RESOURCE_VARIABLE} and {ISSUER_VARIABLE}"
                    )
                hosts = list(s.allowed_hosts or sdk.own_hosts(s.resource))
                with naming(RESOURCE_VARIABLE):
                    app = server.hosted_app(
                        service,
                        hook,
                        s.resource,
                        s.issuer,
                        allowed_hosts=hosts,
                        allowed_origins=s.allowed_origins,
                    )
                if preflight:
                    _bindable(s.host, s.port)
            operator.prepare(s)
    except SettingsError as exc:
        return _refused(str(exc))
    if not s.http:
        sdk.run_stdio(service.server())
        return 0
    for line in operator.startup_lines(s, hosts):
        print(one_line(line), file=sys.stderr, flush=True)
    try:
        sdk.run_http(app, s.host, s.port)
    except sdk.StartupFailed:
        return _refused("cannot start: the application's startup failed")
    except SystemExit as exc:
        if exc.code in (0, None):
            return 0
        return _refused(
            f"cannot serve on {operator.address(s.host, s.port)} ({HOST_VARIABLE}, {PORT_VARIABLE})"
        )
    return 0


def _service(s: Settings, surface: Surface) -> server.Service:
    """The service over `surface`. Its refusals (the instance is not started and no pairing is named, it runs
    under another pairing, the pairing is not installed) are about the entry; any other failure, the store's
    answer for the instance say, is about the instance."""
    try:
        if not s.http:
            return server.local(surface, s.instance, s.entry, s.actor)
        return server.Service(surface, s.instance, s.entry)
    except ValueError:
        with naming(ENTRY_VARIABLE):
            raise
    except Exception:
        with naming(INSTANCE_VARIABLE):
            raise


def _bindable(host: str, port: int) -> None:
    try:
        sdk.bindable(host, port)
    except sdk.Unbindable as exc:
        variable = HOST_VARIABLE if exc.what == "host" else PORT_VARIABLE
        raise SettingsError(f"{variable}: {exc}") from None


if __name__ == "__main__":
    sys.exit(main(preflight=True))
