"""R-7: the reconciliation findings, each on a scratch vault built in tmp_path from plain data (WP5d-U5).

(a) a page `status` that matches no record; (b) a status change whose page is not in the vault after
resolving renamings; (c) a fork. Each finding names the page or record, what was found, what is required,
and the fix options as data. A vault with no store reports nothing and says nothing.
"""

from __future__ import annotations

import itertools
import json
import random
import subprocess
import sys
import threading

import pytest

from byoo.records import (
    CARRIES,
    RETIRES,
    Finding,
    Fix,
    Record,
    RecordStore,
    check,
    reconcile_records,
    to_turtle,
)

from .vaultkit import FilePages, make_fork, set_page_status, write_vault

INITIAL = "stub"
AT = "2030-01-01T00:00:00+00:00"


def found_kinds(findings) -> list[tuple[str, str]]:
    return sorted((f.kind, f.subject) for f in findings)


# ---------------------------------------------------------------- a vault with no store


def test_a_vault_with_no_store_reports_nothing_and_says_nothing(tmp_path, capsys):
    vault = write_vault(tmp_path / "vault", {"a": "draft", "b": "anything"})
    assert check(None, FilePages(vault), initial=INITIAL) == ()
    missing = RecordStore(tmp_path / "vault" / ".byoo" / "records")
    assert check(missing, FilePages(vault), initial=INITIAL) == ()
    assert not missing.directory.exists(), "reading must not create the store"
    out = capsys.readouterr()
    assert out.out == "" and out.err == ""


# ---------------------------------------------------------------- clean vaults are not reported


def test_a_page_whose_status_equals_its_heads_to_is_not_reported(tmp_path, store):
    vault = write_vault(tmp_path / "vault", {"a": "draft", "b": "stub"})
    store.status_change("a", "draft")
    # b has no status change and its status is the declared initial status
    assert check(store, FilePages(vault), initial=INITIAL) == ()


def test_a_page_with_no_status_is_not_judged(tmp_path, store):
    """The store holds records (so it exists) and the page has none and no `status`: nothing is required of it."""
    vault = write_vault(tmp_path / "vault", {"a": None, "b": "draft", "c": None})
    store.status_change("b", "draft")
    store.status_change("c", "done")  # a page with records and no status line is not judged either
    assert store.directory.is_dir()
    assert check(store, FilePages(vault), initial=INITIAL) == ()


# ---------------------------------------------------------------- (a) a page status that matches no record


def test_a_hand_edit_of_a_page_status_is_found(tmp_path, store):
    vault = write_vault(tmp_path / "vault", {"a": "stub"})
    head = store.status_change("a", "draft")
    set_page_status(vault, "a", "done")
    (f,) = check(store, FilePages(vault), initial=INITIAL)
    assert isinstance(f, Finding)
    assert (f.kind, f.subject) == ("unrecorded-status", "a")
    assert f.records == (head.id,)
    assert "done" in f.found and "draft" in f.required
    assert f.where
    actions = {(x.action, x.to) for x in f.fix}
    assert actions == {("record-status", "done"), ("restore-page-status", "draft")}
    assert all(isinstance(x, Fix) and x.subject == "a" for x in f.fix)


def test_the_same_edit_followed_by_the_record_is_not_reported(tmp_path, store):
    vault = write_vault(tmp_path / "vault", {"a": "stub"})
    store.status_change("a", "draft")
    set_page_status(vault, "a", "done")
    (f,) = check(store, FilePages(vault), initial=INITIAL)
    chosen = next(x for x in f.fix if x.action == "record-status")
    store.status_change(chosen.subject, chosen.to)
    assert check(store, FilePages(vault), initial=INITIAL) == ()


def test_restoring_the_page_clears_the_finding(tmp_path, store):
    vault = write_vault(tmp_path / "vault", {"a": "stub"})
    store.status_change("a", "draft")
    set_page_status(vault, "a", "done")
    (f,) = check(store, FilePages(vault), initial=INITIAL)
    chosen = next(x for x in f.fix if x.action == "restore-page-status")
    set_page_status(vault, chosen.subject, chosen.to)
    assert check(store, FilePages(vault), initial=INITIAL) == ()


