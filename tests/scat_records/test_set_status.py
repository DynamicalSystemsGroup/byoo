"""The status write path (R-9, WP5d-U7): in a vault with a store a successful `set_status` appends one
StatusChange and the SCAT result is the one a vault with no store gives; a refused change appends nothing; a
failure of the page write or of the append is reported and leaves a state the reconciliation names; in a vault
with no store the function is what it was.

The order of writes is the page first and then the record (the default of the scope). The two failure tests
below are the test that the order is right: a failed page write leaves no record about a change that did not
happen, and a failed append leaves a page the reconciliation flags."""

from __future__ import annotations

import shlex

import pytest
from adoptkit import ACTOR, START, adopted, document, page_at, status_of, store_bytes, tree
from scat_tools import records
from scat_tools.ops import set_status

from byoo.records import RecordStore


def test_a_status_change_appends_one_record_with_from_to_actor_and_time(examples, ticker):
    store = adopted(examples, ticker)
    name = page_at(examples, "stub")
    before = {r.id for r in store.records()}
    with records.use(clock=ticker):
        result = set_status(name, "draft", root=examples)
    assert result.ok and result.changed
    (new,) = [r for r in store.records() if r.id not in before]
    assert (new.kind, new["subject"], new["to"]) == ("StatusChange", name, "draft")
    assert "from" not in new.fields and not new.get("after")  # the first record of the subject
    assert new["by"] == ACTOR and new["via"] == "env" and new["at"] > START
    assert status_of(examples, name) == "draft"


def test_the_next_change_follows_the_head_and_names_its_from(examples, ticker):
    store = adopted(examples, ticker)
    name = page_at(examples, "stub")
    with records.use(clock=ticker):
        assert set_status(name, "draft", root=examples).ok
        first = store.records()[-1]
        assert set_status(name, "stub", root=examples).ok
    second = store.records()[-1]
    assert (second["from"], second["to"], tuple(second["after"])) == ("draft", "stub", (first.id,))
    assert records.reconcile(examples) == ()


def test_a_change_of_an_adopted_page_follows_its_baseline(examples, ticker):
    store = adopted(examples, ticker)
    name = page_at(examples, "done", "concern")
    (baseline,) = [r for r in store.records() if r["subject"] == name]
    with records.use(clock=ticker):
        assert set_status(name, "draft", root=examples).ok
    newest = store.records()[-1]
    assert (newest["from"], newest["to"], tuple(newest["after"])) == (
        "done",
        "draft",
        (baseline.id,),
    )
    assert records.reconcile(examples) == ()


@pytest.mark.parametrize(
    "case",
    [
        ("stub", "draft"),  # an ordinary change
        ("draft", "stub"),
        ("done", "draft"),  # leaving the top status
        ("draft", "done"),  # reaching it: the page's own check runs (accepted or refused alike)
        ("stub", "stub"),  # already there: unchanged
        ("done", "wip"),  # not a status
    ],
)
def test_the_result_is_the_one_a_vault_with_no_store_gives(examples_pair, ticker, case):
    with_store, without = examples_pair
    start, to = case
    name = page_at(without, start)
    adopted(with_store, ticker)
    with records.use(clock=ticker):
        got = set_status(name, to, root=with_store)
    want = set_status(name, to, root=without)
    # the two vaults have different roots, so the paths a result may name are the same relative ones
    assert document(got) == document(want)
    assert {k: v for k, v in tree(with_store).items() if not k.startswith(".byoo/")} == tree(
        without
    )
    assert not (without / ".byoo").exists()


@pytest.mark.parametrize(
    "which", ["unknown-status", "missing-page", "done-refusal", "no-status-page"]
)
def test_a_refused_change_appends_nothing(examples, ticker, which):
    adopted(examples, ticker)
    (examples / "concern" / "bare.md").write_text(
        '---\ntype: concern\nstatus: draft\ntitle: "Bare"\n---\n', encoding="utf-8"
    )
    (examples / "index").mkdir(exist_ok=True)
    (examples / "concern" / "odd.md").write_text(
        '---\ntype: nonsense\nstatus: draft\ntitle: "Odd"\n---\n', encoding="utf-8"
    )
    name, to = {
        "unknown-status": (page_at(examples, "stub"), "wip"),
        "missing-page": ("no-such-page", "draft"),
        "done-refusal": ("bare", "done"),  # a concern with no description cannot be done
        "no-status-page": ("odd", "draft"),  # its type is no page type
    }[which]
    before = store_bytes(examples)
    with records.use(clock=ticker):
        result = set_status(name, to, root=examples)
    assert not result.ok
    assert store_bytes(examples) == before


def test_an_unchanged_status_appends_nothing(examples, ticker):
    adopted(examples, ticker)
    name = page_at(examples, "stub")
    before = store_bytes(examples)
    result = set_status(name, "stub", root=examples)
    assert result.ok and result.unchanged and not result.changed
    assert store_bytes(examples) == before


