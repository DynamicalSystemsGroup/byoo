"""Renames and merges follow (R-16, WP5d-U7): after `rename` or `merge` in a vault with a store a Renaming
record is appended (a rename `carries` the history to the new name; a merge `retires` the folded name, whose
records stay as its own history), earlier records resolve, the reconciliation is clean, and the surviving page's
status is read from its own history. In a vault with no store the operations are unchanged byte for byte."""

from __future__ import annotations

import json

import pytest
from scat_tools import merge, records, rename
from scat_tools.ops import set_status

from byoo.records import RecordStatusReader, RecordStore

from .kit import ACTOR, tree
from .test_set_status import adopted, document, status_of, store_bytes

OLD, NEW = "quick-checkout", "fast-checkout"  # a done concern of the 13-page vault
FOLDED, INTO = "safe-handling-of-tools", "careful-record-keeping"  # two done concerns


def renamings(store: RecordStore):
    return [r for r in store.records() if r.kind == "Renaming"]


def test_a_rename_appends_a_renaming_that_carries_the_history(examples, ticker):
    store = adopted(examples, ticker)
    with records.use(clock=ticker):
        result = rename(OLD, NEW, root=examples)
    assert result.ok
    (r,) = renamings(store)
    assert (r["from"], r["to"], r["how"], r["by"]) == (OLD, NEW, "carries", ACTOR)
    # the earlier record of the old name resolves to the new, and the page's status is read from it
    assert RecordStatusReader(store).read_status(NEW) == "done" == status_of(examples, NEW)
    assert records.reconcile(examples) == ()


def test_a_status_change_under_the_new_name_follows_the_old_names_history(examples, ticker):
    store = adopted(examples, ticker)
    (baseline,) = [r for r in store.records() if r.get("subject") == OLD]
    with records.use(clock=ticker):
        assert rename(OLD, NEW, root=examples).ok
        assert set_status(NEW, "draft", root=examples).ok
    newest = store.records()[-1]
    assert (newest["subject"], newest["from"], newest["to"]) == (NEW, "done", "draft")
    assert tuple(newest["after"]) == (baseline.id,)
    assert records.reconcile(examples) == ()


def test_a_rename_of_a_page_with_no_record_is_recorded_too(examples, ticker):
    store = adopted(examples, ticker)
    name = next(p for p in ("funders", "borrowers") if status_of(examples, p) == "stub")
    with records.use(clock=ticker):
        assert rename(name, f"{name}-renamed", root=examples).ok
    (r,) = renamings(store)
    assert (r["from"], r["to"]) == (name, f"{name}-renamed")
    assert records.reconcile(examples) == ()


def test_a_merge_appends_a_renaming_that_retires_the_folded_name(examples, ticker):
    store = adopted(examples, ticker)
    with records.use(clock=ticker):
        assert set_status(FOLDED, "draft", root=examples).ok  # the folded page has its own history
        assert merge(FOLDED, INTO, root=examples).ok
    (r,) = renamings(store)
    assert (r["from"], r["to"], r["how"], r["by"]) == (FOLDED, INTO, "retires", ACTOR)
    reader = RecordStatusReader(store)
    # the surviving page reads its own history, not the folded page's
    assert reader.read_status(INTO) == "done" == status_of(examples, INTO)
    assert (
        reader.read_status(FOLDED) == "draft"
    )  # the retired name's records stay as its own history
    assert records.reconcile(examples) == ()  # not an orphan: a merge says what became of it


@pytest.mark.parametrize(
    "operation",
    [
        lambda root: rename(OLD, NEW, root=root),
        lambda root: rename(
            OLD, "careful-record-keeping", root=root
        ),  # a name that is taken: refused
        lambda root: rename("no-such-page", "anything", root=root),
        lambda root: merge(FOLDED, INTO, root=root),
        lambda root: merge("borrowers", "funders", root=root),
        lambda root: merge(OLD, "booking-app", root=root),  # two types: refused
    ],
    ids=["rename", "rename-taken", "rename-missing", "merge", "merge-stub", "merge-types"],
)
def test_without_a_store_the_operations_are_unchanged_and_the_result_is_the_same(
    examples_pair, ticker, operation
):
    with_store, without = examples_pair
    adopted(with_store, ticker)
    with records.use(clock=ticker):
        got = operation(with_store)
    want = operation(without)
    assert document(got) == document(want)
    assert {k: v for k, v in tree(with_store).items() if not k.startswith(".byoo/")} == tree(
        without
    )
    assert not (without / ".byoo").exists()


@pytest.mark.parametrize(
    "operation",
    [
        lambda root: rename(OLD, NEW, plan=True, root=root),
        lambda root: rename(OLD, "careful-record-keeping", root=root),
        lambda root: rename("no-such-page", "anything", root=root),
        lambda root: merge(FOLDED, INTO, plan=True, root=root),
        lambda root: merge(OLD, "booking-app", root=root),
    ],
    ids=["rename-plan", "rename-taken", "rename-missing", "merge-plan", "merge-types"],
)
def test_a_plan_or_a_refusal_appends_nothing(examples, ticker, operation):
    adopted(examples, ticker)
    before = store_bytes(examples)
    with records.use(clock=ticker):
        operation(examples)
    assert store_bytes(examples) == before


@pytest.mark.parametrize("which", ["rename", "merge"])
def test_a_failed_append_is_reported_and_the_reconciliation_flags_it(
    examples, ticker, monkeypatch, which
):
    adopted(examples, ticker)

    def boom(self, path, text):
        raise OSError("disk full")

    run = {
        "rename": lambda: rename(OLD, NEW, root=examples),
        "merge": lambda: merge(FOLDED, INTO, root=examples),
    }[which]
    gone, to, how = (OLD, NEW, "carries") if which == "rename" else (FOLDED, INTO, "retires")
    monkeypatch.setattr(RecordStore, "_write", boom)
    with records.use(clock=ticker):
        result = run()
    monkeypatch.undo()
    assert not result.ok and result.changed
    (refusal,) = result.refused
    assert "disk full" in refusal.why and "renaming" in refusal.fix
    # the pages were changed: the old name is no page, and its record is an orphan until a Renaming is made
    # (and after a rename the new name, which no record reaches yet, holds a status no record gives)
    found = {(f.kind, f.subject) for f in records.reconcile(examples)}
    want = {("orphan-record", gone)} | ({("unrecorded-status", to)} if which == "rename" else set())
    assert found == want
    # the next step the refusal names makes it clean
    command = ["renaming", "--vault", str(examples), "--from", gone, "--to", to, "--how", how]
    assert f"--from {gone} --to {to} --how {how}" in refusal.fix
    assert records.main(command) == 0
    assert records.reconcile(examples) == ()
    json.dumps(result.to_dict())  # still a document of the contract's shape