def test_a_status_equal_to_an_older_records_to_is_not_the_heads_and_is_reported(tmp_path, store):
    vault = write_vault(tmp_path / "vault", {"a": "draft"})
    store.status_change("a", "draft")
    head = store.status_change("a", "done")
    (f,) = check(store, FilePages(vault), initial=INITIAL)
    assert (f.kind, f.subject, f.records) == ("unrecorded-status", "a", (head.id,))
    assert "draft" in f.found and "done" in f.required
    set_page_status(vault, "a", "done")
    assert check(store, FilePages(vault), initial=INITIAL) == ()


def test_a_page_with_no_record_and_not_the_initial_status_is_found(tmp_path, store):
    vault = write_vault(tmp_path / "vault", {"a": "draft", "b": "stub"})
    store.status_change("b", "stub")
    (f,) = check(store, FilePages(vault), initial=INITIAL)
    assert (f.kind, f.subject, f.records) == ("unrecorded-status", "a", ())
    assert INITIAL in f.required
    assert {(x.action, x.to) for x in f.fix} == {
        ("record-status", "draft"),
        ("restore-page-status", INITIAL),
    }


def test_no_declared_initial_status_means_a_page_with_no_record_is_not_reported(tmp_path, store):
    vault = write_vault(tmp_path / "vault", {"a": "draft"})
    store.status_change("b", "x")  # some record, so that the store is not empty
    assert [f for f in check(store, FilePages(vault)) if f.subject == "a"] == []


def test_the_initial_status_may_depend_on_the_page(tmp_path, store):
    vault = write_vault(tmp_path / "vault", {"a": "one", "b": "two"})
    store.directory.mkdir(parents=True)  # an opted-in vault whose store holds nothing yet
    initial = {"a": "one", "b": "one"}.get
    assert found_kinds(check(store, FilePages(vault), initial=initial)) == [
        ("unrecorded-status", "b")
    ]


def test_pages_may_be_given_as_plain_data(store):
    store.status_change("a", "draft")
    assert check(store, {"a": "draft"}) == ()
    assert found_kinds(check(store, {"a": "done"})) == [("unrecorded-status", "a")]


# ---------------------------------------------------------------- (b) a status change whose page is gone


def test_a_status_change_whose_page_is_not_in_the_vault_is_found(tmp_path, store):
    vault = write_vault(tmp_path / "vault", {"a": "draft"})
    r1 = store.status_change("a", "draft")
    r2 = store.status_change("gone", "draft")
    (f,) = check(store, FilePages(vault), initial=INITIAL)
    assert (f.kind, f.subject, f.records) == ("orphan-record", "gone", (r2.id,))
    assert f.found and f.required and f.where
    assert {x.action for x in f.fix} == {"append-renaming", "restore-page"}
    assert r1.id not in f.records


def test_a_renaming_that_carries_resolves_the_old_name_to_the_new(tmp_path, store):
    vault = write_vault(tmp_path / "vault", {"new": "draft"})
    store.status_change("old", "draft")
    assert found_kinds(check(store, FilePages(vault), initial=INITIAL)) == [
        ("orphan-record", "old"),
        ("unrecorded-status", "new"),
    ], "the file was renamed and nothing recorded it: two findings"
    store.append("Renaming", from_="old", to="new", how=CARRIES)
    assert check(store, FilePages(vault), initial=INITIAL) == ()


def test_the_rename_chain_is_followed(tmp_path, store):
    vault = write_vault(tmp_path / "vault", {"c": "draft"})
    store.status_change("a", "draft")
    store.append("Renaming", from_="a", to="b", how=CARRIES)
    store.append("Renaming", from_="b", to="c", how=CARRIES)
    assert check(store, FilePages(vault), initial=INITIAL) == ()
    set_page_status(vault, "c", "done")
    (f,) = check(store, FilePages(vault), initial=INITIAL)
    assert (f.kind, f.subject) == ("unrecorded-status", "c")


def test_a_new_status_change_after_a_carrying_follows_the_old_head(tmp_path, store):
    vault = write_vault(tmp_path / "vault", {"new": "done"})
    store.status_change("old", "draft")
    store.append("Renaming", from_="old", to="new", how=CARRIES)
    store.status_change(
        "new", "done"
    )  # the store follows the old head through the renaming (WP5d-F1)
    assert check(store, FilePages(vault), initial=INITIAL) == ()


