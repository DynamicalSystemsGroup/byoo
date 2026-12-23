"""The review of the readiness route and the Host check, kept as tests.

- the Host and Origin check runs BEFORE any token is read: the token hook is never called for a request with
  a wrong Host or Origin, or with more than one Host or Origin header;
- only GET and HEAD of exactly `/healthz`, with no query, read no token and answer whatever Host is sent;
  the same path with a query string is host-checked, and a token sent with it is passed to the hook, but the
  route answers readiness whatever the hook decides; the path in another case, with a prefix or a suffix, is
  an ordinary request (host-checked, its token read, and no route: 404, or a redirect to one);
- the readiness of the store's root needs the root to be a directory that can be read, written and entered;
- starting the service in a thread leaves the HTTP server's own logging configuration where it was.
"""

from __future__ import annotations

import asyncio
import logging
import os
import stat

import httpx
import pytest
from byoo_surface.mcp import sdk, server
from byoo_surface.mcp.identity import Verified
from byoo_surface.mcp.server import Service, hosted_app
from surface_kit import ANA, ISSUER
from test_readiness import INSTANCE, _git_surface, _memory_surface

HOST = "h.test"
URL = f"http://{HOST}/mcp"


class Recorded:
    """The hosted app over a memory surface, with a hook that records every token it is asked about."""

    def __init__(self, ready=None):
        self.calls: list[str] = []
        self.service = Service(_memory_surface(), INSTANCE)

        def hook(token: str):
            self.calls.append(token)
            return Verified(ANA, URL) if token == "t-ana" else None

        self.app = hosted_app(self.service, hook, URL, ISSUER)

    def ask(self, method: str, path: str, headers=None) -> httpx.Response:
        async def go():
            transport = httpx.ASGITransport(app=self.app)
            async with httpx.AsyncClient(transport=transport, base_url=f"http://{HOST}") as client:
                return await client.request(method, path, headers=headers or {})

        return asyncio.run(go())

    def scope_status(self, headers: list[tuple[bytes, bytes]], path="/mcp", method="POST") -> int:
        """The status of a request built as the server hands it over: headers as given, repeats kept."""
        sent: list[dict] = []

        async def receive():
            return {"type": "http.request", "body": b"", "more_body": False}

        async def send(message):
            sent.append(message)

        scope = {
            "type": "http",
            "asgi": {"version": "3.0"},
            "http_version": "1.1",
            "method": method,
            "scheme": "http",
            "path": path,
            "raw_path": path.encode(),
            "query_string": b"",
            "headers": headers,
            "client": ("127.0.0.1", 50000),
            "server": ("127.0.0.1", 80),
        }
        asyncio.run(self.app(scope, receive, send))
        return next(m["status"] for m in sent if m["type"] == "http.response.start")


BAD = {"Authorization": "Bearer t-nobody"}
GOOD = {"Authorization": "Bearer t-ana"}


# ---- the hook is never called before the Host and Origin check -------------------------------------------


def test_the_hook_is_called_for_a_bad_token_on_the_right_host():
    r = Recorded()
    assert r.ask("POST", "/mcp", BAD).status_code == 401
    assert r.calls == ["t-nobody"]


@pytest.mark.parametrize(
    "headers, status",
    [
        ({"Host": "evil.test", **BAD}, 421),
        ({"Host": "evil.test:80", **BAD}, 421),
        ({"Origin": "http://evil.test", **BAD}, 403),
        ({"Origin": "null", **BAD}, 403),
    ],
    ids=["host", "host with port", "origin", "origin null"],
)
def test_the_hook_is_not_called_on_a_wrong_host_or_origin(headers, status):
    r = Recorded()
    assert r.ask("POST", "/mcp", headers).status_code == status
    assert r.calls == []


BEARER = (b"authorization", b"Bearer t-nobody")


@pytest.mark.parametrize(
    "headers, status",
    [
        ([(b"host", HOST.encode()), (b"host", HOST.encode()), BEARER], 421),
        ([(b"host", HOST.encode()), (b"host", b"evil.test"), BEARER], 421),
        ([(b"host", HOST.encode()), (b"origin", b"http://h.test"), (b"origin", b"http://h.test"), BEARER], 403),
        ([(b"host", HOST.encode()), (b"origin", b"http://h.test"), (b"origin", b"http://evil.test"), BEARER], 403),
    ],
    ids=["two hosts alike", "two hosts", "two origins alike", "two origins"],
)  # fmt: skip
def test_more_than_one_host_or_origin_header_is_refused_before_a_token_is_read(headers, status):
    r = Recorded()
    assert r.scope_status(headers) == status
    assert r.calls == []


def test_one_host_and_one_origin_header_alike_are_taken_to_the_token():
    r = Recorded()
    headers = [(b"host", HOST.encode()), (b"origin", b"http://h.test"), BEARER]
    assert r.scope_status(headers) == 401
    assert r.calls == ["t-nobody"]


# ---- exactly /healthz with no query -----------------------------------------------------------------------


@pytest.mark.parametrize("method", ["GET", "HEAD"])
def test_the_exact_path_reads_no_token_and_answers_whatever_host_is_sent(method):
    r = Recorded()
    for headers in (
        {},
        BAD,
        {"Host": "evil.test", **BAD},
        {"Host": "evil.test", "Origin": "http://x"},
    ):
        got = r.ask(method, "/healthz", headers)
        assert got.status_code == 200 and got.content == b"", (headers, got.status_code)
    assert r.calls == []


