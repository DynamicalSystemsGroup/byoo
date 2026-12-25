"""One bounded, printable line: for every message the service writes at start and every log record it lets out.

`one_line(text)` escapes what cannot be printed (so no value can break a line, whatever log reader reads it),
shows a long word by its head and its length, and cuts the whole under `SHOWN_BYTES` bytes of UTF-8 (so one
line stays under 1 KiB in any script).

`install(detail)` puts in the record factory that writes every log record of the process, of any logger,
made now or later (allow-list logging). With the log detail `fixed` (the default):

- a record of the service's own loggers (`OWN_LOGGERS`, an exact set) keeps its message, a fixed template whose
  fields hold no value a request carried; its traceback is shown only by the class names of the exception
  and its causes;
- a record of any other logger (the MCP SDK, uvicorn, starlette, anyio, httpx, warnings, an operator's hook)
  is written as `event=<name>` and the exception's class names, never its message, arguments or
  traceback: the event name is fixed per logger and kind of message (`EVENTS`), `unclassified` when none is known;
- no record keeps its thread's or task's name.

With `full` (the operator's choice; the module takes the detail it is given), every record is shown, one line under the
bound, its traceback folded in. In both, a JWT-shaped string is shown as `REDACTED` (a second barrier, in
linear time), a record whose message, arguments or traceback raise when read becomes one fixed line, and the
factory never raises. Warnings are sent through logging, so they are records too. `handler(stream)` is the
service's one handler: it writes each record once more through the same rule, so a record made without the
factory (`logging.makeLogRecord`) is held to it too.
"""

from __future__ import annotations

import contextlib
import logging
import re
import traceback
from collections.abc import Iterator
from typing import IO, Any

SHOWN_WORD = 200
"""A word longer than this many characters is shown by its head and its length."""

SHOWN_BYTES = 900
"""A line longer than this many bytes of UTF-8 is cut there, with its length shown: under 1 KiB in all."""


def _escaped(text: str) -> str:
    return "".join(
        c if c.isprintable() else c.encode("unicode_escape").decode("ascii") for c in text
    )


def one_line(text: str, limit: int = SHOWN_BYTES) -> str:
    """`text` as one printable line of at most about `limit` bytes of UTF-8."""
    words = []
    for word in _escaped(text).split(" "):
        if len(word) > SHOWN_WORD:
            word = f"{word[: SHOWN_WORD // 2]}...[{len(word)} characters]"
        words.append(word)
    line = " ".join(words)
    data = line.encode("utf-8")
    if len(data) > limit:
        line = f"{data[:limit].decode('utf-8', 'ignore')}...[{len(line)} characters]"
    return line


REDACTED = "[redacted]"
"""What a token is shown as."""

FIXED = "fixed"
FULL = "full"
DETAILS = (FIXED, FULL)
"""The log details: `fixed` (the default) shows no value a request carried; `full` shows every record."""

OWN_LOGGERS = frozenset({"byoo_surface.mcp"})
"""The service's own loggers, a closed set: the exact names of the loggers its source makes (a test lists every
`getLogger` in the package, so a new one fails until it is registered here). A logger under the service's
name that is not in the set, an operator's token hook say, is any other logger."""

EVENTS: tuple[tuple[str, str, str], ...] = (
    ("mcp.server.transport_security", "Missing Host", "missing-host"),
    ("mcp.server.transport_security", "Invalid Host", "invalid-host"),
    ("mcp.server.transport_security", "Invalid Origin", "invalid-origin"),
    ("mcp.server.transport_security", "Missing Content-Type", "missing-content-type"),
    ("mcp.server.transport_security", "Invalid Content-Type", "invalid-content-type"),
    (
        "mcp.server.auth.middleware.bearer_auth",
        "Bearer token resource",
        "token-for-another-resource",
    ),
    ("mcp.server.streamable_http", "Error handling POST", "request-error"),
    ("mcp.server.streamable_http", "Error processing JSON", "response-error"),
    ("mcp.server.streamable_http_manager", "Stateless session crashed", "session-crashed"),
    ("mcp.server.lowlevel.server", "Processing request", "request"),
    ("mcp.server.lowlevel.server", "Tool '", "unlisted-tool"),
    ("mcp.server.lowlevel.server", "Received exception", "stream-error"),
    ("uvicorn.error", "Exception in ASGI", "unhandled"),
    ("uvicorn.error", "Invalid HTTP request", "invalid-request"),
    ("uvicorn.error", "Unsupported upgrade", "unsupported-upgrade"),
    ("uvicorn.error", "No supported WebSocket", "unsupported-upgrade"),
    ("uvicorn.error", "Exceeded concurrency", "concurrency-limit"),
    ("uvicorn.error", "ASGI callable", "bad-app-return"),
    ("uvicorn.error", "Application startup failed", "startup-failed"),
    ("uvicorn.error", "Application shutdown failed", "shutdown-failed"),
    ("uvicorn.error", "Exception in 'lifespan'", "lifespan-failed"),
    ("uvicorn.error", "Traceback (most recent call last)", "lifespan-failed"),
    ("uvicorn.error", "ASGI 'lifespan' protocol appears unsupported", "lifespan-unsupported"),
    ("uvicorn.error", "Cancel ", "shutdown-timeout"),
    ("uvicorn.error", "Started server process", "server-starting"),
    ("uvicorn.error", "Waiting for application startup", "server-starting"),
    ("uvicorn.error", "Application startup complete", "server-started"),
    ("uvicorn.error", "Uvicorn running on", "server-started"),
    ("uvicorn.error", "Shutting down", "server-stopping"),
    ("uvicorn.error", "Waiting for connections to close", "server-stopping"),
    ("uvicorn.error", "Waiting for application shutdown", "server-stopping"),
    ("uvicorn.error", "Maximum request limit", "server-stopping"),
    ("uvicorn.error", "Lame duck", "server-stopping"),
    ("uvicorn.error", "Application shutdown complete", "server-stopped"),
    ("uvicorn.error", "Finished server process", "server-stopped"),
    ("py.warnings", "", "warning"),
)
"""(logger, how its message begins, event name): the name a record of another logger is written as. The
message is only compared, never written."""

