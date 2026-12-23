"""What a text of the surface must hold, and the measure of a driver's run; not a test module.

A driver of the surface's producers (`surface_producers.py`) returns what came out of an entry point: refusals
and surface errors (objects with `found`, `where`, `required`), the base's refusals, the exceptions caught, the
tool results as serialised, and the lines written to a stream (`Line`). `problems(items)` says what is wrong with
them, as plain sentences, so that a test asserts the list is empty and a failure reads as a finding:

- each text of a refusal (found, where, required, cause) is a plain `str` of at most `TEXT_BOUND` characters;
  an exception's message is at most `BOUND_BYTES['exception']` bytes with no raw control character;
- an object that stands for a refusal is, as JSON written without ASCII escapes in UTF-8, within the bound of
  its kind (`byoo.shown_registry.BOUND_BYTES`); so is an exception's message; so is a tool result, as the
  surface serialises it (`tools.result`: its text and its structured content);
- no text holds a raw control character, a lone surrogate or a line separator; a `Line` is one printable line
  of at most 1 KiB of UTF-8 (`lines.one_line`).
"""

from __future__ import annotations

import enum
import json
import re
import sys
import threading
import types
import unicodedata
from dataclasses import dataclass
from typing import Any

from byoo.shown import TEXT_BOUND
from byoo.shown_registry import BOUND_BYTES

BIG = 40_000
"""How much of an exception's message is looked at for a raw character (its size is judged whole)."""
LINE_BYTES = 1024
"""A line the service writes is under 1 KiB of UTF-8, in any script."""
TEXT_FIELDS = ("found", "where", "required", "cause", "reason")
SEPARATORS = frozenset(
    "\u2028\u2029\u200e\u200f\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069"
)


@dataclass(frozen=True)
class Line:
    """One line the service wrote to a stream (a start message, a refusal at start, a log line)."""

    text: str


@dataclass(frozen=True)
class Reply:
    """A reply as a stream received it: the whole text of one write (the command line's output)."""

    text: str


def json_bytes(value: Any) -> int:
    return len(json.dumps(value, ensure_ascii=False, default=str).encode("utf-8", "surrogatepass"))


def served_bytes(text: str) -> int | None:
    """The UTF-8 bytes of `text` as a transport writes them, or None when it cannot be encoded (a lone surrogate)."""
    try:
        return len(text.encode("utf-8"))
    except UnicodeEncodeError:
        return None


def raw_character(text: str) -> str | None:
    """The first character of `text` a person's terminal would act on: a control, a lone surrogate, a separator."""
    for c in text:
        if unicodedata.category(c) in ("Cc", "Cs") or c in SEPARATORS:
            return repr(c)
    return None


def _text_problems(label: str, text: Any) -> list[str]:
    if isinstance(text, enum.Enum) and isinstance(
        text, str
    ):  # a cause a pairing names: shown whole
        text = str.__str__(text.value)
    if type(text) is not str:
        return [f"{label}: a {type(text).__name__}, not a plain text"]
    out = []
    if len(text) > TEXT_BOUND:
        out.append(f"{label}: {len(text)} characters, over {TEXT_BOUND}")
    raw = raw_character(text)
    if raw is not None:
        out.append(f"{label}: a raw {raw}")
    return out


def _refusal_problems(item: Any) -> list[str]:
    out: list[str] = []
    fields = {}
    for name in TEXT_FIELDS:
        if hasattr(item, name):
            value = object.__getattribute__(item, name)
            if value is not None:
                out += _text_problems(f"{type(item).__name__}.{name}", value)
                fields[name] = value
    detail = getattr(item, "detail", None)
    size = json_bytes({**fields, "detail": detail})
    if size > BOUND_BYTES["refusal"]:
        out.append(f"{type(item).__name__}: {size} bytes as JSON, over {BOUND_BYTES['refusal']}")
    return out


def _walked(value: Any, depth: int = 0) -> list[str]:
    """Every refusal's texts found anywhere in serialised data (a listing holds the reasons of many)."""
    out: list[str] = []
    if depth > 40:
        return out
    if isinstance(value, dict):
        if any(k in value for k in ("found", "where", "required")):
            out += _refusal_problems(_Fields(value))
        for v in value.values():
            out += _walked(v, depth + 1)
    elif isinstance(value, list):
        for v in value:
            out += _walked(v, depth + 1)
    return out


