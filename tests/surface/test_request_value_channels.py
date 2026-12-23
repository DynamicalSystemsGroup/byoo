"""Every way a value borne by a request enters the hosted service, as a table: the completeness evidence of
the logging rule.

The rule: with the log detail `fixed` (the default), no log record of the process, from any logger, made at
any time, and nothing written to standard output or error, shows a value a request carried. The service's
own records are fixed templates; every other record is written as its logger, its level, a fixed event code
and the class names of its exception. With `full` (a loopback resource only), a record may show such a
value, but as one printable line under 1 KiB.

Each row sends a canary of its own through the real hosted service (started from its settings by the entry
point, with an operator's token hook that logs, warns, names threads and tasks, raises and stops with the
token it is given) and looks for the canary in every record (its whole state: message, arguments,
traceback, thread and task names) and in what was written. A new way in is a new row.
"""

from __future__ import annotations

import asyncio
import http.server
import json
import logging
import os
import secrets
import subprocess
import sys
import threading
import time
import types
import warnings

import httpx
import jwt
import pytest
from byoo_surface.layer.identity import Claim
from byoo_surface.mcp import __main__ as entry
from byoo_surface.mcp import oidc, sdk, settings
from byoo_surface.mcp.identity import Verified
from test_oidc import RSA_KEY, public_jwk
from test_operator_probes import HERE, REAL_ISSUER, _send, every_record, probe_env

__all__ = ["every_record"]  # the fixture, imported for the tests here

FORMAT = logging.Formatter("%(levelname)s %(name)s %(threadName)s %(taskName)s: %(message)s")


class Halt(BaseException):
    """A failure no layer catches as an `Exception`: it reaches the outermost one."""


