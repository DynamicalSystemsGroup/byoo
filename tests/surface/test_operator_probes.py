"""The reviewers' probes of the hosted entry point, kept as tests: every value a hostile or careless operator
or client can give, and what the service must do with it.

Each probe of the four reviews of the hosted entry point is here as a deterministic test (the probe scripts
`fz`, `fz2`, `fz3`, `lo`, `warn`, `rdy`, `real`, `idp`, `lg3`/`lg5`, and the mutant-killing cases), so the
next review starts from them. The rules they hold:

- a refusal at start is ONE printable line under 1 KiB of UTF-8, naming the setting's variable, with exit
  status 2 and no traceback, whatever the value (S1);
- an accepted start writes only bounded, printable lines (S2);
- every log record of the running service, from any logger, is one printable line under 1 KiB, and never
  holds the bearer token in hand (S3);
- `localhost`, `localhost.`, 127.0.0.0/8 and ::1 are the local machine everywhere (S4).
"""

from __future__ import annotations

import json
import logging
import os
import socket
import subprocess
import sys
import time
import types
from pathlib import Path

import httpx
import pytest
from byoo_surface.layer.identity import Claim
from byoo_surface.mcp import __main__ as entry
from byoo_surface.mcp import lines, sdk, settings
from byoo_surface.mcp.identity import Verified
from test_oidc import token, verifier
from test_operator import hosted_env, started_or_raised

HERE = Path(__file__).resolve().parent


REAL_RESOURCE = "https://surface.operator-domain.net/mcp"


REAL_ISSUER = "https://id.operator-domain.net"


URL_VARIABLES = (settings.RESOURCE_VARIABLE, settings.ISSUER_VARIABLE, settings.JWKS_VARIABLE)


PATHS = {
    settings.RESOURCE_VARIABLE: "/mcp",
    settings.ISSUER_VARIABLE: "",
    settings.JWKS_VARIABLE: "/jwks",
}


def probe_env(tmp_path, **changes) -> dict[str, str]:
    """The reviewers' base: a real-looking resource and issuer, the built-in verifier."""
    base = {
        settings.RESOURCE_VARIABLE: REAL_RESOURCE,
        settings.ISSUER_VARIABLE: REAL_ISSUER,
        settings.ALLOWED_HOSTS_VARIABLE: "surface.operator-domain.net",
        settings.TOKEN_HOOK_VARIABLE: None,
    }
    base.update(changes)
    return hosted_env(tmp_path, 8000, **base)


def install_factory() -> None:
    getattr(lines, "install", lambda: None)()


def holding(*secrets):
    """The token in hand for the records made inside the block (`lines.holding`)."""
    import contextlib

    return getattr(lines, "holding", lambda *_: contextlib.nullcontext())(*secrets)


def judged(code, err: str, variable: str | None) -> str:
    """S1 and S2 over one start; the verdict: `accept` or `refuse`."""
    assert not str(code).startswith("raised"), (code, err[:300])
    assert "Traceback" not in err, err[:300]
    out = err.splitlines()
    for line in out:
        assert len(line.encode("utf-8")) < 1024 and line.isprintable(), line[:200]
    if code == 0:
        return "accept"
    assert code == 2 and len(out) == 1, (code, err[:400])
    if variable is not None:
        assert variable in out[0], out[0][:300]
    return "refuse"


# ---- probe fz: the URL settings' hosts ----------------------------------------------------------------


HOSTS = [
    "example.com", "example.com.", "www.example.COM", "EXAMPLE.NET", "a.b.example.org", "foo.example",
    "x.test", "a.invalid", "foo.localhost", "foo.localhost.", "localhost", "localhost.", "LOCALHOST",
    "127.0.0.1", "127.1", "0x7f.1", "2130706433", "[::1]", "[::1]:8443", "[fe80::1%25en0]",
    "[fe80::1%en0]", "::1", "example.com%2e", "example%2Ecom", "ex%00.com", "a%2fb.com",
    "user@real.operator-domain.net", "user:pw@real.operator-domain.net", "real.operator-domain.net.",
    "REAL.Operator-Domain.NET", "b\u00fccher.operator-domain.net", "fa\u200cil.ir",
    "\u0646\u0627\u0645\u0647\u200c\u0627\u06cc.ir", "xn--bcher-kva.operator-domain.net",
    "xn--a.operator-domain.net", "xn--.operator-domain.net", "xn--zzzzzzzzzzzz.operator-domain.net",
    "a" * 70 + ".net", "a" * 1000 + ".net", "\u0430pple.operator-domain.net", "example\u3002com",
    "example\uff0ecom", "exam\uff50le.com", "example.com\u2024", "\u2024", "", "a b.net", "a\x00b.net",
    "a\rb.net", "a\nb.net", "a\x1bb.net", "a\u202eb.net", "a\u2028b.net", "a\u2029b.net", "a\x85b.net",
    "a\ud800b.net", "\U0001f600.operator-domain.net", "\u4e2d" * 300 + ".net", "*.operator-domain.net",
    "real.operator-domain.net:99999", "real.operator-domain.net:abc", "real.operator-domain.net:",
    "real.operator-domain.net:8443", "1.2.3.4", "[2001:db8::1]", "999.1.1.1", "a..b.net", ".net", "a.net..",
]  # fmt: skip


ACCEPTED = "accepted"
RESERVED = "reserved for tests and examples"
PERCENT = "percent sign"
NOURL = "is not a URL with a usable host and port"
PARSER = "the service's URL parser refuses"
NOTNAME = "that is not a host name, an address or an internationalised name"
NOHOST = "names no host"
SPACE = "a space or a character that cannot be printed"
UNUSABLE = "holds a character that cannot be printed or used"
PUBLISHED = "published to every client"
KEYSET_USERINFO = "holds a user name or password"
EMPTYPORT = "names a port that is not a number"