def _rendered_problems(item: Any) -> list[str]:
    out = []
    sizes = (
        ("text", served_bytes(item.text)),
        ("structured content", served_bytes(json.dumps(item.structured, ensure_ascii=False))),
    )
    for label, size in sizes:
        if size is None:
            out.append(f"a tool result's {label} cannot be written as UTF-8 (a lone surrogate)")
        elif item.is_error and size > BOUND_BYTES["reply"]:
            out.append(f"a tool result's {label}: {size} bytes, over {BOUND_BYTES['reply']}")
    return out + _walked(item.structured)


def _reply_problems(item: Reply) -> list[str]:
    size = served_bytes(item.text)
    if size is None:
        return ["a reply that cannot be written as UTF-8 (a lone surrogate)"]
    out = []
    if size > BOUND_BYTES["reply"]:
        out.append(f"a reply of {size} bytes, over {BOUND_BYTES['reply']}")
    for number, line in enumerate(item.text.split("\n")):
        raw = raw_character(line)
        if raw is not None:
            out.append(f"line {number} of a reply: a raw {raw}")
    return out


class _Fields:
    """The fields of a serialised refusal as attributes (so one check reads an object and a reply alike)."""

    def __init__(self, fields: dict[str, Any]) -> None:
        for name in (*TEXT_FIELDS, "detail"):
            if name in fields:
                setattr(self, name, fields[name])


def problems(items: Any) -> list[str]:
    """Everything wrong with the texts `items` (what a driver returned), in order."""
    out: list[str] = []
    for item in items:
        if isinstance(item, BaseException):
            message = str(item)
            raw = raw_character(message[:BIG])
            if raw is not None:
                out.append(f"{type(item).__name__} message: a raw {raw}")
            if len(message.encode("utf-8", "surrogatepass")) > BOUND_BYTES["exception"]:
                out.append(
                    f"{type(item).__name__}: a message over {BOUND_BYTES['exception']} bytes"
                )
            continue
        if isinstance(item, Line):
            data = item.text.encode("utf-8", "surrogatepass")
            if len(data) > LINE_BYTES:
                out.append(f"a line of {len(data)} bytes, over {LINE_BYTES}")
            if not item.text.isprintable():
                out.append(f"a line that is not printable: {ascii(item.text)[:80]}")
            continue
        if isinstance(item, Reply):
            out += _reply_problems(item)
            continue
        if hasattr(item, "is_error") and hasattr(item, "structured"):
            out += _rendered_problems(item)
            continue
        if isinstance(item, str):
            out += _text_problems("a text", item)
            continue
        refusal = getattr(item, "refusal", item)  # `Refused` carries the base's refusal
        if any(hasattr(refusal, name) for name in ("found", "where", "required", "reason")):
            out += _refusal_problems(refusal)
    return out


def texts(items: Any) -> list[str]:
    """The texts of `items` that a repeat must give again: an exception's message, a line, a refusal's fields,
    an error's tool result (not a result's: it holds a handle that is new each time). A version (a run of
    hexadecimal digits, a build's folder) and the name of a temporary folder are not compared."""
    out: list[Any] = []
    for item in items:
        if isinstance(item, BaseException):
            out.append((type(item).__name__, str(item)))
        elif isinstance(item, Line | Reply):
            out.append(item.text)
        elif hasattr(item, "is_error"):
            out.append(item.text if item.is_error else "")
        else:
            refusal = getattr(item, "refusal", item)
            out.append(tuple(getattr(refusal, n, None) for n in ("kind", *TEXT_FIELDS, "detail")))
    return [re.sub(r"[0-9a-f]{12,}(-\w{8})?|byoo-surface-[a-z]+-\w+", "#", repr(x)) for x in out]


def reached(fn: Any, watch: set[types.CodeType]) -> tuple[Any, set[types.CodeType]]:
    """Run `fn()` and return its result and which of the `watch` code objects were entered meanwhile, in any
    thread it starts (`shown_drivers.called_codes` sees only the calling thread); a raise is not this check's."""
    seen: set[types.CodeType] = set()

    def profile(frame: types.FrameType, event: str, arg: Any) -> None:
        if event == "call" and frame.f_code in watch:
            seen.add(frame.f_code)

    old, old_threads = sys.getprofile(), getattr(threading, "_profile_hook", None)
    threading.setprofile(profile)
    sys.setprofile(profile)
    try:
        result = fn()
    except Exception:  # noqa: BLE001 (what raised is the property test's finding; here only what was entered)
        result = None
    finally:
        sys.setprofile(old)
        threading.setprofile(old_threads)
    return result, seen
