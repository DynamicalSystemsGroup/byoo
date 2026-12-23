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
import hashlib
import hmac
import io
import json
import logging
import threading
import time
import warnings
from urllib.parse import urlsplit

import jwt
import pytest
from byoo_surface.mcp import lines, oidc, settings
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec, padding, rsa
from cryptography.hazmat.primitives.asymmetric.utils import decode_dss_signature
from entry_standin import entry
from pydantic import AnyHttpUrl
from test_oidc import token as signed_token
from test_operator_probes import (
    URL_VARIABLES,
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


# ---- probe l1 (F1): a token where nothing holds it ---------------------------------------------------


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
