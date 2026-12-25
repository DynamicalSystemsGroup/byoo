"""Every use of the MCP SDK (`mcp`, as locked) is in this module, so a change of the SDK touches one file.

What it offers the rest of the surface, in plain data:

- `server(offered, answer)`: the SDK's low-level server with exactly two handlers, one for `tools/list` and one
  for `tools/call`. `offered()` returns the tools as plain mappings; `answer(name, arguments, bearer)` returns a
  `tools.Rendered`. No tool is registered by itself and the SDK's own input check is off, so every call reaches
  the layer whatever its arguments (the schema describes and never gates).
- `run_stdio(server)`: the local form, over standard input and output.
- `http_app(server, hook, resource, issuer, allowed_hosts=, allowed_origins=, ready=)`: the hosted form,
  streamable HTTP as a resource server. The token hook verifies each bearer token (run off the event loop,
  since a hook may fetch a provider's keys); the SDK's middleware refuses a request with no verified token, or
  with a token issued for another resource, with the transport's 401 and its `WWW-Authenticate` header
  naming the protected resource metadata (RFC 9728), which it publishes, naming the issuer. Every request but
  the readiness route is first held to the allowed hosts and origins (`_Hosts`, the DNS-rebinding check):
  another Host is refused with 421, another Origin with 403, before any token is read, and so is a request
  with more than one Host or more than one Origin header. Host and Origin are compared without case, a name
  in its IDNA form, their ports read by one function (`authority_key`: digits only, no leading zero), and
  the default port of the scheme (443 for https, 80 for http) is the same as no port. Unset, the allowed host
  is the resource URL's own and the allowed origin its own origin, as the URL parser reads them; nothing else
  is answered. A failure a request lets out is caught by the outermost layer, logged as one fixed record and
  answered with a bare 500. The readiness route `READY_PATH` (that path exactly, with no query) reads no
  token (the token hook is never called for it, whatever `Authorization` header is sent), answers
  GET and HEAD with an empty body, 200 when `ready()` holds and 503 when not, and says nothing else. The
  probe's read of the store runs in a thread of a limiter of its own (`READY_LIMIT` reads at most) and is
  held to `READY_BOUND` seconds, so a hung hook, a slow call or a store that does not answer never makes
  the route late or hang; the tool calls run in a worker thread too, one at a time (`CALL_LIMIT`), so the
  event loop is never held by one.
  `run_http` serves it, and `background_http` serves it on a local port for the length of a `with` block;
  neither sends a `Server` header.
- `bearer_of(server)`: inside a call, the verified token of the request that carries it, as a
  `identity.Bearer`, or None.
- `client(url, token)`: a blocking client of a hosted service for the command line: `operations()` gives the
  catalogue as data, in the catalogue's own shape (read back from `tools/list`), and `call(name, arguments)`
  gives the layer's encoded outcome, the structured content whole. The token defaults to the environment
  variable `BYOO_SURFACE_TOKEN`; signing in is left to the operator's identity provider. `memory_remote(server)`
  is the same client over the in-process streams.
- The client side: `memory_client(server)` (the SDK's in-process streams), `stdio_client(...)` and
  `http_client(url, token)`, each giving a `Client` whose `list_tools()` returns the tools as plain mappings and
  whose `call_tool(name, arguments)` returns a `tools.Rendered`. The HTTP client is a plain `httpx` client
  handed to the SDK's transport, its public way to set headers.

Notes for whoever runs it. starlette, uvicorn, anyio, httpx and pydantic are used here as `mcp`'s own
dependencies, through the lock; the surface's package does not declare them itself. The operator's token hook
is called in a worker thread from the SDK's asynchronous verifier, so a hook that blocks (one that fetches
a provider's keys from afar, say) does not block the event loop; a hook must be safe to call from several
threads at once. Naming a hook (or a surface) by `module:attribute` imports that module, which runs its code.
"""

from __future__ import annotations

import asyncio
import errno
import logging
import os
import re
import socket
import sys
import threading
import time
import unicodedata
from collections.abc import AsyncIterator, Callable, Iterator, Mapping, Sequence
from contextlib import asynccontextmanager, contextmanager
from typing import Any
from urllib.parse import urlsplit

