"""Tiers: views read at a chosen granularity, and a node type read as a forest."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent / "checks"))
from helpers import base, doc

from scat_tools import tiers, views
from scat_tools.graph import load


def clustered(make_vault):
    files = base()
    files["scat.toml"] = "attribution = 'disallowed'\n"
    files["concern/handling.md"] = doc("concern", "Handling")
    for name, title in (("safe-handling", "Safe handling"), ("quick-checkout", "Quick checkout")):
        files[f"concern/{name}.md"] = doc("concern", title, extra='broader: "[[handling]]"')
    return make_vault(files)



def test__rolled__as_coded_when_no_tier_is_set(make_vault):
    root = clustered(make_vault)
    g = load(root)
    assert tiers.rolled(g, None) is g
    assert tiers.depth(g) == 2


def test__rolled__moves_edges_to_the_wider_node_and_keeps_every_telling(make_vault):
    root = clustered(make_vault)
    g = load(root)
    wide = tiers.rolled(g, 1)
    concerns = {n.name for n in wide.nodes["concern"]}
    assert "handling" in concerns and not {"safe-handling", "quick-checkout"} & concerns
    ends = {(e.from_node, e.to_node) for e in wide.edges}
    assert all("safe-handling" not in pair and "quick-checkout" not in pair for pair in ends)
    assert sum(len(e.tellings) for e in wide.edges) == sum(len(e.tellings) for e in g.edges)
    assert tiers.rolled(g, 2).edges == g.edges


def test__at__makes_a_view_read_the_wider_tier(make_vault):
    root = clustered(make_vault)
    fine = views.layered(root=root)
    with tiers.at(1):
        wide = views.layered(root=root)
    assert isinstance(fine, views.View) and isinstance(wide, views.View)
    assert "safe-handling" in str(fine.data) and "safe-handling" not in str(wide.data)
    assert "handling" in str(wide.data)
    assert tiers.current() is None
    with pytest.raises(ValueError):
        with tiers.at(0):
            pass


def test__forest__gives_each_tree_with_the_narratives_it_reaches(make_vault):
    root = clustered(make_vault)
    trees = {t["name"]: t for t in tiers.forest("concern", root=root)}
    handling = trees["handling"]
    assert {c["name"] for c in handling["children"]} == {"safe-handling", "quick-checkout"}
    assert handling["tier"] == 1 and all(c["tier"] == 2 for c in handling["children"])
    reached = set().union(*(set(c["narratives"]) for c in handling["children"]))
    assert set(handling["narratives"]) == reached and len(reached) >= 2
    assert handling["leaves"] == 2
    assert "careful-keeping" in trees
    assert tiers.forest_lines(list(trees.values()), tier=1)
    assert tiers.draw_forest("concern", root=root) is not None
