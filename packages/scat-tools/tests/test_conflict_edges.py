"""The two conflict edge types: `pulls against` within any layer, and `is raised by` from a concern."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "checks"))
from helpers import DESK, base, doc, narrative, row

from scat_tools import draw, tiers, views
from scat_tools.graph import load
from scat_tools.tbox import TBOX


def told(make_vault, *rows, extra=None, account=None):
    files = base()
    files["scat.toml"] = "attribution = 'disallowed'\n"
    files.update(extra or {})
    account = account or (
        "[[staff|Staff]] and [[borrowers]] disagree; [[safe-handling]] costs [[quick-checkout]] and [[careful-keeping]]. "
        "The [[booking-app|booking app]] gives [[self-checkout]], and [[briefing]] is the other way.\n"
    )
    files[DESK] = narrative(account=account, rows=rows)
    return make_vault(files)


def test__tbox__has_the_two_conflict_edge_types_after_the_chain():
    assert list(TBOX.edge_types) == [
        "holds",
        "addressed-by",
        "provided-by",
        "threatens",
        "raised-by",
        "undermined-by",
        "reinforces",
        "pulls-against",
    ]
    pulls, raised = TBOX.edge_types["pulls-against"], TBOX.edge_types["raised-by"]
    assert pulls.within_layer and not pulls.chains and len(pulls.ends) == 4
    assert raised.ends == (("concern", "affordance"),)
    assert raised.conflict and pulls.conflict and not TBOX.edge_types["addressed-by"].conflict
    assert TBOX.layers == ("stakeholder", "concern", "affordance", "technology")
    # each of the three bipartite graphs is signed: one edge type in favour, one against, same ends
    for chain in ("holds", "addressed-by", "provided-by"):
        (anti,) = [e for e in TBOX.edge_types.values() if e.opposes == chain]
        assert anti.ends == TBOX.edge_types[chain].ends and anti.sense == "against"
        assert TBOX.edge_types[chain].sense == "for"
    assert pulls.sense == "against" and pulls.opposes == "reinforces"
    with_ = TBOX.edge_types["reinforces"]
    assert (
        with_.sense == "for"
        and with_.within_layer
        and not with_.chains
        and with_.ends == pulls.ends
    )
    assert TBOX.edge_type_between("stakeholder", "concern").slug == "holds"
    assert TBOX.edge_type_between("affordance", "technology").slug == "provided-by"
    assert TBOX.edge_type_between("concern", "affordance").slug == "addressed-by"


def test__pulls_against__joins_two_nodes_of_any_one_layer_without_direction(make_vault):
    root = told(
        make_vault,
        row("pulls against", "safe-handling", "quick-checkout", "A written loan takes time."),
        row(
            "pulls against",
            "quick-checkout",
            "safe-handling",
            "The same pair, the other way round.",
        ),
        row("pulls against", "staff", "borrowers"),
        row("pulls against", "self-checkout", "briefing"),
    )
    g = load(root)
    assert not g.skipped
    keys = {(e.type, e.from_node, e.to_node) for e in g.edges}
    assert (
        "pulls-against",
        "quick-checkout",
        "safe-handling",
    ) in keys  # one edge, ends in name order
    assert ("pulls-against", "borrowers", "staff") in keys
    assert ("pulls-against", "briefing", "self-checkout") in keys
    assert sum(e.type == "pulls-against" for e in g.edges) == 3


def test__pulls_against__refuses_two_layers_and_one_node_twice(make_vault):
    root = told(
        make_vault,
        row("pulls against", "staff", "safe-handling"),
        row("pulls against", "staff", "staff"),
    )
    g = load(root)
    assert len(g.skipped) == 2 and not [e for e in g.edges if e.type == "pulls-against"]
    assert "joins two pages of one node type" in g.skipped[0].reason


def test__raised_by__runs_from_a_concern_to_an_affordance_only(make_vault):
    root = told(
        make_vault,
        row("is raised by", "safe-handling", "self-checkout", "Nobody watches the handover."),
        row("is raised by", "safe-handling", "booking-app"),
        row("is raised by", "self-checkout", "safe-handling", "The wrong way round."),
    )
    g = load(root)
    keys = {(e.from_node, e.to_node) for e in g.edges if e.type == "raised-by"}
    assert keys == {("safe-handling", "self-checkout")}
    assert len(g.skipped) == 2 and all("a concern to an affordance" in k.reason for k in g.skipped)


def test__conflict_edges__are_listed_and_drawn_and_roll_up(make_vault):
    extra = {"concern/handling.md": doc("concern", "Handling")}
    for name, title in (("safe-handling", "Safe handling"), ("quick-checkout", "Quick checkout")):
        extra[f"concern/{name}.md"] = doc("concern", title, extra='broader: "[[handling]]"')
    root = told(
        make_vault,
        row("pulls against", "safe-handling", "quick-checkout"),
        row("pulls against", "safe-handling", "careful-keeping"),
        row("is raised by", "quick-checkout", "self-checkout"),
        extra=extra,
        account="[[safe-handling]] costs [[quick-checkout]] and [[careful-keeping]], with [[self-checkout]].\n",
    )
    assert len(views.edge_table("pulls-against", root=root).data["rows"]) == 2
    assert not isinstance(draw.layered(root=root), views.Refused)
    g = load(root)
    wide = tiers.rolled(g, 1)
    keys = {(e.type, e.from_node, e.to_node) for e in wide.edges}
    assert ("pulls-against", "careful-keeping", "handling") in keys
    assert ("raised-by", "handling", "self-checkout") in keys
    assert not [k for k in keys if k[0] == "pulls-against" and k[1] == k[2]]
    assert tiers.within(g, 1) == {("pulls-against", "handling"): ("desk-day",)}


def test__threatens_and_is_undermined_by__sit_beside_the_edge_they_oppose(make_vault):
    root = told(
        make_vault,
        row("holds", "staff", "safe-handling"),
        row("threatens", "borrowers", "safe-handling", "Borrowers in a hurry skip the briefing."),
        row("is provided by", "self-checkout", "booking-app"),
        row("is undermined by", "briefing", "booking-app", "Nobody is at the desk to brief."),
        row("is undermined by", "self-checkout", "booking-app", "It also breaks."),
        row("threatens", "staff", "booking-app"),
    )
    g = load(root)
    keys = {(e.type, e.from_node, e.to_node) for e in g.edges}
    assert ("threatens", "borrowers", "safe-handling") in keys
    assert ("undermined-by", "briefing", "booking-app") in keys
    # one pair may be told in both senses: two edges
    assert {
        ("provided-by", "self-checkout", "booking-app"),
        ("undermined-by", "self-checkout", "booking-app"),
    } <= keys
    assert (
        len(g.skipped) == 1
    )  # a stakeholder does not threaten a technology: no edge skips a layer


def test__reinforces__mirrors_pulls_against_within_a_layer(make_vault):
    root = told(
        make_vault,
        row(
            "reinforces",
            "safe-handling",
            "careful-keeping",
            "Kit that is kept well is handled well.",
        ),
        row("reinforces", "careful-keeping", "safe-handling"),
        row("pulls against", "safe-handling", "careful-keeping", "Told both ways: two edges."),
        row("reinforces", "staff", "safe-handling"),
    )
    g = load(root)
    keys = {(e.type, e.from_node, e.to_node) for e in g.edges}
    assert (
        "reinforces",
        "careful-keeping",
        "safe-handling",
    ) in keys  # no direction: ends in name order
    assert sum(e.type == "reinforces" for e in g.edges) == 1
    assert ("pulls-against", "careful-keeping", "safe-handling") in keys
    assert len(g.skipped) == 1  # two layers: refused
    assert not g.candidates or all(
        c.type != "reinforces" for c in g.candidates
    )  # never suggested from links alone
