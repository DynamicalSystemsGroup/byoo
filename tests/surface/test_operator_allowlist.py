"""The sixth review of the hosted entry point, kept as tests: allow-list logging and what it replaced.

A record of the service's own loggers is a fixed template; a record of any other logger is written as its
logger, level, a fixed event code and its exception's class names, never its message, arguments or
traceback, unless the operator sets the full log detail (on a loopback resource only, announced at start).
The JWT-shape scan is a second barrier, in linear time. The rest: one reading of a Host or Origin port, a
repeated Host or Origin refused, an internationalised resource served under both its spellings, a fetch
that connects to the host the URL parser read, a bind address the server cannot bind refused before the
start line, and the mutants that survived the review.
"""

from __future__ import annotations

import base64
import inspect
import io
import json
import logging
import threading
import time

import pytest
from byoo_surface.mcp import __main__ as entry
from byoo_surface.mcp import lines, oidc, sdk, settings
from test_oidc import OTHER_RSA, RSA_KEY, Provider, public_jwk, verifier
from test_oidc import token as signed_token
from test_operator import started_from
from test_operator_probes import _send, _started_app, every_record, judged, probe_env, run_entry

__all__ = ["every_record"]  # the fixture, imported for the tests here


LINE = logging.Formatter("%(levelname)s %(name)s: %(message)s")


def log_detail(detail: str) -> None:
    parameters = inspect.signature(lines.install).parameters
    assert "detail" in parameters, "the record factory takes no log detail"
    lines.install(detail)


def b64(raw: bytes, std: bool = False, pad: bool = False) -> str:
    text = (base64.b64encode(raw) if std else base64.urlsafe_b64encode(raw)).decode()
    return text if pad else text.rstrip("=")


HEAD = json.dumps({"alg": "RS256", "kid": "k1", "typ": "JWT"}).encode()


BODY = json.dumps(
    {"iss": "https://id.example", "sub": "PAYLOADSUBJECT?>~~12345", "exp": 1}
).encode()


SIG = b"S" * 40


SHAPES = {
    "plain": f"{b64(HEAD)}.{b64(BODY)}.{b64(SIG)}",
    "padded": f"{b64(HEAD, pad=True)}.{b64(BODY, pad=True)}.{b64(SIG, pad=True)}",
    "standard base64": f"{b64(HEAD, std=True)}.{b64(BODY, std=True)}.{b64(SIG, std=True)}",
    "JWE, five parts": f"{b64(json.dumps({'alg': 'RSA-OAEP', 'enc': 'A256GCM'}).encode())}"
    ".ENCKEYENCKEYENCKEYENCKEY.IVIVIVIVIVIV.CIPHERTEXTCIPHERTEXT1234.TAGTAGTAGTAGTAG12",
    "percent-encoded dots": f"{b64(HEAD)}%2e{b64(BODY)}%252E{b64(SIG)}",
}


# ---- (d) the JWT-shape scan: linear time, every shape -----------------------------------------------


@pytest.mark.parametrize(
    "text",
    [
        "ey" * 8000,
        "ew" * 8000 + "ey" * 8000,
        "eyJ" + "a" * 32000,
        ("eyJabcdefgh." * 4000),
        "e" * 32000,
    ],
    ids=["ey", "ew-ey", "eyJ-run", "dotted", "e-run"],
)
def test_U13_the_jwt_shape_scan_is_linear(text):
    start = time.perf_counter()
    lines.JWT_SHAPED.search(text)
    lines.redacted(text)
    assert time.perf_counter() - start < 0.05


@pytest.mark.parametrize("shape", sorted(SHAPES))
def test_U13_every_token_shape_is_redacted(shape):
    token = SHAPES[shape]
    for text in (
        f"got {token} now",
        f"application/{token}",
        f"Origin: https://{token}.example.org",
    ):
        out = lines.redacted(text)
        parts = token.replace("%252E", ".").replace("%2e", ".").split(".")
        assert not [p for p in parts if len(p) >= 8 and p in out], (shape, out)


def test_U13_ordinary_dotted_text_is_left_alone():
    plain = "host surface.operator-domain.net, version 1.2.3, address 127.0.0.1, file a.b.c, key.ey.json"
    assert lines.redacted(plain) == plain


# ---- (a), (b) what a record shows: fixed templates and event codes ------------------------------------


def _one(every_record) -> str:
    assert len(every_record.seen) == 1, [LINE.format(r) for r in every_record.seen]
    return LINE.format(every_record.seen[0])


def test_U13_another_logger_s_record_shows_its_event_code_and_never_its_text(every_record):
    log_detail("fixed")
    logging.getLogger("mcp.server.transport_security").warning(
        "Invalid Origin header: https://CANARY1"
    )
    assert _one(every_record) == "WARNING mcp.server.transport_security: event=invalid-origin"