VERDICT = {
    'example.com': RESERVED,
    'example.com.': RESERVED,
    'www.example.COM': RESERVED,
    'EXAMPLE.NET': RESERVED,
    'a.b.example.org': RESERVED,
    'foo.example': RESERVED,
    'x.test': RESERVED,
    'a.invalid': RESERVED,
    'foo.localhost': RESERVED,
    'foo.localhost.': RESERVED,
    'localhost': ACCEPTED,
    'localhost.': ACCEPTED,
    'LOCALHOST': ACCEPTED,
    '127.0.0.1': ACCEPTED,
    '127.1': ACCEPTED,
    '0x7f.1': ACCEPTED,
    '2130706433': ACCEPTED,
    '[::1]': ACCEPTED,
    '[::1]:8443': ACCEPTED,
    '[fe80::1%25en0]': PERCENT,
    '[fe80::1%en0]': PERCENT,
    '::1': NOURL,
    'example.com%2e': PERCENT,
    'example%2Ecom': PERCENT,
    'ex%00.com': PERCENT,
    'a%2fb.com': PERCENT,
    'user@real.operator-domain.net': { 'resource': PUBLISHED, 'issuer': PUBLISHED, 'jwks': KEYSET_USERINFO },
    'user:pw@real.operator-domain.net': { 'resource': PUBLISHED, 'issuer': PUBLISHED, 'jwks': KEYSET_USERINFO },
    'real.operator-domain.net.': ACCEPTED,
    'REAL.Operator-Domain.NET': ACCEPTED,
    'bücher.operator-domain.net': ACCEPTED,
    'fa\u200cil.ir': PARSER,
    'نامه\u200cای.ir': ACCEPTED,
    'xn--bcher-kva.operator-domain.net': ACCEPTED,
    'xn--a.operator-domain.net': PARSER,
    'xn--.operator-domain.net': PARSER,
    'xn--zzzzzzzzzzzz.operator-domain.net': PARSER,
    "a" * 70 + ".net": NOTNAME,
    "a" * 1000 + ".net": NOTNAME,
    'аpple.operator-domain.net': ACCEPTED,
    'example。com': RESERVED,
    'example．com': RESERVED,
    'examｐle.com': RESERVED,
    'example.com․': PARSER,
    '․': PARSER,
    '': NOHOST,
    'a b.net': SPACE,
    'a\x00b.net': UNUSABLE,
    'a\rb.net': UNUSABLE,
    'a\nb.net': UNUSABLE,
    'a\x1bb.net': UNUSABLE,
    'a\u202eb.net': UNUSABLE,
    'a\u2028b.net': UNUSABLE,
    'a\u2029b.net': UNUSABLE,
    'a\x85b.net': UNUSABLE,
    'a\ud800b.net': UNUSABLE,
    '😀.operator-domain.net': ACCEPTED,
    "\u4e2d" * 300 + ".net": NOTNAME,
    '*.operator-domain.net': NOTNAME,
    'real.operator-domain.net:99999': NOURL,
    'real.operator-domain.net:abc': NOURL,
    'real.operator-domain.net:': EMPTYPORT,
    'real.operator-domain.net:8443': ACCEPTED,
    '1.2.3.4': ACCEPTED,
    '[2001:db8::1]': ACCEPTED,
    '999.1.1.1': PARSER,
    'a..b.net': NOTNAME,
    '.net': NOTNAME,
    'a.net..': NOTNAME,
}  # fmt: skip
"""The verdict on every host of `HOSTS`, from the design's rules: `ACCEPTED`, or the text of the refusal that
must be in the line (the rule that refuses it). A host with a user name or password is refused in
every URL setting, and an empty port (`host:`) in every one: a port that is not a number. A different verdict
(a host taken where it was refused, or refused by another rule) fails."""


@pytest.mark.parametrize("variable", URL_VARIABLES)
@pytest.mark.parametrize("host", HOSTS)
def test_F14_probe_fz_a_url_host_is_refused_by_name_or_taken_cleanly(
    variable, host, tmp_path, monkeypatch, capsys
):
    env = probe_env(tmp_path, **{variable: f"https://{host}{PATHS[variable]}"})
    _app, code, err = started_or_raised(env, monkeypatch, capsys)
    verdict = judged(code, err, variable)
    expected = VERDICT[host]
    if isinstance(expected, dict):
        expected = expected[variable.removeprefix("BYOO_SURFACE_").removesuffix("_URL").lower()]
    if expected == ACCEPTED:
        assert verdict == "accept", (host, err)
    else:
        assert verdict == "refuse", (host, err)
        assert expected in err, (host, expected, err)
        assert "cannot start" not in err, err


def test_F14_probe_fz_every_host_has_a_verdict():
    assert set(VERDICT) == set(HOSTS) and len(VERDICT) == len(HOSTS)


# ---- probes fz2, fz3: every setting with hostile values --------------------------------------------


HOSTILE = [
    ("1e6", "x" * 10**6), ("cjk", "\u4e2d" * 400), ("cjk+x", "x" + "\u4e2d" * 400),
    ("bidi", "a\u202eb\u2028c\x85d\x00e\r\nf\x1bg"), ("surrogate", "a\ud800b"),
    ("emoji", "\U0001f600" * 500), ("modattr", "nomod:attr"), ("modattr2", "surface_kit:nope"),
    ("colon-only", ":"), ("a:b:c", "a:b:c"), ("nul", "a\x00b"), ("space", " "),
    ("numeric", "99999999999999999999"), ("neg", "-1"), ("pct", "%2e%00%2f"),
    ("bad-ref-1e6", "x" * 10**6 + ":" + "x" * 10**6),
]  # fmt: skip


SETTINGS = [
    settings.TOKEN_HOOK_VARIABLE, settings.SURFACE_VARIABLE, settings.INSTALLED_VARIABLE,
    settings.ENTRY_VARIABLE, settings.INSTANCE_VARIABLE, settings.STORE_VARIABLE,
    settings.BINDINGS_VARIABLE, settings.HOST_VARIABLE, settings.PORT_VARIABLE,
    settings.ALLOWED_HOSTS_VARIABLE, settings.ALLOWED_ORIGINS_VARIABLE, settings.KEY_GRACE_VARIABLE,
    settings.HTTP_VARIABLE, settings.TEST_IDENTITIES_VARIABLE, settings.ACTOR_VARIABLE,
    settings.RESOURCE_VARIABLE, settings.ISSUER_VARIABLE, settings.JWKS_VARIABLE,
]  # fmt: skip


