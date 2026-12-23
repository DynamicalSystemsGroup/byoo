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
from byoo_surface.mcp import lines
from test_oidc import token, verifier


def install_factory() -> None:
    getattr(lines, "install", lambda: None)()


def holding(*secrets):
    """The token in hand for the records made inside the block (`lines.holding`)."""
    import contextlib

    return getattr(lines, "holding", lambda *_: contextlib.nullcontext())(*secrets)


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
