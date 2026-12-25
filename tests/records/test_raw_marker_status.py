"""A raw git conflict-marker string offered to the base as a status (WP5d-U10; the claim of docs/records-store.md,
"Page-status conflicts", Not covered (1)).

What the document says, pinned exactly: the base never reads a page, so a raw marker string handed over as a
page's `status` is *reported as an unrecorded status* (a finding, not a refusal), a `None` is not judged, and
neither is named as a conflict. What the store does with a marker offered as a record's `to` or `from` is the
store's own rule: when the pairing declares a status set, the marker is no member of it and the append is
refused with a reason (found, where, required) and nothing is written; `from` must be the `to` of a current
head, so a marker there is refused too. A base with no declared status set holds statuses as opaque strings
(`kinds.py`), so it takes the marker as it takes any string: the refusal is the pairing's declaration (SCAT
declares one), and the last test says so rather than hide it.
"""

from __future__ import annotations

import io

import pytest

from byoo.records import (
    Declaration,
    RecordStore,
    Refused,
    default_directory,
    reconcile_records,
)
from byoo.records import command as cmd
from byoo.records.store import FROM_NOT_HEAD
from byoo.shown import shown_name

MARKERS = [
    "<<<<<<< HEAD",
    "=======",
    ">>>>>>> branch",
    "<<<<<<< HEAD\r",
    "=======\r",
    ">>>>>>> branch\r",
    "<<<<<<< HEAD\r\n=======\r\n>>>>>>> branch",
    "<<<<<<< HEAD\n=======\n>>>>>>> branch",
]
IDS = [repr(m) for m in MARKERS]
STATUSES = ("draft", "done")


def declared() -> Declaration:
    return Declaration(statuses=lambda _subject: STATUSES)


@pytest.fixture
def held(make_store) -> RecordStore:
    """A store with a declared status set and one subject, `p`, at `draft`."""
    store = make_store(declared())
    store.status_change("p", "draft")
    return store


def snapshot(store: RecordStore) -> tuple[dict[str, bytes], tuple]:
    files = {p.name: p.read_bytes() for p in sorted(store.directory.iterdir()) if p.is_file()}
    return files, tuple(r.id for r in store.records())


@pytest.mark.parametrize("marker", MARKERS, ids=IDS)
def test_a_marker_as_the_to_of_a_status_change_is_refused_with_a_reason_and_nothing_is_written(
    held, marker
):
    before = snapshot(held)
    with pytest.raises(Refused) as caught:
        held.status_change("p", marker, from_="draft")
    assert caught.value.found == f"status {marker!r}"
    assert caught.value.where == "StatusChange field `to` of p"
    assert caught.value.required == "one of done, draft"
    assert snapshot(held) == before


@pytest.mark.parametrize("marker", MARKERS, ids=IDS)
def test_a_marker_as_the_to_of_a_first_record_is_refused_and_the_store_stays_empty(
    make_store, marker
):
    store = make_store(declared())
    with pytest.raises(Refused) as caught:
        store.status_change("fresh", marker)
    assert caught.value.where == "StatusChange field `to` of fresh"
    assert store.records() == ()
    assert not any(store.directory.glob("*.ttl"))


@pytest.mark.parametrize("marker", MARKERS, ids=IDS)
def test_a_marker_as_the_from_of_a_status_change_is_refused_as_the_to_of_no_head(held, marker):
    before = snapshot(held)
    with pytest.raises(Refused) as caught:
        held.status_change("p", "done", from_=marker)
    assert caught.value.cause == FROM_NOT_HEAD
    assert caught.value.found == f"`from` {marker!r}, which is the `to` of no current head of p"
    assert caught.value.where == "StatusChange field `from` of p"
    assert "draft" in caught.value.required
    assert snapshot(held) == before


@pytest.mark.parametrize("marker", MARKERS, ids=IDS)
def test_the_command_refuses_a_marker_as_to_or_from_with_a_reason_and_writes_nothing(
    tmp_path, ticker, marker
):
    vault = tmp_path / "vault"
    store = RecordStore(default_directory(vault), declared(), clock=ticker, actor=lambda: "alice")
    store.status_change("p", "draft")
    before = snapshot(store)
    for argv in (
        ["status-change", "--subject", "p", "--from", "draft", "--to", marker],
        ["status-change", "--subject", "p", "--from", marker, "--to", "done"],
    ):
        out, err = io.StringIO(), io.StringIO()
        code = cmd.main(
            [*argv, "--vault", str(vault)],
            env={"BYOO_ACTOR": "alice"},
            git_config=lambda _key: None,
            os_user=lambda: None,
            clock=ticker,
            stdout=out,
            stderr=err,
            declaration=declared(),
        )
        assert code == cmd.EXIT_REFUSED
        assert "found:" in err.getvalue() and "required:" in err.getvalue()
        assert snapshot(store) == before


@pytest.mark.parametrize("marker", MARKERS, ids=IDS)
def test_a_marker_as_a_page_status_is_reported_as_an_unrecorded_status_and_not_as_a_conflict(
    held, marker
):
    (finding,) = reconcile_records(held.records(), {"p": marker}, "draft")
    assert finding.kind == "unrecorded-status"
    assert finding.subject == "p"
    assert finding.found == f"page status {shown_name(marker)}, which matches no record"
    assert finding.where == "page p, field `status`"
    assert "conflict" not in finding.kind and "conflict" not in finding.message.lower()


def test_a_marker_as_the_status_of_a_page_with_no_record_is_unrecorded_too(make_store):
    store = make_store(declared())
    (finding,) = reconcile_records(store.records(), {"q": "<<<<<<< HEAD"}, "draft")
    assert (finding.kind, finding.subject) == ("unrecorded-status", "q")


def test_a_page_status_of_none_is_not_judged(held):
    assert reconcile_records(held.records(), {"p": None}, "draft") == ()


@pytest.mark.parametrize("marker", MARKERS, ids=IDS)
def test_the_fix_the_finding_offers_for_a_marker_status_is_itself_refused(held, marker):
    (finding,) = reconcile_records(held.records(), {"p": marker}, "draft")
    record_it = next(f for f in finding.fix if f.action == "record-status")
    before = snapshot(held)
    with pytest.raises(Refused):
        held.status_change(record_it.subject, str(record_it.to), from_="draft")
    assert snapshot(held) == before


def test_a_base_with_no_declared_status_set_takes_the_marker_as_any_string(make_store):
    """Stated, not hidden: refusal of a marker is the pairing's declared status set; the bare base holds statuses
    as opaque strings (kinds.py), so it appends the marker. A pairing that declares no set gets no refusal."""
    store = make_store()
    record = store.status_change("p", "<<<<<<< HEAD")
    assert store.records() == (record,)
    assert record["to"] == "<<<<<<< HEAD"
