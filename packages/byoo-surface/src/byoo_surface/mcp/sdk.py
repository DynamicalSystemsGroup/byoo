"""Every use of the MCP SDK (`mcp`, as locked) is in this module, so a change of the SDK touches one file.

What it offers the rest of the surface, in plain data:

- `server(offered, answer)`: the SDK's low-level server with exactly two handlers, one for `tools/list` and one
  for `tools/call`. `offered()` returns the tools as plain mappings; `answer(name, arguments, bearer)` returns a
  `tools.Rendered`. No tool is registered by itself and the SDK's own input check is off, so every call reaches
  the layer whatever its arguments (the schema describes and never gates).
- `run_stdio(server)`: the local form, over standard input and output.
- `http_app(server, hook, resource, issuer)`: the hosted form, streamable HTTP as a resource server. The
  operator's token hook verifies each bearer token; the SDK's middleware refuses a request with no verified
  token, or with a token issued for another resource, with the transport's 401, and publishes the protected
  resource metadata naming the issuer (RFC 9728). `run_http` serves it, and `background_http` serves it on a
  local port for the length of a `with` block.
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
is called synchronously inside the SDK's asynchronous verifier, so a hook that blocks (one that fetches a
provider's keys from afar, say) blocks the event loop while it runs: such a hook must be wrapped to
run off the loop. Naming a hook (or a surface) by `module:attribute` imports that module, which runs its code.
"""

from __future__ import annotations

import asyncio
import errno
import os
import socket
import threading
import time
from collections.abc import AsyncIterator, Callable, Iterator, Mapping, Sequence
from contextlib import asynccontextmanager, contextmanager
from typing import Any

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
from mcp.shared.memory import create_connected_server_and_client_session
from pydantic import AnyHttpUrl
from starlette.applications import Starlette
from starlette.middleware import Middleware
from starlette.middleware.authentication import AuthenticationMiddleware
from starlette.routing import Route

from byoo_surface.layer.refusals import data
from byoo_surface.mcp.identity import TOKEN_VARIABLE, Bearer, TokenHook
from byoo_surface.mcp.oidc import url_host
from byoo_surface.mcp.tools import Rendered, specs

NAME = "byoo-surface"
PATH = "/mcp"
READY_PATH = "/healthz"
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


def server(offered: Offered, answer: Answer, name: str = NAME) -> Server:
    """The low-level server: one handler for `tools/list`, one for `tools/call`."""
    app: Server = Server(name)

    async def list_tools() -> list[types.Tool]:
        return [types.Tool.model_validate(t) for t in offered()]

    async def call_tool(tool: str, arguments: dict[str, Any]) -> types.CallToolResult:
        got = answer(tool, dict(arguments or {}), bearer_of(app))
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
        got = self.hook(token)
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


DEFAULT_PORTS = {"http": 80, "https": 443}


class _Caught:
    def __init__(self, app: Any):
        self.app = app

    async def __call__(self, scope, receive, send) -> None:
        await self.app(scope, receive, send)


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
    """The hosted form: `app` over streamable HTTP at `PATH`, as a resource server for `resource`."""
    manager = StreamableHTTPSessionManager(app=app, json_response=True, stateless=True)
    resource_url = AnyHttpUrl(resource)

    async def handle(scope, receive, send) -> None:
        await manager.handle_request(scope, receive, send)

    routes = [
        Route(
            PATH,
            endpoint=RequireAuthMiddleware(handle, [], build_resource_metadata_url(resource_url)),
        ),
        *create_protected_resource_routes(resource_url, [AnyHttpUrl(issuer)]),
    ]
    middleware = [
        Middleware(
            AuthenticationMiddleware,
            backend=BearerAuthBackend(_HookVerifier(hook), resource_server_url=resource_url),
        ),
        Middleware(AuthContextMiddleware),
    ]
    return Starlette(routes=routes, middleware=middleware, lifespan=lambda _: manager.run())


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
        raise Unbindable("host", f"{host!r} does not resolve ({type(exc).__name__})") from None
    except OSError as exc:
        if exc.errno in PORT_ERRORS:
            raise Unbindable(
                "port", f"cannot bind port {port} on {host} ({exc.strerror})"
            ) from None
        reason = exc.strerror or type(exc).__name__
        raise Unbindable(
            "host",
            f"cannot bind {host}: not an address of this machine the server can take ({reason})",
        ) from None


def run_http(asgi: Starlette, host: str, port: int) -> None:
    """Serve the hosted form until stopped."""
    uvicorn.run(asgi, host=host, port=port, log_level="warning")


def free_port(host: str = "127.0.0.1") -> int:
    """A local port free at the time of asking."""
    with socket.socket() as s:
        s.bind((host, 0))
        return s.getsockname()[1]


@contextmanager
def background_http(asgi: Starlette, port: int, host: str = "127.0.0.1") -> Iterator[str]:
    """Serve the hosted form on a local port in a thread; yields its base URL, stops it on exit."""
    running = uvicorn.Server(uvicorn.Config(asgi, host=host, port=port, log_level="warning"))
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
    async with (
        httpx.AsyncClient(headers=headers, timeout=httpx.Timeout(30, read=300)) as http,
        streamable_http_client(url, http_client=http) as (read, write, _),
        ClientSession(read, write) as session,
    ):
        await session.initialize()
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