class _Stub:
    """A local provider whose every answer names the path asked for (a body and an error that carry it)."""

    def __init__(self):
        class Handler(http.server.BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_GET(self):
                body = ("not json " + self.path).encode()
                self.send_response(404 if self.path.startswith("/missing") else 200)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.server.daemon_threads = True
        self.base = f"http://127.0.0.1:{self.server.server_address[1]}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def close(self):
        self.server.shutdown()
        self.server.server_close()


STUB: list[_Stub] = []
RESOURCE: list[str] = []


def _fixed_key_set(_url: str) -> dict:
    return {"keys": [public_jwk(RSA_KEY, "k1")]}


def channel_hook(token: str) -> Verified | None:
    """The operator's hook of the table: it does with the token all an operator's code might."""
    kind, _, canary = token.strip().partition("-")
    log = logging.getLogger("operator.hook")
    log.warning("hook saw %s", token)
    warnings.warn("hook warns " + token, stacklevel=1)
    if token.startswith("ey"):
        return oidc.Verifier(
            REAL_ISSUER, RESOURCE[0], "https://id.operator-domain.net/jwks", fetch=_fixed_key_set
        )(token)
    if kind == "boom":
        try:
            raise ValueError("inner " + canary)
        except ValueError as exc:
            raise RuntimeError("outer " + canary) from exc
    if kind == "exit":
        raise SystemExit("exit " + canary)
    if kind == "halt":
        raise Halt("halt " + canary)
    if kind == "thread":
        t = threading.Thread(target=lambda: log.warning("in a thread"), name=canary)
        t.start()
        t.join()
    if kind == "task":

        async def inner():
            log.warning("in a task")

        async def go():
            await asyncio.create_task(inner(), name=canary)

        asyncio.run(go())
    if kind == "late":
        threading.Thread(
            target=lambda: (time.sleep(0.4), log.warning("late %s", canary)), daemon=True
        ).start()
    if kind == "fetchfail":

        def failing(url):
            raise ValueError("the provider said " + canary)

        oidc.KeySet(REAL_ISSUER, "https://id.operator-domain.net/jwks", fetch=failing).key("k1")
    if kind == "fetchbody":
        try:
            oidc.fetch_json(STUB[0].base + "/body-" + canary)
        except ValueError:
            log.exception("the fetch failed")
        try:
            oidc.fetch_json(STUB[0].base + "/missing-" + canary)
        except ValueError:
            log.exception("the fetch failed")
    if kind == "httpx":
        try:
            httpx.get(STUB[0].base + "/missing-" + canary, timeout=5).raise_for_status()
        except httpx.HTTPError:
            log.exception("a client call failed")
    if kind == "pyjwt":
        try:
            jwt.decode(canary, "k", algorithms=["HS256"])
        except jwt.PyJWTError:
            log.exception("a token library failed")
    if kind == "anyio":
        import anyio

        raise anyio.WouldBlock(canary)
    return Verified(Claim(REAL_ISSUER, "ana", "c"), RESOURCE[0], int(time.time()) + 600)


class Started:
    """A hosted service of the table, as the entry point left the process: the record factory and the way
    warnings are shown are what its start put in, and nothing the tests put in."""

    def __init__(self, port: int, resource: str, factory, showwarning):
        self.port = port
        self.resource = resource
        self.factory = factory
        self.showwarning = showwarning


def _start(tmp_path_factory, detail: str):
    """One hosted service for the table, started by the entry point from its settings (with `detail` as its
    log detail); the process state its start made is kept, and the tests are run in it."""
    tmp_path = tmp_path_factory.mktemp("channels-" + detail)
    port = sdk.free_port()
    resource = f"http://127.0.0.1:{port}/mcp"
    RESOURCE[:] = [resource]
    if not STUB:
        STUB[:] = [_Stub()]
    module = types.ModuleType("channel_hook_module")
    module.hook = channel_hook
    caught = {}
    with pytest.MonkeyPatch.context() as mp:
        mp.setitem(sys.modules, "channel_hook_module", module)
        mp.setattr(sdk, "run_http", lambda app, host, p: caught.update(app=app))
        env = probe_env(
            tmp_path,
            **{
                settings.RESOURCE_VARIABLE: resource,
                settings.ALLOWED_HOSTS_VARIABLE: None,
                settings.TOKEN_HOOK_VARIABLE: "channel_hook_module:hook",
                settings.LOG_DETAIL_VARIABLE: detail,
            },
        )
        assert entry.main([], env) == 0
        started = Started(port, resource, logging.getLogRecordFactory(), warnings.showwarning)
        assert getattr(started.factory, "detail", None) == detail, (
            "the start did not install the factory"
        )
        with sdk.background_http(caught["app"], port):
            yield started


@pytest.fixture(scope="module")
def served(tmp_path_factory):
    yield from _start(tmp_path_factory, "fixed")
    STUB[0].close()
    STUB.clear()


@pytest.fixture(scope="module")
def served_full(tmp_path_factory, served):
    yield from _start(tmp_path_factory, "full")


def _in_start_state(started: Started) -> int:
    """Run the test in the process state the entry point's start made (not one the test makes): its
    record factory and its way of showing a warning. Returns the port."""
    RESOURCE[:] = [started.resource]
    logging.setLogRecordFactory(started.factory)
    warnings.showwarning = started.showwarning
    return started.port


def _pct(text: str, times: int) -> str:
    for _ in range(times):
        text = "".join(f"%{ord(c):02X}" for c in text)
    return text


def _jwt(**changes) -> str:
    claims = {"iss": REAL_ISSUER, "aud": RESOURCE[0], "sub": "ana", "exp": int(time.time()) + 300}
    headers = {"kid": "k1"}
    headers.update(changes.pop("headers", {}))
    claims.update(changes)
    return jwt.encode(claims, RSA_KEY, algorithm="RS256", headers=headers)


def _rpc(method: str, params=None, id_=1) -> bytes:
    return json.dumps(
        {"jsonrpc": "2.0", "id": id_, "method": method, "params": params or {}}
    ).encode()


LIST = _rpc("tools/list")
JSON = [("Content-Type", "application/json"), ("Accept", "application/json, text/event-stream")]


def request(port, method="POST", path="/mcp", headers=(), body=LIST, host=None, auth="ok-x"):
    """A raw request: the service's own host, a bearer token the hook takes, JSON, `body`."""
    lines_ = [f"{method} {path} HTTP/1.1", f"Host: {host or f'127.0.0.1:{port}'}"]
    if auth is not None:
        lines_.append(f"Authorization: Bearer {auth}")
    named = {k.lower() for k, _ in headers}
    lines_ += [f"{k}: {v}" for k, v in JSON if k.lower() not in named]
    lines_ += [f"{k}: {v}" for k, v in headers]
    if "content-length" not in named:
        lines_.append(f"Content-Length: {len(body)}")
    lines_.append("Connection: close")
    return ("\r\n".join(lines_) + "\r\n\r\n").encode("utf-8") + body


def _call(tool, arguments) -> bytes:
    return _rpc("tools/call", {"name": tool, "arguments": arguments})


ROWS = {
    # the Authorization header, every way it comes
    "authorization": lambda c, p: request(p, auth="ok-" + c),
    "authorization-odd-casing-and-spacing": lambda c, p: request(p, auth=None, headers=[("Authorization", f"bEaReR    ok-{c}  ")]),
    "authorization-repeated": lambda c, p: request(p, headers=[("Authorization", "Bearer ok-" + c)]),
    "authorization-basic": lambda c, p: request(p, auth=None, headers=[("Authorization", "Basic " + c)]),
    "authorization-scheme-repeated": lambda c, p: request(p, auth="Bearer ok-" + c),
    # other headers
    "cookie": lambda c, p: request(p, headers=[("Cookie", f"s={c}")]),
    "host": lambda c, p: request(p, host=c + ".operator-domain.net"),
    "host-with-port": lambda c, p: request(p, host=f"127.0.0.1:{p}0{c[:3]}"),
    "origin": lambda c, p: request(p, headers=[("Origin", f"https://{c}.operator-domain.net")]),
    "origin-unreadable": lambda c, p: request(p, headers=[("Origin", f"https://127.0.0.1?{c}")]),
    "referer": lambda c, p: request(p, headers=[("Referer", f"https://x.operator-domain.net/{c}")]),
    "x-forwarded": lambda c, p: request(p, headers=[("X-Forwarded-For", c), ("X-Forwarded-Host", c), ("Forwarded", f"host={c}")]),
    "header-name": lambda c, p: request(p, headers=[(c, "v")]),
    "header-value": lambda c, p: request(p, headers=[("X-Anything", c)]),
    "content-type-parameter": lambda c, p: request(p, headers=[("Content-Type", f"application/json; charset={c}")]),
    "content-type": lambda c, p: request(p, headers=[("Content-Type", f"application/{c}")]),
    "accept": lambda c, p: request(p, headers=[("Accept", f"application/{c}")]),
    "mcp-session-id": lambda c, p: request(p, headers=[("Mcp-Session-Id", c)]),
    "mcp-protocol-version": lambda c, p: request(p, headers=[("Mcp-Protocol-Version", c)]),
    # the request line
    "path-segment": lambda c, p: request(p, path="/mcp/" + c),
    "path-unknown": lambda c, p: request(p, path="/" + c),
    "path-metadata": lambda c, p: request(p, method="GET", path="/.well-known/oauth-protected-resource/" + c, body=b""),
    "method": lambda c, p: request(p, method=c.upper()),
    "query-key": lambda c, p: request(p, path=f"/mcp?{c}=1"),
    "query-value": lambda c, p: request(p, path=f"/mcp?a={c}"),
    "query-value-percent-encoded-once": lambda c, p: request(p, path=f"/mcp?a={_pct(c, 1)}"),
    "query-value-percent-encoded-twice": lambda c, p: request(p, path=f"/mcp?a={_pct(c, 2)}"),
    "query-token": lambda c, p: request(p, auth=None, path=f"/mcp?access_token=ok-{c}"),
    "fragment": lambda c, p: request(p, path=f"/mcp#{c}"),
    # bodies
    "form-body": lambda c, p: request(p, headers=[("Content-Type", "application/x-www-form-urlencoded")], body=f"token={c}".encode()),
    "multipart-body": lambda c, p: request(
        p,
        headers=[("Content-Type", "multipart/form-data; boundary=BB")],
        body=f'--BB\r\nContent-Disposition: form-data; name="{c}"\r\n\r\n{c}\r\n--BB--\r\n'.encode(),
    ),
    "json-body-malformed": lambda c, p: request(p, body=b'{"a": "' + c.encode() + b'", '),
    "json-body-field": lambda c, p: request(p, body=json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/list", c: c}).encode()),
    "jsonrpc-id": lambda c, p: request(p, body=_rpc("tools/list", id_=c)),
    "jsonrpc-method": lambda c, p: request(p, body=_rpc(c)),
    "jsonrpc-params": lambda c, p: request(p, body=_rpc("tools/list", {c: c})),
    "jsonrpc-params-wrong-type": lambda c, p: request(p, body=_rpc("tools/call", {"name": 7, "arguments": c})),
    "tool-name": lambda c, p: request(p, body=_call(c, {})),
    "tool-arguments": lambda c, p: request(p, body=_call("whoami", {c: c})),
    "tool-instance-and-record-names": lambda c, p: request(p, body=_call("show", {"instance": c, "record": c, "store": c})),
    "resource-uri": lambda c, p: request(p, body=_rpc("resources/read", {"uri": "byoo://" + c})),
    "prompt-name": lambda c, p: request(p, body=_rpc("prompts/get", {"name": c})),
    "client-name-and-version": lambda c, p: request(
        p,
        body=_rpc("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": c, "version": c}}),
    ),
    "notification": lambda c, p: request(p, body=json.dumps({"jsonrpc": "2.0", "method": "notifications/" + c}).encode()),
    "batch": lambda c, p: request(p, body=json.dumps([{"jsonrpc": "2.0", "id": c, "method": c}]).encode()),
    # tokens: claims and header fields, through the built-in verifier
    "jwt-subject": lambda c, p: request(p, auth=_jwt(sub=c), body=_call("whoami", {})),
    "jwt-audience-issuer-custom": lambda c, p: request(p, auth=_jwt(aud=c, iss=c, custom=c)),
    "jwt-header-kid-typ": lambda c, p: request(p, auth=_jwt(headers={"kid": c, "typ": c})),
    "jwt-header-alg": lambda c, p: request(p, auth=jwt.encode({"sub": c}, "k" * 32, algorithm="HS256", headers={"kid": c})),
    "jwt-garbage": lambda c, p: request(p, auth="eyJ" + c + "." + c + "." + c),
    # the operator's hook and what it calls
    "hook-raises-chained": lambda c, p: request(p, auth="boom-" + c),
    "hook-stops-the-process": lambda c, p: request(p, auth="exit-" + c),
    "hook-lets-out-a-base-exception": lambda c, p: request(p, auth="halt-" + c),
    "hook-anyio-exception": lambda c, p: request(p, auth="anyio-" + c),
    "hook-thread-name": lambda c, p: request(p, auth="thread-" + c),
    "hook-task-name": lambda c, p: request(p, auth="task-" + c),
    "hook-late-thread": lambda c, p: request(p, auth="late-" + c),
    "key-set-fetch-error": lambda c, p: request(p, auth="fetchfail-" + c),
    "key-set-fetch-body-and-status": lambda c, p: request(p, auth="fetchbody-" + c),
    "httpx-exception": lambda c, p: request(p, auth="httpx-" + c),
    "pyjwt-exception": lambda c, p: request(p, auth="pyjwt-" + c),
    # failures before the application, and the readiness route
    "readiness": lambda c, p: request(p, method="GET", path=f"/healthz?{c}={c}", host=c, auth=c, body=b""),
    "readiness-path-prefix": lambda c, p: request(p, method="GET", path="/healthz" + c, host=c, body=b""),
    "malformed-request-line": lambda c, p: f"GET /mcp?{c} HTTP/9.9\r\nHost: x\r\n\r\n".encode(),
    "malformed-header-line": lambda c, p: f"GET /mcp HTTP/1.1\r\nHost: x\r\nAuthorization: Bearer ok-{c}\r\nBad Header Line {c}\r\n\r\n".encode(),
    "content-length-not-a-number": lambda c, p: request(p, headers=[("Content-Length", c)]),
    "wrong-method": lambda c, p: request(p, method="PUT", path=f"/mcp?{c}"),
    "no-token": lambda c, p: request(p, auth=None, path=f"/mcp?a={c}"),
}  # fmt: skip
"""Each way in: a canary and the port give the bytes sent."""

