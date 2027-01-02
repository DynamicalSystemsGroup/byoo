"""The call's one line and its sink: what the base writes for the logs (C-B3.16, C-B3.17; WP28 study S11).

Each operation gives one line per call, whatever its result, built by :func:`call_line` and handed by :func:`emit` to
the sink the caller binds. The line's byte form is S11's grammar, ASCII key=value::

    time=<ISO 8601 with offset> op=<operation> case=<token> kinds=<kind>{,<kind>}[,+n] [hash=<64 hex>]

A kind may hold blanks, so ``kinds=`` runs to `` hash=`` or the line's end. Every character is ASCII by
construction, so the bound, :data:`LINE_BOUND`, is a byte bound; the destination adds the newline. The time is the
logical :func:`instant` of the resolution's index; the time a line is received is the sink's to add, outside the line.

The base keeps no log: the sink is a callable, none by default, and with none bound no line is made. It reads
nothing back and holds neither the sink nor a line once the call returns. The sink's destination is the adapter's.
"""

from __future__ import annotations

import hashlib
from collections.abc import Callable, Sequence
from datetime import UTC, datetime, timedelta

Sink = Callable[[str], object]
"""The custodian's sink: called with one line; what it returns is ignored."""

OPERATIONS = ("declarations", "listing", "act", "case", "state")
"""The base's five operations (C-B5.1), the only values a line takes as its operation."""

LINE_BOUND = 480
"""The most characters a line holds. A line and its newline stay within POSIX's least atomic pipe write, 512 bytes
(S11)."""

CASE_CUT = 64
"""The most characters of a case the line keeps before its digest."""

OTHER = "other"
"""What a kind the line does not know becomes, so that no free text of a result reaches the line."""

KINDS = frozenset(
    {"admitted", "admitted with a warning", "refused", "applied", "queued", "stale"}
    | {"not met", "not a write action", "undeclared action", "malformed draft", "case not held"}
    | {"not afforded", "not admissible", "cannot be determined", "improvement rule broken"}
    | {"malformed measure output", "not permissible to the role", "credential not verified"}
    | {"authority unreachable", "conformance finding", "code failure", "malformed answer"}
)
"""The kinds a line names: the decision's and the move's states (C-B5.25), the refusal types the contracts name
(contracts README section 5), the other refusal kinds ``spec/`` raises, and a guard's warning, ``not met``. Any other
kind is written :data:`OTHER`."""

EMITTED = "emitted"
"""The log outcome when the sink took the line."""

CANNOT_BE_DETERMINED = "cannot be determined"
"""The log outcome when the sink failed: the line may or may not have reached its destination (C-B3.13)."""

_HEX = frozenset("0123456789abcdef")
_SAFE = frozenset("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789._:/-")
_EPOCH = datetime(2026, 1, 1, tzinfo=UTC)


def instant(n: int) -> str:
    """The logical time of resolution ``n``, the time a line shows.

    Parameters
    ----------
    n : int
        The resolution's index.

    Returns
    -------
    str
        ``n`` seconds after 2026-01-01 UTC, in ISO 8601 with its offset.
    """
    return (_EPOCH + timedelta(seconds=n)).isoformat()


def _checked(time: object, operation: object) -> None:
    """Raise ValueError for an operation outside :data:`OPERATIONS` or a time that is not an ASCII ISO 8601 instant."""
    if operation not in OPERATIONS:
        raise ValueError(f"operation {operation!r} is not one of {OPERATIONS}")
    try:
        ok = (
            isinstance(time, str)
            and len(time) <= 40
            and time.isascii()
            and time.isprintable()
            and " " not in time
            and datetime.fromisoformat(time).tzinfo is not None
        )
    except ValueError:
        ok = False
    if not ok:
        raise ValueError(f"time {time!r} is not an ISO 8601 instant with an offset")


