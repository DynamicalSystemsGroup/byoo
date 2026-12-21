"""Statements: the paths a narrative tells, each written as one sentence. An edge is written once, as a hop."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "checks"))
from helpers import DESK, base, doc, narrative

import scat_tools
from scat_tools import rdf, statements, tiers
from scat_tools.graph import load

ACCOUNT = (
    "[[staff|Staff]] and [[borrowers]] disagree; [[safe-handling]] costs [[quick-checkout]]. "
    "The [[booking-app|booking app]] gives [[self-checkout]].\n"
)


def vault(make_vault, *items, extra=None, status="done"):
    files = base()
    files["scat.toml"] = "attribution = 'disallowed'\n"
    files.update(extra or {})
    section = "\n## Statements\n\n" + "\n".join(f"- {i}" for i in items) + "\n"
    files[DESK] = narrative(account=ACCOUNT + section, section="", status=status)
    return make_vault(files)


def desk(g):
    return next(n for n in g.narratives if n.name == "desk-day")


def test__a_narrative_with_no_table_tells_its_edges_in_statements(make_vault):
    root = vault(
        make_vault,
        "[[borrowers]] holds [[quick-checkout]] is addressed by [[self-checkout]] is provided by [[booking-app|the app]]\n"
        "  Said at the desk, twice.",
        "[[staff]] holds [[safe-handling]] is raised by [[self-checkout]]",
        "[[staff]] holds [[safe-handling]] pulls against [[quick-checkout]]",
        "[[borrowers]] threatens [[safe-handling]]",
    )
    g = load(root)
    n = desk(g)
    assert n.table is None and not n.statement_problems
    assert [s.types for s in n.statements] == [
        ("holds", "addressed-by", "provided-by"),
        ("holds", "raised-by"),
        ("holds", "pulls-against"),
        ("threatens",),  # an edge on its own is a statement of one hop
    ]
    # the narrative's subgraph is the union of its paths: one edge per distinct hop
    assert set(n.edges) == {e for s in n.statements for e in s.edges} and len(n.edges) == 7
    told = {(e.type, e.from_node, e.to_node): e for e in g.edges if "desk-day" in e.narratives}
    assert (
        "pulls-against",
        "quick-checkout",
        "safe-handling",
    ) in told  # within a layer: ends in name order
    assert (
        told[("holds", "borrowers", "quick-checkout")].tellings[-1].note
        == "Said at the desk, twice."
    )
    d = statements.listing(root=root)
    assert d["shapes"]["stakeholder holds concern is raised by affordance"] == 1
    assert "desk-day" not in d["outside"]
    report = scat_tools.check(root=root)
    assert not report.errors, report.errors


def test__a_line_that_is_no_statement_tells_no_edge_and_is_reported(make_vault):
    root = vault(
        make_vault,
        "[[staff]] worries about [[safe-handling]]",
        "[[staff]] holds [[booking-app]]",
        "[[staff]]",
        "[[borrowers]] holds [[quick-checkout]] is addressed by [[nowhere]]",
        "[[borrowers]] holds [[quick-checkout]]",
    )
    n = desk(load(root))
    assert [s.nodes for s in n.statements] == [("borrowers", "quick-checkout")]
    assert len(n.edges) == 1
    whats = [p.what for p in n.statement_problems]
    assert len(whats) == 4
    assert "is not an edge type" in whats[0]
    assert "joins a stakeholder to a technology" in whats[1]
    assert "at least two nodes" in whats[2]
    assert "`nowhere` is not a node page" in whats[3]
    found = [p for p in scat_tools.check(root=root).problems if p.rule == "SCAT-STATEMENT"]
    assert len(found) == 4 and {p.severity for p in found} == {"error"}
    draft = vault(make_vault, "[[staff]] worries about [[safe-handling]]", status="draft")
    assert {
        p.severity for p in scat_tools.check(root=draft).problems if p.rule == "SCAT-STATEMENT"
    } == {"warning"}


def test__a_statement_rolls_up_with_the_tiers(make_vault):
    extra = {
        "concern/handling.md": doc("concern", "Handling"),
        "concern/safe-handling.md": doc(
            "concern", "Safe handling", extra='broader: "[[handling]]"'
        ),
        "concern/quick-checkout.md": doc(
            "concern", "Quick checkout", extra='broader: "[[handling]]"'
        ),
    }
    root = vault(
        make_vault,
        "[[staff]] holds [[safe-handling]] pulls against [[quick-checkout]] is addressed by [[self-checkout]]",
        extra=extra,
    )
    with tiers.at(1):
        d = statements.listing(root=root)
    assert [s["sentence"] for s in d["statements"]] == [
        "[[staff]] holds [[handling]] is addressed by [[self-checkout]]"
    ]


def test__the_export_writes_each_statement_as_an_ordered_path(make_vault):
    root = vault(
        make_vault, "[[borrowers]] holds [[quick-checkout]] is addressed by [[self-checkout]]"
    )
    g = rdf.build(root)
    (st,) = g.subjects(rdf.RDF.type, rdf.SCAT.Statement)
    nodes = [str(x).rsplit("/", 1)[-1] for x in rdf.Collection(g, g.value(st, rdf.SCAT.pathNodes))]
    assert nodes == ["borrowers", "quick-checkout", "self-checkout"]
    types = [
        str(x).rsplit("#", 1)[-1] for x in rdf.Collection(g, g.value(st, rdf.SCAT.pathEdgeTypes))
    ]
    assert types == ["Heldby", "Addresses"]


def test__in_a_statements_only_vault_the_edges_are_the_hops_and_a_table_row_tells_none(make_vault):
    from helpers import row

    files = base()
    files["scat.toml"] = "attribution = 'disallowed'\nedges = 'statements'\n"
    files[DESK] = narrative(
        account=ACCOUNT + "\n## Statements\n\n- [[borrowers]] holds [[quick-checkout]]\n",
        rows=(row("holds", "staff", "safe-handling"),),
    )
    g = load(make_vault(files))
    n = desk(g)
    assert [(k.type, k.from_node, k.to_node) for k in n.edges] == [
        ("holds", "borrowers", "quick-checkout")
    ]
    assert any(s.narrative == "desk-day" and "statements only" in s.reason for s in g.skipped)
    every = {(e.type, e.from_node, e.to_node) for e in g.edges}
    assert every == {
        tuple(k.__dict__.values()) for m in g.narratives for st in m.statements for k in st.edges
    }


def test__a_statement_has_one_reading_and_a_narrative_may_hold_conflicting_statements(make_vault):
    root = vault(
        make_vault,
        "[[safe-handling]] reinforces [[quick-checkout]] pulls against [[safe-handling]]",
        "[[safe-handling]] reinforces [[quick-checkout]]",
        "[[quick-checkout]] pulls against [[safe-handling]]",
        "[[staff]] holds [[quick-checkout]]",
        "[[staff]] threatens [[quick-checkout]]",
    )
    n = desk(load(root))
    assert len(n.statements) == 4 and len(n.edges) == 4
    (problem,) = n.statement_problems
    assert "one reading" in problem.what


def test__record__writes_a_statement_once_and_refuses_what_is_none(make_vault):
    files = base()
    files["scat.toml"] = "attribution = 'disallowed'\nedges = 'statements'\n"
    files[DESK] = narrative(account=ACCOUNT, section="", status="draft")
    root = make_vault(files)
    made = statements.record(
        "desk-day",
        ["borrowers", "quick-checkout", "self-checkout"],
        ["holds", "addressed-by"],
        "Said at the desk.",
        root=root,
    )
    assert made["result"] == "created"
    assert (
        made["sentence"]
        == "[[borrowers]] holds [[quick-checkout]] is addressed by [[self-checkout]]"
    )
    again = statements.record(
        "desk-day",
        ["borrowers", "quick-checkout", "self-checkout"],
        ["holds", "is addressed by"],
        root=root,
    )
    assert again["result"] == "unchanged"
    assert (
        statements.record("desk-day", ["staff", "quick-checkout"], ["threatens"], root=root)[
            "result"
        ]
        == "created"
    )
    n = desk(load(root))
    assert [s.types for s in n.statements] == [("holds", "addressed-by"), ("threatens",)]
    assert n.statements[0].note == "Said at the desk."
    for nodes, verbs, why in (
        (["staff", "booking-app"], ["holds"], "joins a stakeholder to a technology"),
        (["staff", "nobody"], ["holds"], "no node page"),
        (["staff", "safe-handling"], ["likes"], "is not an edge type"),
    ):
        got = statements.record("desk-day", nodes, verbs, root=root)
        assert got["result"] == "refused" and why in got["why"], got
    assert len(desk(load(root)).statements) == 2
    assert not scat_tools.check(root=root).errors


def test__a_layer_jump_is_named_and_the_vault_suggests_the_hidden_node(make_vault):
    files = base()
    files["scat.toml"] = "attribution = 'disallowed'\nedges = 'statements'\n"
    files[DESK] = narrative(
        account=ACCOUNT
        + "\n## Statements\n\n- [[quick-checkout]] is addressed by [[self-checkout]]\n"
        "- [[self-checkout]] is provided by [[booking-app]]\n- [[safe-handling]] is raised by [[self-checkout]]\n",
        section="",
        status="draft",
    )
    root = make_vault(files)
    got = statements.record(
        "desk-day", ["quick-checkout", "booking-app"], ["is addressed by"], root=root
    )
    assert (
        got["result"] == "refused"
        and "a layer jump" in got["why"]
        and "hidden affordance" in got["why"]
    )
    assert "what the technology lets someone do" in got["why"]
    (found,) = got["bridges"].values()
    assert found["affordance"][0] == {"name": "self-checkout", "joins": "both", "paths": 2}
    far = statements.record("desk-day", ["staff", "booking-app"], ["holds"], root=root)
    assert "hidden concern and affordance" in far["why"]
    assert (
        statements.jump("stakeholder", "affordance") == ("concern",)
        and statements.jump("concern", "affordance") == ()
    )


def test__remove__takes_one_statement_and_its_note_off_the_page(make_vault):
    files = base()
    files["scat.toml"] = "attribution = 'disallowed'\nedges = 'statements'\n"
    files[DESK] = narrative(account=ACCOUNT, section="", status="draft")
    root = make_vault(files)
    statements.record("desk-day", ["staff", "safe-handling"], ["holds"], "A note.", root=root)
    statements.record("desk-day", ["borrowers", "quick-checkout"], ["holds"], root=root)
    assert statements.remove("desk-day", 1, root=root)["result"] == "removed"
    n = desk(load(root))
    assert [s.nodes for s in n.statements] == [("borrowers", "quick-checkout")]
    assert "A note." not in (Path(root) / DESK).read_text()
    assert statements.remove("desk-day", 5, root=root)["result"] == "refused"


def test__a_narrative_whose_statements_make_two_parts_is_warned_and_a_hop_within_a_layer_joins_them(
    make_vault,
):
    two = ["[[borrowers]] holds [[quick-checkout]]", "[[staff]] holds [[safe-handling]]"]
    root = vault(make_vault, *two)
    found = [p for p in scat_tools.check(root=root).problems if p.rule == "SCAT-NARRATIVE-PARTS"]
    assert len(found) == 1 and found[0].severity == "warning"
    assert (
        "2 parts" in found[0].what
        and "statement 1 (`borrowers`, `quick-checkout`)" in found[0].what
    )
    joined = vault(make_vault, *two, "[[quick-checkout]] pulls against [[safe-handling]]")
    assert not [
        p for p in scat_tools.check(root=joined).problems if p.rule == "SCAT-NARRATIVE-PARTS"
    ]