def test_a_status_change_of_a_clone_that_never_saw_the_renaming_is_a_fork_under_the_new_name(
    tmp_path, store
):
    vault = write_vault(tmp_path / "vault", {"new": "done"})
    head = store.status_change("old", "draft")
    store.append("Renaming", from_="old", to="new", how=CARRIES)
    store.status_change("new", "done")  # this clone: follows the old head through the renaming
    # the other clone knows no `new`: it wrote subject `old` with the old head in `after`, which its own
    # store accepted. This store refuses that record now (the name was carried away), so the merge is
    # put in the directory as git would bring it
    raw = Record("StatusChange", {"subject": "old", "to": "stub", "after": (head.id,), "at": AT})
    (store.directory / f"{raw.id}.ttl").write_text(to_turtle(raw), encoding="utf-8")
    assert found_kinds(check(store, FilePages(vault), initial=INITIAL)) == [("fork", "new")]


def test_a_renaming_that_retires_keeps_the_old_records_as_history(tmp_path, store):
    vault = write_vault(tmp_path / "vault", {"kept": "draft"})
    store.status_change("kept", "draft")
    store.status_change("absorbed", "done")
    assert found_kinds(check(store, FilePages(vault), initial=INITIAL)) == [
        ("orphan-record", "absorbed")
    ]
    store.append("Renaming", from_="absorbed", to="kept", how=RETIRES)
    assert check(store, FilePages(vault), initial=INITIAL) == (), (
        "retired records are history, not orphans, and the survivor reads from its own history"
    )


# ---------------------------------------------------------------- (c) a fork


def test_a_fork_is_found_naming_both_heads_even_if_the_page_agrees_with_one(
    tmp_path, store, make_store
):
    vault = write_vault(tmp_path / "vault", {"a": "done"})
    store.status_change("a", "draft")
    make_fork(make_store, store, "a", "done", "stub")
    h = [r for r in store.records() if r["subject"] == "a" and r["to"] in ("done", "stub")]
    (f,) = check(store, FilePages(vault), initial=INITIAL)
    assert (f.kind, f.subject) == ("fork", "a")
    assert set(f.records) == {r.id for r in h}
    assert f.found and f.required and f.where
    assert any(x.action == "append-status-change-after-heads" for x in f.fix)


def test_a_fork_is_cleared_by_a_status_change_that_follows_both_heads(tmp_path, store, make_store):
    vault = write_vault(tmp_path / "vault", {"a": "done"})
    store.status_change("a", "draft")
    make_fork(make_store, store, "a", "done", "stub")
    store.status_change(
        "a", "done", from_="done"
    )  # follows every head; `from` names one head's `to`
    assert check(store, FilePages(vault), initial=INITIAL) == ()


def test_a_rename_chain_reads_the_same_whatever_order_its_records_arrive_in(tmp_path, make_store):
    store = make_store(name="chain")
    vault = write_vault(tmp_path / "vault", {"d": "draft"})
    store.status_change("a", "draft")
    store.append("Renaming", from_="a", to="b", how=CARRIES, at="2026-02-01T00:00:00+00:00")
    store.append("Renaming", from_="b", to="c", how=CARRIES, at="2026-02-02T00:00:00+00:00")
    store.append("Renaming", from_="c", to="d", how=CARRIES, at="2026-02-03T00:00:00+00:00")
    records = list(store.records())
    pages = FilePages(vault).pages()
    assert reconcile_records(records, pages, initial=INITIAL) == ()
    for order in itertools.permutations(records):
        assert reconcile_records(order, pages, initial=INITIAL) == ()


def test_renamings_of_one_instant_resolve_by_id_in_every_arrival_order(tmp_path, make_store):
    store = make_store(name="instant")
    vault = write_vault(tmp_path / "vault", {"c": "draft"})
    store.status_change("a", "draft")
    same = "2026-02-01T00:00:00+00:00"
    store.append("Renaming", from_="a", to="b", how=CARRIES, at=same)
    store.append("Renaming", from_="b", to="c", how=CARRIES, at=same)
    store.append("Renaming", from_="b", to="a", how=CARRIES, at=same)
    records = list(store.records())
    pages = FilePages(vault).pages()
    expected = reconcile_records(records, pages, initial=INITIAL)
    for order in itertools.permutations(records):
        assert reconcile_records(order, pages, initial=INITIAL) == expected
    assert expected == reconcile_records(
        sorted(records, key=lambda r: r.id), pages, initial=INITIAL
    )