MUST_REFUSE_SETTING = {
    settings.TOKEN_HOOK_VARIABLE, settings.SURFACE_VARIABLE, settings.INSTALLED_VARIABLE,
    settings.HOST_VARIABLE, settings.PORT_VARIABLE, settings.KEY_GRACE_VARIABLE,
    settings.HTTP_VARIABLE, settings.TEST_IDENTITIES_VARIABLE, settings.ACTOR_VARIABLE,
    settings.RESOURCE_VARIABLE, settings.ISSUER_VARIABLE, settings.JWKS_VARIABLE,
}  # fmt: skip


@pytest.mark.parametrize("variable", SETTINGS)
@pytest.mark.parametrize("label, value", HOSTILE, ids=[h[0] for h in HOSTILE])
def test_F14_probe_fz2_every_setting_with_a_hostile_value_is_refused_by_name_or_taken_cleanly(
    variable, label, value, tmp_path, monkeypatch, capsys
):
    monkeypatch.chdir(tmp_path)  # a relative store path is made under the test's own directory
    changes = {variable: value}
    if variable == settings.HOST_VARIABLE and label == "numeric":
        changes[variable] = (
            value  # a name of digits: the bind check, not the settings, has the last word
        )
    _app, code, err = started_or_raised(probe_env(tmp_path, **changes), monkeypatch, capsys)
    verdict = judged(code, err, variable)
    if variable in MUST_REFUSE_SETTING and label not in ("numeric",):
        assert verdict == "refuse", (variable, label, err[:300])
    if label in ("nul", "surrogate", "bidi"):
        assert verdict == "refuse", (variable, label, err[:300])
    if verdict == "refuse":
        assert "cannot start" not in err, err[:300]


@pytest.mark.parametrize(
    "variable, value",
    [
        (settings.TOKEN_HOOK_VARIABLE, "nomod:attr"),
        (settings.SURFACE_VARIABLE, "nomod:attr"),
        (settings.TOKEN_HOOK_VARIABLE, "surface_kit:nope"),
        (settings.SURFACE_VARIABLE, ":"),
        (settings.TOKEN_HOOK_VARIABLE, ":"),
        (settings.INSTALLED_VARIABLE, "nomod:attr"),
        (settings.BINDINGS_VARIABLE, "/nonexistent/bindings.json"),
        (settings.ENTRY_VARIABLE, "not-installed"),
        (settings.STORE_VARIABLE, "/" + "s" * 5000),
        (settings.STORE_VARIABLE, "/tmp/a\x00b"),
        (settings.INSTANCE_VARIABLE, "a\ud800b"),
    ],
)
def test_F14_probe_fz2_a_plausible_bad_value_is_refused_naming_its_variable(
    variable, value, tmp_path, monkeypatch, capsys
):
    changes = {variable: value}
    if variable == settings.SURFACE_VARIABLE:
        changes[settings.STORE_VARIABLE] = None
    _app, code, err = started_or_raised(probe_env(tmp_path, **changes), monkeypatch, capsys)
    assert judged(code, err, variable) == "refuse", err
    assert "cannot start" not in err, err


# ---- probe lo and warn: one loopback predicate ------------------------------------------------------


LOOPBACK = [
    "127.0.0.1",
    "127.0.0.2",
    "127.255.0.9",
    "localhost",
    "localhost.",
    "LOCALHOST",
    "[::1]",
]


NOT_LOOPBACK_HTTP = ["foo.localhost", "0.0.0.0", "10.0.0.1", "surface.operator-domain.net"]


@pytest.mark.parametrize("variable", URL_VARIABLES)
@pytest.mark.parametrize("host", LOOPBACK)
def test_F14_probe_lo_a_loopback_http_url_is_taken(variable, host, tmp_path, monkeypatch, capsys):
    value = f"http://{host}:8000{PATHS[variable]}"
    changes = {variable: value}
    if variable == settings.RESOURCE_VARIABLE:
        changes[settings.ALLOWED_HOSTS_VARIABLE] = None
    _app, code, err = started_or_raised(probe_env(tmp_path, **changes), monkeypatch, capsys)
    assert judged(code, err, variable) == "accept", err


@pytest.mark.parametrize("variable", URL_VARIABLES)
@pytest.mark.parametrize("host", NOT_LOOPBACK_HTTP)
def test_F14_probe_lo_an_http_url_beyond_the_local_machine_is_refused(
    variable, host, tmp_path, monkeypatch, capsys
):
    changes = {variable: f"http://{host}:8000{PATHS[variable]}"}
    _app, code, err = started_or_raised(probe_env(tmp_path, **changes), monkeypatch, capsys)
    assert judged(code, err, variable) == "refuse", err


def test_F14_probe_lo_one_loopback_predicate_answers_every_check():
    from byoo_surface.mcp import oidc

    loopback = getattr(oidc, "loopback", lambda host: False)
    for host in ("localhost", "localhost.", "LOCALHOST.", "127.0.0.1", "127.9.9.9", "::1", "[::1]"):
        assert loopback(host) and settings.on_local_machine(host), host
    for url in (
        "http://localhost./x",
        "http://LOCALHOST/x",
        "http://127.0.0.2:9/x",
        "http://[::1]/x",
    ):
        assert oidc.secure_url(url), url
    for url in ("http://foo.localhost/x", "http://0.0.0.0/x"):
        assert not oidc.secure_url(url), url
    for host in ("foo.localhost", "0.0.0.0", "::", "10.0.0.1", "", None):
        assert not loopback(host) and not settings.on_local_machine(host), host


WIDE = ["0.0.0.0", "::", "192.168.1.5", "surface.operator-domain.net"]


NARROW = ["127.0.0.1", "localhost", "::1", "127.0.0.2", "LOCALHOST."]


@pytest.mark.parametrize("bind", WIDE + NARROW)
@pytest.mark.parametrize(
    "variable, value",
    [
        (settings.RESOURCE_VARIABLE, "http://127.0.0.1:8000/mcp"),
        (settings.ISSUER_VARIABLE, "http://localhost:9000"),
        (settings.JWKS_VARIABLE, "http://[::1]:9/jwks"),
    ],
)
def test_F14_probe_warn_a_loopback_url_with_a_wider_bind_is_warned_and_only_then(
    bind, variable, value, tmp_path, monkeypatch, capsys
):
    changes = {variable: value, settings.HOST_VARIABLE: bind}
    if variable == settings.RESOURCE_VARIABLE:
        changes[settings.ALLOWED_HOSTS_VARIABLE] = None
    _app, code, err = started_or_raised(probe_env(tmp_path, **changes), monkeypatch, capsys)
    assert judged(code, err, variable) == "accept", err
    warned = [
        line for line in err.splitlines() if line.startswith("WARNING") and "container" in line
    ]
    assert len(warned) == (1 if bind in WIDE else 0), (bind, err)


