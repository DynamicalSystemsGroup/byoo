"""One bounded, printable line for every message the service writes and every log record it lets out. Not yet built."""

from __future__ import annotations

import logging
from typing import IO, Any

SHOWN_WORD = 200
SHOWN_BYTES = 900
REDACTED = "[redacted]"
FIXED = "fixed"
FULL = "full"
DETAILS = (FIXED, FULL)
OWN = "byoo_surface"
UNCLASSIFIED = "unclassified"


class _Shape:
    def search(self, text: str) -> tuple[int, int] | None:
        return None

    def sub(self, replacement: str, text: str) -> str:
        return text


JWT_SHAPED = _Shape()


def one_line(text: str, limit: int = SHOWN_BYTES) -> str:
    return text


def redacted(text: str) -> str:
    return text


def own(name: object) -> bool:
    text = str(name)
    return text == OWN or text.startswith(OWN + ".")


def event(name: object, msg: object) -> str:
    return UNCLASSIFIED


def classes(exc_info: object) -> str:
    return ""


def bounded(record: logging.LogRecord, detail: str = FIXED) -> logging.LogRecord:
    try:
        record.getMessage()
    except Exception:  # noqa: BLE001 (a stand-in: it shows nothing of a record that cannot be read)
        record.msg, record.args = "", None
    return record


def current_detail() -> str:
    return FIXED


def install(detail: str | None = None) -> None:
    made = logging.getLogRecordFactory()

    def factory(*args: Any, **kwargs: Any) -> logging.LogRecord:
        return bounded(made(*args, **kwargs))

    factory.bounded = True
    factory.detail = detail or FIXED
    logging.setLogRecordFactory(factory)


def handler(stream: IO[str]) -> logging.Handler:
    return logging.StreamHandler(stream)