import anyio
import httpx
import uvicorn
from mcp import types
from mcp.client.session import ClientSession
from mcp.client.stdio import StdioServerParameters
from mcp.client.stdio import stdio_client as _stdio_transport
from mcp.client.streamable_http import streamable_http_client
from mcp.server.auth.middleware.auth_context import AuthContextMiddleware
from mcp.server.auth.middleware.bearer_auth import (
    AuthenticatedUser,
    BearerAuthBackend,
    RequireAuthMiddleware,
)
from mcp.server.auth.provider import AccessToken
from mcp.server.auth.routes import build_resource_metadata_url, create_protected_resource_routes
from mcp.server.lowlevel import Server
from mcp.server.stdio import stdio_server
from mcp.server.streamable_http_manager import StreamableHTTPSessionManager
from mcp.server.transport_security import TransportSecurityMiddleware, TransportSecuritySettings
from mcp.shared.memory import create_connected_server_and_client_session
from pydantic import AnyHttpUrl
from starlette.applications import Starlette
from starlette.middleware import Middleware
from starlette.middleware.authentication import AuthenticationMiddleware
from starlette.requests import Request
from starlette.responses import Response
from starlette.routing import Route

from byoo_surface import forms
from byoo_surface.layer.refusals import data
from byoo_surface.mcp import lines
from byoo_surface.mcp.identity import TOKEN_VARIABLE, Bearer, TokenHook
from byoo_surface.mcp.oidc import url_host
from byoo_surface.mcp.tools import Rendered, specs

NAME = "byoo-surface"
REQUEST_BYTES = 4 * 1024 * 1024
"""The most bytes a request body to the hosted entry holds (the SDK's own default, named here so that an upgrade
cannot change it unseen): a larger body is refused with 413 before it is read."""

HANDSHAKE_SECONDS = 30
"""How long a client waits for a service's answer to its opening request before it gives up."""


class NotMcp(Exception):
    """A service answered over HTTP but did not complete the MCP handshake within `HANDSHAKE_SECONDS`."""


PATH = "/mcp"
READY_PATH = "/healthz"
"""The readiness route: no token, an empty body, 200 or 503."""

READY_BOUND = 15.0
"""Seconds the readiness route waits for the store to answer, whatever the store's own settings: a fixed
constant, longer than the store's default wait on a ref lock (so a lock another process holds is answered by
the store, which names it, before this bound is reached). A read that has not answered by then is not ready."""

READY_LIMIT = 4
"""The most readiness reads of the store under way at once, in threads of their own (a limiter that nothing
else uses). A read that hangs holds its thread until it returns, so while this many are under way a probe is
answered not ready at once, and a store that stays hung never grows the process."""

CALL_LIMIT = 1
"""The most tool calls run at once: one, as when they ran on the event loop. They run in a worker thread of a
limiter of their own, so a call that takes long never holds the event loop (and the readiness route)."""

logger = logging.getLogger("byoo_surface.mcp")
MARKER = "byoo-surface/test-identity"
"""The claim under which a verified token carries the test marker to the server."""

Offered = Callable[[], list[dict[str, Any]]]
Answer = Callable[[str, dict[str, Any], Bearer | None], Rendered]


# ---- the server -------------------------------------------------------------------------------------


def bearer_of(app: Server) -> Bearer | None:
    """The verified token of the request being answered, or None (no request, or no token)."""
    try:
        request = app.request_context.request
    except LookupError:
        return None
    scope = getattr(request, "scope", None)
    user = scope.get("user") if isinstance(scope, Mapping) else None
    if not isinstance(user, AuthenticatedUser):
        return None
    token = user.access_token
    claims = token.claims or {}
    return Bearer(
        str(claims.get("iss", "")),
        str(token.subject or ""),
        token.client_id or None,
        bool(claims.get(MARKER, False)),
    )


NOT_RUN = "the call was not run: its client had gone before its turn"
"""The text of the result of a call that waited its turn and whose client was gone when it came (a call that
has started always runs to its end)."""


def _request_of(app: Server) -> Any:
    """The HTTP request being answered, or None (no request, or a transport with none)."""
    try:
        return app.request_context.request
    except LookupError:
        return None