def test_F14_probe_warn_a_bracketed_bind_host_is_refused_naming_it(tmp_path, monkeypatch, capsys):
    env = probe_env(tmp_path, **{settings.HOST_VARIABLE: "[::]"})
    _app, code, err = started_or_raised(env, monkeypatch, capsys)
    assert judged(code, err, settings.HOST_VARIABLE) == "refuse", err


# ---- the survivors of the reviewers' mutants --------------------------------------------------------


@pytest.mark.parametrize("variable", URL_VARIABLES)
def test_F14_a_joiner_outside_an_internationalised_host_is_refused_naming_it(
    variable, tmp_path, monkeypatch, capsys
):
    value = f"https://surface.operator-domain.net/a\u200cb{PATHS[variable]}"
    _app, code, err = started_or_raised(
        probe_env(tmp_path, **{variable: value}), monkeypatch, capsys
    )
    assert judged(code, err, variable) == "refuse" and "joiner" in err, err


@pytest.mark.parametrize("variable", URL_VARIABLES)
@pytest.mark.parametrize("bad", ["\x00", "\x1b", "\r", "\t", "\x7f"])
def test_F14_a_character_that_cannot_be_printed_in_a_url_is_refused_naming_it(
    variable, bad, tmp_path, monkeypatch, capsys
):
    value = f"https://a{bad}b.operator-domain.net{PATHS[variable]}"
    _app, code, err = started_or_raised(
        probe_env(tmp_path, **{variable: value}), monkeypatch, capsys
    )
    assert judged(code, err, variable) == "refuse" and "printed" in err, err


# ---- probe real: the real entry point, in its own process -------------------------------------------


def run_entry(tmp_path, changes: dict[str, str], serve_seconds: float = 0) -> tuple[object, str]:
    """`python -m byoo_surface.mcp` over an environment; its status and what it wrote to stderr. A service
    that starts is stopped (its own process only) once it has written its start line."""
    bindings = tmp_path / "b.json"
    bindings.write_text(json.dumps({"bindings": []}))
    env = {
        "PATH": os.environ.get("PATH", ""),
        "PYTHONPATH": str(HERE),
        settings.HTTP_VARIABLE: "1",
        settings.INSTALLED_VARIABLE: "surface_kit:CRATES",
        settings.STORE_VARIABLE: str(tmp_path / "store"),
        settings.BINDINGS_VARIABLE: str(bindings),
        settings.INSTANCE_VARIABLE: "crates-1",
        settings.ENTRY_VARIABLE: "crates",
        settings.RESOURCE_VARIABLE: REAL_RESOURCE,
        settings.ISSUER_VARIABLE: REAL_ISSUER,
        settings.HOST_VARIABLE: "127.0.0.1",
    }
    env.update(changes)
    p = subprocess.Popen(
        [sys.executable, "-m", "byoo_surface.mcp"],
        env=env,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        cwd=tmp_path,
    )
    try:
        _out, err = p.communicate(timeout=20 if not serve_seconds else serve_seconds)
        status: object = p.returncode
    except subprocess.TimeoutExpired:
        p.terminate()
        _out, err = p.communicate(timeout=10)
        status = "served"
    return status, err.decode("utf-8", "replace")


@pytest.mark.parametrize(
    "host",
    ["a b", "x" * 100000, "\u4e2d" * 2000, "a..b", "-bad", "bad-", "[::]", "host:80", "a_b c"],
    ids=[
        "space",
        "1e5",
        "cjk",
        "empty-label",
        "lead-hyphen",
        "trail-hyphen",
        "bracket",
        "port",
        "us",
    ],
)
def test_F14_probe_real_a_bad_bind_host_is_one_line_naming_it_from_the_real_entry_point(
    host, tmp_path
):
    status, err = run_entry(tmp_path, {settings.HOST_VARIABLE: host})
    assert status == 2 and "Traceback" not in err, (status, err[-500:])
    out = err.splitlines()
    assert len(out) == 1 and settings.HOST_VARIABLE in out[0] and len(out[0].encode()) < 1024, out


def test_F14_probe_real_a_busy_port_is_one_line_naming_it_from_the_real_entry_point(tmp_path):
    with socket.socket() as busy:
        busy.bind(("127.0.0.1", 0))
        busy.listen()
        port = busy.getsockname()[1]
        status, err = run_entry(tmp_path, {settings.PORT_VARIABLE: str(port)})
    assert status == 2 and "Traceback" not in err, (status, err[-500:])
    out = err.splitlines()
    assert len(out) == 1 and settings.PORT_VARIABLE in out[0], out


def test_F14_probe_real_an_ephemeral_port_serves_from_the_real_entry_point(tmp_path):
    status, err = run_entry(tmp_path, {settings.PORT_VARIABLE: "0"}, serve_seconds=6)
    assert status == "served" and "Traceback" not in err, (status, err[-500:])
    assert any(line.startswith("byoo-surface: instance crates-1") for line in err.splitlines()), err
    assert all(len(line.encode()) < 1024 and line.isprintable() for line in err.splitlines())


def test_F14_probe_real_an_unresolvable_bind_host_is_one_line_naming_it(
    tmp_path, monkeypatch, capsys
):
    def unresolvable(*_args, **_kwargs):
        raise socket.gaierror(8, "nodename nor servname provided, or not known")

    monkeypatch.setattr(socket, "getaddrinfo", unresolvable)
    monkeypatch.setattr(sdk.uvicorn, "run", lambda *a, **k: pytest.fail("served"))
    env = probe_env(tmp_path, **{settings.HOST_VARIABLE: "no-such-host.operator-domain.net"})
    try:
        code = entry.main([], env, preflight=True)
    except (
        SystemExit
    ) as exc:  # the entry point returns its status; any other raise fails the test itself
        code = f"raised {type(exc).__name__}"
    err = capsys.readouterr().err
    assert judged(code, err, settings.HOST_VARIABLE) == "refuse", err


