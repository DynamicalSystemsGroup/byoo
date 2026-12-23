"""Hostile input against the hosted entry point: the fifth review's probes, kept as tests.

Each group names the probe it carries. A token is never shown in any record of the service: with the log
detail `fixed` no record of another logger shows its message at all (allow-list logging), and a JWT-shaped
string is redacted wherever it shows; work a request starts in another thread is under the same rule; a URL setting whose host two parsers read differently is
refused; every spelling of the local machine is the local machine for every check; an Origin is refused on
any difference; a failure the request lets out never reaches the HTTP server's logger with what it holds;
the record factory never raises and never lets a record print more than one bounded line.
"""

from __future__ import annotations

import asyncio
import base64
import concurrent.futures
import contextlib
import hashlib
import hmac
import io
import json
import logging
import random
import threading
import time
import warnings
from urllib.parse import urlsplit

import httpx
import jwt
import pytest
from byoo_surface.layer.identity import Claim
from byoo_surface.mcp import __main__ as entry
from byoo_surface.mcp import lines, oidc, operator, sdk, settings
from byoo_surface.mcp.identity import Verified
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec, padding, rsa
from cryptography.hazmat.primitives.asymmetric.utils import decode_dss_signature
from pydantic import AnyHttpUrl
from test_oidc import token as signed_token
from test_operator_probes import (
    REAL_ISSUER,
    REAL_RESOURCE,
    URL_VARIABLES,
    _hosted,
    _send,
    _started_app,
    every_record,
    install_factory,
    judged,
    probe_env,
    records_hold_no_secret_and_fit,
)

__all__ = ["every_record"]  # the fixture, imported for the tests here


JWT_TOKEN = signed_token()


"""A real signed token: JWT-shaped, so redacted wherever it shows, held or not."""


PLAIN_TOKEN = "SECRETTOKEN" + "abcdefghij" * 5


"""A token that is not JWT-shaped: only holding it keeps it out of a record."""


CLIENT_LOGGERS = ("httpx", "httpcore")


def windows(secret: str, n: int = 20) -> set[str]:
    """Every 20-character window of `secret`, 7 apart: a record showing any of them shows part of it."""
    return {secret[i : i + n] for i in range(0, max(1, len(secret) - n + 1), 7)}


def leaks(handler, secret: str) -> list[tuple[str, str]]:
    found = []
    for name, text in handler.texts():
        if name.split(".")[0] in CLIENT_LOGGERS:
            continue
        found += [(name, w) for w in windows(secret) if w in text]
    return found


def started(tmp_path, monkeypatch, capsys, port, hook=None):
    resource = f"http://127.0.0.1:{port}/mcp"

    def accepting(t):
        return Verified(Claim(REAL_ISSUER, "ana", "c"), resource, int(time.time()) + 600)

    return _started_app(tmp_path, monkeypatch, capsys, hook or accepting, port)


def post(
    port: int,
    extra: bytes = b"",
    body: bytes = b"{}",
    tok: bytes | None = None,
    path=b"/mcp",
    host=None,
):
    h = host if host is not None else b"127.0.0.1:%d" % port
    a = (b"Authorization: Bearer " + tok + b"\r\n") if tok else b""
    return (
        b"POST " + path + b" HTTP/1.1\r\nHost: " + h + b"\r\n" + a
        + b"Content-Type: application/json\r\nAccept: application/json, text/event-stream\r\n" + extra
        + b"Content-Length: %d\r\n\r\n" % len(body) + body
    )  # fmt: skip


# ---- probe l1 (F1): a token where nothing holds it ---------------------------------------------------


def l1_cases(port: int, t: bytes) -> dict[str, bytes]:
    h = b"127.0.0.1:%d" % port
    return {
        "origin=T": post(port, b"Origin: " + t + b"\r\n"),
        "origin=http://T": post(port, b"Origin: http://" + t + b"\r\n"),
        "host=T": post(port, host=t),
        "host=T, auth": post(port, host=t, tok=t),
        "referer=T": post(port, b"Referer: https://a.operator-domain.net/" + t + b"\r\n"),
        "cookie=T": post(port, b"Cookie: s=" + t + b"\r\n"),
        "content-type=T": post(port).replace(b"application/json", t, 1),
        "path=/T": post(port, path=b"/" + t),
        "path=/mcp/T": post(port, path=b"/mcp/" + t),
        "query ?T": post(port, path=b"/mcp?" + t),
        "query ?T=1": post(port, path=b"/mcp?" + t + b"=1"),
        "query ?a=T;b": post(port, path=b"/mcp?a=" + t + b";b=2"),
        "query double-encoded": post(port, path=b"/mcp?a=" + t.replace(b".", b"%252e")),
        "query encoded": post(port, path=b"/mcp?a=" + t.replace(b".", b"%2e")),
        "path encoded": post(port, path=b"/mcp/" + t.replace(b".", b"%2E")),
        "form body": post(port, body=b"access_token=" + t).replace(
            b"application/json", b"application/x-www-form-urlencoded", 1
        ),
        "json body": post(port, body=b'{"jsonrpc":"2.0","id":1,"method":"x","params":{"t":"' + t + b'"}}'),
        "junk body": post(port, body=b"{" + t),
        "method=T": t + b" /mcp HTTP/1.1\r\nHost: " + h + b"\r\n\r\n",
        "request line junk": b"GET /mcp " + t + b"\r\nHost: " + h + b"\r\n\r\n",
        "bad header line": b"GET /mcp HTTP/1.1\r\nHost: " + h + b"\r\n" + t + b"\r\n\r\n",
        "auth + control": post(port, tok=t + b"\x01"),
        "auth + NUL": post(port, tok=t + b"\x00"),
        "auth + non-ASCII": post(port, tok=t + b"\xff"),
        "auth name with space": b"GET /mcp HTTP/1.1\r\nHost: " + h + b"\r\nAuthorization : Bearer " + t + b"\r\n\r\n",
        "auth folded": b"GET /mcp HTTP/1.1\r\nHost: " + h + b"\r\nAuthorization: Bearer\r\n " + t + b"\r\n\r\n",
        "two auth headers": post(port, b"Authorization: Bearer " + t + b"\r\n", tok=b"z" * 12),
        "Bearer Bearer T": post(port, tok=b"Bearer " + t),
        "Basic T": post(port, tok=t).replace(b"Bearer", b"Basic"),
        "Proxy-Authorization": post(port, b"Proxy-Authorization: Bearer " + t + b"\r\n", host=t),
        "HTTP/0.9": b"GET /" + t + b"\r\n",
        "HTTP/9.9": b"GET /mcp HTTP/9.9\r\nHost: " + h + b"\r\nAuthorization: Bearer " + t + b"\r\n\r\n",
        "bad chunk": b"POST /mcp HTTP/1.1\r\nHost: " + h + b"\r\nAuthorization: Bearer " + t
        + b"\r\nTransfer-Encoding: chunked\r\nContent-Type: application/json\r\n\r\nZZ" + t + b"\r\n",
        "Content-Length=T": b"POST /mcp HTTP/1.1\r\nHost: " + h + b"\r\nAuthorization: Bearer " + t
        + b"\r\nContent-Length: " + t + b"\r\n\r\n",
        "upgrade key=T": b"GET /mcp HTTP/1.1\r\nHost: " + h + b"\r\nAuthorization: Bearer " + t
        + b"\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Version: 13\r\nSec-WebSocket-Key: "
        + t + b"\r\n\r\n",
    }  # fmt: skip