async def _gone(request: Any) -> bool:
    """Whether the request's client has disconnected (False when that cannot be told)."""
    looking = getattr(request, "is_disconnected", None)
    if looking is None:
        return False
    try:
        return bool(await looking())
    except Exception:  # noqa: BLE001 (not knowing is not a reason to refuse the call)
        return False


def server(offered: Offered, answer: Answer, name: str = NAME) -> Server:
    """The low-level server: one handler for `tools/list`, one for `tools/call`."""
    app: Server = Server(name)
    turns = anyio.Semaphore(CALL_LIMIT)
    calls = anyio.CapacityLimiter(CALL_LIMIT)

    async def list_tools() -> list[types.Tool]:
        return [types.Tool.model_validate(t) for t in offered()]

    async def call_tool(tool: str, arguments: dict[str, Any]) -> types.CallToolResult:
        bearer = bearer_of(app)  # read where the request is, before the call goes to its own thread
        request = _request_of(app)
        async with turns:  # one call at a time, in the order the calls came
            if await _gone(
                request
            ):  # its client left while it waited: nothing would read the answer
                return types.CallToolResult(
                    content=[types.TextContent(type="text", text=NOT_RUN)], isError=True
                )
            got = await anyio.to_thread.run_sync(
                lambda: answer(tool, dict(arguments or {}), bearer), limiter=calls
            )
        return types.CallToolResult(
            content=[types.TextContent(type="text", text=got.text)],
            structuredContent=got.structured,
            isError=got.is_error,
        )

    app.list_tools()(list_tools)
    app.call_tool(validate_input=False)(call_tool)
    return app


def run_stdio(app: Server) -> None:
    """Serve `app` over standard input and output until the client closes them."""

    async def go() -> None:
        async with stdio_server() as (read, write):
            await app.run(read, write, app.create_initialization_options())

    anyio.run(go)


class _HookVerifier:
    """The SDK's token verifier, over the operator's hook."""

    def __init__(self, hook: TokenHook):
        self.hook = hook

    async def verify_token(self, token: str) -> AccessToken | None:
        try:
            got = await anyio.to_thread.run_sync(self.hook, token)
        except Exception as exc:
            logger.warning("the token hook raised: the token is refused", exc_info=exc)
            return None
        if got is None:
            return None
        c = got.claim
        return AccessToken(
            token=token,
            client_id=c.client or "",
            scopes=[],
            expires_at=got.expires,
            resource=got.audience,
            subject=c.subject,
            claims={"iss": c.issuer, MARKER: c.marked},
        )


def own_hosts(resource: str) -> list[str]:
    """The Host header value of `resource` itself: its host as the URL parser reads it (an internationalised
    name in its IDNA form), and its port when it is not the scheme's default."""
    parsed = AnyHttpUrl(resource)
    host = url_host(resource) or ""
    port = parsed.port
    default = DEFAULT_PORTS.get(parsed.scheme)
    return [host if port in (None, default) else f"{host}:{port}"]


def own_origins(resource: str) -> list[str]:
    """The Origin of `resource` itself: its scheme, host and port."""
    return [f"{AnyHttpUrl(resource).scheme}://{own_hosts(resource)[0]}"]


DEFAULT_PORTS = {"http": 80, "https": 443}
PORT_TEXT = re.compile(r"[1-9][0-9]{0,4}")
"""A port as Host and Origin write it: digits, no sign and no leading zero."""


def _idna(host: str) -> str:
    """`host` without case, each label that is not ASCII in its IDNA (punycode) form."""
    labels = []
    for label in unicodedata.normalize("NFC", host).lower().split("."):
        if label.isascii():
            labels.append(label)
            continue
        try:
            labels.append("xn--" + label.encode("punycode").decode("ascii"))
        except UnicodeError:
            return ""
    return ".".join(labels)