def _case_text(case: str) -> str:
    """The case as one safe token: unsafe characters become ``?``, and a cut or changed case keeps a digest."""
    safe = "".join(c if c in _SAFE else "?" for c in case)
    if len(safe) <= CASE_CUT and safe == case:
        return safe
    digest = hashlib.sha256(case.encode(errors="surrogatepass")).hexdigest()[:8]
    return f"{safe[:CASE_CUT]}~{digest}"


def call_line(
    time: str,
    operation: str,
    case: str | None,
    kinds: Sequence[str] = (),
    entry_hash: str | None = None,
) -> str:
    """The one line a call gives, whatever its result: time, operation, case, the result's kinds and a hash.

    A pure function of the call and its result (C-B3.16). No parameter can carry a value of the call or a
    credential. The line never raises on what a result carries, since logging is a call's last step (C-B5.18): a
    kind outside :data:`KINDS` is written :data:`OTHER`; kinds past the bound become ``+n``, n being how many were
    left out; a hash that is not 64 lowercase hex digits is left out; a case is escaped and cut, never refused. Any
    character of a case outside ``[A-Za-z0-9._:/-]`` becomes ``?``, so a case cannot forge a second line; a case cut
    at :data:`CASE_CUT` characters, or changed by the escape, ends with ``~`` and the first 8 hex digits of the
    SHA-256 of the whole case, which separates cases and is not a secret.

    Parameters
    ----------
    time : str
        The call's logical time, :func:`instant` of the resolution's index.
    operation : str
        One of :data:`OPERATIONS`.
    case : str or None
        The case the call names, none where it names none (written ``-``).
    kinds : sequence of str
        The result's kinds: its states and refusal types.
    entry_hash : str or None
        The hash of the call's last entry, none where the call made no entry.

    Returns
    -------
    str
        One line of at most :data:`LINE_BOUND` ASCII characters, with no newline.

    Raises
    ------
    ValueError
        Only for a programming error: an operation outside :data:`OPERATIONS`, or a time that is not an ASCII
        ISO 8601 instant with an offset of at most 40 characters.
    """
    _checked(time, operation)
    named = "-" if case is None else _case_text(case)
    good = isinstance(entry_hash, str) and len(entry_hash) == 64 and _HEX.issuperset(entry_hash)
    stamp = f" hash={entry_hash}" if good else ""
    head = f"time={time} op={operation} case={named} kinds="
    room = LINE_BOUND - len(head) - len(stamp) - max(10, len(str(len(kinds))) + 1)
    out, used = [], 0
    for i, k in enumerate(kinds):
        k = k if isinstance(k, str) and k in KINDS else OTHER
        if used + len(k) + 1 > room:
            out.append(f"+{len(kinds) - i}")
            break
        out.append(k)
        used += len(k) + 1
    return head + ",".join(out) + stamp


def emit(
    time: str,
    operation: str,
    case: str | None,
    kinds: Sequence[str] = (),
    entry_hash: str | None = None,
    *,
    sink: Sink | None = None,
) -> str | None:
    """Hand the call's one line to ``sink``, behind the one guard, and say how it went.

    The line is :func:`call_line`'s for the same arguments. A sink that raises an ``Exception`` changes no result:
    the outcome is :data:`CANNOT_BE_DETERMINED` (C-B3.13, C-B5.18), and nothing is retried or queued. An interrupt
    or any other ``BaseException`` that is not an ``Exception`` is not caught.

    Parameters
    ----------
    time, operation, case, kinds, entry_hash
        As :func:`call_line`.
    sink : callable or None
        The custodian's sink. With none, no line is made and nothing is kept (C-B3.17).

    Returns
    -------
    str or None
        :data:`EMITTED`, :data:`CANNOT_BE_DETERMINED`, or none where no sink is bound.

    Raises
    ------
    ValueError
        As :func:`call_line`, whether or not a sink is bound, and before the sink is called.
    """
    _checked(time, operation)
    if sink is None:
        return None
    line = call_line(time, operation, case, kinds, entry_hash)
    try:
        sink(line)
    except Exception:  # noqa: BLE001  the custodian's sink may fail in any way; the result still goes out
        return CANNOT_BE_DETERMINED
    return EMITTED