def test_F14_a_jwt_shaped_token_is_in_no_record_wherever_the_request_carries_it(
    tmp_path, monkeypatch, capsys, every_record
):
    port = sdk.free_port()
    app = started(tmp_path, monkeypatch, capsys, port)
    t = JWT_TOKEN.encode()
    logging.getLogger("uvicorn.access").setLevel(logging.INFO)
    try:
        with sdk.background_http(app, port):
            logging.getLogger("uvicorn.access").setLevel(logging.INFO)
            for raw in l1_cases(port, t).values():
                _send(port, raw)
            time.sleep(0.3)
    finally:
        logging.getLogger("uvicorn.access").setLevel(logging.NOTSET)
    assert every_record.seen, "nothing was logged: the probe saw nothing"
    assert not leaks(every_record, JWT_TOKEN), leaks(every_record, JWT_TOKEN)[:3]
    records_hold_no_secret_and_fit(every_record, [])


@pytest.mark.parametrize(
    "text",
    [
        "Invalid Origin header: {t}",
        "Invalid Host header: {t}:443",
        "GET /mcp/{t} HTTP/1.1",
        "cookie s={t}; other=1",
        "body access_token={t}&x=1",
        "a dotted %2e form: {e}",
    ],
)
def test_F14_a_jwt_shaped_string_is_redacted_from_any_record_held_or_not(text, every_record):
    install_factory()
    encoded = JWT_TOKEN.replace(".", "%2e")
    logging.getLogger("mcp.server.transport_security").warning(text.format(t=JWT_TOKEN, e=encoded))
    assert not leaks(every_record, JWT_TOKEN), every_record.seen[0].getMessage()


def test_F14_ordinary_dotted_text_is_not_taken_for_a_token(every_record):
    install_factory()
    plain = "host surface.operator-domain.net, version 1.2.3, address 127.0.0.1, file a.b.c"
    logging.getLogger("byoo_surface.mcp").warning(plain)  # the service's own: its message is kept
    assert every_record.seen[0].getMessage() == plain


# ---- probe l3 (F2): work a request starts in another thread ------------------------------------------


def _carriers(log: logging.Logger) -> None:
    t = threading.Thread(target=lambda: log.warning("thread saw %s", PLAIN_TOKEN))
    t.start()
    t.join()
    with concurrent.futures.ThreadPoolExecutor(1) as pool:
        pool.submit(lambda: log.warning("pool saw %s", PLAIN_TOKEN)).result()
    timer = threading.Timer(0.01, lambda: log.warning("timer saw %s", PLAIN_TOKEN))
    timer.start()
    timer.join()

    async def go():
        loop = asyncio.get_running_loop()
        await loop.run_in_executor(None, lambda: log.warning("executor saw %s", PLAIN_TOKEN))
        await asyncio.to_thread(lambda: log.warning("to_thread saw %s", PLAIN_TOKEN))
        loop.call_later(0.01, lambda: log.warning("call_later saw %s", PLAIN_TOKEN))
        await asyncio.sleep(0.05)

    asyncio.run(go())


def test_F14_a_token_logged_from_any_thread_or_task_shows_in_no_record(every_record):
    install_factory()
    _carriers(logging.getLogger("probe.carriers"))
    said = [r.getMessage() for r in every_record.seen if r.name == "probe.carriers"]
    assert said == ["event=unclassified"] * 6, said
    assert not leaks(every_record, PLAIN_TOKEN), [r.getMessage() for r in every_record.seen]


def test_F14_a_token_in_an_exception_note_or_args_shows_in_no_record(every_record):
    install_factory()
    for log in (logging.getLogger("probe.notes"), logging.getLogger("byoo_surface.mcp")):
        try:
            e = ValueError("x")
            e.add_note("note " + PLAIN_TOKEN)
            raise e
        except ValueError:
            log.exception("noted")
        try:
            raise KeyError(("a", {"k": PLAIN_TOKEN}))
        except KeyError:
            log.exception("args")
    assert len(every_record.seen) == 4
    assert not leaks(every_record, PLAIN_TOKEN)


def test_F14_a_request_s_worker_thread_shows_no_token(tmp_path, monkeypatch, capsys, every_record):
    port = sdk.free_port()
    app = started(tmp_path, monkeypatch, capsys, port)

    async def handle(self, scope, receive, send):
        t = threading.Thread(
            target=lambda: logging.getLogger("mcp.server").warning("worker saw %s", PLAIN_TOKEN)
        )
        t.start()
        t.join()
        await send({"type": "http.response.start", "status": 200, "headers": []})
        await send({"type": "http.response.body", "body": b""})

    monkeypatch.setattr(sdk.StreamableHTTPSessionManager, "handle_request", handle)
    with sdk.background_http(app, port):
        _send(port, post(port, tok=PLAIN_TOKEN.encode()))
        time.sleep(0.2)
    assert every_record.seen
    assert not leaks(every_record, PLAIN_TOKEN)