def test_U13_another_logger_s_failure_shows_only_the_class_names(every_record):
    log_detail("fixed")
    try:
        try:
            raise KeyError("CANARY2")
        except KeyError as inner:
            raise RuntimeError("outer CANARY2") from inner
    except RuntimeError:
        logging.getLogger("some.library").exception("failed with %s", "CANARY2")
    assert _one(every_record) == (
        "ERROR some.library: event=unclassified class=RuntimeError<-KeyError"
    )


def test_U13_a_record_of_the_service_s_own_keeps_its_template_and_drops_the_traceback(every_record):
    log_detail("fixed")
    try:
        raise ValueError("CANARY3")
    except ValueError as exc:
        logging.getLogger("byoo_surface.mcp").warning(
            "the key set was not fetched: %s", type(exc).__name__, exc_info=exc
        )
    assert _one(every_record) == (
        "WARNING byoo_surface.mcp: the key set was not fetched: ValueError class=ValueError"
    )


def test_U13_thread_and_task_names_are_not_shown(every_record):
    log_detail("fixed")
    t = threading.Thread(target=lambda: logging.getLogger("x").warning("w"), name="CANARY4")
    t.start()
    t.join()
    assert "CANARY4" not in repr(vars(every_record.seen[0]))


def test_U13_a_record_made_without_the_factory_is_bounded_by_the_service_s_handler():
    log_detail("fixed")
    stream = io.StringIO()
    handler = lines.handler(stream)
    handler.handle(
        logging.makeLogRecord({"name": "x", "msg": "CANARY5 " + "z" * 5000, "levelname": "WARNING"})
    )
    out = stream.getvalue()
    assert "CANARY5" not in out and out.count("\n") == 1 and len(out.encode()) < 1024, out[:200]


def test_U13_a_failing_write_is_dropped_without_a_report(capsys):
    class Broken(io.StringIO):
        def write(self, text):
            raise OSError("the stream is gone")

    handler = lines.handler(Broken())
    try:
        raise ValueError("CANARY7 in hand")
    except ValueError:
        handler.handle(logging.makeLogRecord({"name": "x", "msg": "m", "levelname": "WARNING"}))
    err = capsys.readouterr().err
    assert "CANARY7" not in err and "Logging error" not in err, err[:300]


def test_U13_the_full_log_detail_keeps_the_bound_and_the_jwt_barrier(every_record):
    log_detail("full")
    token = SHAPES["padded"]
    logging.getLogger("some.library").warning("saw %s and CANARY6\n%s", token, "z" * 5000)
    text = _one(every_record)
    assert "CANARY6" in text and "\n" not in text and len(text.encode()) < 1024
    assert b64(BODY, pad=True)[:20] not in text


# ---- (c) the log detail setting --------------------------------------------------------------------


@pytest.mark.parametrize("value", ["verbose", "FULL ", "1", "debug"])
def test_U13_a_log_detail_other_than_fixed_or_full_is_refused_naming_it(
    value, tmp_path, monkeypatch, capsys
):
    env = probe_env(tmp_path, BYOO_SURFACE_LOG_DETAIL=value)
    _app, code, err = started_from(env, monkeypatch, capsys)
    assert judged(code, err, "BYOO_SURFACE_LOG_DETAIL") == "refuse"


def test_U13_the_full_log_detail_is_refused_beyond_the_local_machine(tmp_path, monkeypatch, capsys):
    env = probe_env(tmp_path, BYOO_SURFACE_LOG_DETAIL="full")
    _app, code, err = started_from(env, monkeypatch, capsys)
    assert judged(code, err, "BYOO_SURFACE_LOG_DETAIL") == "refuse"


def test_U13_the_full_log_detail_on_loopback_is_announced_at_start(tmp_path, monkeypatch, capsys):
    env = probe_env(
        tmp_path,
        **{
            "BYOO_SURFACE_LOG_DETAIL": "full",
            settings.RESOURCE_VARIABLE: "http://127.0.0.1:8000/mcp",
            settings.ALLOWED_HOSTS_VARIABLE: None,
        },
    )
    monkeypatch.setattr(sdk, "run_http", lambda *a, **k: None)
    code = entry.main([], env)
    err = capsys.readouterr().err
    assert code == 0, err
    assert any("BYOO_SURFACE_LOG_DETAIL=full" in line for line in err.splitlines()), err
    assert getattr(logging.getLogRecordFactory(), "detail", None) == "full"


def test_U13_the_fixed_log_detail_is_the_default(tmp_path, monkeypatch, capsys):
    env = probe_env(tmp_path)
    _app, code, err = started_from(env, monkeypatch, capsys)
    assert code == 0 and "LOG_DETAIL" not in err, err
    assert getattr(logging.getLogRecordFactory(), "detail", None) == "fixed"


# ---- (e) no state kept per request (E1); a stop carries nothing (E9) ----------------------------------


def _lines_state() -> dict[str, str]:
    return {
        k: repr(v)
        for k, v in vars(lines).items()
        if not k.startswith("__") and not callable(v) and not inspect.ismodule(v)
    }


