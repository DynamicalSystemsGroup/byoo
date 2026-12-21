"""The RDF export: nodes, `skos:broader`, edges with the narrative that tells each, and uncoded pages."""

import sys
from pathlib import Path

from rdflib import Graph, Namespace
from rdflib.namespace import DCTERMS, RDF, SKOS

sys.path.insert(0, str(Path(__file__).parent / "checks"))
from helpers import base, doc

from scat_tools.rdf import export_rdf

SCAT = Namespace("https://w3id.org/scat#")
V = Namespace("urn:test:")


def test__export_rdf__writes_nodes_broader_edges_and_their_narratives(make_vault):
    files = base()
    files["stakeholder/night-staff.md"] = doc(
        "stakeholder", "Night staff", status="stub", extra='broader: "[[staff]]"'
    )
    root = make_vault(files)
    out = root / "views" / "graph.ttl"
    assert export_rdf(out, root=root, base="urn:test:") > 0
    g = Graph().parse(out, format="turtle")
    staff, night = V["stakeholder/staff"], V["stakeholder/night-staff"]
    assert (staff, RDF.type, SCAT.Stakeholder) in g and (staff, RDF.type, SKOS.Concept) in g
    assert (night, SKOS.broader, staff) in g  # an uncoded node is written, with its broader node
    assert (staff, SCAT.Heldby, V["concern/safe-handling"]) in g
    told = [
        s
        for s in g.subjects(RDF.predicate, SCAT.Heldby)
        if (s, RDF.subject, staff) in g and (s, DCTERMS.source, V["narrative/desk-day"]) in g
    ]
    assert len(told) == 1
    assert (V["narrative/desk-day"], DCTERMS.references, staff) in g