def test_a_chain_that_returns_to_a_name_terminates_within_a_second(tmp_path, store):
    """No pytest-timeout here: the work runs in a daemon thread and a hang fails the test instead of the run."""
    vault = write_vault(tmp_path / "vault", {"a": "draft"})
    store.status_change("a", "draft")
    for old, new in (("a", "b"), ("b", "c"), ("c", "a"), ("a", "c"), ("c", "b"), ("b", "a")):
        store.append("Renaming", from_=old, to=new, how=CARRIES)
    done: list[tuple] = []
    worker = threading.Thread(
        target=lambda: done.append(check(store, FilePages(vault), initial=INITIAL)), daemon=True
    )
    worker.start()
    worker.join(timeout=1)
    assert not worker.is_alive(), "the chain of renamings did not terminate"
    assert len(done) == 1


# ---------------------------------------------------------------- order independence and byte stability


def scenario(tmp_path, make_store):
    store = make_store(name="scenario")
    vault = write_vault(
        tmp_path / "vault", {"a": "done", "b": "draft", "c": "draft", "new": "draft"}
    )
    store.status_change("a", "draft")
    store.status_change("b", "draft")
    store.status_change("gone", "draft")
    store.status_change("old", "draft")
    store.append("Renaming", from_="old", to="new", how=CARRIES)
    make_fork(make_store, store, "b", "done", "stub")
    return store, vault


def as_data(findings) -> str:
    return json.dumps([f.as_data() for f in findings], sort_keys=True, indent=1)


def test_findings_do_not_depend_on_the_order_records_are_given(tmp_path, make_store):
    store, vault = scenario(tmp_path, make_store)
    pages = FilePages(vault).pages()
    records = list(store.records())
    expected = reconcile_records(records, pages, initial=INITIAL)
    assert len(expected) >= 4
    rng = random.Random(7)
    for _ in range(20):
        rng.shuffle(records)
        assert reconcile_records(records, pages, initial=INITIAL) == expected
    assert (
        reconcile_records(reversed(records), dict(reversed(pages.items())), initial=INITIAL)
        == expected
    )


def test_findings_are_byte_stable_as_data(tmp_path, make_store):
    store, vault = scenario(tmp_path, make_store)
    first = as_data(check(store, FilePages(vault), initial=INITIAL))
    again = as_data(check(RecordStore(store.directory), FilePages(vault), initial=INITIAL))
    records = list(store.records())
    random.Random(3).shuffle(records)
    shuffled = as_data(reconcile_records(records, FilePages(vault).pages(), initial=INITIAL))
    assert first == again == shuffled
    assert json.loads(first)[0].keys() >= {
        "kind",
        "subject",
        "records",
        "found",
        "where",
        "required",
        "fix",
    }


# ---------------------------------------------------------------- the one-load rule


class CountingStore(RecordStore):
    loads = 0

    def records(self):
        type(self).loads += 1
        return super().records()


def test_check_loads_all_records_once_per_run_with_no_index(tmp_path, make_store):
    base, vault = scenario(tmp_path, make_store)
    counting = CountingStore(base.directory)
    CountingStore.loads = 0
    check(counting, FilePages(vault), initial=INITIAL)
    assert CountingStore.loads == 1
    check(counting, FilePages(vault), initial=INITIAL)
    assert CountingStore.loads == 2, "a second run loads again: nothing is kept between runs"


# ---------------------------------------------------------------- the base only


def test_reconciliation_runs_with_the_pairing_and_the_domain_half_blocked(tmp_path):
    code = (
        "import sys\n"
        "sys.modules['scat_tools'] = None\n"
        "sys.modules['byoo.domain'] = None\n"
        "from byoo.records import RecordStore, check, port, view, reconcile as rc\n"
        f"s = RecordStore({str(tmp_path / 'x')!r}, actor=lambda: 'alice')\n"
        "s.status_change('a', 'one')\n"
        "(f,) = check(s, {'a': 'two'})\n"
        "assert f.kind == 'unrecorded-status', f\n"
        "assert not any(m.split('.')[0] == 'scat_tools' for m in sys.modules if sys.modules[m])\n"
    )
    done = subprocess.run([sys.executable, "-c", code], check=False, capture_output=True, text=True)
    assert done.returncode == 0, done.stderr


@pytest.mark.parametrize("module", ["reconcile", "port", "view"])
def test_the_modules_import_nothing_of_a_pairing(module):
    import ast
    from pathlib import Path

    path = Path(__file__).resolve().parents[2] / "src" / "byoo" / "records" / f"{module}.py"
    for node in ast.walk(ast.parse(path.read_text())):
        names = []
        if isinstance(node, ast.Import):
            names = [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            names = [node.module or ""]
        for n in names:
            assert n.split(".")[0] != "scat_tools" and not n.startswith("byoo.domain"), n