# ---- probes u1, u2 (F3): a URL two parsers read differently ------------------------------------------


DIFFERENTIAL = [
    "http://evil.test\\@127.0.0.1:9/x",
    "http://evil.com\\@localhost/x",
    "http://evil.com\\@127.0.0.1/x",
    "http://evil.com\\@localhost:80/",
    "http://evil.com\u3002\\@localhost/",
    "http://localhost\\@evil.com/x",
    "https://evil.com\\@real.operator-domain.net/x",
    "http://evil.com/\\@localhost/",
    "http://localhost:80\\@evil.com/",
    "http://[::1]\\@evil.com/",
    "http://\\evil.com/",
]


ACCEPTED = "accepted"
HTTPS = "must be an https URL"
BACKSLASH = "holds a backslash"
NOHOST = "names no host"
PUBLISHED = "published to every client"


NOURL = "is not a URL with a usable host and port"


U1 = {
    **{value: BACKSLASH for value in DIFFERENTIAL if value != "http://[::1]\\@evil.com/"},
    "http://[::1]\\@evil.com/": NOURL,
    'http://evil.com?@localhost/': HTTPS,
    'http://evil.com#@localhost/': HTTPS,
    'http://evil.com\\.localhost/x': BACKSLASH,
    'http:\\\\localhost\\x': NOHOST,
    'http:/localhost/x': NOHOST,
    'http:localhost/x': NOHOST,
    'http://localhost∕@evil.com/': HTTPS,
    'http://evil.com＼@localhost/': PUBLISHED,
    'http://127.0.0.1。/x': ACCEPTED,
    'http://user:pass@localhost/x': PUBLISHED,
    'http://localhost@/x': NOHOST,
}  # fmt: skip
"""The values of probe u1, with the verdict of each from the design's rules: `ACCEPTED`, or the text of the
refusal (the rule) that must be in the line. A verdict that flips, or a refusal by another rule, fails."""


@pytest.mark.parametrize("variable", URL_VARIABLES)
@pytest.mark.parametrize("value", DIFFERENTIAL)
def test_F14_a_url_whose_host_two_parsers_read_differently_is_refused(
    variable, value, tmp_path, monkeypatch, capsys
):
    from test_operator import started_or_raised

    _app, code, err = started_or_raised(
        probe_env(tmp_path, **{variable: value}), monkeypatch, capsys
    )
    assert judged(code, err, variable) == "refuse", err


@pytest.mark.parametrize("value", sorted(U1))
def test_F14_probe_u1_a_url_taken_is_local_by_the_service_s_url_parser_too(
    value, tmp_path, monkeypatch, capsys
):
    from test_operator import started_or_raised

    env = probe_env(tmp_path, **{settings.ISSUER_VARIABLE: value})
    _app, code, err = started_or_raised(env, monkeypatch, capsys)
    verdict = judged(code, err, settings.ISSUER_VARIABLE)
    if U1[value] == ACCEPTED:
        assert verdict == "accept", (value, err)
        host = AnyHttpUrl(value).host
        assert oidc.loopback(host) == oidc.loopback(urlsplit(value).hostname), (value, host)
        assert getattr(oidc, "url_host", lambda _v: None)(value) == host, (value, host)
    else:
        assert verdict == "refuse", (value, err)
        assert U1[value] in err, (value, U1[value], err)


def test_F14_probe_u2_the_published_issuer_is_the_one_checked(tmp_path, monkeypatch, capsys):
    from test_operator import started_or_raised

    issuer = "http://127.0.0.1:9"
    env = probe_env(tmp_path, **{settings.ISSUER_VARIABLE: issuer})
    app, code, err = started_or_raised(env, monkeypatch, capsys)
    assert code == 0, err
    port = sdk.free_port()
    with sdk.background_http(app, port) as base:
        got = httpx.get(
            base + "/.well-known/oauth-protected-resource/mcp",
            headers={"Host": "surface.operator-domain.net"},
            timeout=10,
        )
    body = got.json()
    assert [urlsplit(s).hostname for s in body.get("authorization_servers", [])] == ["127.0.0.1"], (
        body
    )


# ---- probes lo1, lo2 (F4): one spelling of the local machine is every spelling ------------------------


SPELLINGS = [
    "localhost", "localhost.", "LOCALHOST", "Localhost.",
    "\uff4c\uff4f\uff23\uff21\uff2c\uff28\uff2f\uff33\uff34", "localhost\u3002", "localhost\uff0e",
    "localhost\uff61", "127.0.0.1", "127.1", "0x7f.1", "0x7f.0.0.1", "2130706433", "127.0.0.1.",
    "127.0.0.0", "127.255.255.255", "\uff11\uff12\uff17.\uff10.\uff10.\uff11", "[::1]", "::1",
    "[0:0:0:0:0:0:0:1]", "[::0001]",
    "128.0.0.1", "126.255.255.255", "localhost.localdomain", "foo.localhost", "a.b.LOCALHOST",
    "0.0.0.0", "[::]", "localhos\u0442",
]  # fmt: skip


LOCAL = SPELLINGS[: SPELLINGS.index("128.0.0.1")]


def _url_of(spelling: str) -> str:
    host = spelling if spelling.startswith("[") or ":" not in spelling else f"[{spelling}]"
    return f"http://{host}/mcp"


@pytest.mark.parametrize("spelling", SPELLINGS)
def test_F14_probe_lo1_every_check_reads_a_spelling_of_the_local_machine_alike(spelling):
    local = spelling in LOCAL
    assert oidc.loopback(spelling) is local, spelling
    assert settings.on_local_machine(spelling) is local, spelling
    assert oidc.secure_url(_url_of(spelling)) is local, spelling
    if settings.reserved_for_tests(spelling) and not settings.placeholder_host(spelling):
        assert settings.on_local_machine(spelling), spelling


