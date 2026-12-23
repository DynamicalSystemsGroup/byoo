"""A store whose directory the file system cannot hold (a component over 255 characters, a NUL, a lone surrogate)
is a store with no directory, not an exception: it reads as empty, reconciliation finds nothing, a check against an
earlier copy sees it as having lost the records, and a write is refused with the store's own `StoreError` (one
bounded printable line), as the command's `init` refuses it. Nothing is created. A directory that exists but is
not readable or writable (permission denied) is another failure and stays an `OSError`.
"""

from __future__ import annotations

import unicodedata
from datetime import UTC, datetime

import pytest

from byoo.records import (
    RecordLedger,
    RecordStatusReader,
    RecordStore,
    StoreError,
    check,
    default_directory,
)
from byoo.records.batch import append_together
from byoo.records.kinds import Record
from byoo.shown import TEXT_BOUND

DIRECTORIES = {"component over 255": "x" * 300, "nul": "a\x00b", "surrogate": "\ud800"}
AT = "2026-01-01T00:00:00+00:00"
CLOCK = lambda: datetime(2026, 1, 1, tzinfo=UTC)


def attempt(fn, *args, **kwargs):
    """What `fn` returns; an exception that is not a `StoreError` is a failure of the test, not an error."""
    try:
        return fn(*args, **kwargs)
    except StoreError as refusal:
        return refusal
    except Exception as raised:  # noqa: BLE001 (the test reports what escaped)
        pytest.fail(f"raised {type(raised).__name__}: {str(raised)[:100]!r}")


@pytest.fixture(params=DIRECTORIES)
def unusable(request, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    return RecordStore(DIRECTORIES[request.param], clock=CLOCK, actor=lambda: "alice")


def test_such_a_store_reads_as_empty(unusable):
    assert attempt(unusable.records) == ()
    assert attempt(unusable.verify) == ()
    assert attempt(len, unusable) == 0
    assert attempt(list, unusable) == []
    assert attempt(unusable.get, "0" * 32) is None
    assert attempt(lambda: "0" * 32 in unusable) is False


def test_reconciliation_of_such_a_store_finds_nothing(unusable):
    assert attempt(check, unusable, {"p": "draft"}) == ()


def test_the_status_and_the_ledger_read_it_as_empty(unusable):
    assert attempt(RecordStatusReader(unusable, "fallback").read_status, "p") == "fallback"
    assert attempt(RecordLedger(unusable, lambda *a: a).records) == ()


def test_a_check_against_an_earlier_copy_sees_the_records_as_removed(unusable, tmp_path):
    earlier = RecordStore(tmp_path / "earlier", clock=CLOCK, actor=lambda: "alice")
    made = earlier.append("SignOff", over="x")
    problems = attempt(unusable.check_since, earlier)
    assert [(p.kind, p.record_id) for p in problems] == [("removed", made.id)]


def test_a_check_of_a_store_against_such_an_earlier_copy_finds_nothing_lost(unusable, tmp_path):
    held = RecordStore(tmp_path / "held", clock=CLOCK, actor=lambda: "alice")
    held.append("SignOff", over="x")
    assert attempt(held.check_since, unusable.directory) == ()
    assert attempt(held.check_since, str(unusable.directory)) == ()


@pytest.mark.parametrize(
    "write", ["append", "status_change", "append_record", "append_together", "ledger"]
)
def test_a_write_into_such_a_store_is_a_refusal_of_the_store_and_creates_nothing(
    unusable, tmp_path, write
):
    record = Record("SignOff", {"at": AT, "over": "x", "by": "alice"})
    calls = {
        "append": lambda: unusable.append("SignOff", over="x"),
        "status_change": lambda: unusable.status_change("p", "draft"),
        "append_record": lambda: unusable.append_record(record),
        "append_together": lambda: append_together(unusable, [record]),
        "ledger": lambda: RecordLedger(unusable, lambda *a: a).append(
            type("W", (), {"constraint": "c", "subject": "s", "justification": "j", "by": "alice",
                           "at": AT, "expires": None, "id": "i"})
        ),
    }  # fmt: skip
    refusal = attempt(calls[write])
    assert isinstance(refusal, StoreError), refusal
    text = str(refusal)
    assert len(text) <= TEXT_BOUND and text.startswith("cannot make the store at ")
    assert not any(unicodedata.category(c) in ("Cc", "Cs") for c in text)
    assert list(tmp_path.iterdir()) == []


def test_the_default_directory_of_an_ordinary_vault_is_unchanged(tmp_path):
    store = RecordStore(default_directory(tmp_path), clock=CLOCK, actor=lambda: "alice")
    assert store.records() == () and check(store, {}) == ()
    store.append("SignOff", over="x")
    assert len(store.records()) == 1
