"""The adapter between SCAT and the records base (`scat_tools/records.py`): where the store is, who the actor
is, the status set and the initial status read from SCAT's process instance, the page-name join and the page
port. WP5d-U7, R-12, R-14 (the base knows none of this)."""

from __future__ import annotations

import pytest
from adoptkit import ACTOR, git
from scat_tools import rdf, records
from scat_tools.process.status import STATUS_SCHEME
from scat_tools.tbox import TBOX
from scat_tools.vault import read_vault

from byoo.records import RecordStore, Refused


def test_the_store_is_in_a_dot_directory_of_the_vault_root(examples):
    assert records.store_path(examples) == examples / ".byoo" / "records"
    assert not records.has_store(examples)
    assert not (examples / ".byoo").exists()


def test_the_initial_status_and_the_status_set_are_the_process_instances():
    assert records.initial_status() == STATUS_SCHEME.initial == "stub"
    assert records.status_set() == STATUS_SCHEME.values == TBOX.statuses


def test_the_declaration_gives_the_store_the_status_set_and_requires_an_actor(examples, ticker):
    store = RecordStore(
        records.store_path(examples), records.declaration(), actor=lambda: ACTOR, clock=ticker
    )
    store.status_change("some-page", "draft")
    with pytest.raises(Refused) as why:
        store.status_change("other-page", "wip")
    assert "wip" in why.value.found
    assert all(s in why.value.required for s in ("stub", "draft", "done"))
    bare = RecordStore(records.store_path(examples), records.declaration(), clock=ticker)
    with pytest.raises(Refused) as missing:
        bare.status_change("third-page", "draft")
    assert missing.value.kind is not None and "actor" in str(missing.value.kind).lower()


def test_the_actor_comes_from_the_command_source_order(examples, monkeypatch):
    # the environment source, as `python -m byoo.records` reads it
    actor = records.actor_source(examples)()
    assert (actor.name, actor.via) == (ACTOR, "env")
    # an injected one wins over every source
    with records.use(actor="injected"):
        assert records.actor_source(examples)().name == "injected"
    # without the environment, the git configuration of the vault's folder (then the system user)
    monkeypatch.delenv("BYOO_ACTOR")
    git(examples, "init", "-q")
    git(examples, "config", "user.name", "Pat Page")
    git(examples, "config", "user.email", "pat@example.org")
    actor = records.actor_source(examples)()
    assert (actor.name, actor.via) == ("Pat Page <pat@example.org>", "git")


def test_the_page_port_gives_each_page_its_status_and_leaves_out_pages_with_none(examples):
    vault = read_vault(examples)
    got = records.VaultPages(examples).pages()
    assert got == {p.name: p.status for p in vault.pages}
    assert len(got) == 13 and set(got.values()) == {"stub", "draft", "done"}


def test_a_page_whose_frontmatter_cannot_be_read_is_a_page_with_no_status(examples):
    page = examples / "concern" / "quick-checkout.md"
    page.write_text(page.read_text().replace("status: done", "status: [unclosed"), encoding="utf-8")
    assert records.VaultPages(examples).pages()["quick-checkout"] is None


def test_the_export_node_of_a_page_is_joined_by_the_page_name(examples):
    export = rdf.build(examples)
    named = {records.node_name(s) for s in export.subjects()} - {None}
    vault = read_vault(examples)
    # every node page and every narrative has a node, under its page name
    wanted = {p.name for p in vault.pages if p.type != "contributor"}
    assert named == wanted
    assert records.node_name("urn:scat:x:concern/a-name") == "a-name"
    assert records.node_name("urn:scat:x:telling/0123abcd") is None  # a telling is no page
    assert records.node_name("urn:scat:x:scheme") is None
    assert records.node_name("https://example.org/other") is None
