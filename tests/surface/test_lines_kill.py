"""The line-writing module (`mcp/lines.py`), pinned where a change to one condition would otherwise pass: each
test names a rule that no other test of the module states alone (the character classes that are escaped, the
exact limit of the cut, only the exact word `full` selecting the full detail, the exact name of an own logger,
the clearing of the task name and of a cached traceback text, every token of a text, the event names)."""

from __future__ import annotations

import asyncio
import io
import logging

import pytest
from byoo_surface.mcp import lines

BAD = {
    "NUL": "\x00",
    "ESC": "\x1b",
    "CR": "\r",
    "LF": "\n",
    "U+2028": "\u2028",
    "U+2029": "\u2029",
    "bidi RLO": "\u202e",
    "bidi isolate": "\u2066",
    "lone surrogate": "\ud800",
    "DEL": "\x7f",
    "NEL": "\x85",
    "tab": "\t",
}
TOKEN = "eyJhbGciOiJSUzI1NiJ9.eyJzdWIiOiJhbmEifQ.c2lnbmF0dXJlMDEyMzQ1"


def _record(name, msg, args=(), exc_info=None):
    return logging.getLogger(name).makeRecord(name, 30, "p", 1, msg, args, exc_info)


@pytest.mark.parametrize("name", sorted(BAD))
def test_each_class_of_unprintable_character_is_escaped(name):
    shown = lines.one_line(f"a{BAD[name]}b")
    assert shown.isprintable() and shown.startswith("a") and shown.endswith("b")
    assert BAD[name] not in shown


@pytest.mark.parametrize("name", sorted(BAD))
def test_each_class_is_escaped_in_a_record(name, monkeypatch):
    lines.install("fixed")
    out = io.StringIO()
    own = logging.getLogger("byoo_surface.mcp")
    monkeypatch.setattr(own, "handlers", [lines.handler(out)])
    monkeypatch.setattr(own, "propagate", False)
    own.warning("x%sy", BAD[name])
    written = out.getvalue()
    assert written.count("\n") == 1 and BAD[name] not in written.rstrip("\n")


@pytest.mark.parametrize("limit", [10, 50, 900])
def test_the_cut_is_at_exactly_the_limit(limit):
    shown = lines.one_line(("\u00e9" * 9 + " ") * 500, limit)
    head = shown.split("...[")[0]
    assert limit - 3 <= len(head.encode()) <= limit
    exact = "a" * 50
    assert lines.one_line(exact, 50) == exact
    assert lines.one_line(exact + "b", 50).startswith("a" * 50 + "...[")
    assert lines.one_line("a" * 49 + " b", 51) == "a" * 49 + " b"


def test_a_standard_base64_token_with_plus_and_slash_is_redacted():
    token = (
        "eyJhbGciOiAiUlMyNTYiLCAia2lkIjogIms/Pn5+IiwgInR5cCI6ICJKV1QifQ."
        "eyJzdWIiOiJh+/bmEi+/fQ.c2lnbm+/YXR1cm+/UwMTIz"
    )
    assert lines.redacted(f"got {token} now") == "got [redacted] now"


@pytest.mark.parametrize("detail", ["FULL", " full ", "Full\n", "full ", "bogus", 5, ["full"]])
def test_only_exactly_full_selects_full(detail):
    lines.install(detail)
    record = _record("some.lib", "SECRETX %s", ("a",))
    assert "SECRETX" not in lines.bounded(record, lines.current_detail()).getMessage()


@pytest.mark.parametrize(
    "name",
    [
        "byoo_surface.mcp ",
        " byoo_surface.mcp",
        "BYOO_SURFACE.MCP",
        "byoo_surface.MCP",
        "byoo_surface.mcp\n",
    ],
)
def test_own_is_the_exact_name(name):
    assert not lines.own(name)


def test_a_task_name_is_cleared():
    async def make():
        lines.install("fixed")
        asyncio.current_task().set_name("TASKSECRET")
        return _record("some.lib", "m", ())

    record = asyncio.run(make())
    assert record.taskName is None and "TASKSECRET" not in str(record.__dict__)