# ---- probe rdy: the readiness route on a started service --------------------------------------------


def _send(port: int, raw: bytes) -> bytes:
    with socket.create_connection(("127.0.0.1", port), timeout=5) as s:
        s.sendall(raw)
        s.settimeout(3)
        got = b""
        while True:
            try:
                part = s.recv(65536)
            except TimeoutError:
                break
            if not part:
                break
            got += part
            if b"\r\n\r\n" in got and (b"content-length: 0" in got.lower() or len(got) > 64):
                break
        return got


def _started_app(tmp_path, monkeypatch, capsys, hook, port):
    module = types.ModuleType("probe_hook_module")
    module.hook = hook
    monkeypatch.setitem(sys.modules, "probe_hook_module", module)
    caught = {}
    monkeypatch.setattr(sdk, "run_http", lambda app, host, p: caught.update(app=app))
    env = probe_env(
        tmp_path,
        **{
            settings.RESOURCE_VARIABLE: f"http://127.0.0.1:{port}/mcp",
            settings.ALLOWED_HOSTS_VARIABLE: None,
            settings.TOKEN_HOOK_VARIABLE: "probe_hook_module:hook",
        },
    )
    assert entry.main([], env) == 0, capsys.readouterr().err
    capsys.readouterr()
    return caught["app"]


def test_F14_probe_rdy_readiness_answers_any_host_with_an_empty_body_and_says_when_the_store_goes(
    tmp_path, monkeypatch, capsys
):
    port = sdk.free_port()
    app = _started_app(tmp_path, monkeypatch, capsys, lambda t: None, port)
    with sdk.background_http(app, port):
        for method in (b"GET", b"HEAD"):
            got = _send(port, method + b" /healthz HTTP/1.1\r\nHost: evil.example\r\n\r\n")
            head, _, body = got.partition(b"\r\n\r\n")
            assert head.startswith(b"HTTP/1.1 200") and body == b"", got[:200]
            assert b"server:" not in head.lower()
        got = _send(port, b"GET /healthz HTTP/1.1\r\nHost: x\r\nAuthorization: Bearer junk\r\n\r\n")
        assert got.startswith(b"HTTP/1.1 200")
        got = _send(port, b"POST /healthz HTTP/1.1\r\nHost: x\r\nContent-Length: 0\r\n\r\n")
        assert got.startswith(b"HTTP/1.1 405"), got[:100]
        import shutil

        shutil.rmtree(tmp_path / "store")
        got = _send(port, b"GET /healthz HTTP/1.1\r\nHost: x\r\n\r\n")
        assert got.startswith(b"HTTP/1.1 503"), got[:100]


# ---- probe idp: the built-in verifier ----------------------------------------------------------------


def test_F14_probe_idp_the_built_in_verifier_takes_only_good_tokens():
    v, _provider = verifier()
    now = int(time.time())
    assert v(token()) is not None
    for bad in (
        token(exp=now - 100),
        token(nbf=now + 500),
        token(iss="https://evil.operator-domain.net"),
        token(aud="https://other.operator-domain.net/mcp"),
        token(sub=""),
        token(kid="zz"),
        token(kid=None),
        token(alg="RS512"),
        token(headers={"crit": ["exp"]}),
        token() + "A" * 200000,
        "a.b.c",
        "",
        token() + "\x00",
    ):
        assert v(bad) is None, bad[:80]
    assert (
        v(token(headers={"jku": "http://127.0.0.1:1/x"})) is not None
    )  # a pointer in the header is ignored


# ---- probes lg3, lg5: the records of a running service ---------------------------------------------


GOOD = "good" + "t" * 40


SECRETS = [GOOD, "bad" + "s" * 40, "\u4e2d" * 1000, "good" + "A" * 60000]


class Records(logging.Handler):
    def __init__(self):
        super().__init__(level=0)
        self.seen: list[logging.LogRecord] = []

    def emit(self, record):
        self.seen.append(record)

    def texts(self):
        for r in self.seen:
            text = r.getMessage()
            if r.exc_info:
                text += logging.Formatter().formatException(r.exc_info)
            if r.exc_text:
                text += r.exc_text
            if r.stack_info:
                text += r.stack_info
            yield r.name, text


def records_hold_no_secret_and_fit(handler: Records, secrets) -> None:
    for name, text in handler.texts():
        assert len(text.encode("utf-8")) < 1024 and text.isprintable(), (
            name,
            len(text),
            text[:200],
        )
        for secret in secrets:
            assert secret not in text, (name, "a token in a record", text[:200])
            for part in secret.split("."):
                if len(part) >= 8:
                    assert part not in text, (name, "a token part in a record", text[:200])


UVICORN = ("uvicorn", "uvicorn.error", "uvicorn.access", "uvicorn.asgi")


@pytest.fixture
def every_record():
    """Every record that reaches the root logger (the uvicorn loggers made to pass theirs up)."""
    handler = Records()
    root = logging.getLogger()
    level = root.level
    kept = {name: logging.getLogger(name).propagate for name in UVICORN}
    root.addHandler(handler)
    root.setLevel(0)
    for name in UVICORN:
        logging.getLogger(name).propagate = True
    try:
        yield handler
    finally:
        root.removeHandler(handler)
        root.setLevel(level)
        for name, propagate in kept.items():
            logging.getLogger(name).propagate = propagate


