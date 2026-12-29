"""Build crosswalk.md from crosswalk.ttl, or check that it is current (``--check``).

The graph is checked as it is read: every field concept sits in exactly one field scheme and maps to at least one
byoo concept, every mapping points into byoo's scheme, and byoo's labels are unique.

    uv run python docs/vocabulary/crosswalk/build.py            write crosswalk.md
    uv run python docs/vocabulary/crosswalk/build.py --check    fail if it is stale or the graph is malformed
"""

from __future__ import annotations

import sys
from pathlib import Path

from rdflib import Graph, Namespace
from rdflib.namespace import DCTERMS, RDF, SKOS

HERE = Path(__file__).parent
BYOO = Namespace("https://github.com/DynamicalSystemsGroup/byoo/glossary#")
MAPS = {
    SKOS.exactMatch: "same",
    SKOS.closeMatch: "close",
    SKOS.broadMatch: "byoo's is broader",
    SKOS.narrowMatch: "byoo's is narrower",
    SKOS.relatedMatch: "related, not the same",
}
FIELDS = (
    "institutional economics",
    "AI engineering",
    "control engineering",
    "safety engineering",
    "systems engineering",
    "digital identity",
    "constitutional theory",
)


def load(path: Path) -> Graph:
    g = Graph()
    g.parse(path, format="turtle")
    return g


def problems(g: Graph) -> list[str]:
    found = []
    byoo_scheme = BYOO.glossary
    byoo = set(g.subjects(SKOS.inScheme, byoo_scheme))
    labels = [str(g.value(c, SKOS.prefLabel)) for c in byoo]
    found += [
        f"byoo label used twice: {x}" for x in sorted({x for x in labels if labels.count(x) > 1})
    ]
    for c in set(g.subjects(RDF.type, SKOS.Concept)) - byoo:
        schemes = list(g.objects(c, SKOS.inScheme))
        if len(schemes) != 1:
            found.append(f"{c} is in {len(schemes)} schemes")
        targets = [t for p in MAPS for t in g.objects(c, p)]
        if not targets:
            found.append(f"{c} maps to no byoo concept")
        found += [f"{c} maps outside byoo: {t}" for t in targets if t not in byoo]
        if g.value(c, DCTERMS.source) is None:
            found.append(f"{c} cites no source")
    return found


def table(g: Graph) -> str:
    label = lambda c: str(g.value(c, SKOS.prefLabel))
    scheme_of = {
        str(g.value(s, SKOS.prefLabel)): s for s in g.subjects(RDF.type, SKOS.ConceptScheme)
    }
    rows = []
    for b in sorted(g.subjects(SKOS.inScheme, BYOO.glossary), key=label):
        cells = []
        for field in FIELDS:
            items = []
            for p, how in MAPS.items():
                for c in g.subjects(p, b):
                    if g.value(c, SKOS.inScheme) != scheme_of[field]:
                        continue
                    note = g.value(c, SKOS.scopeNote)
                    items.append(f"*{label(c)}* ({how})" + (f": {note}" if note else ""))
            cells.append("<br>".join(sorted(items)) or " ")
        if any(x.strip() for x in cells):
            rows.append(f"| **{label(b)}** | " + " | ".join(cells) + " |")
    head = (
        "# byoo's crosswalk\n\n"
        "Generated from `crosswalk.ttl` by `build.py`; edit the graph, not this file. Each row is a byoo term; "
        "each cell is the field's word for a related concept, how close it is, and where it differs. The "
        "everyday sense is in the approved glossary.\n\n"
        "| byoo | " + " | ".join(FIELDS) + " |\n|---|" + "---|" * len(FIELDS) + "\n"
    )
    return head + "\n".join(rows) + "\n"


def main(argv: list[str]) -> int:
    g = load(HERE / "crosswalk.ttl")
    if found := problems(g):
        print("\n".join(found), file=sys.stderr)
        return 1
    text, target = table(g), HERE / "crosswalk.md"
    if "--check" in argv:
        if not target.exists() or target.read_text() != text:
            print("crosswalk.md is stale: run build.py", file=sys.stderr)
            return 1
        return 0
    target.write_text(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