LATE = {"hook-late-thread": 1.0}


def _canary(row: str) -> str:
    return "CNRY" + secrets.token_hex(8) + str(len(row))


def _shown(record: logging.LogRecord, canary: str) -> bool:
    text = FORMAT.format(record)
    return canary in text or canary.lower() in text.lower() or canary in repr(vars(record))


@pytest.mark.parametrize("row", sorted(ROWS))
def test_U13_no_request_value_shows_in_any_record_with_the_fixed_log_detail(
    row, served, every_record, capsys
):
    port = _in_start_state(served)
    canary = _canary(row)
    _send(port, ROWS[row](canary, port))
    time.sleep(LATE.get(row, 0.3))
    out = capsys.readouterr()
    assert canary not in out.out and canary not in out.err, (out.out + out.err)[-400:]
    shown = [FORMAT.format(r)[:300] for r in every_record.seen if _shown(r, canary)]
    assert not shown, shown
    got = _send(port, f"GET /healthz HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\n\r\n".encode())
    assert got.startswith(b"HTTP/1.1 200"), got[:100]


@pytest.mark.parametrize("row", sorted(ROWS))
def test_U13_with_the_full_log_detail_a_request_value_shows_only_bounded(
    row, served_full, every_record, capsys
):
    port = _in_start_state(served_full)
    canary = _canary(row)
    _send(port, ROWS[row](canary, port))
    time.sleep(LATE.get(row, 0.3))
    out = capsys.readouterr()
    assert canary not in out.out and canary not in out.err, (out.out + out.err)[-400:]
    for record in every_record.seen:
        text = logging.Formatter("%(levelname)s %(name)s: %(message)s").format(record)
        assert "\n" not in text and text.isprintable(), text[:300]
        assert len(text.encode("utf-8")) < 1024, len(text.encode("utf-8"))