UNCLASSIFIED = "unclassified"

BIND_FAILED = "bind-failed"
"""What the HTTP server's record of an address it could not bind is written as: it logs the error itself, not
a message, and its text names the address."""

STOPPED = "stopped"
"""What a record of the HTTP server's logger about an exception in the application is written as when that
exception is a stop (an interrupt, an exit, a cancellation): the outermost layer has logged it already."""

_PART = r"[A-Za-z0-9_+/-]*+=*+"
_SEP = r"(?:\.|%(?:25)*+2[eE]|\\u002[eE]|\u3002|\uff0e|\uff61)"
_CHUNK = re.compile(rf"[A-Za-z0-9_+/-]++=*+(?:{_SEP}{_PART})*+")
_SPLIT = re.compile(_SEP)
_HEADER = re.compile(r"e[wy]|e30")


class _Shape:
    """The JWT-shape scan, in linear time: each run of base64 characters and dots is taken whole once (no
    backtracking: possessive quantifiers), then split at its dots; a run of three parts or more whose first
    part holds a base64 JSON header (`ey`, `ew`, `e30`) of 8 characters or more is a token from there on.
    Padded, standard-base64 and five-part (encrypted) tokens are covered, and dots percent-encoded any
    number of times."""

    def _spans(self, text: str) -> Iterator[tuple[int, int]]:
        for run in _CHUNK.finditer(text):
            chunk = run.group()
            parts = _SPLIT.split(chunk)
            if len(parts) < 3:
                continue
            first = parts[0]
            for head in _HEADER.finditer(first):
                if len(first) - head.start() >= 8 or first[head.start() :] == "e30":
                    yield run.start() + head.start(), run.end()
                    break

    def search(self, text: str) -> tuple[int, int] | None:
        """The first token's span in `text`, or None."""
        return next(self._spans(text), None)

    def sub(self, replacement: str, text: str) -> str:
        """`text` with every token replaced by `replacement`."""
        out, last = [], 0
        for start, end in self._spans(text):
            out += [text[last:start], replacement]
            last = end
        return "".join(out) + text[last:] if out else text


JWT_SHAPED = _Shape()
"""A JSON Web Token (signed or encrypted), wherever it shows: redacted from every record, in every mode."""

FALLBACK = "a record of {name} that could not be shown (it raised while it was read)"
"""The whole text of a record whose message, arguments or traceback raise when read."""


def redacted(text: str) -> str:
    """`text` with every JWT-shaped string shown as `REDACTED`."""
    return JWT_SHAPED.sub(REDACTED, text)


def own(name: object) -> bool:
    """Whether a logger of this name is one of the service's own (`OWN_LOGGERS`, by exact name)."""
    return str(name) in OWN_LOGGERS


def event(name: object, msg: object) -> str:
    """The fixed event name of a record of another logger (the message is compared, never kept)."""
    if name == "uvicorn.error" and isinstance(msg, OSError):
        return BIND_FAILED
    text = msg if isinstance(msg, str) else ""
    for logger, begins, kind in EVENTS:
        if name == logger and text.startswith(begins):
            return kind
    return UNCLASSIFIED


def classes(exc_info: object) -> str:
    """The class names of a record's exception and its causes, `Outer<-Cause`; empty if none."""
    exc = exc_info[1] if isinstance(exc_info, tuple) and len(exc_info) == 3 else None
    names, seen = [], set()
    while isinstance(exc, BaseException) and id(exc) not in seen and len(names) < 8:
        seen.add(id(exc))
        names.append(type(exc).__name__)
        exc = exc.__cause__ if exc.__cause__ is not None else exc.__context__
    return "<-".join(names)


