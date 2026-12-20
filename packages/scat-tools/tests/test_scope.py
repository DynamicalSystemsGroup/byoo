"""Scopes: selectors in the ontology's terms, named scopes, and plots that take a scope.

Each selector is held equal to a SPARQL query over the exported graph plus the ontology file, so the Python the
tool runs means what the RDF says. SPARQL, rdflib and the export are used here only, not when the tool runs.
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent / "checks"))
sys.path.insert(0, str(Path(__file__).parent))
from helpers import DESK, base, doc, narrative
from test_matrices import ACCOUNT, ITEMS

from scat_tools import matrices, plots, rdf, scope, tbox

OTHER = "narrative/yard-day.md"
YARD = (
    "[[staff]] holds [[safe-handling]] is addressed by [[self-checkout]]\n  Imputed: self-checkout, from the queue.",
    '[[self-checkout]] is undermined by [[booking-app]]\n  Text: "it crashed" [checked]',
)


def vault(make_vault):
    files = base()
    files["scat.toml"] = "attribution = 'disallowed'\nedges = 'statements'\n"
    files["concern/handling.md"] = doc("concern", "Handling")
    for name, title in (("safe-handling", "Safe handling"), ("quick-checkout", "Quick checkout")):
        files[f"concern/{name}.md"] = doc("concern", title, extra='broader: "[[handling]]"')
    section = lambda items: "\n## Statements\n\n" + "\n".join(f"- {i}" for i in items) + "\n"
    files[DESK] = narrative(account=ACCOUNT + section(ITEMS), section="")
    files[OTHER] = narrative(
        "Yard day", kind="architecture", account=ACCOUNT + section(YARD), section=""
    )
    return make_vault(files)


def ids(s):
    return {(x.narrative, x.n) for x in s.statements}


PREFIX = """
PREFIX scat: <https://w3id.org/scat#>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
PREFIX dcterms: <http://purl.org/dc/terms/>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
"""


def sparql(root, where):
    """The statements a SPARQL pattern selects, as (narrative, n), over the export joined with the ontology."""
    g = rdf.build(root, base="urn:v:")
    g.parse(data=tbox.ttl_text(), format="turtle")
    q = (
        PREFIX
        + "PREFIX v: <urn:v:>\nSELECT DISTINCT ?st WHERE { ?st a scat:Statement . "
        + where
        + " }"
    )
    out = set()
    for (st,) in g.query(q):
        _, name, n = str(st).rsplit("/", 2)
        out.add((name, int(n)))
    return out


NODES = "scat:pathNodes/rdf:rest*/rdf:first"
TYPES = "scat:pathEdgeTypes/rdf:rest*/rdf:first"
CASES = [
    ({"narrative": "yard-day"}, "?st dcterms:isPartOf <urn:v:narrative/yard-day> ."),
    ({"kind": "architecture"}, '?st dcterms:isPartOf ?n . ?n scat:kind "architecture" .'),
    ({"verb": "is undermined by"}, f"?st {TYPES} scat:UnderminedBy ."),
    (
        {"verb": ["holds", "threatens"]},
        f"?st {TYPES} ?t . FILTER(?t IN (scat:Heldby, scat:Threatens))",
    ),
    ({"sense": "against"}, f"?st {TYPES} ?t . ?t a scat:ConflictEdgeType ."),
    ({"sense": "for"}, f"?st {TYPES} ?t . FILTER NOT EXISTS {{ ?t a scat:ConflictEdgeType }}"),
    (
        {"within": True},
        f"?st {TYPES} ?t . ?t a <http://www.w3.org/2002/07/owl#SymmetricProperty> .",
    ),
    ({"layer": "technology"}, f"?st {NODES} ?x . ?x a scat:Technology ."),
    ({"starts": "stakeholder"}, "?st scat:pathNodes/rdf:first ?x . ?x a scat:Stakeholder ."),
    (
        {"ends": "affordance"},
        "?st scat:pathNodes/rdf:rest* ?last . ?last rdf:rest rdf:nil ; rdf:first ?x . ?x a scat:Affordance .",
    ),
    ({"through": "safe-handling"}, f"?st {NODES} <urn:v:concern/safe-handling> ."),
    ({"under": "handling"}, f"?st {NODES} ?x . ?x skos:broader* <urn:v:concern/handling> ."),
]


@pytest.mark.parametrize(
    "selector,pattern",
    CASES,
    ids=[next(iter(c[0])) + "=" + str(next(iter(c[0].values()))) for c in CASES],
)
def test__a_selector_means_what_its_sparql_says(make_vault, selector, pattern):
    root = vault(make_vault)
    got = ids(scope.whole(root).where(**selector))
    assert got == sparql(root, pattern)
    assert got and got != ids(scope.whole(root)), (
        "the case should select some statements and not all"
    )


def test__selectors_combine_and_keep_whole_statements(make_vault):
    w = scope.whole(vault(make_vault))
    s = w.where(narrative="desk-day", sense="against")
    assert ids(s) == ids(w.where(narrative="desk-day")) & ids(w.where(sense="against"))
    assert all(len(x.nodes) == len(x.types) + 1 for x in s.statements)


def test__a_word_the_ontology_does_not_have_is_refused(make_vault):
    w = scope.whole(vault(make_vault))
    for bad in (
        {"verb": "worries about"},
        {"layer": "people"},
        {"starts": "people"},
        {"sense": "maybe"},
        {"through": "nowhere"},
        {"under": "nowhere"},
        {"narrative": "nowhere"},
        {"kind": "story"},
    ):
        with pytest.raises(ValueError):
            w.where(**bad)


def test__an_uncoded_narrative_is_known_and_gives_nothing(make_vault):
    files_root = vault(make_vault)
    (Path(files_root) / "narrative" / "blank.md").write_text(
        (Path(files_root) / OTHER)
        .read_text()
        .split("## Statements")[0]
        .replace("[[", "")
        .replace("]]", "")
    )
    w = scope.whole(files_root)
    assert "blank" in {x.narrative for x in w.g.excluded}
    assert ids(w.where(narrative=["blank", "yard-day"])) == ids(w.where(narrative="yard-day"))


def test__evidence_reads_the_note(make_vault):
    root = vault(make_vault)
    assert ids(scope.evidence("imputed", root)) == {("yard-day", 1)}
    assert ids(scope.evidence("[checked]", root)) == {("yard-day", 2)}
    assert ids(scope.evidence("told", root)) == ids(scope.whole(root)) - {("yard-day", 1)}


def test__the_blocks_of_the_whole_vault_are_the_matrices(make_vault):
    root = vault(make_vault)
    flat = lambda bs: {
        (x["rows"], x["cols"], frozenset((x["from"], x["to"])), x["for"], x["against"])
        for x in matrices.entries(bs)
    }
    for tier in (None, 1):
        assert flat(scope.whole(root).at(tier).blocks) == flat(
            matrices.blocks(root=root, tier=tier)
        )


def test__a_scope_reads_at_a_tier(make_vault):
    s = scope.whole(vault(make_vault)).at(1)
    assert "handling" in s.nodes["concern"] and "safe-handling" not in s.nodes["concern"]
    assert len(s.paths) < len(
        s.statements
    )  # a hop inside one category drops out, and a path of one node with it


def test__a_layer_can_be_read_at_a_tier_of_its_own(make_vault):
    w = scope.whole(vault(make_vault))
    s = w.at(None, concern=1)
    assert "handling" in s.nodes["concern"] and "safe-handling" not in s.nodes["concern"]
    assert (
        s.nodes["technology"] == w.nodes["technology"]
        and s.tier_text == "as coded (concerns: widest categories)"
    )
    assert w.at(1, concern=1) == w.at(1)
    assert w.at(1, concern=None).nodes["concern"] == w.nodes["concern"]
    with pytest.raises(ValueError):
        w.at(1, people=2)
    assert plots.within(s, "concern").axes and plots.layered(s).axes


def test__the_named_scopes(make_vault):
    root = vault(make_vault)
    assert scope.narrative("yard-day", root).narratives == ("yard-day",)
    assert scope.narratives(kind="architecture", root=root).narratives == ("yard-day",)
    near = scope.neighbourhood("booking-app", widen=False, root=root)
    assert all("booking-app" in x.nodes for x in near.statements)
    wide = scope.neighbourhood("booking-app", widen=True, root=root)
    assert ids(near) < ids(wide)  # the statements joined to those through a shared node come too
    assert ids(scope.branch("handling", root)) == ids(scope.whole(root).where(under="handling"))
    assert ids(scope.sense("against", root=root)) == ids(scope.whole(root).where(sense="against"))
    both = scope.sense("contested", tier=None, root=root)
    pairs = {
        frozenset((x["from"], x["to"]))
        for x in matrices.entries(scope.whole(root).blocks)
        if x["contested"]
    }
    assert pairs and ids(both) == {
        (x.narrative, x.n)
        for x in scope.whole(root).statements
        if any(frozenset((a, b)) in pairs for a, _, b in x.hops)
    }
    with pytest.raises(ValueError):
        scope.narratives(kind="story", root=root)


def test__a_tree_counts_the_scope_s_narratives(make_vault):
    root = vault(make_vault)
    (top,) = [
        t for t in scope.narrative("yard-day", root).forest("concern") if t["name"] == "handling"
    ]
    assert top["narratives"] == ["yard-day"] and [c["name"] for c in top["children"]] == [
        "safe-handling"
    ]


def test__every_plot_draws_on_every_scope(make_vault):
    root = vault(make_vault)
    found = [
        scope.whole(root),
        scope.whole(root).at(1),
        scope.narrative("yard-day", root),
        scope.neighbourhood("booking-app", root=root),
        scope.branch("handling", root).at(1),
        scope.evidence("imputed", root),
        scope.sense("against", root=root),
    ]
    for s in found:
        for fig in (
            plots.layered(s),
            plots.layered(s, at_least=2),
            plots.heatmap(s, "concern"),
            plots.balance(s, "concern"),
            plots.within(s, "concern"),
            plots.shapes(s),
            plots.tree(s, "concern"),
        ):
            assert fig.axes
        for text in (plots.size(s), plots.narrative(s), plots.listing(s), plots.reach(s)):
            assert isinstance(text, str) and text


def test__a_trace_follows_links_through_the_whole_graph_not_only_the_statements_that_name_the_node(
    make_vault,
):
    root = vault(make_vault)
    everything = scope.whole(root)
    node = everything.nodes["technology"][0]
    through = scope.neighbourhood(node, root=root)
    traced = scope.trace(node, root)
    assert all(len(s.nodes) == 2 for s in traced.statements)  # the coding taken apart into links
    assert traced.nodes["technology"] == (
        node,
    )  # links are followed layer by layer, never back down
    layers = list(scope.TBOX.layers)
    cross = lambda s: {
        frozenset((a, b))
        for x in s.statements
        for a, _, b in x.hops
        if s.type_of(a) != s.type_of(b)
    }
    # every link in a statement through the node that lies above it is in the trace
    reached = {n for ns in traced.nodes.values() for n in ns}
    assert {k for k in cross(through) if k <= reached} <= cross(traced)
    # and the trace goes on where those statements stop: a link told elsewhere, to an item the trace reached
    for a, _, b in (h for x in everything.statements for h in x.hops):
        la, lb = layers.index(everything.type_of(a)), layers.index(everything.type_of(b))
        if la != lb and (b if la < lb else a) in reached:
            assert frozenset((a, b)) in cross(traced)
    top = everything.nodes["stakeholder"][0]  # from a stakeholder the trace only goes down
    assert scope.trace(top, root).nodes["stakeholder"] == (top,)