def authority_key(value: str, default_port: int | None) -> str | None:
    """A host and port, as a Host header or an Origin writes them, as compared: without case, a name in its
    IDNA form, the default port dropped; None if it holds a user, an empty or unreadable port, or no host.
    The one reading of a port for Host and Origin alike."""
    text = value.strip()
    if not text or "@" in text:
        return None
    if text.startswith("["):
        end = text.find("]")
        if end < 0:
            return None
        host, rest = text[: end + 1].lower(), text[end + 1 :]
    else:
        name, colon, port_text = text.partition(":")
        host, rest = _idna(name), colon + port_text
    if not host or host == "[]":
        return None
    if not rest:
        return host
    if not rest.startswith(":") or not PORT_TEXT.fullmatch(rest[1:]) or int(rest[1:]) > 65535:
        return None
    port = int(rest[1:])
    return host if port == default_port else f"{host}:{port}"


def host_key(value: str, default_port: int | None) -> str | None:
    """A Host header value as compared (`authority_key`)."""
    return authority_key(value, default_port)


def origin_key(value: str) -> str | None:
    """An Origin as compared: its scheme without case and its host and port read as a Host header's
    (`authority_key`); None if it is no origin of a scheme the service knows, or holds anything an origin
    does not (a path, a query, a fragment, a user, an empty port)."""
    scheme, sep, rest = value.strip().partition("://")
    scheme = scheme.lower()
    if not sep or scheme not in DEFAULT_PORTS or any(c in rest for c in "/?#\\"):
        return None
    key = authority_key(rest, DEFAULT_PORTS[scheme])
    return None if key is None else f"{scheme}://{key}"


UNREADABLE_ORIGIN = "unreadable-origin"
"""What an Origin that is no origin is compared as: never allowed."""

UNREADABLE_HOST = "unreadable-host"
"""What a Host that is no host is compared as: never allowed."""


class _Hosts:
    """The SDK's DNS-rebinding check of Host and Origin on every request but the readiness route, over the
    compared forms (`host_key`, `origin_key`) of the allowed values and of the request's headers: another
    Host is 421, another Origin 403, before any token is read."""

    def __init__(
        self, app: Any, hosts: Sequence[str], origins: Sequence[str], resource: str, exempt: str
    ):
        self.app = app
        self.default = DEFAULT_PORTS.get(urlsplit(resource).scheme.lower())
        security = TransportSecuritySettings(
            enable_dns_rebinding_protection=True,
            allowed_hosts=sorted({host_key(h, self.default) or h for h in hosts}),
            allowed_origins=sorted({origin_key(o) or o for o in origins}),
        )
        self.check = TransportSecurityMiddleware(security)
        self.exempt = exempt

    def _compared(self, scope: Any) -> Any:
        headers = []
        for name, value in scope.get("headers") or ():
            if name.lower() == b"host":
                key = host_key(_text(value), self.default) or UNREADABLE_HOST
                value = key.encode("ascii", "replace")
            elif name.lower() == b"origin":
                key = origin_key(_text(value)) or UNREADABLE_ORIGIN
                value = key.encode("ascii", "replace")
            headers.append((name, value))
        return {**scope, "headers": headers}

    def _exempt(self, scope: Any) -> bool:
        return scope["path"] == self.exempt and not scope.get("query_string")

    async def __call__(self, scope, receive, send) -> None:
        if scope["type"] == "http" and not self._exempt(scope):
            names = [name.lower() for name, _value in scope.get("headers") or ()]
            if names.count(b"host") > 1:
                await Response("Invalid Host header", status_code=421)(scope, receive, send)
                return
            if names.count(b"origin") > 1:
                await Response("Invalid Origin header", status_code=403)(scope, receive, send)
                return
            refused = await self.check.validate_request(
                Request(self._compared(scope)), is_post=False
            )
            if refused is not None:
                await refused(scope, receive, send)
                return
        await self.app(scope, receive, send)


def _text(value: bytes) -> str:
    """A header value as text: UTF-8 when it is (an internationalised name sent as is), else Latin-1."""
    try:
        return value.decode("utf-8")
    except UnicodeDecodeError:
        return value.decode("latin-1")


NOT_CAUGHT = (SystemExit, KeyboardInterrupt, asyncio.CancelledError)
"""What the outermost middleware lets through: stopping the process, or cancelling the request. Each is
logged first, as one fixed record, and passed on bare (its kind and exit status only), so the HTTP server's
own logger never sees what it carried."""


def _bare(exc: BaseException) -> BaseException:
    if isinstance(exc, SystemExit):
        return SystemExit(exc.code if isinstance(exc.code, int) else 1)
    return type(exc)()