@pytest.mark.parametrize("mode", ["raise", "answer", "log"])
def test_F14_probe_lg_the_records_of_a_running_service_fit_and_hold_no_token(
    mode, tmp_path, monkeypatch, capsys, every_record
):
    port = sdk.free_port()
    resource = f"http://127.0.0.1:{port}/mcp"

    def hook(t):
        if mode == "raise":
            try:
                raise KeyError("inner " + t)
            except KeyError as inner:
                raise ValueError("bad token " + t) from inner
        if mode == "log":
            logging.getLogger("probe.hook").warning("the hook saw %s", t)
            logging.getLogger("probe.hook").warning("the hook saw " + t + "\nsecond line")
        if t.startswith("good"):
            return Verified(Claim(REAL_ISSUER, "ana", "c"), resource, int(time.time()) + 600)
        return None

    app = _started_app(tmp_path, monkeypatch, capsys, hook, port)
    host = b"Host: 127.0.0.1:%d\r\n" % port
    big = b"A" * 20000
    cjk = "\u4e2d".encode() * 3000
    accept = b"Accept: application/json, text/event-stream\r\n"
    json_type = b"Content-Type: application/json\r\n" + accept
    init = json.dumps(
        {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2025-03-26",
                "capabilities": {},
                "clientInfo": {"name": "x", "version": "1"},
            },
        }
    ).encode()

    def post(extra: bytes, body: bytes = b"{}", tok: bytes = GOOD.encode(), path: bytes = b"/mcp"):
        return (
            b"POST " + path + b" HTTP/1.1\r\n" + host + b"Authorization: Bearer " + tok + b"\r\n" + extra
            + b"Content-Length: %d\r\n\r\n" % len(body) + body
        )  # fmt: skip

    cases = [
        post(json_type, init),
        post(b"Content-Type: " + big + b"\r\n" + accept, init),
        post(b"Content-Type: " + cjk + b"\r\n" + accept, init),
        post(b"Content-Type: application/json\r\nAccept: " + big + b"\r\n", init),
        post(json_type, b"{" + big),
        post(json_type, json.dumps({"jsonrpc": "2.0", "id": 2, "method": "m" * 5000}).encode()),
        post(
            json_type,
            json.dumps(
                {
                    "jsonrpc": "2.0",
                    "id": 3,
                    "method": "tools/call",
                    "params": {"name": "n" * 5000, "arguments": {"a": "b" * 5000}},
                }
            ).encode(),
        ),
        post(json_type + b"mcp-protocol-version: " + big + b"\r\n", init),
        post(json_type + b"mcp-session-id: " + big + b"\r\n", init),
        b"GET /mcp HTTP/1.1\r\n"
        + host
        + b"Authorization: Bearer "
        + GOOD.encode()
        + b"\r\n"
        + accept
        + b"\r\n",
        b"DELETE /mcp HTTP/1.1\r\n"
        + host
        + b"Authorization: Bearer "
        + GOOD.encode()
        + b"\r\n\r\n",
        post(json_type, init, tok=SECRETS[3].encode()),
        post(json_type, init, tok=SECRETS[2].encode()),
        post(json_type, init, tok=SECRETS[1].encode()),
        post(json_type, init, path=b"/mcp?access_token=" + SECRETS[1].encode()),
        b"GET /mcp?token=" + SECRETS[1].encode() + b" HTTP/1.1\r\n" + host + b"\r\n",
        b"GET /" + b"p" * 5000 + b" HTTP/1.1\r\n" + host + b"\r\n",
    ]
    logging.getLogger("uvicorn.access").setLevel(logging.INFO)
    try:
        with sdk.background_http(app, port):
            for raw in cases:
                _send(port, raw)
            time.sleep(0.3)
    finally:
        logging.getLogger("uvicorn.access").setLevel(logging.NOTSET)
    assert every_record.seen, "no record at all: the probe saw nothing"
    records_hold_no_secret_and_fit(every_record, SECRETS)


# ---- every logger, existing or created later, under the record factory -----------------------------


@pytest.mark.parametrize(
    "name",
    [
        "",
        "mcp.server.late_child_xyz",
        "uvicorn.late_xyz",
        "uvicorn.access",
        "uvicorn.asgi",
        "starlette.late",
        "anyio",
        "httpx",
        "httpcore.late",
        "asyncio",
        "some.other.library",
    ],
)
def test_F14_every_record_of_every_logger_is_one_bounded_line_once_the_factory_is_in(
    name, every_record
):
    install_factory()
    logger = logging.getLogger(name) if name else logging.getLogger()
    logger.warning("first line\nsecond\u2028third " + "z" * 5000)
    logger.warning("%s and %s", "a" * 3000 + "\r\n", "\u4e2d" * 3000)
    try:
        raise RuntimeError("boom\n" + "y" * 5000)
    except RuntimeError:
        logger.exception("failed")
    logger.warning("with a stack", stack_info=True)
    assert len(every_record.seen) == 4
    records_hold_no_secret_and_fit(every_record, [])


def test_F14_the_token_in_hand_is_redacted_from_every_record(every_record):
    install_factory()
    secret = "eyJhbGciOiJSUzI1NiJ9.eyJzdWIiOiJhbmEifQ.c2lnbmF0dXJlLXRoYXQtaXMtbG9uZw"
    with holding(secret, "Bearer " + secret):
        log = logging.getLogger("mcp.server.late_secret")
        log.warning("token %s", secret)
        log.warning("header Bearer " + secret)
        log.warning("part " + secret.split(".")[2])
        try:
            try:
                raise KeyError(secret)
            except KeyError as inner:
                raise ValueError("chained " + secret) from inner
        except ValueError:
            log.exception("failed with %s", secret[:20])
    assert len(every_record.seen) == 4
    records_hold_no_secret_and_fit(every_record, [secret])


def test_F14_a_record_that_needs_nothing_is_left_as_it_is_with_the_full_log_detail(every_record):
    lines.install("full")
    logging.getLogger("plain.library").warning("%s and %d", "short", 3)
    record = every_record.seen[0]
    assert record.args == ("short", 3) and record.getMessage() == "short and 3"


def test_F14_with_the_fixed_log_detail_another_logger_s_record_shows_only_its_event(every_record):
    install_factory()
    logging.getLogger("plain.library").warning("%s and %d", "short", 3)
    record = every_record.seen[0]
    assert record.args is None and record.getMessage() == "event=unclassified"


def test_F14_the_entry_point_puts_the_factory_in_first(tmp_path, monkeypatch, capsys):
    plain = logging.getLogRecordFactory()
    logging.setLogRecordFactory(logging.LogRecord)
    try:
        started_or_raised(probe_env(tmp_path), monkeypatch, capsys)
        assert logging.getLogRecordFactory() is not logging.LogRecord
    finally:
        logging.setLogRecordFactory(plain)