def test_U13_the_table_names_every_channel_of_the_ruling():
    """The channels the ruling lists, each a row (a new channel is a new row)."""
    named = {
        "authorization", "authorization-odd-casing-and-spacing", "authorization-repeated", "cookie",
        "host", "origin", "referer", "x-forwarded", "header-name", "header-value", "path-segment",
        "query-key", "query-value", "query-value-percent-encoded-once", "query-value-percent-encoded-twice",
        "fragment", "form-body", "multipart-body", "json-body-field", "content-type-parameter", "jsonrpc-id",
        "jsonrpc-method", "jsonrpc-params", "tool-name", "tool-arguments", "resource-uri", "mcp-session-id",
        "client-name-and-version", "jwt-subject", "jwt-audience-issuer-custom", "jwt-header-kid-typ",
        "jwt-header-alg", "key-set-fetch-error", "key-set-fetch-body-and-status", "pyjwt-exception",
        "httpx-exception", "hook-anyio-exception", "malformed-request-line", "jsonrpc-params-wrong-type",
        "hook-warns", "hook-thread-name", "hook-task-name", "wrong-method", "hook-lets-out-a-base-exception",
        "readiness", "tool-instance-and-record-names", "hook-stops-the-process",
    }  # fmt: skip
    named.discard("hook-warns")  # every hook row warns with the token (channel_hook)
    assert named <= set(ROWS), sorted(named - set(ROWS))