def _warned(tmp_path, resource: str, host: str, test_identities: bool = False) -> str:
    bindings = tmp_path / "b.json"
    bindings.write_text('{"bindings":[]}')
    env = {
        settings.HTTP_VARIABLE: "1",
        settings.INSTALLED_VARIABLE: "surface_kit:CRATES",
        settings.STORE_VARIABLE: str(tmp_path / "s"),
        settings.BINDINGS_VARIABLE: str(bindings),
        settings.INSTANCE_VARIABLE: "i",
        settings.ENTRY_VARIABLE: "crates",
        settings.RESOURCE_VARIABLE: resource,
        settings.ISSUER_VARIABLE: REAL_ISSUER,
        settings.HOST_VARIABLE: host,
        settings.TOKEN_HOOK_VARIABLE: "json:loads",
    }
    if test_identities:
        env[settings.TEST_IDENTITIES_VARIABLE] = "1"
    try:
        s = settings.settings([], env)
    except settings.SettingsError:
        return "refused"
    said = operator.startup_lines(s, ["h"])
    return (
        "warn" if any(x.startswith("WARNING") and "local machine" in x for x in said) else "quiet"
    )


@pytest.mark.parametrize(
    "spelling",
    ["127.0.0.1.", "localhost.", "localhost\u3002", "\uff4c\uff4f\uff43\uff41\uff4c\uff48\uff4f\uff53\uff54",
     "127.1", "0x7f.1", "2130706433", "\uff11\uff12\uff17.0.0.1"],
)  # fmt: skip
def test_F14_probe_lo2_a_spelling_of_the_local_machine_warns_as_the_plain_one(spelling, tmp_path):
    plain = _warned(tmp_path, "https://127.0.0.1/mcp", "0.0.0.0")
    assert _warned(tmp_path, f"https://{spelling}/mcp", "0.0.0.0") == plain == "warn", spelling
    assert _warned(tmp_path, f"https://{spelling}/mcp", "0.0.0.0", True) != "refused", spelling
    assert _warned(tmp_path, f"https://{spelling}/mcp", "127.1") == "quiet", spelling


def test_F14_a_bind_on_127_1_is_the_local_machine_and_warns_of_nothing(tmp_path):
    assert _warned(tmp_path, "http://127.0.0.1:8000/mcp", "127.1") == "quiet"
    assert _warned(tmp_path, "http://127.0.0.1:8000/mcp", "LOCALHOST.") == "quiet"


# ---- probe ho1 (F5): the Host and Origin matrix -------------------------------------------------------


HOST_PASSES = [b"surface.operator-domain.net", b"SURFACE.Operator-Domain.NET", b"surface.operator-domain.net:443",
               b"SURFACE.operator-domain.net:443"]  # fmt: skip


HOST_REFUSED = [
    b"surface.operator-domain.net:0443", b"surface.operator-domain.net:8443", b"surface.operator-domain.net:80",
    b"surface.operator-domain.net.", b"surface.operator-domain.net.:443", b"surface.operator-domain.net:",
    b"user@surface.operator-domain.net", b"surface.operator-domain.net@evil", b"evil@surface.operator-domain.net",
    b"xn--surface.operator-domain.net", b"surface.operator-domain.net,evil.test",
    b"surface.operator-domain.net evil.test", b"[::1]", b"localhost", b"surface.operator-domain.net:443:443",
    b"surface.operator-domain.net%2e", b"surface\xc2\xa0.operator-domain.net", b"surf\xc4\xb1ce.operator-domain.net",
]  # fmt: skip


ORIGIN_PASSES = [b"https://surface.operator-domain.net", b"HTTPS://SURFACE.Operator-Domain.NET",
                 b"https://surface.operator-domain.net:443"]  # fmt: skip


ORIGIN_REFUSED = [
    b"https://surface.operator-domain.net:8443", b"http://surface.operator-domain.net",
    b"https://surface.operator-domain.net/", b"https://surface.operator-domain.net.",
    b"https://user@surface.operator-domain.net", b"null", b"*", b"https://evil.test",
    b"https://surface.operator-domain.net.evil.test", b"https://surface.operator-domain.net evil",
    b"https://surface.operator-domain.net,https://evil.test", b"https://SURFACE.operator-domain.net:",
    b"https://[::1]", b"file://", b"https://surface.operator-domain.net?x", b"https://surface.operator-domain.net#x",
    b"https://surface.operator-domain.net:", JWT_TOKEN.encode(),
]  # fmt: skip


def _status_of(
    port: int, host: bytes = b"surface.operator-domain.net", origin: bytes | None = None
) -> str:
    o = (b"Origin: " + origin + b"\r\n") if origin is not None else b""
    raw = (
        b"POST /mcp HTTP/1.1\r\nHost: " + host + b"\r\n" + o + b"Content-Type: application/json\r\n"
    )
    raw += b"Accept: application/json, text/event-stream\r\nContent-Length: 2\r\n\r\n{}"
    got = _send(port, raw)
    return got.split(b"\r\n", 1)[0][9:12].decode() or "---"


def test_F14_probe_ho1_any_other_host_or_origin_is_refused(every_record):
    port = sdk.free_port()
    app = _hosted(REAL_RESOURCE)
    with sdk.background_http(app, port):
        for h in HOST_PASSES:
            assert _status_of(port, h) == "401", h
        for h in HOST_REFUSED:
            assert _status_of(port, h) in ("421", "400"), h
        for o in ORIGIN_PASSES:
            assert _status_of(port, origin=o) == "401", o
        for o in ORIGIN_REFUSED:
            assert _status_of(port, origin=o) == "403", o
    assert not leaks(every_record, JWT_TOKEN)


# ---- probes l5, phook (F6): what the catch-all lets through ------------------------------------------


def _failing(mode: str):
    async def handle(self, scope, receive, send):
        tok = dict(scope["headers"]).get(b"authorization", b"").decode().partition(" ")[2]
        if mode == "cancel":
            try:
                raise ValueError("inner " + tok)
            except ValueError as e:
                raise asyncio.CancelledError("cancelled " + tok) from e
        if mode == "systemexit":
            raise SystemExit("exit " + tok)
        if mode == "kbd":
            raise KeyboardInterrupt("kbd " + tok)
        if mode == "group":
            raise ExceptionGroup(
                "g", [ValueError(tok), BaseExceptionGroup("h", [KeyboardInterrupt(tok)])]
            )
        if mode == "logfail":

            class Boom(Exception):
                def __repr__(self):
                    raise RuntimeError("repr boom " + tok)

            logging.getLogger("mcp.server").warning("x %r", Boom())
            raise ValueError("after " + tok)
        if mode == "big":
            raise ValueError(tok + "x" * (3 * 1024 * 1024))
        if mode == "stream":
            await send({"type": "http.response.start", "status": 200, "headers": []})
            await send({"type": "http.response.body", "body": b"part", "more_body": True})
            raise ValueError("late " + tok)
        raise AssertionError(mode)

    return handle