def _stop(exc_info: object) -> bool:
    """Whether a record's exception is a stop: one that is no `Exception`."""
    exc = exc_info[1] if isinstance(exc_info, tuple) and len(exc_info) == 3 else None
    return isinstance(exc, BaseException) and not isinstance(exc, Exception)


def _message(record: logging.LogRecord) -> tuple[str, bool]:
    """The record's message, and whether it is as written (False: its arguments do not fit it)."""
    try:
        return record.getMessage(), True
    except (TypeError, ValueError, KeyError):
        return f"{record.msg} (with arguments that do not fit it)", False


def bounded(record: logging.LogRecord, detail: str = FIXED) -> logging.LogRecord:
    """`record` as the log detail `detail` writes it (see the module)."""
    record.threadName = None
    record.taskName = None
    if detail != FULL:
        kind = classes(record.exc_info)
        suffix = f" class={kind}" if kind else ""
        if own(record.name):
            message, _fits = _message(record)
            return _rewritten(record, one_line(redacted(message + suffix)))
        named = event(record.name, record.msg)
        if named == "unhandled" and _stop(record.exc_info):
            named = STOPPED
        return _rewritten(record, f"event={named}{suffix}")
    message, fits = _message(record)
    if not (
        not fits
        or record.exc_info
        or record.exc_text
        or record.stack_info
        or not message.isprintable()
        or len(message.encode("utf-8", "replace")) > SHOWN_BYTES
        or JWT_SHAPED.search(message)
    ):
        return _rewritten(record, message, keep=True)
    text = message
    if record.exc_info and record.exc_info is not True:
        text += " | " + "".join(traceback.format_exception(*record.exc_info))
    elif record.exc_text:
        text += " | " + record.exc_text
    if record.stack_info:
        text += " | " + record.stack_info
    return _rewritten(record, one_line(redacted(text)))


def _rewritten(record: logging.LogRecord, line: str, keep: bool = False) -> logging.LogRecord:
    """`record` with `line` as its whole text. A record that needs nothing (`keep`) is left as it is, with
    the text it was formatted to once (`byoo_text`): the handler writes that, and never formats it again."""
    if keep:
        record.byoo_text = line
    else:
        record.msg = line
        record.args = None
        record.exc_info = None
        record.exc_text = None
        record.stack_info = None
    record.byoo_shown = record.msg
    return record


def _shown(value: object, limit: int = 100) -> str:
    """`value` as one bounded line of text; a value that raises when read as text is shown as `?`."""
    with contextlib.suppress(Exception):
        return one_line(str(value), limit)
    return "?"


def _safely(record: logging.LogRecord, detail: str) -> logging.LogRecord:
    try:
        return bounded(record, detail)
    except Exception:  # noqa: BLE001 (the factory never raises into the caller that logs)
        return _rewritten(record, FALLBACK.format(name=_shown(record.name)))


def current_detail() -> str:
    """The log detail of the factory in place (`fixed` when none is)."""
    return getattr(logging.getLogRecordFactory(), "detail", FIXED)


def install(detail: str | None = None) -> None:
    """Put the record factory in with the log detail `detail` (unchanged when None, `fixed` at first; the
    factory it finds still makes each record), and send warnings through logging, so that a warning is a
    record like any other."""
    logging.captureWarnings(True)
    current = logging.getLogRecordFactory()
    if getattr(current, "bounded", False):
        if detail is None or detail == current.detail:
            return
        current = current.base
    chosen = detail or FIXED

    def factory(*args: Any, **kwargs: Any) -> logging.LogRecord:
        return _safely(current(*args, **kwargs), chosen)

    factory.bounded = True
    factory.detail = chosen
    factory.base = current
    logging.setLogRecordFactory(factory)


class _Again(logging.Filter):
    """Writes a record once more through the rule, unless the factory already wrote it as it is now."""

    def filter(self, record: logging.LogRecord) -> logging.LogRecord:
        if getattr(record, "byoo_shown", None) is record.msg and record.msg is not None:
            return record
        return _safely(record, current_detail())


class _Line(logging.Formatter):
    """One line for a record: its level, its logger's name and its text, each shown as one bounded line (a
    name or a level that holds a line break or a million characters is still one short line)."""

    def format(self, record: logging.LogRecord) -> str:
        text = getattr(record, "byoo_text", None)
        text = record.getMessage() if text is None else text
        return one_line(f"{_shown(record.levelname, 20)} {_shown(record.name)}: {text}")


class _Quiet(logging.StreamHandler):
    """A handler that, when writing fails, writes nothing more: logging's own report of the failure would
    print the exception being handled, whatever it carries."""

    def handleError(self, record: logging.LogRecord) -> None:
        return


def handler(stream: IO[str]) -> logging.Handler:
    """The service's one handler: one line per record on `stream`, each written through the rule; a write
    that fails is dropped without a report."""
    out = _Quiet(stream)
    out.setFormatter(_Line())
    out.addFilter(_Again())
    return out