class _Caught:
    """The outermost layer: any failure the app lets out is logged once, as a fixed record (`event=unhandled`
    and the exception's class names: `lines`), and answered with a bare 500 if no answer was begun; a stop
    is logged so and passed on bare. Nothing reaches the HTTP server's own logger."""

    def __init__(self, app: Any):
        self.app = app

    async def __call__(self, scope, receive, send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        begun = False

        async def sending(message) -> None:
            nonlocal begun
            if message.get("type") == "http.response.start":
                begun = True
            await send(message)

        try:
            await self.app(scope, receive, sending)
        except NOT_CAUGHT as exc:
            logger.error("a request was stopped: event=stopped", exc_info=exc)
            raise _bare(exc) from None
        except BaseException as exc:  # every failure: one fixed record, then answered
            logger.error("a request failed: event=unhandled", exc_info=exc)
            if not begun:
                await Response("Internal Server Error", status_code=500)(scope, receive, send)


class _Reads:
    """The readiness reads under way: at most `READY_LIMIT`, counted from the moment a probe takes a place
    until its read returns (a read the probe stopped waiting for still counts), in threads of a limiter that
    nothing else uses."""

    def __init__(self) -> None:
        self.limiter = anyio.CapacityLimiter(READY_LIMIT)
        self._lock = threading.Lock()
        self._under_way = 0

    def take(self) -> Callable[[], None] | None:
        """A place for one read, as the function that gives it back (once, however often it is called), or
        None when `READY_LIMIT` reads are under way."""
        with self._lock:
            if self._under_way >= READY_LIMIT:
                return None
            self._under_way += 1
        given = False

        def give_back() -> None:
            nonlocal given
            with self._lock:
                if not given:
                    given = True
                    self._under_way -= 1

        return give_back


async def _ready(ready: Callable[[], bool], reads: _Reads) -> bool:
    """One readiness read, held to `READY_BOUND` seconds. A read that does not answer in time is left to
    finish in its thread (it cannot be stopped) and the probe is not ready; while `READY_LIMIT` reads are so
    under way, a probe is not ready at once."""
    give_back = reads.take()
    if give_back is None:
        logger.warning(
            "the readiness probe: reads of the store still under way fill the limit: not ready"
        )
        return False
    begun = False

    def read() -> bool:
        nonlocal begun
        begun = True
        try:
            return bool(ready())
        finally:
            give_back()

    try:
        with anyio.fail_after(READY_BOUND):
            return await anyio.to_thread.run_sync(
                read, abandon_on_cancel=True, limiter=reads.limiter
            )
    except TimeoutError:
        logger.warning(
            "the readiness probe: the store did not answer within %s seconds: not ready",
            READY_BOUND,
        )
    except Exception:
        logger.debug("the readiness probe failed", exc_info=True)
    finally:
        if not begun:
            give_back()  # the read never started: its place is free
    return False


class _Backend(BearerAuthBackend):
    """The SDK's bearer backend, except on the readiness route, where no token is read at all."""

    async def authenticate(self, conn):
        if conn.scope.get("path") == READY_PATH and not conn.scope.get("query_string"):
            return None
        return await super().authenticate(conn)


def http_app(
    app: Server,
    hook: TokenHook,
    resource: str,
    issuer: str,
    *,
    allowed_hosts: Sequence[str] | None = None,
    allowed_origins: Sequence[str] | None = None,
    ready: Callable[[], bool] | None = None,
) -> Starlette:
    """The hosted form: `app` over streamable HTTP at `PATH`, as a resource server for `resource`.

    The record factory is put in first (`lines.install`): the SDK logs a refused Host or Origin header as
    the client sent it, before any token is read, and the factory writes it as its event name only.
    """
    lines.install()
    hosts = list(own_hosts(resource) if allowed_hosts is None else allowed_hosts)
    origins = list(own_origins(resource) if allowed_origins is None else allowed_origins)
    manager = StreamableHTTPSessionManager(
        app=app, json_response=True, stateless=True, max_request_body_size=REQUEST_BYTES
    )
    resource_url = AnyHttpUrl(resource)

    async def handle(scope, receive, send) -> None:
        await manager.handle_request(scope, receive, send)

    reads = _Reads()

    async def readiness(_request: Request) -> Response:
        up = True if ready is None else await _ready(ready, reads)
        return Response(status_code=200 if up else 503)

    routes = [
        Route(
            PATH,
            endpoint=RequireAuthMiddleware(handle, [], build_resource_metadata_url(resource_url)),
        ),
        Route(READY_PATH, endpoint=readiness, methods=["GET"]),
        *create_protected_resource_routes(resource_url, [AnyHttpUrl(issuer)]),
    ]
    middleware = [
        Middleware(_Caught),
        Middleware(_Hosts, hosts=hosts, origins=origins, resource=resource, exempt=READY_PATH),
        Middleware(
            AuthenticationMiddleware,
            backend=_Backend(_HookVerifier(hook), resource_server_url=resource_url),
        ),
        Middleware(AuthContextMiddleware),
    ]

    @asynccontextmanager
    async def lifespan(started: Starlette) -> AsyncIterator[None]:
        up = False
        try:
            async with manager.run():
                up = True
                yield
        except BaseException:
            if not up:
                started.state.startup_failed = True
            raise

    return Starlette(routes=routes, middleware=middleware, lifespan=lifespan)


class StartupFailed(Exception):
    """The application's own startup raised, so the HTTP server stopped before it served: not a failure to
    take its address. Carries nothing of what raised."""


class Unbindable(OSError):
    """The service cannot serve on its bind address: `what` is "host" (it does not resolve, or is not an
    address of this machine the server can bind) or "port"."""

    def __init__(self, what: str, detail: str):
        super().__init__(detail)
        self.what = what


PORT_ERRORS = frozenset({errno.EADDRINUSE, errno.EACCES})
"""The bind failures that are the port's (taken, or not the service's to take); any other is the host's
(an address this machine does not have, or one the server's sockets cannot take, say)."""


def bindable(host: str, port: int) -> None:
    """Bind `host` and `port` exactly as the HTTP server will (its event loop's `create_server`, every
    address the host resolves to), then let go; or raise `Unbindable`."""

    async def attempt() -> None:
        listening = await asyncio.get_running_loop().create_server(asyncio.Protocol, host, port)
        listening.close()
        await listening.wait_closed()

    try:
        asyncio.run(attempt())
    except (socket.gaierror, UnicodeError) as exc:
        raise Unbindable(
            "host", f"{forms.shown(host, forms.NAME_SHOWN)} does not resolve ({type(exc).__name__})"
        ) from None
    except OSError as exc:
        if exc.errno in PORT_ERRORS:
            raise Unbindable(
                "port",
                f"cannot bind port {port} on {forms.bounded(host, forms.NAME_SHOWN)} ({exc.strerror})",
            ) from None
        reason = exc.strerror or type(exc).__name__
        raise Unbindable(
            "host",
            f"cannot bind {forms.bounded(host, forms.NAME_SHOWN)}: not an address of this machine the server can take ({reason})",
        ) from None


def run_http(asgi: Starlette, host: str, port: int) -> None:
    """Serve the hosted form until stopped, its records written by one handler on the root logger (uvicorn
    adds none of its own), each record as the log detail writes it (`lines`). The HTTP server's exit is
    raised as the `SystemExit` it ends with, except a start the application itself failed (its lifespan
    raised), which is raised as `StartupFailed`."""
    lines.install()
    root = logging.getLogger()
    root.handlers[:] = [lines.handler(sys.stderr)]
    root.setLevel(logging.WARNING)
    try:
        uvicorn.run(
            asgi, host=host, port=port, log_level="warning", log_config=None, server_header=False
        )
    except SystemExit:
        if getattr(getattr(asgi, "state", None), "startup_failed", False):
            raise StartupFailed from None
        raise


def free_port(host: str = "127.0.0.1") -> int:
    """A local port free at the time of asking."""
    with socket.socket() as s:
        s.bind((host, 0))
        return s.getsockname()[1]


@contextmanager
def background_http(asgi: Starlette, port: int, host: str = "127.0.0.1") -> Iterator[str]:
    """Serve the hosted form on a local port in a thread; yields its base URL, stops it on exit."""
    running = uvicorn.Server(
        uvicorn.Config(
            asgi, host=host, port=port, log_level="warning", log_config=None, server_header=False
        )
    )
    thread = threading.Thread(target=running.run, daemon=True)
    thread.start()
    deadline = time.monotonic() + 10
    while not running.started:
        if time.monotonic() > deadline or not thread.is_alive():
            raise RuntimeError("the local service did not start")
        time.sleep(0.01)
    try:
        yield f"http://{host}:{port}"
    finally:
        running.should_exit = True
        thread.join(10)


# ---- the client -------------------------------------------------------------------------------------


class Client:
    """An MCP client session, in plain data."""

    def __init__(self, session: ClientSession):
        self._session = session

    async def list_tools(self) -> list[dict[str, Any]]:
        got = await self._session.list_tools()
        return [t.model_dump(by_alias=True, exclude_none=True, mode="json") for t in got.tools]

    async def call_tool(self, name: str, arguments: Mapping[str, Any] | None = None) -> Rendered:
        got = await self._session.call_tool(name, dict(arguments or {}))
        text = "".join(c.text for c in got.content if isinstance(c, types.TextContent))
        return Rendered(bool(got.isError), dict(got.structuredContent or {}), text)


@asynccontextmanager
async def memory_client(app: Server) -> AsyncIterator[Client]:
    """A client of `app` over the SDK's in-process streams."""
    async with create_connected_server_and_client_session(app) as session:
        yield Client(session)


@asynccontextmanager
async def stdio_client(
    command: str,
    args: list[str],
    env: Mapping[str, str] | None = None,
    cwd: str | None = None,
) -> AsyncIterator[Client]:
    """A client of a local service started as `command args`, over its standard input and output."""
    params = StdioServerParameters(
        command=command, args=args, env=None if env is None else dict(env), cwd=cwd
    )
    async with _stdio_transport(params) as (read, write), ClientSession(read, write) as session:
        await session.initialize()
        yield Client(session)


@asynccontextmanager
async def http_client(url: str, token: str | None) -> AsyncIterator[Client]:
    """A client of a hosted service at `url`, presenting `token` as its bearer token."""
    headers = {"Authorization": f"Bearer {token}"} if token else None
    answered: list[int] = []

    async def note(response: httpx.Response) -> None:
        answered.append(response.status_code)

    async with (
        httpx.AsyncClient(
            headers=headers,
            timeout=httpx.Timeout(30, read=300),
            event_hooks={"response": [note]},
        ) as http,
        streamable_http_client(url, http_client=http) as (read, write, _),
        ClientSession(read, write) as session,
    ):
        try:
            with anyio.fail_after(
                HANDSHAKE_SECONDS
            ):  # a service that answers no MCP never answers this
                await session.initialize()
        except TimeoutError:
            if answered:
                raise NotMcp(f"answered {answered[0]}, not as an MCP service") from None
            raise
        yield Client(session)


class Remote:
    """A blocking client: each method opens one session with `connect()` and closes it."""

    def __init__(self, connect: Callable[[], Any]):
        self._connect = connect

    def _run(self, use: Callable[[Client], Any]) -> Any:
        async def go() -> Any:
            async with self._connect() as c:
                return await use(c)

        return anyio.run(go)

    def operations(self) -> list[dict[str, Any]]:
        """The operations the service offers: the catalogue as data, read back from `tools/list`."""
        return data(specs(self._run(lambda c: c.list_tools())))

    def call(self, name: str, arguments: Mapping[str, Any] | None = None) -> dict[str, Any]:
        """The layer's encoded outcome of `name` called with `arguments`, whole."""
        return self._run(lambda c: c.call_tool(name, arguments)).structured


def client(url: str, token: str | None = None) -> Remote:
    """A blocking client of the hosted service at `url`, presenting `token` (or `BYOO_SURFACE_TOKEN`)."""
    given = token if token is not None else os.environ.get(TOKEN_VARIABLE)
    return Remote(lambda: http_client(url, given))


def memory_remote(app: Server) -> Remote:
    """The same blocking client, over the SDK's in-process streams to `app`."""
    return Remote(lambda: memory_client(app))