@pytest.mark.parametrize(
    "mode", ["cancel", "systemexit", "kbd", "group", "logfail", "big", "stream"]
)
def test_F14_probe_l5_no_failure_shows_the_token_to_the_server_s_logger(
    mode, tmp_path, monkeypatch, capsys, every_record
):
    port = sdk.free_port()
    app = started(tmp_path, monkeypatch, capsys, port)
    monkeypatch.setattr(sdk.StreamableHTTPSessionManager, "handle_request", _failing(mode))
    with sdk.background_http(app, port):
        _send(port, post(port, tok=PLAIN_TOKEN.encode()))
        time.sleep(0.3)
        health = _send(port, b"GET /healthz HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n")
    assert health.startswith(b"HTTP/1.1 200"), health[:40]
    assert every_record.seen
    assert not leaks(every_record, PLAIN_TOKEN), leaks(every_record, PLAIN_TOKEN)[:2]
    records_hold_no_secret_and_fit(every_record, [])


# ---- probe l4 (F7, F8): the factory never raises and never lets a record print more than one line ---


class BadStr:
    def __str__(self):
        raise RuntimeError("str boom")


class BadBoth(BadStr):
    def __repr__(self):
        raise RuntimeError("repr boom")


class BadRepr:
    def __repr__(self):
        raise RuntimeError("repr boom")

    def __str__(self):
        return "fine"


class HugeRepr:
    def __repr__(self):
        return "r" * 10**6


class Evil(Exception):
    def __str__(self):
        raise RuntimeError("exc str boom")


class Evil2(Exception):
    def __repr__(self):
        raise RuntimeError("x")

    def __str__(self):
        raise RuntimeError("y")


def _raised(log, e):
    try:
        raise e
    except BaseException:
        log.exception("failed")


TWO = "two %s %s"


"""A message with more fields than the arguments given (kept in a name: the point is that it does not fit)."""


L4 = {
    "msg=BadStr": lambda log: log.warning(BadStr()),
    "msg=BadBoth": lambda log: log.warning(BadBoth()),
    "arg=BadStr": lambda log: log.warning("a %s", BadStr()),
    "arg=BadBoth": lambda log: log.warning("a %s", BadBoth()),
    "arg=BadRepr %r": lambda log: log.warning("a %r", BadRepr()),
    "arg=BadRepr %s": lambda log: log.warning("a %s", BadRepr()),
    "args do not fit, BadRepr": lambda log: log.warning(TWO, BadRepr()),
    "args do not fit, short": lambda log: log.warning(TWO, "short"),
    "arg of the wrong type": lambda log: log.warning("bad %d", "notanumber"),
    "msg=None": lambda log: log.warning(None),
    "msg=bytes": lambda log: log.warning(b"\xff\xfe"),
    "dict args": lambda log: log.warning("%(a)s", {"a": "x"}),
    "exc Evil": lambda log: _raised(log, Evil("a")),
    "exc Evil2": lambda log: _raised(log, Evil2("a")),
    "exc_info=(None, None, None)": lambda log: log.warning("x", exc_info=(None, None, None)),
    "exc_info=junk": lambda log: log.warning("x", exc_info=(ValueError, "notexc", None)),
    "exc_info instance with BadStr": lambda log: log.warning("x", exc_info=ValueError(BadStr())),
    "HugeRepr arg": lambda log: log.warning("%s", HugeRepr()),
    "stack_info": lambda log: log.warning("x", stack_info=True),
    "stacklevel huge": lambda log: log.warning("x", stacklevel=500),
}


@pytest.mark.parametrize("case", list(L4))
def test_F14_probe_l4_a_record_never_raises_and_prints_one_bounded_line(case, every_record, capsys):
    install_factory()
    out = io.StringIO()
    handler = logging.StreamHandler(out)
    handler.setFormatter(logging.Formatter("%(levelname)s %(name)s: %(message)s"))
    log = logging.getLogger("probe.l4")
    log.addHandler(handler)
    raised = None
    try:
        L4[case](log)
    except (RuntimeError, TypeError, AttributeError, ValueError) as exc:
        raised = exc
    finally:
        log.removeHandler(handler)
    assert raised is None, f"the record factory raised into the caller: {raised!r}"
    assert "Logging error" not in capsys.readouterr().err
    written = out.getvalue().splitlines()
    assert len(written) == 1, written[:3]
    assert len(written[0].encode()) < 1024 and written[0].isprintable(), written[0][:200]
    records_hold_no_secret_and_fit(every_record, [])


# ---- F9: a warning goes through the record factory -----------------------------------------------------


@pytest.fixture
def warnings_restored():
    yield
    logging.captureWarnings(False)


def test_F14_a_warning_is_a_bounded_redacted_record_not_raw_stderr(
    every_record, capsys, warnings_restored
):
    install_factory()
    with warnings.catch_warnings():
        warnings.simplefilter("always")
        warnings.warn("a library says " + PLAIN_TOKEN + "\n" + "w" * 5000, stacklevel=1)
    err = capsys.readouterr().err
    assert PLAIN_TOKEN not in err and "UserWarning" not in err, err[:300]
    assert [r.getMessage() for r in every_record.seen if r.name == "py.warnings"] == [
        "event=warning"
    ]
    assert not leaks(every_record, PLAIN_TOKEN)
    records_hold_no_secret_and_fit(every_record, [])


# ---- the lax URL host: a host that is no host name, address or IDNA name -----------------------------


LAX = [
    "a.{{",
    "$(id)",
    '"\U0001f600',
    "a{b}.net",
    "x|y.net",
    "a`b.net",
    "a'b.net",
    "a^b.net",
    "a<b.net",
]


