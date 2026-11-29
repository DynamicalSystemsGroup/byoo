"""WP44-G7, R8, R10: the optional link page, made by one operation, never required."""

import pytest
from mergeutil import copy_of, tree

import scat_tools

NODE = "data-retention"


@pytest.fixture
def vault(tmp_path):
    return copy_of("disallowed", tmp_path)


def narrative_of(vault, node=NODE):
    g = scat_tools.load(vault)
    return next(n.name for n in g.narratives if node in n.nodes)


def test_it_writes_an_empty_page_with_the_two_links(vault):
    nar = narrative_of(vault)
    r = scat_tools.link_page(nar, NODE, root=vault)
    assert r.ok and len(r.created) == 1 and r.created[0].startswith("link/")
    text = (vault / r.created[0]).read_text(encoding="utf-8")
    assert text == f'---\ntype: link\nnarrative: "[[{nar}]]"\nnode: "[[{NODE}]]"\n---\n'
    assert not scat_tools.check(root=vault).errors


def test_it_writes_nothing_else(vault):
    before = tree(vault)
    r = scat_tools.link_page(narrative_of(vault), NODE, root=vault)
    assert set(tree(vault)) - set(before) == set(r.created) and not r.changed


def test_a_second_call_writes_nothing(vault):
    nar = narrative_of(vault)
    scat_tools.link_page(nar, NODE, root=vault)
    before = tree(vault)
    r = scat_tools.link_page(nar, NODE, root=vault)
    assert r.ok and r.unchanged and tree(vault) == before


def test_a_node_no_row_of_the_narrative_ends_at_is_refused(vault):
    nar = narrative_of(vault)
    g = scat_tools.load(vault)
    other = next(
        n.name
        for ns in g.nodes.values()
        for n in ns
        if n.name not in next(x for x in g.narratives if x.name == nar).nodes
    )
    before = tree(vault)
    r = scat_tools.link_page(nar, other, root=vault)
    assert not r.ok and "not an end of a row" in str(r)
    assert tree(vault) == before


@pytest.mark.parametrize("args", [("nobody", NODE), (NODE, NODE), (3, NODE)])
def test_pages_that_are_not_a_narrative_and_a_node_are_refused(vault, args):
    before = tree(vault)
    assert not scat_tools.link_page(*args, root=vault).ok
    assert tree(vault) == before


def test_no_rule_fires_for_the_absence_of_a_link_page(vault):
    report = scat_tools.check(root=vault)
    assert all(p.rule != "SCAT-LINKPAGE" for p in report.problems)


def test_a_link_page_does_not_change_the_graph_or_a_view(vault):
    g0 = scat_tools.load(vault)
    scat_tools.link_page(narrative_of(vault), NODE, root=vault)
    g1 = scat_tools.load(vault)
    assert [(e.type, e.from_node, e.to_node, e.narratives) for e in g1.edges] == [
        (e.type, e.from_node, e.to_node, e.narratives) for e in g0.edges
    ]
    assert str(scat_tools.layered(root=vault)) != ""


def test_status_leaves_a_link_page_out_because_it_carries_no_status(vault):
    before = scat_tools.status(root=vault).to_dict()
    r = scat_tools.link_page(narrative_of(vault), NODE, root=vault)
    after = scat_tools.status(root=vault).to_dict()
    assert after == before
    assert all(row["path"] != r.created[0] for row in after["rows"])
