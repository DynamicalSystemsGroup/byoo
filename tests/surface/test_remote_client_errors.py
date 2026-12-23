"""The command line's remote client names the token or the cause when it cannot reach the service.

Every check runs the installed `byoo-surface --service URL` as a subprocess with only the environment a user
gives (`BYOO_SURFACE_TOKEN` or none), against a real hosted service (a refused token is the transport's own 401),
a stub that answers a status or closes the connection, or a port nobody listens on. What the user sees is the
surface's own four-part error: the missing token, the refused token (with the status), the service not reached
(with its host and port and the cause's class), another status; never the transport's exception group, and never
the token's value, which a sentinel token tests across the whole output.
"""

from __future__ import annotations

import http.server
import json
import os
import subprocess
import sys
import threading
from contextlib import contextmanager
from pathlib import Path

import pytest
from byoo_surface.mcp import sdk
from byoo_surface.stores.git import GitStore
from test_hosted_git import hosted

BIN = Path(sys.executable).parent
SENTINEL = "t-SENTINEL-4f9c1d7e-never-shown"
WHERE_SHOWN = "127.0.0.1:"


def _run(
    url: str, *argv: str, token: str | None = None
) -> tuple[subprocess.CompletedProcess, dict]:
    env = {k: v for k, v in os.environ.items() if not k.startswith("BYOO_")}
    if token is not None:
        env["BYOO_SURFACE_TOKEN"] = token
    done = subprocess.run(
        [str(BIN / "byoo-surface"), "--service", url, *argv, "--json"],
        env=env,
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
        stdin=subprocess.DEVNULL,
    )
    return done, json.loads(done.stdout)


@contextmanager
def stub(mode: str):
    """A server on a free local port that answers every request with the status `mode`, or closes the
    connection (`mode == "close"`)."""

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_POST(self):
            self.rfile.read(int(self.headers.get("content-length") or 0))
            if mode == "close":
                self.connection.close()
                return
            self.send_response(int(mode))
            self.send_header("content-length", "0")
            self.end_headers()

        do_GET = do_POST

        def log_message(self, *_):
            pass

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_address[1]}/mcp"
    finally:
        server.shutdown()
        server.server_close()


def _never_shows_the_token(done: subprocess.CompletedProcess) -> None:
    assert SENTINEL not in done.stdout + done.stderr
    assert "Traceback" not in done.stderr and "ExceptionGroup" not in done.stdout + done.stderr


def _named(shown: dict, kind: str, *, found: tuple[str, ...], where: str | None = None) -> None:
    assert shown["outcome"] == "error" and shown["kind"] == kind, shown
    for part in ("found", "where", "required"):
        assert shown[part] and "\n" not in shown[part] and len(shown[part]) < 400, shown
    for word in found:
        assert word in shown["found"], shown
    if where is not None:
        assert where in shown["where"], shown
    assert shown["required"] != "a command the command line's parts can run", shown


def test_no_token_set_is_refused_naming_the_variable():
    with stub("401") as url:
        done, shown = _run(url, "whoami")
    assert done.returncode == 4, done
    _named(shown, "surface:bad-arguments", found=("BYOO_SURFACE_TOKEN", "not set"))
    assert "BYOO_SURFACE_TOKEN" in shown["required"]
    _never_shows_the_token(done)


@pytest.mark.parametrize("status", ["401", "403"])
def test_a_refused_token_names_the_variable_and_the_status(status):
    with stub(status) as url:
        done, shown = _run(url, "whoami", token=SENTINEL)
    assert done.returncode == 4, done
    _named(shown, "surface:unbound", found=("BYOO_SURFACE_TOKEN", status))
    assert shown["detail"] == int(status)
    _never_shows_the_token(done)


def test_a_refused_token_at_a_real_hosted_service_names_the_variable_and_the_status(tmp_path):
    with hosted("ant", GitStore(tmp_path / "service"), "ant-remote", test=True) as url:
        done, shown = _run(url, "whoami", token=SENTINEL)
        legit, who = _run(url, "whoami", token="t-bot-marked")
    assert done.returncode == 4, done
    _named(shown, "surface:unbound", found=("BYOO_SURFACE_TOKEN", "401"), where=WHERE_SHOWN)
    _never_shows_the_token(done)
    assert legit.returncode == 0 and who["outcome"] == "result", (
        legit,
        who,
    )  # a valid token: unchanged
    assert who["value"]["test"] is True


def test_a_service_that_is_down_names_the_address_and_the_cause():
    url = f"http://127.0.0.1:{sdk.free_port()}/mcp"  # a port nobody listens on
    done, shown = _run(url, "whoami", token=SENTINEL)
    assert done.returncode == 4, done
    _named(
        shown, "surface:raised", found=("could not be reached", "ConnectError"), where=WHERE_SHOWN
    )
    assert url.rsplit("/", 1)[0].rsplit(":", 1)[1] in shown["found"]  # the port
    assert shown["detail"] == "ConnectError"
    _never_shows_the_token(done)


def test_a_service_that_closes_the_connection_names_the_address_and_the_cause():
    with stub("close") as url:
        done, shown = _run(url, "whoami", token=SENTINEL)
    assert done.returncode == 4, done
    _named(shown, "surface:raised", found=("could not be reached", "RemoteProtocolError"))
    _never_shows_the_token(done)


def test_a_name_that_does_not_resolve_names_the_cause():
    done, shown = _run("http://no-such-host.invalid:9/mcp", "whoami", token=SENTINEL)
    assert done.returncode == 4, done
    _named(shown, "surface:raised", found=("could not be reached", "no-such-host.invalid:9"))
    _never_shows_the_token(done)


@pytest.mark.parametrize("status", ["500", "503"])
def test_another_status_is_one_bounded_line_naming_it(status):
    with stub(status) as url:
        done, shown = _run(url, "whoami", token=SENTINEL)
    assert done.returncode == 4, done
    _named(shown, "surface:raised", found=(f"answered {status}",))
    _never_shows_the_token(done)


@pytest.mark.skipif(os.environ.get("BYOO_FULL") != "1", reason="waits out the 30 s handshake limit")
def test_an_answer_that_is_not_mcp_ends_with_a_named_error():
    class Html(http.server.BaseHTTPRequestHandler):
        def do_POST(self):
            self.rfile.read(int(self.headers.get("content-length") or 0))
            body = b"not mcp"
            self.send_response(200)
            self.send_header("content-type", "text/html")
            self.send_header("content-length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *_):
            pass

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Html)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        done, shown = _run(
            f"http://127.0.0.1:{server.server_address[1]}/mcp", "whoami", token=SENTINEL
        )
    finally:
        server.shutdown()
        server.server_close()
    assert done.returncode == 4, done
    _named(
        shown,
        "surface:raised",
        found=("answered, but not as an MCP service within 30 s", "127.0.0.1:"),
    )
    assert "could not be reached" not in shown["found"] and "TimeoutError" not in json.dumps(shown)
    _never_shows_the_token(done)