@pytest.mark.parametrize("variable", URL_VARIABLES)
@pytest.mark.parametrize("host", LAX)
def test_F14_a_url_host_that_is_no_host_name_is_refused_naming_the_variable(
    variable, host, tmp_path, monkeypatch, capsys
):
    from test_operator import started_or_raised

    paths = {
        settings.RESOURCE_VARIABLE: "/mcp",
        settings.ISSUER_VARIABLE: "",
        settings.JWKS_VARIABLE: "/k",
    }
    env = probe_env(tmp_path, **{variable: f"https://{host}{paths[variable]}"})
    _app, code, err = started_or_raised(env, monkeypatch, capsys)
    assert judged(code, err, variable) == "refuse", err


# ---- probe r1 (F10): a bind address the machine does not have names the host -------------------------


@pytest.mark.parametrize("host", ["192.0.2.1", "8.8.8.8", "203.0.113.9"])
def test_F14_probe_r1_a_bind_address_not_on_this_machine_names_the_host(
    host, tmp_path, monkeypatch, capsys
):
    monkeypatch.setattr(sdk.uvicorn, "run", lambda *a, **k: pytest.fail("served"))
    env = probe_env(tmp_path, **{settings.HOST_VARIABLE: host, settings.PORT_VARIABLE: "8765"})
    code = entry.main([], env, preflight=True)
    err = capsys.readouterr().err
    assert judged(code, err, settings.HOST_VARIABLE) == "refuse", err
    assert settings.PORT_VARIABLE not in err, err


def test_F14_probe_r1_a_bind_on_127_1_starts(tmp_path, monkeypatch, capsys):
    served = {}
    monkeypatch.setattr(sdk, "run_http", lambda app, host, port: served.update(host=host))
    env = probe_env(tmp_path, **{settings.HOST_VARIABLE: "127.1", settings.PORT_VARIABLE: "0"})
    code = entry.main([], env, preflight=True)
    err = capsys.readouterr().err
    assert code == 0 and served == {"host": "127.1"}, err
    assert "WARNING" not in err, err


@pytest.mark.parametrize("host", ["[::1]", "a..b", "-a", "a b"])
def test_F14_probe_r1_a_malformed_bind_host_names_the_host(host, tmp_path, monkeypatch, capsys):
    env = probe_env(tmp_path, **{settings.HOST_VARIABLE: host})
    code = entry.main([], env, preflight=True)
    assert judged(code, capsys.readouterr().err, settings.HOST_VARIABLE) == "refuse"


# ---- X1: a line is cut by bytes, not characters ---------------------------------------------------------


@pytest.mark.parametrize("word", ["\u4e2d" * 150, "\U0001f600" * 150, "\u00e9" * 150])
def test_F14_one_line_is_cut_under_1_kib_of_utf8_whatever_the_script(word):
    line = lines.one_line(" ".join([word] * 10))
    data = line.encode("utf-8")
    assert len(data) < 1024, len(data)
    assert data.decode("utf-8") == line


# ---- probes f1, f2: random hostile settings and options at the real entry point ----------------------


POOL = ["", " ", "\t", "\u00a0", "\u3000", "\u200b", "\u200d", "\ufeff", "\u2028", "\u2029", "\x85", "\x00",
        "\r\n", "\x1b[31m", "\u202e", "\u2066", "\ud800", "\udfff", "%2e", "%00", "%2f", "%25", "%", "\\", "'",
        '"', "`", "$(id)", "{}", "{0}", "%s", "%(x)s", "{{", "\U0001f600", "\U0010ffff", "\ufffe", "\u0301",
        "\u0627\u0644", "\u200f", "xn--", "xn--a", "xn--zca", "xn--ls8h", "-", "_", ".", "..", ":", "::", "[",
        "]", "[::1]", "[::1", "@", "user@", ":pw@", "#", "?", "/", "//", "a" * 64, "a" * 300, "\u4e2d" * 400,
        "\u4e2d" * 301, "\U0001f600" * 226, "\U0001f600" * 225 + "x", "a " * 600, "x" * 10**5]  # fmt: skip


FUZZED = [
    settings.RESOURCE_VARIABLE, settings.ISSUER_VARIABLE, settings.JWKS_VARIABLE, settings.HOST_VARIABLE,
    settings.PORT_VARIABLE, settings.ALLOWED_HOSTS_VARIABLE, settings.ALLOWED_ORIGINS_VARIABLE,
    settings.KEY_GRACE_VARIABLE, settings.HTTP_VARIABLE, settings.TEST_IDENTITIES_VARIABLE,
    settings.INSTANCE_VARIABLE, settings.ENTRY_VARIABLE, settings.STORE_VARIABLE, settings.BINDINGS_VARIABLE,
    settings.INSTALLED_VARIABLE, settings.TOKEN_HOOK_VARIABLE, settings.ACTOR_VARIABLE,
]  # fmt: skip


def _prefixes(variable: str) -> list[str]:
    if variable in URL_VARIABLES:
        return ["https://", "https://a.", "https://x.operator-domain.net/", "http://", "https://[", "https://h:",
                "https://u:p@", "HTTPS://", "ftp://", "https:/", "//", "https://real.operator-domain.net"]  # fmt: skip
    if variable == settings.ALLOWED_ORIGINS_VARIABLE:
        return ["https://", "http://", "https://a.operator-domain.net,", ""]
    if variable == settings.ALLOWED_HOSTS_VARIABLE:
        return ["a.operator-domain.net,", "a:", "[", ""]
    if variable == settings.PORT_VARIABLE:
        return ["", "80", "-", "+", "0x", "1e3", "\u0663"]
    if variable == settings.HOST_VARIABLE:
        return ["", "a.", "[", "1.2.3.", "::"]
    return [""]


def _fuzzed_values():
    rng = random.Random(7)
    for variable in FUZZED:
        for _ in range(30):
            value = rng.choice(_prefixes(variable)) + rng.choice(POOL)
            if rng.random() < 0.5:
                value += rng.choice([*POOL[:50], ""])
            yield variable, value


