"""`init` on a real vault (R-8, WP5d-U7): the store is made, each page not at the initial status gets one
baseline status change, no page is rewritten, a second run adds nothing, and the reconciliation is clean."""

from __future__ import annotations

import json
import shutil

from adoptkit import ACTOR, SAMPLES, START, git, tree, vault_state
from scat_tools import rdf, records
from scat_tools.checks import check_vault
from scat_tools.vault import read_vault

from byoo.records import JoinedGraph, RecordStore


def store_of(root) -> RecordStore:
    return RecordStore(records.store_path(root), records.declaration())


def problems(root) -> list:
    return [p.to_dict() for p in check_vault(read_vault(root)).problems]


def expected_baselines(root) -> dict[str, str]:
    return {
        p.name: p.status
        for p in read_vault(root).pages
        if isinstance(p.status, str) and p.status != records.initial_status()
    }


def test_each_page_not_at_the_initial_status_gets_one_baseline_record(sample, ticker):
    for root in sample.roots:
        done = records.adopt(root, actor=ACTOR, clock=ticker)
        found = store_of(root).records()
        want = expected_baselines(root)
        assert want, "the sample has pages above the initial status"
        assert {r.kind for r in found} == {"StatusChange"}
        assert {str(r["subject"]): str(r["to"]) for r in found} == want
        assert len(found) == len(want) and done.recorded == tuple(sorted(want))
        for r in found:
            assert "from" not in r.fields and not r.get("after")
            assert r["reason"] == "adopted" and r["by"] == ACTOR
            assert r["at"] >= START


def test_adoption_gives_actor_and_time_to_each_baseline(sample, ticker):
    root = sample.roots[0]
    records.adopt(root, actor="somebody", clock=ticker)
    found = store_of(root).records()
    assert {r["by"] for r in found} == {"somebody"}
    assert len({r["at"] for r in found}) == len(found)  # the ticking clock gave each its own second


def test_adoption_rewrites_no_page(sample, ticker):
    before = {root: vault_state(read_vault(root)) for root in sample.roots}
    for root in sample.roots:
        records.adopt(root, actor=ACTOR, clock=ticker)
    assert git(sample.base, "diff", "--stat") == ""
    assert git(sample.base, "diff", "--stat", "--cached") == ""
    # the only change the repository sees is the new store folder(s), untracked
    status = git(sample.base, "status", "--porcelain").splitlines()
    assert status and all(line.startswith("?? ") and ".byoo/" in line for line in status)
    assert len(status) == len(sample.roots)
    for root in sample.roots:
        assert vault_state(read_vault(root)) == before[root]


def test_adoption_changes_no_byte_outside_the_store(sample, ticker):
    before = {root: tree(root) for root in sample.roots}
    for root in sample.roots:
        records.adopt(root, actor=ACTOR, clock=ticker)
        now = tree(root)
        assert {k: v for k, v in now.items() if not k.startswith(".byoo/")} == before[root]
        assert any(k.startswith(".byoo/records/") for k in now)


def test_a_second_run_adds_nothing(sample, ticker):
    for root in sample.roots:
        records.adopt(root, actor=ACTOR, clock=ticker)
    first = {root: tree(root) for root in sample.roots}
    for root in sample.roots:
        again = records.adopt(root, actor="another", clock=ticker)
        assert again.recorded == () and not again.created
        assert tree(root) == first[root]


def test_the_vault_check_and_the_reconciliation_are_clean_afterwards(sample, ticker):
    for root in sample.roots:
        was = problems(root)
        assert records.reconcile(root) == ()  # no store yet: silent
        records.adopt(root, actor=ACTOR, clock=ticker)
        assert records.reconcile(root) == ()
        assert problems(root) == was
        json.dumps(was)  # the problems are plain data, as the check reports them


def test_adoption_makes_the_store_even_when_no_page_needs_a_baseline(tmp_path, ticker):
    root = tmp_path / "v"
    (root / "concern").mkdir(parents=True)
    (root / "scat.toml").write_text("attribution = 'disallowed'\n", encoding="utf-8")
    (root / "concern" / "a.md").write_text(
        '---\ntype: concern\nstatus: stub\ntitle: "A"\n---\n', encoding="utf-8"
    )
    done = records.adopt(root, actor=ACTOR, clock=ticker)
    assert done.created and done.recorded == ()
    assert records.has_store(root) and store_of(root).records() == ()
    assert (records.store_path(root) / ".byoo-store").is_file()  # the empty-store marker
    assert not records.adopt(root, actor=ACTOR, clock=ticker).created


def test_a_page_with_a_status_outside_the_set_is_listed_and_still_flagged(examples, ticker):
    page = examples / "concern" / "quick-checkout.md"
    page.write_text(page.read_text().replace("status: done", "status: wip"), encoding="utf-8")
    done = records.adopt(examples, actor=ACTOR, clock=ticker)
    assert [name for name, _ in done.skipped] == ["quick-checkout"]
    assert "wip" in done.skipped[0][1]
    (finding,) = records.reconcile(examples)
    assert (finding.kind, finding.subject) == ("unrecorded-status", "quick-checkout")


def test_a_baseline_follows_the_page_status_it_is_adopted_at(examples, ticker):
    records.adopt(examples, actor=ACTOR, clock=ticker)
    store = store_of(examples)
    heads = {str(r["subject"]): str(r["to"]) for r in store.records()}
    status = {p.name: p.status for p in read_vault(examples).pages}
    assert all(status[n] == to for n, to in heads.items())
    # a page at the initial status has no record: the initial status is implied
    assert [n for n, s in status.items() if s == "stub" and n in heads] == []


def test_contributor_pages_are_adopted_like_any_page_but_the_export_has_no_node_for_them(
    tmp_path, ticker
):
    source, _, _ = SAMPLES["node-pages"]
    root = tmp_path / "required"
    shutil.copytree(source / "required", root)
    records.adopt(root, actor=ACTOR, clock=ticker)
    contributors = sorted(p.name for p in read_vault(root).pages if p.type == "contributor")
    assert len(contributors) == 3
    subjects = {str(r["subject"]) for r in store_of(root).records()}
    assert set(contributors) <= subjects  # a record of each, and reconciled like any page
    assert records.reconcile(root) == ()
    # the decision: the export writes no node for a contributor, so the join lists them unjoined
    joined = JoinedGraph.from_store(
        store_of(root),
        rdf.build(root),
        name_of=records.node_name,
        status_predicate=rdf.SCAT.status,
    )
    assert set(contributors) <= set(joined.unjoined())
    assert set(joined.unjoined()) == set(contributors)
