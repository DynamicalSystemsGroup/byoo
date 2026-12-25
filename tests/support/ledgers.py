"""The expected whole sets of a record's ids, read from the record itself (not a test module).

A test that checks a parser reads the whole of a record needs the whole set from somewhere the parser does not
read. Each record whose ids a test enumerates states them in one ledger line: `Issued:` the ids issued, as ranges
(`FW-1 to FW-9`) or single ids separated by commas, then `Withdrawn:` the ids taken out of them (or `none`), then a
full stop. Removing an id is then an edit of the record's ledger line, never a carve-out in a test. A record that
cannot carry a ledger (an approved scope) is read through `table_ids` instead, a second and simpler reading of its
tables.

Both readers use a regex of their own, never the parser under test.
"""

from __future__ import annotations

import re
from pathlib import Path

_LEDGER = re.compile(
    r"^Issued: (?P<issued>.*?)\.(?: Withdrawn: (?P<withdrawn>.*?)\.)?\s*$", re.MULTILINE
)
_ID = r"[A-Za-z][A-Za-z0-9]*(?:-[A-Za-z0-9]+)*?"
_SINGLE = re.compile(rf"(?P<prefix>{_ID})-(?P<tail>[A-Za-z0-9]+)")
_RANGE = re.compile(rf"(?P<prefix>{_ID})-(?P<lo>\d+) to (?P=prefix)-(?P<hi>\d+)")


def _token(prefix: str) -> str:
    """One id of the kind `prefix`: the prefix, a hyphen, and a number or a name (`FW-1`, `SCAT-FM-TYPE`)."""
    return rf"(?<![\w-]){re.escape(prefix)}-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*"


def _items(path: Path, clause: str, text: str) -> list[str]:
    items = [item.strip() for item in text.split(",")]
    for item in items:
        single = _SINGLE.fullmatch(item)
        # An item is `PREFIX-n to PREFIX-m` or one id; a last part that starts with a digit is a number, so it
        # holds only digits (a mistyped `FW-4O` is refused, never read as a name).
        ok = _RANGE.fullmatch(item) or (
            single and not re.fullmatch(r"\d+[A-Za-z]+", single["tail"])
        )
        assert ok, (
            f"{path.name}: the ledger's {clause} has an item that is no id or range: {item!r}"
        )
    return items


def declared_ids(path: Path, prefix: str) -> frozenset[str]:
    """The ids of kind `prefix` that the record's one ledger line issues and does not withdraw. A line, or an
    item of it, that does not read is refused, so that no id is dropped silently."""
    found = _LEDGER.findall(path.read_text(encoding="utf-8"))
    assert len(found) == 1, (
        f"{path.name} must hold exactly one ledger line (`Issued: ...`), has {len(found)}"
    )
    issued, withdrawn = found[0]
    assert withdrawn, (
        f"{path.name}: the ledger line has no `Withdrawn:` part (write `Withdrawn: none.`)"
    )
    ids: set[str] = set()
    for item in _items(path, "Issued", issued):
        span = _RANGE.fullmatch(item)
        if span and span["prefix"] == prefix:
            ids |= {f"{prefix}-{n}" for n in range(int(span["lo"]), int(span["hi"]) + 1)}
        elif not span and re.fullmatch(_token(prefix), item):
            ids.add(item)
    gone = set() if withdrawn == "none" else set(_items(path, "Withdrawn", withdrawn))
    return frozenset(ids - gone)


def table_ids(text: str, prefix: str) -> frozenset[str]:
    """Every id of kind `prefix` in the first column of a table row of `text`."""
    ids: set[str] = set()
    for line in text.splitlines():
        if line.startswith("|"):
            ids |= set(re.findall(_token(prefix), line.split("|")[1]))
    return frozenset(ids)