def test_a_cached_exc_text_is_not_kept():
    lines.install("fixed")
    record = _record("byoo_surface.mcp", "m", ())
    record.exc_text = "Traceback SECRETTRACE"
    assert lines.bounded(record, "fixed").exc_text is None
    made = logging.makeLogRecord(
        {
            "name": "byoo_surface.mcp",
            "msg": "m",
            "exc_text": "Traceback SECRETTRACE",
            "levelno": 30,
            "levelname": "WARNING",
        }
    )
    out = io.StringIO()
    lines.handler(out).handle(made)
    assert "SECRETTRACE" not in out.getvalue()


def test_an_implicit_context_is_named_too():
    try:
        try:
            raise KeyError("a")
        except KeyError:
            raise ValueError("b")
    except ValueError as exc:
        assert lines.classes((ValueError, exc, None)) == "ValueError<-KeyError"


def test_an_explicit_cause_is_named_before_the_context():
    try:
        try:
            raise KeyError("a")
        except KeyError:
            raise ValueError("b") from OSError("c")
    except ValueError as exc:
        assert lines.classes((ValueError, exc, None)) == "ValueError<-OSError"


def test_full_detail_keeps_one_printable_bounded_redacted_line_without_an_exception():
    for msg in ["a\nb", "tok " + TOKEN, " ".join(["w" * 150] * 40)]:
        shown = lines.bounded(_record("some.lib", msg), "full").getMessage()
        assert shown.isprintable() and "eyJhbGci" not in shown and len(shown.encode()) < 1000, shown


def test_fixed_own_message_is_redacted_and_one_line():
    shown = lines.bounded(_record("byoo_surface.mcp", "saw " + TOKEN), "fixed").getMessage()
    assert "eyJhbGci" not in shown
    shown = lines.bounded(_record("byoo_surface.mcp", "a\nb"), "fixed").getMessage()
    assert "\n" not in shown


def test_arguments_that_do_not_fit_are_named_so():
    shown = lines.bounded(_record("byoo_surface.mcp", "%(a)s", ({"b": 1},)), "fixed").getMessage()
    assert "do not fit" in shown


@pytest.mark.parametrize(
    ("logger", "msg", "kind"),
    [
        ("mcp.server.transport_security", "Missing Host header", "missing-host"),
        ("mcp.server.transport_security", "Invalid Host header: x", "invalid-host"),
        ("mcp.server.transport_security", "Invalid Origin header", "invalid-origin"),
        ("mcp.server.transport_security", "Missing Content-Type header", "missing-content-type"),
        ("mcp.server.transport_security", "Invalid Content-Type header", "invalid-content-type"),
        (
            "mcp.server.auth.middleware.bearer_auth",
            "Bearer token resource x",
            "token-for-another-resource",
        ),
        ("mcp.server.streamable_http", "Error handling POST request", "request-error"),
        ("mcp.server.streamable_http", "Error processing JSON response", "response-error"),
        ("mcp.server.streamable_http_manager", "Stateless session crashed", "session-crashed"),
        ("mcp.server.lowlevel.server", "Processing request of type X", "request"),
        ("mcp.server.lowlevel.server", "Tool 'x' not listed", "unlisted-tool"),
        ("mcp.server.lowlevel.server", "Received exception from stream", "stream-error"),
        ("uvicorn.error", "Exception in ASGI application", "unhandled"),
        ("uvicorn.error", "Invalid HTTP request received", "invalid-request"),
        ("py.warnings", "w", "warning"),
        ("uvicorn.error", "anything else", "unclassified"),
        ("some.lib", "Invalid Host header", "unclassified"),
    ],
)
def test_event_names(logger, msg, kind):
    assert lines.event(logger, msg) == kind


def test_every_token_in_a_text_is_redacted():
    assert lines.redacted(f"{TOKEN} and {TOKEN}") == "[redacted] and [redacted]"
    assert (
        lines.redacted(f"a {TOKEN}, b {TOKEN}; c {TOKEN}")
        == "a [redacted], b [redacted]; c [redacted]"
    )
    assert lines.redacted(f"{TOKEN} tail") == "[redacted] tail"


def test_a_record_that_carries_true_as_its_exception_is_shown_with_the_full_detail():
    shown = lines.bounded(_record("some.lib", "saw it", (), True), "full").getMessage()
    assert "saw it" in shown and "could not be shown" not in shown, shown