def test_a_vault_with_no_store_is_untouched(examples):
    before = tree(examples)
    assert set_status(page_at(examples, "stub"), "draft", root=examples).ok
    assert not (examples / ".byoo").exists()
    assert set(tree(examples)) == set(before)


def test_a_first_record_of_a_page_above_the_initial_status_says_what_had_no_record(
    examples, ticker
):
    adopted(examples, ticker)
    page = examples / "concern" / "later.md"
    page.write_text('---\ntype: concern\nstatus: draft\ntitle: "Later"\n---\n', encoding="utf-8")
    (flag,) = records.reconcile(examples)
    assert (flag.kind, flag.subject) == (
        "unrecorded-status",
        "later",
    )  # a hand-made page, not adopted
    with records.use(clock=ticker):
        assert set_status("later", "stub", root=examples).ok
    newest = RecordStore(records.store_path(examples), records.declaration()).records()[-1]
    assert (newest["subject"], newest["to"]) == ("later", "stub")
    assert "from" not in newest.fields  # a first record has none
    assert newest["note"] == "the page was at draft before this change, which had no record"
    assert records.reconcile(examples) == ()


def test_a_failed_page_write_appends_nothing(examples, ticker, monkeypatch):
    """The page is written first, so a failure there leaves no record of a change that did not happen."""
    adopted(examples, ticker)
    name = page_at(examples, "stub")

    def boom(path, data):
        raise OSError("read-only file system")

    monkeypatch.setattr("scat_tools.ops.status.replace_file", boom)
    before = tree(examples)
    result = set_status(name, "draft", root=examples)
    assert not result.ok and "could not write" in str(result)
    assert tree(examples) == before
    assert records.reconcile(examples) == ()


def test_a_failed_append_is_reported_and_the_reconciliation_flags_the_page(
    examples, ticker, monkeypatch
):
    """The record is written second, so a failure there leaves a page change the reconciliation names."""
    adopted(examples, ticker)
    name = page_at(examples, "done", "concern")

    def boom(self, path, text):
        raise OSError("disk full")

    monkeypatch.setattr(RecordStore, "_write", boom)
    with records.use(clock=ticker):
        result = set_status(name, "draft", root=examples)
    monkeypatch.undo()
    assert not result.ok
    assert result.changed  # the page was written and the result says so
    (refusal,) = result.refused
    assert "disk full" in refusal.why and "could not be appended" in refusal.why
    assert "python -m scat_tools.records check" in refusal.fix and name in str(result)
    assert status_of(examples, name) == "draft"
    (flag,) = records.reconcile(examples)
    assert (flag.kind, flag.subject) == ("unrecorded-status", name)
    # the fix the finding offers is recording the status the page holds
    assert any(f.action == "record-status" and f.to == "draft" for f in flag.fix)


def test_a_hand_edit_before_the_change_is_reported_and_stays_flagged(examples, ticker):
    """The page said draft by hand while the record said done: the append is refused, never silently."""
    adopted(examples, ticker)
    name = page_at(examples, "done", "concern")
    page = next(examples.rglob(f"{name}.md"))
    page.write_text(page.read_text().replace("status: done", "status: draft"), encoding="utf-8")
    with records.use(clock=ticker):
        result = set_status(name, "stub", root=examples)
    assert not result.ok and result.changed
    (refusal,) = result.refused
    assert "draft" in refusal.why  # the `from` that is no head's `to`
    (flag,) = records.reconcile(examples)
    assert (flag.kind, flag.subject) == ("unrecorded-status", name)


def test_a_store_that_was_altered_stops_the_record_and_is_reported(examples, ticker):
    adopted(examples, ticker)
    some = min(records.store_path(examples).glob("*.ttl"))
    some.write_text(some.read_text().replace("adopted", "tampered"), encoding="utf-8")
    name = page_at(examples, "stub")
    with records.use(clock=ticker):
        result = set_status(name, "draft", root=examples)
    assert not result.ok and result.changed and "store" in str(result).lower()


def test_the_fix_command_of_a_refused_append_makes_the_vault_clean(examples, ticker):
    """A hand edit before the change: the refusal names the exact command, and running it clears the finding."""
    adopted(examples, ticker)
    name = page_at(examples, "done", "concern")
    page = next(examples.rglob(f"{name}.md"))
    page.write_text(page.read_text().replace("status: done", "status: draft"), encoding="utf-8")
    with records.use(clock=ticker):
        result = set_status(name, "stub", root=examples)
    (refusal,) = result.refused
    assert records.reconcile(examples) != ()
    command = refusal.fix.rsplit("`", 2)[1]
    words = shlex.split(command)
    assert words[:3] == ["python", "-m", "scat_tools.records"] and words[3] == "status-change"
    assert "--from" in words and words[words.index("--from") + 1] == "done"  # the head's `to`
    assert records.main(words[3:]) == 0
    assert records.reconcile(examples) == ()