@pytest.mark.parametrize("variable", FUZZED)
def test_F14_probe_f1_random_hostile_settings_are_one_line_naming_the_variable_or_taken(
    variable, tmp_path, monkeypatch, capsys
):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sdk, "run_http", lambda *a, **k: None)
    monkeypatch.setattr(sdk, "run_stdio", lambda *a, **k: None)
    for var, value in _fuzzed_values():
        if var != variable:
            continue
        env = probe_env(tmp_path, **{settings.TOKEN_HOOK_VARIABLE: "json:loads", var: value})
        code = entry.main([], env)
        err = capsys.readouterr().err
        assert code in (0, 2) and "Traceback" not in err, (value[:60], err[:200])
        said = err.splitlines()
        assert all(
            len(x.encode("utf-8", "surrogatepass")) < 1024 and x.isprintable() for x in said
        ), said
        if code == 2:
            assert len(said) == 1 and "BYOO_SURFACE_" in said[0], (value[:60], said)


BIG = "x" * 10**5


ARGV = [
    ["--bogus"], ["--bogus=" + BIG], ["--"], ["--po", "8000"], ["--port"], ["--port="], ["--port=-1"],
    ["--port", "\u0663"], ["--port", " 80 "], ["--host"], ["--http=1"], ["--http", "x"], ["--resource"],
    ["--resource", BIG], ["--instance", "\u4e2d" * 3000], ["--instance", ""], ["--installed", "a:b," * 5000],
    ["--installed", ",,,"], ["--entry", "\x00"], ["-" + "v" * 50], ["\u4e2d" * 2000], ["--allowed-hosts", "a," * 5000],
    ["--surface", "os:system"], ["--token-hook", "os:getcwd"], ["--token-hook", "nomodule.sub:x"],
    ["--token-hook", ":"], ["--token-hook", "a:b:c"], ["--token-hook", "\u4e2d:\u4e2d"], ["--store", "/dev/null/x"],
    ["--store", "a" * 5000], ["--bindings", "/dev/null"], ["--bindings", "/"], ["--bindings", "\x00x"],
]  # fmt: skip


@pytest.mark.parametrize("argv", ARGV, ids=[repr(a)[:40] for a in ARGV])
def test_F14_probe_f2_a_hostile_option_is_one_bounded_line_or_taken(
    argv, tmp_path, monkeypatch, capsys
):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sdk, "run_http", lambda *a, **k: None)
    monkeypatch.setattr(sdk, "run_stdio", lambda *a, **k: None)
    env = probe_env(tmp_path, **{settings.TOKEN_HOOK_VARIABLE: "json:loads"})
    with contextlib.redirect_stdout(io.StringIO()):
        code = entry.main(argv, env)
    err = capsys.readouterr().err
    assert code in (0, 2) and "Traceback" not in err, (argv, err[:200])
    said = err.splitlines()
    assert all(len(x.encode("utf-8", "surrogatepass")) < 1024 and x.isprintable() for x in said), (
        said
    )
    if code == 2:
        assert len(said) == 1, said


# ---- probe v1: forged tokens against the built-in verifier --------------------------------------------


V_ISS, V_AUD = "https://id.operator-domain.net", "https://surface.operator-domain.net/mcp"


RK = rsa.generate_private_key(public_exponent=65537, key_size=2048)


EK = ec.generate_private_key(ec.SECP256R1())


R2 = rsa.generate_private_key(public_exponent=65537, key_size=2048)


def _jwk_rsa(k, kid, **x):
    return {**json.loads(jwt.algorithms.RSAAlgorithm.to_jwk(k.public_key())), "kid": kid, **x}


def _jwk_ec(k, kid, **x):
    return {**json.loads(jwt.algorithms.ECAlgorithm.to_jwk(k.public_key())), "kid": kid, **x}


def _b(d: bytes) -> str:
    return base64.urlsafe_b64encode(d).rstrip(b"=").decode()


def _sign(alg, key, data):
    if alg == "RS256":
        return key.sign(data, padding.PKCS1v15(), hashes.SHA256())
    if alg == "ES256":
        r, s = decode_dss_signature(key.sign(data, ec.ECDSA(hashes.SHA256())))
        return r.to_bytes(32, "big") + s.to_bytes(32, "big")
    return b""


def _forge(hdr, pl, key=None, alg="RS256", sigbytes=None, raw_hdr=None, raw_pl=None):
    h = raw_hdr.encode() if raw_hdr is not None else json.dumps(hdr).encode()
    p = raw_pl.encode() if raw_pl is not None else json.dumps(pl).encode()
    si = _b(h) + "." + _b(p)
    sg = sigbytes if sigbytes is not None else _sign(alg, key, si.encode())
    return si + "." + _b(sg)


def _hs(secret, hdr, pl, alg="HS256"):
    si = _b(json.dumps(hdr).encode()) + "." + _b(json.dumps(pl).encode())
    digest = {"HS256": hashlib.sha256, "HS384": hashlib.sha384, "HS512": hashlib.sha512}[alg]
    return si + "." + _b(hmac.new(secret, si.encode(), digest).digest())