# ---- the process state the start path leaves, seen from outside the process ------------------------------

CHILD = """
import json, logging, sys, warnings

from byoo_surface.mcp import __main__ as entry
from byoo_surface.mcp import sdk

canary = sys.argv[2]


def serve(app, host, port):
    log = logging.getLogger("operator.hook")
    log.warning("hook saw %s", canary)
    warnings.warn("hook warns " + canary, stacklevel=1)
    logging.getLogger("mcp.server").error("server saw %s", canary)
    try:
        raise ValueError("inner " + canary)
    except ValueError:
        log.exception("hook failed %s", canary)


sdk.run_http = serve
sys.exit(entry.main([], json.loads(sys.argv[1])))
"""


def _through_the_start_path(tmp_path, detail: str, canary: str):
    """`entry.main` in a process of its own, serving replaced by a function that logs, warns and raises a
    caught exception, all with `canary`; the status and what the process wrote to its two file descriptors."""
    env = probe_env(
        tmp_path,
        **{
            settings.RESOURCE_VARIABLE: "http://127.0.0.1:8000/mcp",
            settings.ALLOWED_HOSTS_VARIABLE: None,
            settings.LOG_DETAIL_VARIABLE: detail,
        },
    )
    done = subprocess.run(
        [sys.executable, "-c", CHILD, json.dumps(env), canary],
        env={"PATH": os.environ.get("PATH", ""), "PYTHONPATH": str(HERE)},
        stdin=subprocess.DEVNULL,
        capture_output=True,
        cwd=tmp_path,
        timeout=60,
        check=False,
    )
    return (
        done.returncode,
        done.stdout.decode("utf-8", "replace"),
        done.stderr.decode("utf-8", "replace"),
    )


def test_U13_the_start_path_leaves_the_process_writing_no_request_value_with_the_fixed_log_detail(
    tmp_path,
):
    canary = _canary("start-path")
    status, out, err = _through_the_start_path(tmp_path, "fixed", canary)
    assert status == 0, err[-400:]
    assert canary not in out and canary not in err and canary.lower() not in err.lower(), err[-600:]
    # the three records the serving made reached the file descriptor, as their event and the exception's
    # class names; the warning, taken through logging, is no line of its own
    assert err.count("event=") == 3 and "class=ValueError" in err, err


def test_U13_the_start_path_takes_a_warning_through_logging_so_that_it_is_written_as_a_record(
    tmp_path,
):
    canary = _canary("start-path-warning")
    status, _out, err = _through_the_start_path(tmp_path, "fixed", canary)
    assert status == 0, err[-400:]
    assert "UserWarning" not in err and "warns" not in err and canary not in err, err[-600:]


def test_U13_the_start_path_passes_the_log_detail_on_and_the_full_detail_is_one_bounded_line(
    tmp_path,
):
    canary = _canary("start-path-full")
    status, out, err = _through_the_start_path(tmp_path, "full", canary)
    assert status == 0, err[-400:]
    assert canary not in out
    assert canary in err, (
        "the full log detail shows what a record carries: the setting did not reach the factory"
    )
    for line in err.splitlines():
        assert line.isprintable() and len(line.encode("utf-8")) < 1024, line[:200]
