"""RDF export: the vault's pages and edges as one Turtle file, written only when called.

    uv run python -m scat_tools.rdf views/graph.ttl        # from the vault folder
    scat_tools.rdf.export_rdf("views/graph.ttl", root=".")

What is written: every node page as a `skos:Concept` of its node type, with its title, description, status and
`skos:broader`; every edge the narratives tell, as a plain triple and as one `rdf:Statement` per telling that names
the narrative; every narrative with its title, description, status, kind and claim type and the nodes it links. The
accounts themselves (the page bodies) are not written. Uncoded pages are written too: a node with no edge and a
narrative with no link still appear. Every statement (a path a narrative writes under `Statements`) is written as a `scat:Statement` that
is part of its narrative, with its nodes and its edge types as two ordered lists.
"""

import hashlib
import sys
from pathlib import Path

from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.collection import Collection  # noqa: F401  (readers of the path lists use rdf.Collection)
from rdflib.namespace import DCTERMS, RDF, RDFS, SKOS

from scat_tools import graph as scat_graph
from scat_tools import statements as scat_statements
from scat_tools.tbox import TBOX
from scat_tools.vault import entry_target, read_vault

SCAT = Namespace("https://w3id.org/scat#")
NARRATIVE = TBOX.table_type.slug


def _class(slug: str) -> URIRef:
    return SCAT[slug.capitalize()]


def _list(g: Graph, subject, prop, items: list, name: URIRef) -> None:
    """An rdf:List whose cells are named `<name>/<i>`, so that no blank node is written."""
    cells = [URIRef(f"{name}/{i}") for i in range(len(items))]
    g.add((subject, prop, cells[0] if cells else RDF.nil))
    for i, (cell, item) in enumerate(zip(cells, items)):
        g.add((cell, RDF.first, item))
        g.add((cell, RDF.rest, cells[i + 1] if i + 1 < len(cells) else RDF.nil))


def build(root: str | Path = ".", base: str | None = None) -> Graph:
    root = Path(root)
    vault = read_vault(root)
    base = base or f"urn:scat:{root.resolve().name}:"
    ns = Namespace(base)

    def iri(kind: str, name: str) -> URIRef:
        return ns[f"{kind}/{name}"]

    g = Graph()
    for prefix, n in (("scat", SCAT), ("skos", SKOS), ("dcterms", DCTERMS), ("v", ns)):
        g.bind(prefix, n)
    scheme = ns["scheme"]
    g.add((scheme, RDF.type, SKOS.ConceptScheme))
    g.add((scheme, DCTERMS.title, Literal(root.resolve().name)))

    kind_of = {p.name: p.type_key for p in vault.pages if p.type_key}

    def text(page, key):
        v = page.fields.get(key)
        return v.strip() if isinstance(v, str) and v.strip() else None

    for p in sorted(vault.pages, key=lambda p: p.path):
        kind = p.type_key
        if kind not in TBOX.layers and kind != NARRATIVE:
            continue
        s = iri(kind, p.name)
        g.add((s, RDF.type, _class(kind)))
        if text(p, "status"):
            g.add((s, SCAT.status, SCAT[text(p, "status")]))
        if kind in TBOX.layers:
            g.add((s, RDF.type, SKOS.Concept))
            g.add((s, SKOS.inScheme, scheme))
            if text(p, "title"):
                g.add((s, SKOS.prefLabel, Literal(text(p, "title"))))
            if text(p, "description"):
                g.add((s, SKOS.definition, Literal(text(p, "description"))))
            target = entry_target(text(p, "broader") or "")
            if target and kind_of.get(target) == kind and target != p.name:
                g.add((s, SKOS.broader, iri(kind, target)))
        else:
            if text(p, "title"):
                g.add((s, DCTERMS.title, Literal(text(p, "title"))))
            if text(p, "description"):
                g.add((s, DCTERMS.description, Literal(text(p, "description"))))
            for key, prop in (("kind", SCAT.kind), ("claim_type", SCAT.claimType)):
                if text(p, key):
                    g.add((s, prop, Literal(text(p, key))))
            for link in p.body_links:
                if kind_of.get(link.target) in TBOX.layers:
                    g.add((s, DCTERMS.references, iri(kind_of[link.target], link.target)))

    loaded = scat_graph.load(root)
    if loaded.ok:
        for e in loaded.edges:
            et = TBOX.edge_types[e.type]
            a, b = loaded.node(e.from_node), loaded.node(e.to_node)
            s, pred, o = iri(a.type, e.from_node), SCAT[et.name], iri(b.type, e.to_node)
            g.add((s, pred, o))
            ordinal: dict[str, int] = {}
            for t in e.tellings:
                # named by content (narrative, ends, type, ordinal among identical tellings), not by
                # line numbers or other rows, so the export is deterministic and the name is stable
                key = f"{t.narrative}\x1f{e.from_node}\x1f{e.type}\x1f{e.to_node}"
                ordinal[key] = ordinal.get(key, 0) + 1
                digest = hashlib.sha256(f"{key}\x1f{ordinal[key]}".encode()).hexdigest()[:20]
                st = ns[f"telling/{digest}"]
                g.add((st, RDF.type, RDF.Statement))
                g.add((st, RDF.subject, s))
                g.add((st, RDF.predicate, pred))
                g.add((st, RDF.object, o))
                g.add((st, DCTERMS.source, iri(NARRATIVE, t.narrative)))
                if t.note:
                    g.add((st, RDFS.comment, Literal(t.note)))
        count: dict[str, int] = {}
        for s_ in scat_statements.read(loaded)[0]:
            count[s_.narrative] = count.get(s_.narrative, 0) + 1
            st = ns[f"statement/{s_.narrative}/{count[s_.narrative]}"]
            g.add((st, RDF.type, SCAT.Statement))
            g.add((st, DCTERMS.isPartOf, iri(NARRATIVE, s_.narrative)))
            g.add((st, RDFS.label, Literal(s_.sentence.replace("[[", "").replace("]]", ""))))
            for prop, part, items in (
                (SCAT.pathNodes, "nodes", [iri(loaded.node(n).type, n) for n in s_.nodes]),
                (SCAT.pathEdgeTypes, "types", [SCAT[TBOX.edge_types[t].name] for t in s_.types]),
            ):
                _list(g, st, prop, items, ns[f"{st[len(ns) :]}/{part}"])
    return g


def export_rdf(out: str | Path, *, root: str | Path = ".", base: str | None = None) -> int:
    """Write the vault's graph to `out` as Turtle; returns the number of triples."""
    g = build(root, base)
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(g.serialize(format="turtle"), encoding="utf-8")
    return len(g)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: python -m scat_tools.rdf OUT.ttl   (run from the vault folder)")
    print(f"wrote {sys.argv[1]}: {export_rdf(sys.argv[1])} triples")
