"""The review of the start path, kept as tests: what each bind failure is taken to be, what a server that
stops with a status means, and how the address of the service is written.

- a bind that fails with `EACCES` (a privileged port) or `EADDRINUSE` is the port's (named `BYOO_SURFACE_PORT`);
  any other failure of the bind is the host's (named `BYOO_SURFACE_HOST`);
- a server that exits with a non-zero status (or a message) ends the start with one `cannot serve` refusal and
  status 2; one that exits with 0 or no status ends it quietly, status 0;
- an address is written `host:port`, an IPv6 address in brackets (`[::1]:8000`).
"""

from __future__ import annotations

import asyncio
import errno
import os

import pytest
from byoo_surface.mcp import __main__ as entry
from byoo_surface.mcp import operator, sdk, settings
from test_operator import hosted_env


def _fail_to_bind(monkeypatch, code: int) -> None:
    async def create_server(self, *args, **kwargs):
        raise OSError(code, os.strerror(code))

    monkeypatch.setattr(asyncio.base_events.BaseEventLoop, "create_server", create_server)


PORT_ONES = [errno.EACCES, errno.EADDRINUSE]
HOST_ONES = [errno.EADDRNOTAVAIL, errno.EAFNOSUPPORT, errno.EINVAL]


@pytest.mark.parametrize("code", PORT_ONES, ids=[errno.errorcode[c] for c in PORT_ONES])
def test_a_port_the_service_cannot_take_is_the_ports_failure(monkeypatch, code):
    _fail_to_bind(monkeypatch, code)
    with pytest.raises(sdk.Unbindable) as refused:
        sdk.bindable("127.0.0.1", 80)
    assert refused.value.what == "port" and "cannot bind port 80" in str(refused.value)


@pytest.mark.parametrize("code", HOST_ONES, ids=[errno.errorcode[c] for c in HOST_ONES])
def test_any_other_failure_to_bind_is_the_hosts_failure(monkeypatch, code):
    _fail_to_bind(monkeypatch, code)
    with pytest.raises(sdk.Unbindable) as refused:
        sdk.bindable("127.0.0.1", 8000)
    assert refused.value.what == "host" and "cannot bind 127.0.0.1" in str(refused.value)


@pytest.mark.parametrize("code, variable, other", [
    (errno.EACCES, settings.PORT_VARIABLE, settings.HOST_VARIABLE),
    (errno.EADDRINUSE, settings.PORT_VARIABLE, settings.HOST_VARIABLE),
    (errno.EADDRNOTAVAIL, settings.HOST_VARIABLE, settings.PORT_VARIABLE),
])  # fmt: skip
def test_the_start_is_refused_naming_the_setting_the_bind_failure_is_about(
    tmp_path, monkeypatch, capsys, code, variable, other
):
    _fail_to_bind(monkeypatch, code)
    monkeypatch.setattr(entry.sdk, "run_http", lambda app, host, port: pytest.fail("served"))
    status = entry.main(
        [], hosted_env(tmp_path, 80, **{settings.PORT_VARIABLE: "80"}), preflight=True
    )
    err = capsys.readouterr().err
    assert status == entry.REFUSED and len(err.splitlines()) == 1, err
    assert f"{variable}: " in err and other not in err, err


# ---- a server that stops with a status -------------------------------------------------------------------


def _served(tmp_path, monkeypatch, capsys, stops):
    def run_http(app, host, port):
        raise stops

    monkeypatch.setattr(entry.sdk, "run_http", run_http)
    status = entry.main([], hosted_env(tmp_path, 8123, **{settings.PORT_VARIABLE: "8123"}))
    return status, capsys.readouterr().err.splitlines()


@pytest.mark.parametrize("code", [1, 2, 3, 255, "boom", True])
def test_a_server_that_exits_with_a_status_ends_the_start_with_one_refusal(
    tmp_path, monkeypatch, capsys, code
):
    status, written = _served(tmp_path, monkeypatch, capsys, SystemExit(code))
    assert status == entry.REFUSED, (status, written)
    assert written[-1] == (
        "byoo_surface.mcp: cannot serve on 127.0.0.1:8123 (BYOO_SURFACE_HOST, BYOO_SURFACE_PORT)"
    )
    assert sum("cannot serve" in line for line in written) == 1 and "boom" not in " ".join(written)


@pytest.mark.parametrize("code", [0, None])
def test_a_server_that_exits_with_no_status_or_zero_ends_the_start_quietly(
    tmp_path, monkeypatch, capsys, code
):
    status, written = _served(tmp_path, monkeypatch, capsys, SystemExit(code))
    assert status == 0, (status, written)
    assert not any("cannot serve" in line for line in written), written


def test_a_server_that_returns_ends_the_start_quietly(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(entry.sdk, "run_http", lambda app, host, port: None)
    status = entry.main([], hosted_env(tmp_path, 8123, **{settings.PORT_VARIABLE: "8123"}))
    assert status == 0 and "cannot serve" not in capsys.readouterr().err


# ---- the address, written -------------------------------------------------------------------------------


ADDRESSES = [
    ("127.0.0.1", "127.0.0.1:8000"),
    ("0.0.0.0", "0.0.0.0:8000"),
    ("localhost", "localhost:8000"),
    ("::1", "[::1]:8000"),
    ("::", "[::]:8000"),
    ("fe80::1", "[fe80::1]:8000"),
]


@pytest.mark.parametrize("host, written", ADDRESSES)
def test_the_start_line_writes_the_address_with_an_ipv6_host_in_brackets(tmp_path, host, written):
    env = hosted_env(
        tmp_path, 8000, **{settings.HOST_VARIABLE: host, settings.PORT_VARIABLE: "8000"}
    )
    s = settings.settings([], env)
    line = operator.startup_lines(s, sdk.own_hosts(s.resource))[-1]
    assert f" on {written}; " in line, line


@pytest.mark.parametrize("host, written", ADDRESSES)
def test_the_refusal_to_serve_writes_the_address_the_same_way(
    tmp_path, monkeypatch, capsys, host, written
):
    def run_http(app, host, port):
        raise SystemExit(1)

    monkeypatch.setattr(entry.sdk, "run_http", run_http)
    env = hosted_env(
        tmp_path, 8000, **{settings.HOST_VARIABLE: host, settings.PORT_VARIABLE: "8000"}
    )
    assert entry.main([], env) == entry.REFUSED
    assert f"cannot serve on {written} (" in capsys.readouterr().err.splitlines()[-1]