def test_the_exact_path_answers_with_more_than_one_host_header_too():
    r = Recorded()
    headers = [(b"host", b"a.test"), (b"host", b"b.test"), BEARER]
    assert r.scope_status(headers, "/healthz", "GET") == 200
    assert r.calls == []


NOT_EXACT = [
    "/HEALTHZ",
    "/Healthz",
    "/healthz/",
    "/healthzx",
    "/healthz/x",
    "/xhealthz",
    "/healthz%2f",
]


@pytest.mark.parametrize("path", NOT_EXACT)
def test_another_spelling_of_the_path_is_host_checked(path):
    r = Recorded()
    for method in ("GET", "HEAD"):
        assert r.ask(method, path, {"Host": "evil.test"}).status_code == 421, (method, path)
    assert r.calls == []


@pytest.mark.parametrize("path", NOT_EXACT)
def test_another_spelling_of_the_path_has_its_token_read_and_is_no_route(path):
    r = Recorded()
    for method in ("GET", "HEAD"):
        assert r.ask(method, path, BAD).status_code in (307, 404), (method, path)
    assert r.calls == ["t-nobody", "t-nobody"]


QUERIES = ["?x", "?x=1", "?c=c", "?%00", "?a=b&c=d"]


@pytest.mark.parametrize("query", QUERIES)
@pytest.mark.parametrize("method", ["GET", "HEAD"])
def test_the_path_with_a_query_and_a_wrong_host_is_refused_421(query, method):
    r = Recorded()
    assert r.ask(method, "/healthz" + query, {"Host": "evil.test"}).status_code == 421
    assert r.ask(method, "/healthz" + query, {"Host": "evil.test", **BAD}).status_code == 421
    assert r.calls == []


@pytest.mark.parametrize("query", QUERIES)
@pytest.mark.parametrize("method", ["GET", "HEAD"])
def test_the_path_with_a_query_and_a_bad_token_calls_the_hook_and_the_route_answers_readiness(
    query, method
):
    r = Recorded()
    got = r.ask(method, "/healthz" + query, BAD)
    assert got.status_code == 200 and got.content == b"" and r.calls == ["t-nobody"]


@pytest.mark.parametrize("query", QUERIES)
@pytest.mark.parametrize("method", ["GET", "HEAD"])
def test_the_path_with_a_query_and_a_good_token_on_the_right_host_answers_readiness(query, method):
    r = Recorded()
    got = r.ask(method, "/healthz" + query, GOOD)
    assert got.status_code == 200 and got.content == b"" and r.calls == ["t-ana"]


@pytest.mark.parametrize("query", QUERIES)
def test_the_path_with_a_query_and_no_token_answers_readiness_and_reads_nothing(query):
    r = Recorded()
    got = r.ask("GET", "/healthz" + query)
    assert got.status_code == 200 and got.content == b"" and r.calls == []


# ---- the readiness of the store's root --------------------------------------------------------------------


@pytest.mark.parametrize("bit", [os.R_OK, os.W_OK, os.X_OK], ids=["read", "write", "enter"])
def test_a_root_that_cannot_be_read_written_or_entered_is_not_ready(tmp_path, monkeypatch, bit):
    service = Service(_git_surface(tmp_path / "store"), INSTANCE)
    assert service.ready() is True
    asked: list[int] = []

    def access(path, mode):
        asked.append(mode)
        return not (mode & bit)

    monkeypatch.setattr(server.os, "access", access)
    assert service.ready() is False
    assert asked and all(mode == os.R_OK | os.W_OK | os.X_OK for mode in asked), asked


@pytest.mark.skipif(os.geteuid() == 0, reason="the superuser can write anywhere")
def test_a_root_that_is_not_writable_is_not_ready(tmp_path):
    root = tmp_path / "store"
    service = Service(_git_surface(root), INSTANCE)
    assert service.ready() is True
    mode = stat.S_IMODE(root.stat().st_mode)
    root.chmod(0o500)
    try:
        assert service.ready() is False
    finally:
        root.chmod(mode)
    assert service.ready() is True


def test_a_root_that_is_a_file_is_not_ready(tmp_path):
    root = tmp_path / "store"
    service = Service(_git_surface(root), INSTANCE)
    other = tmp_path / "other"
    other.write_text("x")
    service.surface.store.root = other
    assert service.ready() is False


# ---- the HTTP server's own logging configuration ----------------------------------------------------------


NAMES = ["uvicorn", "uvicorn.error", "uvicorn.access", "uvicorn.asgi"]


def _logging_of(names):
    state = {}
    for name in names:
        log = logging.getLogger(name)
        state[name] = (list(log.handlers), log.propagate, log.disabled)
    return state


def test_starting_the_service_in_a_thread_leaves_the_http_servers_logging_alone():
    before = _logging_of(NAMES)
    port = sdk.free_port()
    r = Recorded()
    with sdk.background_http(r.app, port):
        during = _logging_of(NAMES)
    after = _logging_of(NAMES)
    assert during == before and after == before
