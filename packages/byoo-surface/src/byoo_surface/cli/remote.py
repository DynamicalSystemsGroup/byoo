"""Remote mode: the command line as a client of a hosted service (F-14; design 5.4).

A `Remote` answers two things, both as plain data: the operations the service offers (the catalogue, as
`describe` gives it, one mapping per operation with its name, description, parameters and returns), and the
encoded outcome of one operation called with its arguments (the layer's encoding: a result, the base's
X
`connect(url)` returns the client of the MCP adapter (`byoo_surface.mcp.sdk`), imported only when remote mode
is used, so the command line imports and runs locally without it. Tests inject their own `Remote`.
"""

from __future__ import annotations

import os
from collections.abc import Callable, Iterator, Mapping, Sequence
from typing import Any, Protocol
from urllib.parse import urlsplit

from byoo_surface import forms
from byoo_surface.layer.refusals import BAD_ARGUMENTS, RAISED, UNBOUND, Stop, SurfaceError


class Remote(Protocol):
    """A hosted service, as the command line uses it."""

    def operations(self) -> Sequence[Mapping[str, Any]]:
        """The operations the service offers, as data."""
        ...

    def call(self, name: str, arguments: Mapping[str, Any]) -> Mapping[str, Any]:
        """The encoded outcome of the operation `name` called with `arguments`."""
        ...


Connect = Callable[[str], Remote]


REFUSED_STATUSES = (401, 403)


def _leaves(exc: BaseException) -> Iterator[BaseException]:
    """The exceptions of `exc` that hold no others, in order (a transport's task group wraps its failures)."""
    if isinstance(exc, BaseExceptionGroup):
        for inner in exc.exceptions:
            yield from _leaves(inner)
    else:
        yield exc


def _address(url: str) -> str:
    """The host and port of `url` as one shown name; nothing else of the URL (it may carry a secret)."""
    try:
        parts = urlsplit(url)
        host, port = parts.hostname or "", parts.port
    except ValueError:
        host, port = "", None
    host = f"[{host}]" if ":" in host else host
    return forms.shown(f"{host}:{port}" if port else host, forms.NAME_SHOWN)


def explained(exc: BaseException, url: str, variable: str) -> BaseException:
    """What the command line reports for `exc`, raised by the client of the service at `url`: a `Stop` for a
    failure of the connection (by the class of the first leaf), else the first leaf itself. Never a text taken
    from the exception: a status, a class name and the address, so no token reaches any output."""
    import httpx

    from byoo_surface.mcp.sdk import HANDSHAKE_SECONDS, NotMcp

    leaf = next(_leaves(exc), exc)
    where = f"the client of the service at {_address(url)}"
    if isinstance(leaf, httpx.HTTPStatusError):
        status = leaf.response.status_code
        if status in REFUSED_STATUSES:
            return Stop(
                SurfaceError(
                    UNBOUND,
                    f"the service answered {status}: it refused the token in {variable} "
                    "(not accepted, or expired)",
                    where,
                    f"a token the service accepts, in {variable}",
                    detail=status,
                )
            )
        return Stop(
            SurfaceError(
                RAISED,
                f"the service answered {status}",
                where,
                "a service that answers the protocol of the command line's client",
                detail=status,
            )
        )
    if isinstance(leaf, NotMcp):
        return Stop(
            SurfaceError(
                RAISED,
                f"the service at {_address(url)} answered, but not as an MCP service within "
                f"{HANDSHAKE_SECONDS} s",
                where,
                "a service that answers the protocol of the command line's client",
                detail="NotMcp",
            )
        )
    if isinstance(leaf, httpx.TransportError | OSError):
        cause = type(leaf).__name__
        return Stop(
            SurfaceError(
                RAISED,
                f"the service could not be reached at {_address(url)}: {cause}",
                where,
                "a service answering at that address",
                detail=cause,
            )
        )
    return leaf


class Guarded:
    """A `Remote` whose failures are the command line's own errors (see the module's note)."""

    def __init__(self, inner: Remote, url: str, variable: str):
        self._inner, self._url, self._variable = inner, url, variable

    def _run[R](self, run: Callable[[], R]) -> R:
        try:
            return run()
        except Stop:
            raise
        except Exception as exc:  # noqa: BLE001 (any failure of the client is reported, by its first leaf)
            raise explained(exc, self._url, self._variable) from None

    def operations(self) -> Sequence[Mapping[str, Any]]:
        return self._run(self._inner.operations)

    def call(self, name: str, arguments: Mapping[str, Any]) -> Mapping[str, Any]:
        return self._run(lambda: self._inner.call(name, arguments))


def connect(url: str) -> Remote:
    """The MCP adapter's client of the service at `url`, with the token from `BYOO_SURFACE_TOKEN`; ImportError
    when this build has none; `Stop` (`surface:bad-arguments`) when that variable is not set."""
    from byoo_surface.mcp import sdk
    from byoo_surface.mcp.identity import TOKEN_VARIABLE

    token = os.environ.get(TOKEN_VARIABLE)
    if not token:
        raise Stop(
            SurfaceError(
                BAD_ARGUMENTS,
                f"no token: the environment variable {TOKEN_VARIABLE} is not set",
                f"option --service, the service at {_address(url)}",
                f"remote mode with {TOKEN_VARIABLE} set to a token the service accepts (the command line "
                "has no command that gets one)",
            )
        )
    return Guarded(sdk.client(url, token), url, TOKEN_VARIABLE)