def test_F14_a_raising_token_hook_is_a_refused_token_not_a_traceback(
    tmp_path, monkeypatch, capsys, every_record
):
    port = sdk.free_port()

    def hook(t):
        raise ValueError("bad token " + t)

    app = _started_app(tmp_path, monkeypatch, capsys, hook, port)
    with sdk.background_http(app, port) as base:
        got = httpx.post(
            base + "/mcp",
            json={"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}},
            headers={
                "Authorization": "Bearer " + GOOD,
                "Accept": "application/json, text/event-stream",
            },
            timeout=10,
        )
    assert got.status_code == 401
    records_hold_no_secret_and_fit(every_record, [GOOD])
    assert not any(r.exc_info for r in every_record.seen)


# ---- the U11b review: the start line's URL, the allowed hosts and origins, and the Host comparison ---


def test_F14_an_ipv6_resource_is_shown_as_a_valid_url(tmp_path, monkeypatch, capsys):
    env = probe_env(
        tmp_path,
        **{
            settings.RESOURCE_VARIABLE: "http://[::1]:8000/mcp",
            settings.ALLOWED_HOSTS_VARIABLE: None,
        },
    )
    _app, code, err = started_or_raised(env, monkeypatch, capsys)
    assert code == 0, err
    assert "http://[::1]:8000/mcp" in err and "http://::1:8000" not in err, err


@pytest.mark.parametrize(
    "variable, value",
    [
        (settings.ALLOWED_HOSTS_VARIABLE, "https://surface.operator-domain.net"),
        (settings.ALLOWED_HOSTS_VARIABLE, "surface.operator-domain.net/mcp"),
        (settings.ALLOWED_HOSTS_VARIABLE, "surface operator.net"),
        (settings.ALLOWED_HOSTS_VARIABLE, "a.operator-domain.net,,b.operator-domain.net"),
        (settings.ALLOWED_HOSTS_VARIABLE, "a.operator-domain.net,A.operator-domain.net"),
        (settings.ALLOWED_HOSTS_VARIABLE, "user@surface.operator-domain.net"),
        (settings.ALLOWED_HOSTS_VARIABLE, "surface.operator-domain.net:99999"),
        (settings.ALLOWED_HOSTS_VARIABLE, "surface.operator-domain.net:"),
        (settings.ALLOWED_ORIGINS_VARIABLE, "surface.operator-domain.net:8443"),
        (settings.ALLOWED_ORIGINS_VARIABLE, "https://client.operator-domain.net/path"),
        (settings.ALLOWED_ORIGINS_VARIABLE, "https://client operator.net"),
        (
            settings.ALLOWED_ORIGINS_VARIABLE,
            "https://a.operator-domain.net,,https://b.operator-domain.net",
        ),
        (
            settings.ALLOWED_ORIGINS_VARIABLE,
            "https://a.operator-domain.net,HTTPS://a.operator-domain.net",
        ),
        (settings.ALLOWED_ORIGINS_VARIABLE, "https://user@client.operator-domain.net"),
        (settings.ALLOWED_ORIGINS_VARIABLE, "ftp://client.operator-domain.net"),
        (settings.ALLOWED_ORIGINS_VARIABLE, "https://client.operator-domain.net:99999"),
    ],
)
def test_F14_a_malformed_allowed_host_or_origin_is_refused_naming_it_and_the_form(
    variable, value, tmp_path, monkeypatch, capsys
):
    _app, code, err = started_or_raised(
        probe_env(tmp_path, **{variable: value}), monkeypatch, capsys
    )
    assert judged(code, err, variable) == "refuse", err
    form = "name:port" if variable == settings.ALLOWED_HOSTS_VARIABLE else "scheme://name[:port]"
    assert form in err, err


@pytest.mark.parametrize(
    "variable, value",
    [
        (settings.ALLOWED_HOSTS_VARIABLE, "surface.operator-domain.net"),
        (settings.ALLOWED_HOSTS_VARIABLE, "surface.operator-domain.net:8443, 10.0.0.5:8000"),
        (settings.ALLOWED_HOSTS_VARIABLE, "[2001:db8::1]:8443"),
        (settings.ALLOWED_ORIGINS_VARIABLE, "https://client.operator-domain.net"),
        (
            settings.ALLOWED_ORIGINS_VARIABLE,
            "https://client.operator-domain.net:8443,http://127.0.0.1:3000",
        ),
    ],
)
def test_F14_a_well_formed_allowed_host_or_origin_is_taken(
    variable, value, tmp_path, monkeypatch, capsys
):
    _app, code, err = started_or_raised(
        probe_env(tmp_path, **{variable: value}), monkeypatch, capsys
    )
    assert judged(code, err, variable) == "accept", err


def _status(port: int, host: str, origin: str | None = None) -> int:
    headers = {"Host": host, "Accept": "application/json, text/event-stream"}
    if origin is not None:
        headers["Origin"] = origin
    body = {"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}
    return httpx.post(
        f"http://127.0.0.1:{port}/mcp", json=body, headers=headers, timeout=10
    ).status_code


def _hosted(resource: str, allowed_hosts=None, allowed_origins=None):
    from byoo_surface.mcp.server import Service, hosted_app
    from surface_kit import bindings_for, kind_installed, surface

    s = surface(kind_installed("crates"), bindings=bindings_for("crates", "crates-1"))
    return hosted_app(
        Service(s, "crates-1", "crates"),
        lambda t: None,
        resource,
        REAL_ISSUER,
        allowed_hosts=allowed_hosts,
        allowed_origins=allowed_origins,
    )


def test_F14_the_host_is_compared_without_case_and_with_the_default_port_elided():
    port = sdk.free_port()
    app = _hosted(
        "https://surface.operator-domain.net/mcp", None, ["https://client.operator-domain.net"]
    )
    with sdk.background_http(app, port):
        for host in (
            "surface.operator-domain.net",
            "SURFACE.Operator-Domain.NET",
            "surface.operator-domain.net:443",
        ):
            assert _status(port, host) == 401, host
        for host in (
            "surface.operator-domain.net:80",
            "surface.operator-domain.net:8443",
            "evil.operator-domain.net",
            "surface.operator-domain.net.evil.net",
        ):
            assert _status(port, host) == 421, host
        good = "surface.operator-domain.net"
        for origin in (
            "https://client.operator-domain.net",
            "HTTPS://Client.Operator-Domain.NET",
            "https://client.operator-domain.net:443",
        ):
            assert _status(port, good, origin) == 401, origin
        for origin in (
            "http://client.operator-domain.net",
            "https://client.operator-domain.net:8443",
            "https://evil.operator-domain.net",
            "null",
        ):
            assert _status(port, good, origin) == 403, origin


def test_F14_an_http_resource_elides_port_80_only():
    port = sdk.free_port()
    app = _hosted("http://127.0.0.1/mcp")
    with sdk.background_http(app, port):
        assert _status(port, "127.0.0.1") == 401
        assert _status(port, "127.0.0.1:80") == 401
        assert _status(port, "127.0.0.1:443") == 421
        assert _status(port, f"127.0.0.1:{port}") == 421


def test_F14_the_entry_point_puts_the_factory_in_before_any_setting_is_read(
    tmp_path, monkeypatch, capsys
):
    plain = logging.getLogRecordFactory()
    logging.setLogRecordFactory(logging.LogRecord)
    try:
        env = probe_env(tmp_path, **{settings.KEY_GRACE_VARIABLE: "not a number"})
        _app, code, err = started_or_raised(env, monkeypatch, capsys)
        assert judged(code, err, settings.KEY_GRACE_VARIABLE) == "refuse", err
        assert logging.getLogRecordFactory() is not logging.LogRecord
    finally:
        logging.setLogRecordFactory(plain)


# ---- an unexpected failure while a request is served: no token or query value in any record ------------


HELD_TOKEN = "eyJhbGciOiJSUzI1NiJ9.eyJzdWIiOiJhbmEiLCJ4IjoxfQ.c2lnLXNlZ21lbnQtZm9yLXRlc3Rz"


HELD_QUERY = "q-secret value/xyz"


HELD_QUERY_SENT = "q-secret%20value%2Fxyz"


def _failing(mode: str):
    """A request handler that fails in the way `mode` names, its failure carrying the token and query."""
    import asyncio

    async def handle(self, scope, receive, send):
        said = f"store failed for {HELD_TOKEN} q={HELD_QUERY}"
        if mode == "raise":
            raise ValueError(said)
        if mode == "chain":
            try:
                try:
                    raise KeyError(HELD_TOKEN)
                except KeyError:
                    raise OSError(HELD_QUERY) from None
            except OSError as inner:
                raise RuntimeError("outer failure") from inner
        if mode == "context":
            try:
                raise KeyError(said)
            except KeyError:
                raise RuntimeError("while handling")
        if mode == "group":
            raise ExceptionGroup(
                "outer", [ExceptionGroup("inner", [ValueError(said)]), KeyError(HELD_QUERY)]
            )
        if mode == "stream":
            await send({"type": "http.response.start", "status": 200, "headers": []})
            await send({"type": "http.response.body", "body": b"part", "more_body": True})
            raise ValueError(said)
        if mode == "background":

            async def later():
                await asyncio.sleep(0.05)
                try:
                    raise ValueError(said)
                except ValueError:
                    logging.getLogger("mcp.server.background_probe").exception("late failure")

            asyncio.get_running_loop().create_task(later())
            await send({"type": "http.response.start", "status": 200, "headers": []})
            await send({"type": "http.response.body", "body": b""})
            return
        raise AssertionError(mode)

    return handle


CLIENT_LOGGERS = ("httpx", "httpcore")


"""The test's own client logs its requests: its records are not the service's."""


def _held_values_absent(handler) -> None:
    forms = [
        HELD_TOKEN,
        *HELD_TOKEN.split("."),
        HELD_QUERY,
        HELD_QUERY_SENT,
        "Bearer " + HELD_TOKEN,
    ]
    records_hold_no_secret_and_fit(handler, [])
    for name, text in handler.texts():
        if name.split(".")[0] in CLIENT_LOGGERS:
            continue
        for form in forms:
            assert form not in text, (name, form, text[:300])


@pytest.mark.parametrize("mode", ["raise", "chain", "context", "group", "stream", "background"])
def test_F14_an_unexpected_failure_while_serving_shows_no_token_or_query_value(
    mode, tmp_path, monkeypatch, capsys, every_record
):
    port = sdk.free_port()
    resource = f"http://127.0.0.1:{port}/mcp"

    def hook(t):
        return Verified(Claim(REAL_ISSUER, "ana", "c"), resource, int(time.time()) + 600)

    app = _started_app(tmp_path, monkeypatch, capsys, hook, port)
    monkeypatch.setattr(sdk.StreamableHTTPSessionManager, "handle_request", _failing(mode))
    body = {"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}
    with sdk.background_http(app, port) as base:
        try:
            got = httpx.post(
                f"{base}/mcp?access_token={HELD_QUERY_SENT}",
                json=body,
                headers={
                    "Authorization": "Bearer " + HELD_TOKEN,
                    "Accept": "application/json, text/event-stream",
                },
                timeout=10,
            )
        except httpx.HTTPError:
            got = None
        time.sleep(0.3)
    if mode in ("raise", "chain", "context", "group"):
        assert got is not None and got.status_code == 500, got
        assert len(got.content) < 200, got.content[:300]
        assert HELD_TOKEN.split(".")[0].encode() not in got.content
        assert any("Error" in text or "Group" in text for _n, text in every_record.texts())
    if got is not None:
        for form in (HELD_TOKEN, HELD_QUERY):
            assert form.encode() not in got.content
    assert every_record.seen, "the failure was not logged at all"
    _held_values_absent(every_record)


def test_F14_a_token_only_in_the_cause_or_context_of_a_failure_is_redacted(every_record):
    install_factory()
    log = logging.getLogger("mcp.server.chain_probe")
    with holding(HELD_TOKEN, HELD_QUERY):
        try:
            try:
                raise KeyError(HELD_TOKEN)
            except KeyError as inner:
                raise RuntimeError("outer") from inner
        except RuntimeError:
            log.exception("failed")
        try:
            try:
                raise KeyError(HELD_QUERY)
            except KeyError:
                raise RuntimeError("while handling")
        except RuntimeError:
            log.exception("failed")
    assert len(every_record.seen) == 2
    _held_values_absent(every_record)