def _forged() -> list[tuple[str, object, bool]]:
    now = int(time.time())

    def good(**k):
        return {"iss": V_ISS, "aud": V_AUD, "sub": "ana", "exp": now + 600, **k}

    def without(name):
        return {k: v for k, v in good().items() if k != name}

    def hd(**k):
        return {"alg": "RS256", "kid": "k1", **k}

    pem = RK.public_key().public_bytes(
        serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo
    )
    c = [
        ("baseline RS256", _forge(hd(), good(), RK), True),
        ("ES256 e1", _forge({"alg": "ES256", "kid": "e1"}, good(), EK, "ES256"), True),
        ("alg none", _forge({"alg": "none", "kid": "k1"}, good(), None, "none"), False),
        ("alg None", _forge({"alg": "None", "kid": "k1"}, good(), None, "none"), False),
        ("alg NONE sigless", _forge({"alg": "NONE", "kid": "k1"}, good(), sigbytes=b""), False),
        ("alg missing", _forge({"kid": "k1"}, good(), RK), False),
        ("alg list", _forge({"alg": ["RS256"], "kid": "k1"}, good(), RK), False),
        ("alg with space", _forge({"alg": "RS256 ", "kid": "k1"}, good(), RK), False),
        ("alg lower", _forge({"alg": "rs256", "kid": "k1"}, good(), RK), False),
        (
            "ES256 header, RSA kid",
            _forge({"alg": "ES256", "kid": "k1"}, good(), EK, "ES256"),
            False,
        ),
        ("RS256 header, EC kid", _forge({"alg": "RS256", "kid": "e1"}, good(), RK), False),
        ("wrong key", _forge(hd(), good(), R2), False),
        ("sig empty", _forge(hd(), good(), sigbytes=b""), False),
        ("sig truncated", _forge(hd(), good(), RK)[:-10], False),
        ("kid unknown", _forge(hd(kid="zz"), good(), RK), False),
        ("kid int", _forge(hd(kid=1), good(), RK), False),
        ("kid null", _forge(hd(kid=None), good(), RK), False),
        ("kid empty", _forge(hd(kid=""), good(), RK), False),
        ("kid path", _forge(hd(kid="../../etc/passwd"), good(), RK), False),
        ("kid newline", _forge(hd(kid="k1\n"), good(), RK), False),
        ("kid case", _forge(hd(kid="K1"), good(), RK), False),
        ("jku ignored", _forge(hd(jku="http://127.0.0.1:1/x"), good(), RK), True),
        ("jwk embedded", _forge(hd(jwk=_jwk_rsa(R2, "k1")), good(), R2), False),
        ("crit", _forge(hd(crit=["exp"]), good(), RK), False),
        ("crit empty", _forge(hd(crit=[]), good(), RK), False),
        ("b64 false", _forge(hd(b64=False, crit=["b64"]), good(), RK), False),
        (
            "dup alg, none last",
            _forge(None, good(), RK, raw_hdr='{"alg":"RS256","alg":"none","kid":"k1"}'),
            False,
        ),
        ("iss trailing slash", _forge(hd(), good(iss=V_ISS + "/"), RK), False),
        ("iss case", _forge(hd(), good(iss=V_ISS.upper()), RK), False),
        ("iss list", _forge(hd(), good(iss=[V_ISS]), RK), False),
        ("iss missing", _forge(hd(), without("iss"), RK), False),
        ("aud list ours", _forge(hd(), good(aud=[V_AUD]), RK), True),
        ("aud list other", _forge(hd(), good(aud=["x"]), RK), False),
        ("aud empty list", _forge(hd(), good(aud=[]), RK), False),
        ("aud trailing slash", _forge(hd(), good(aud=V_AUD + "/"), RK), False),
        ("aud case", _forge(hd(), good(aud=V_AUD.upper()), RK), False),
        ("aud missing", _forge(hd(), without("aud"), RK), False),
        ("aud int", _forge(hd(), good(aud=1), RK), False),
        ("aud nested", _forge(hd(), good(aud=[[V_AUD]]), RK), False),
        ("exp past 31s", _forge(hd(), good(exp=now - 31), RK), False),
        ("exp missing", _forge(hd(), without("exp"), RK), False),
        ("exp str", _forge(hd(), good(exp=str(now + 600)), RK), False),
        ("exp bool", _forge(hd(), good(exp=True), RK), False),
        ("exp null", _forge(hd(), good(exp=None), RK), False),
        (
            "exp NaN",
            _forge(None, good(), RK, raw_pl=json.dumps(good()).replace(str(now + 600), "NaN")),
            False,
        ),
        ("exp -1", _forge(hd(), good(exp=-1), RK), False),
        ("nbf future 120s", _forge(hd(), good(nbf=now + 120), RK), False),
        ("nbf str", _forge(hd(), good(nbf="0"), RK), False),
        ("iat str", _forge(hd(), good(iat="x"), RK), False),
        ("sub missing", _forge(hd(), without("sub"), RK), False),
        ("sub empty", _forge(hd(), good(sub=""), RK), False),
        ("sub int", _forge(hd(), good(sub=5), RK), False),
        ("payload list", _forge(hd(), [1], RK), False),
        ("payload str", _forge(hd(), "x", RK), False),
        ("payload empty", _forge(hd(), None, RK, raw_pl=""), False),
        ("Bearer prefix", "Bearer " + _forge(hd(), good(), RK), False),
        ("non-ASCII", _forge(hd(), good(), RK) + "\u00e9", False),
        ("empty", "", False),
        ("dots", "..", False),
        ("None", None, False),
        ("100KB", _forge(hd(), good(pad="a" * 100000), RK), False),
        ("deep payload", _forge(None, good(), RK, raw_pl='{"a":' * 2000 + "1" + "}" * 2000), False),
    ]
    t = _forge(hd(), good(), RK)
    c += [("two parts", ".".join(t.split(".")[:2]), False), ("four parts", t + ".x", False)]
    for a in ("HS256", "HS384", "HS512"):
        c.append((f"{a} secret=PEM", _hs(pem, {"alg": a, "kid": "k1"}, good(), a), False))
        c.append(
            (
                f"{a} secret=JWK",
                _hs(json.dumps(_jwk_rsa(RK, "k1")).encode(), {"alg": a, "kid": "k1"}, good(), a),
                False,
            )
        )
    return c


def test_F14_probe_v1_forged_tokens_are_refused_and_good_ones_taken():
    keys = [_jwk_rsa(RK, "k1", use="sig", alg="RS256"), _jwk_ec(EK, "e1", use="sig")]
    wrong = []
    for name, tok, expected in _forged():
        v = oidc.Verifier(
            V_ISS, V_AUD, V_ISS + "/jwks", fetch=lambda _u: {"keys": keys}, clock=lambda: 1000.0
        )
        got = v(tok) is not None
        if got is not expected:
            wrong.append(name)
    assert not wrong, wrong


def test_F14_an_unreadable_origin_is_never_logged_as_sent(every_record):
    sent = "https://surface.operator-domain.net?" + "q" * 40 + "-client-text"
    port = sdk.free_port()
    app = _hosted(REAL_RESOURCE)
    with sdk.background_http(app, port):
        assert _status_of(port, origin=sent.encode()) == "403"
    refused = [r.getMessage() for r in every_record.seen if "invalid-origin" in r.getMessage()]
    assert refused == ["event=invalid-origin"], "the refused Origin was not logged by its event"
    assert not any("client-text" in text or "q" * 20 in text for text in refused), refused
