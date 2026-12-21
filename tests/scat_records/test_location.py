"""The store's place, and that the vault reader ignores it (R-12, WP5d-U7)."""

from __future__ import annotations

import shutil

from adoptkit import ACTOR, SAMPLES, tree, vault_state
from rdflib import Graph
from scat_tools import records
from scat_tools.checks import check_vault
from scat_tools.vault import read_vault

from byoo.records import RecordStore


def test_read_vault_gives_the_same_vault_with_and_without_the_store(sample, ticker, tmp_path):
    untouched = tmp_path / "untouched"
    shutil.copytree(sample.base, untouched, ignore=shutil.ignore_patterns(".git"))
    for root in sample.roots:
        was = vault_state(read_vault(root))
        records.adopt(root, actor=ACTOR, clock=ticker)
        assert records.has_store(root) and any(records.store_path(root).glob("*.ttl"))
        now = read_vault(root)
        assert vault_state(now) == was
        # the store is no page and no other file of the vault either
        assert not any(".byoo" in p for p in now.non_pages)
        twin = untouched / root.relative_to(sample.base)
        assert [p.path for p in read_vault(twin).pages] == [p.path for p in now.pages]
        # the vault's own check says the same thing with the store as without it
        was_problems = [p.to_dict() for p in check_vault(read_vault(twin)).problems]
        assert [p.to_dict() for p in check_vault(now).problems] == was_problems


def test_each_sub_vault_of_node_pages_gets_a_store_of_its_own(tmp_path, ticker):
    source, subs, _ = SAMPLES["node-pages"]
    base = tmp_path / "node-pages"
    shutil.copytree(source, base)
    roots = [base / s for s in subs]
    assert all((root / "scat.toml").is_file() for root in roots)
    for root in roots:
        records.adopt(root, actor=ACTOR, clock=ticker)
    stores = sorted(p.relative_to(base).as_posix() for p in base.rglob("records") if p.is_dir())
    assert stores == [f"{s}/.byoo/records" for s in subs]  # three, none at the top
    assert not (base / ".byoo").exists()
    # names that occur in all three are recorded in each store on its own: the join is per vault
    held = [
        {
            r["subject"]
            for r in RecordStore(records.store_path(root), records.declaration()).records()
        }
        for root in roots
    ]
    assert all(held)
    assert sum(len(h) for h in held) > len(set().union(*held))  # a name held by more than one store


def test_every_record_file_is_turtle_that_rdflib_parses_and_a_person_can_read(sample, ticker):
    for root in sample.roots:
        records.adopt(root, actor=ACTOR, clock=ticker)
        files = sorted(records.store_path(root).glob("*.ttl"))
        assert files
        for path in files:
            graph = Graph()
            graph.parse(path, format="turtle")
            assert len(graph) > 0
            assert path.read_text(encoding="utf-8").startswith(("@prefix", "#", "PREFIX"))
        # the whole store is a plain folder of files: nothing else is in it but the marker
        names = {p.name for p in records.store_path(root).iterdir()}
        assert names - {p.name for p in files} == {".byoo-store"}


def test_the_store_lives_inside_the_vault_and_nowhere_else(examples, ticker):
    before = set(tree(examples))
    records.adopt(examples, actor=ACTOR, clock=ticker)
    new = set(tree(examples)) - before
    assert new and all(p.startswith(".byoo/records/") for p in new)
