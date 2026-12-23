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

import logging
import time

import pytest
from byoo_surface.mcp import lines, settings
from test_oidc import token, verifier
from test_operator import hosted_env, started_or_raised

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


# ---- the U11b review: the start line's URL, the allowed hosts and origins, and the Host comparison ---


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


# ---- an unexpected failure while a request is served: no token or query value in any record ------------


HELD_TOKEN = "eyJhbGciOiJSUzI1NiJ9.eyJzdWIiOiJhbmEiLCJ4IjoxfQ.c2lnLXNlZ21lbnQtZm9yLXRlc3Rz"


HELD_QUERY = "q-secret value/xyz"


HELD_QUERY_SENT = "q-secret%20value%2Fxyz"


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