def test_U13_no_state_is_left_after_requests(tmp_path, monkeypatch, capsys):
    port = sdk.free_port()
    app = _started_app(tmp_path, monkeypatch, capsys, lambda t: None, port)
    before = _lines_state()
    with sdk.background_http(app, port):
        for i in range(50):
            _send(
                port,
                f"POST /mcp?q=value{i:06d}x HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\n"
                f"Authorization: Bearer tok{i:08d}abcdef\r\nContent-Length: 0\r\n\r\n".encode(),
            )
    assert _lines_state() == before
    assert not hasattr(lines, "holding") and not hasattr(lines, "held")


# ---- (6) an internationalised resource; the fetch connects where the parser points -------------------


IDN = "https://b\u00fccher.operator-domain.net/mcp"


def test_U13_the_own_hosts_of_a_resource_are_read_by_the_url_parser():
    assert sdk.own_hosts(IDN) == ["xn--bcher-kva.operator-domain.net"]
    assert sdk.own_hosts("https://user@Surface.Operator-Domain.NET:8443/mcp") == [
        "surface.operator-domain.net:8443"
    ]


def test_U13_the_fetch_connects_to_the_host_the_url_parser_read(monkeypatch):
    asked = []

    class Refusing:
        def __init__(self, host, port=None, **_kw):
            asked.append(host)
            self.sock = None

        def connect(self):
            raise OSError("no connection in a test")

        def close(self):
            pass

    monkeypatch.setattr(oidc.http.client, "HTTPConnection", Refusing)
    with pytest.raises(OSError):
        oidc.fetch_json("http://0177.0.0.1:9/k")
    assert asked == ["127.0.0.1"]


# ---- (7) a bind address the server cannot bind is refused before the start line (E5) ---------------


@pytest.mark.parametrize("host", ["::ffff:127.0.0.1", "::ffff:7f00:1", "::ffff:0.0.0.0"])
def test_U13_an_ipv4_mapped_bind_address_is_refused_before_the_start_line(host, tmp_path):
    status, err = run_entry(tmp_path, {settings.HOST_VARIABLE: host})
    out = err.splitlines()
    assert status == 2 and len(out) == 1 and settings.HOST_VARIABLE in out[0], (status, out)
    assert not any(line.startswith("byoo-surface: instance") for line in out)


@pytest.mark.parametrize("host", ["::ffff:127.0.0.1", "[::ffff:127.0.0.1]", "::ffff:7f00:1"])
def test_U13_an_ipv4_mapped_loopback_address_is_the_local_machine_for_every_check(host):
    assert oidc.loopback(host) and settings.on_local_machine(host)
    assert oidc.secure_url("http://[::ffff:127.0.0.1]/k")


# ---- (8) the survivors -----------------------------------------------------------------------------


def test_U13_a_repeated_key_id_keeps_the_first_key():
    provider = Provider(public_jwk(RSA_KEY, "k1"), public_jwk(OTHER_RSA, "k1"))
    v, _ = verifier(provider)
    assert v(signed_token(key=RSA_KEY)) is not None
    assert v(signed_token(key=OTHER_RSA)) is None


@pytest.mark.parametrize(
    "url,secure",
    [("https:/id.operator-domain.net/k", False), ("https:///h/", False), ("https:\\\\h/k", False),
     ("HTTPS://id.operator-domain.net/k", True), ("HtTp://127.0.0.1/k", True)],
)  # fmt: skip
def test_U13_a_url_the_two_parsers_read_apart_is_never_secure(url, secure):
    assert oidc.secure_url(url) is secure


# ---- the outermost layer, the factory's guard and the full detail's fold (mutant-killing) -------------


class _Raising:
    def __str__(self):
        raise RuntimeError("cannot be shown")


@pytest.mark.parametrize("detail", ["fixed", "full"])
@pytest.mark.parametrize("name", ["byoo_surface.mcp", "some.library"])
def test_U13_a_record_that_raises_when_read_is_one_fixed_line(detail, name, every_record):
    log_detail(detail)
    logging.getLogger(name).warning(_Raising())
    text = _one(every_record)
    if detail == "fixed" and name == "some.library":
        assert text == "WARNING some.library: event=unclassified", text
    else:
        assert text.endswith("(it raised while it was read)"), text


def test_U13_with_the_full_log_detail_arguments_that_do_not_fit_are_one_line(every_record, capsys):
    log_detail("full")
    two = "two %s %s"
    logging.getLogger("some.library").warning(two, "only-one")
    assert "(with arguments that do not fit it)" in _one(every_record)
    assert "Logging error" not in capsys.readouterr().err


def test_U13_with_the_full_log_detail_a_traceback_is_folded_into_the_line(every_record):
    log_detail("full")
    try:
        raise ValueError("FOLDED8")
    except ValueError:
        logging.getLogger("some.library").exception("failed")
    text = _one(every_record)
    assert "ValueError: FOLDED8" in text and "\n" not in text
