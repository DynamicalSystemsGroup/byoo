"""WP5e-U6b (scope D-5, R-9): each loader fact L1 to L13 is stated, by both loaders, as the document says.

`docs/rule-form/loader-facts.md` is the contract between a loader and the shapes. For each fact of it there is a
probe vault (`data/loader_fact_probes.json.gz`, written by `data/loader_fact_probes.py`; more than one where the
alternatives of a fact cannot be in one vault), and for each probe this file runs BOTH loaders: the stand-in
(`scat_stand_in.records_with_facts`, which asks SCAT's check context for part of what it states) and the real
adapter (`scat_vault_adapter.load`, which reaches the vault through SCAT's loading layer only). It asserts, for
every probe:

    stated    every property and class the document names for the fact is in the graph of the probes of the
              fact (the names are read from the document's table, so the document and the tests cannot drift);
    equal     the two loaders' graphs are the same triple for triple, and the fact's own triples are the same;
    as said   the fact, read back from each graph (`SUMMARY`), is what the document says it is for that vault
              (`EXPECTED`, written by hand from the document, not from a graph).

The document and the probes cannot drift: every fact the document lists has a probe, every probe is of a fact
the document lists, and the recorded file is the one the generator writes now. A loader that drops a fact or
states a wrong value is caught for each fact (`-k seeded`: a dropped fact and a wrong value, in each loader).

Fast: the whole file runs in a few seconds, with no test near 20 s.
"""

import gzip
import importlib.util
import json
import re
import urllib.parse
from pathlib import Path

import pytest
import scat_stand_in
import scat_vault_adapter
from rdflib import RDF, Graph, Literal, URIRef
from rdflib.namespace import SKOS
from scat_tools.vault import read_vault

ROOT = Path(__file__).resolve().parents[2]
DOC = ROOT / "docs" / "rule-form" / "loader-facts.md"
GENERATOR = ROOT / "tests" / "domain" / "data" / "loader_fact_probes.py"
RECORDED = ROOT / "tests" / "domain" / "data" / "loader_fact_probes.json.gz"
REC = scat_stand_in.REC


# ---------------------------------------------------------------------------------------------------------
# The document: the facts, and the names each states
# ---------------------------------------------------------------------------------------------------------


def document_facts() -> dict[str, list[str]]:
    """Fact id -> the `rec:` and `skos:` names its row of the document's table lists (as written)."""
    facts = {}
    for line in DOC.read_text().splitlines():
        m = re.match(r"\| (L\d+) \|", line)
        if m:
            cells = [c.strip() for c in line.strip().strip("|").split(" | ")]
            facts[m.group(1)] = re.findall(r"`((?:rec|skos):[^`\s]+)`", cells[2])
    return facts


FACTS = document_facts()


def local(term) -> str:
    return str(term).rsplit("#", 1)[-1]


def terms_stated(g: Graph) -> set[str]:
    """The names a graph states: the properties, the classes of typed nodes and the datatypes of literals."""
    names = {("skos:" if p == SKOS.broader else "rec:") + local(p) for p in g.predicates()}
    names |= {"rec:" + local(o) for o in g.objects(None, RDF.type)}
    names |= {
        "rec:" + local(o.datatype) for o in g.objects() if isinstance(o, Literal) and o.datatype
    }
    return names


def is_stated(name: str, stated: set[str]) -> bool:
    """A name of the document is stated when the graph has it; `rec:cap_<layer>` by its prefix; `rec:<key>` (any
    front matter key) by any property."""
    if "<" in name:
        prefix = name.split("<")[0]
        return any(s.startswith(prefix) and s != prefix for s in stated) or prefix == "rec:"
    return name in stated


# ---------------------------------------------------------------------------------------------------------
# The probes, run by both loaders
# ---------------------------------------------------------------------------------------------------------


def probes() -> dict[str, dict]:
    with gzip.open(RECORDED, "rt", encoding="utf-8") as f:
        return json.load(f)


PROBES = probes()


@pytest.fixture(scope="module")
def graphs(tmp_path_factory) -> dict[str, tuple[Graph, Graph]]:
    """probe id -> (the stand-in's graph, the adapter's graph), over the same vault written once."""
    out = {}
    for pid, probe in PROBES.items():
        root = tmp_path_factory.mktemp(pid)
        for rel, text in probe["files"].items():
            path = root / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        out[pid] = (
            scat_stand_in.records_with_facts(read_vault(root)),
            scat_vault_adapter.load(root),
        )
    return out


def page_name(iri) -> str:
    """The vault path a page node names (`urn:scat:page:<quoted path>`), or what another node is."""
    m = re.fullmatch(r"urn:scat:(?:g\d+:)?(\w+):(.*)", str(iri))
    kind, tail = (m.group(1), urllib.parse.unquote(m.group(2))) if m else ("", str(iri))
    return tail if kind == "page" else f"{kind}:{tail}" if kind else tail


def value(o) -> tuple:
    """A literal as (datatype, text); a node as its name."""
    if isinstance(o, Literal):
        return (local(o.datatype) if o.datatype else None, str(o))
    return (page_name(o),)


def the_vault(g: Graph):
    (v,) = g.subjects(RDF.type, REC.Vault)
    return v


def narrative_of(g: Graph, path: str = "narrative/n1.md"):
    (n,) = [s for s in g.subjects(REC.path, Literal(path))]
    return n


# --- what each fact reads back to (the facts as the document states them) ---------------------------------


def l1(g):
    v = the_vault(g)
    return {
        "attribution": str(g.value(v, REC.attribution)) if g.value(v, REC.attribution) else None,
        "caps": {
            local(p)[4:]: int(o) for p, o in g.predicate_objects(v) if local(p).startswith("cap_")
        },
        "problem": str(g.value(v, REC.attributionProblem))
        if g.value(v, REC.attributionProblem)
        else None,
        "every page names the vault": all(
            g.value(p, REC.vault) == v for p in g.subjects(RDF.type, REC.Page)
        ),
    }


def l2(g):
    def keys(path, names):
        (n,) = g.subjects(REC.path, Literal(path))
        return {k: sorted(value(o) for o in g.objects(n, REC[k])) for k in names}

    return {
        "concern/c1.md": keys(
            "concern/c1.md", ["title", "nothing", "blank", "tags", "count", "mapping", "empty_list"]
        ),
        "narrative/n1.md": keys("narrative/n1.md", ["attributed_to"]),
    }


def names(g, node, prop):
    return sorted(page_name(o) for o in g.objects(node, prop))


def l3(g):
    n = narrative_of(g)
    rows = {}
    for r in g.objects(n, REC.tableRow):
        rows[int(g.value(r, REC.n))] = {
            "line": int(g.value(r, REC.line)),
            "column": int(g.value(r, REC.column)),
            "well formed": (r, RDF.type, REC.WellFormedRow) in g,
            "cells": {
                str(g.value(c, REC.holds)): str(g.value(c, REC.cellText))
                for c in g.subjects(REC.inRow, r)
            },
        }
    return {
        "rows": dict(sorted(rows.items())),
        "tellsNode": names(g, n, REC.tellsNode),
        "tells": names(g, n, REC.tells),
        "statementName": sorted(str(o) for o in g.objects(n, REC.statementName)),
    }


def l4(g):
    return {
        path: (narrative_of(g, path), REC.tableMalformed, Literal(True)) in g
        for path in ("narrative/n1.md", "narrative/n2.md")
    }


def reached(g, o) -> str:
    if (o, RDF.type, REC.AmbiguousName) in g:
        return "ambiguous"
    return page_name(o)


def l5(g):
    (c1,) = g.subjects(REC.path, Literal("concern/c1.md"))
    n = narrative_of(g)
    links = {}
    for ln in g.objects(c1, REC.bodyLink):
        links[str(g.value(ln, REC.linkName))] = (
            int(g.value(ln, REC.line)),
            reached(g, g.value(ln, REC.reaches)),
        )
    nlinks = {
        str(g.value(ln, REC.linkName)): reached(g, g.value(ln, REC.reaches))
        for ln in g.objects(n, REC.bodyLink)
    }
    return {
        "pages": sorted(page_name(p) for p in g.subjects(RDF.type, REC.Page)),
        "named": {page_name(p): str(g.value(p, REC.name)) for p in g.subjects(RDF.type, REC.Page)},
        "body links of c1": links,
        "body links of the narrative": dict(sorted(nlinks.items())),
        "account links of the narrative": len(list(g.objects(n, REC.accountLink))),
        "row ends of the narrative": sorted(
            str(g.value(ln, REC.linkName))
            for ln in g.objects(n, REC.bodyLink)
            if (ln, REC.rowEnd, Literal(True)) in g
        ),
    }


def l6(g):
    return {
        "skos:broader": sorted(
            (page_name(s), page_name(o)) for s, o in g.subject_objects(SKOS.broader)
        ),
        "rec:broader": sorted(
            (page_name(s), page_name(o) if isinstance(o, URIRef) else str(o))
            for s, o in g.subject_objects(REC.broader)
        ),
    }


def l7(g):
    return {
        page_name(p): (
            str(g.value(p, REC.frontmatterError)),
            _int(g.value(p, REC.frontmatterErrorLine)),
        )
        for p in g.subjects(REC.frontmatterError, None)
    }


def _int(o):
    return None if o is None else int(o)


def l8(g):
    return sorted(str(o) for o in g.objects(the_vault(g), REC.hasEntry))


def l9(g):
    v = the_vault(g)
    entries = {
        str(g.value(e, REC.layer)): value(g.value(e, REC.value)) for e in g.objects(v, REC.capEntry)
    }
    return {
        "parse": str(g.value(v, REC.configParse)) if g.value(v, REC.configParse) else None,
        "keys": sorted(str(o) for o in g.objects(v, REC.configKey)),
        "capsKind": str(g.value(v, REC.capsKind)) if g.value(v, REC.capsKind) else None,
        "capEntry": dict(sorted(entries.items())),
    }


def l10(g):
    n = narrative_of(g)
    return {
        "header at": (
            _int(g.value(n, REC.tableHeaderLine)),
            _int(g.value(n, REC.tableHeaderColumn)),
        ),
        "header cells": sorted(
            (int(g.value(c, REC.at)), str(g.value(c, REC.cellText)))
            for c in g.objects(n, REC.headerCell)
        ),
        "separator cells": sorted(
            (int(g.value(c, REC.at)), str(g.value(c, REC.cellText)))
            for c in g.objects(n, REC.separatorCell)
        ),
        "rows": sorted(
            (int(g.value(r, REC.n)), _int(g.value(r, REC.cellCount)), str(g.value(r, REC.closed)))
            for r in g.objects(n, REC.tableRow)
        ),
    }


def l11(g):
    n = narrative_of(g)
    items = {}
    for it in g.subjects(RDF.type, REC.StatementItem):
        if g.value(it, REC.inPage) != n:
            continue
        links = sorted(
            (
                int(g.value(ln, REC.pos)),
                str(g.value(ln, REC.linkName)) if g.value(ln, REC.linkName) else None,
                reached(g, g.value(ln, REC.reaches)) if g.value(ln, REC.reaches) else None,
            )
            for ln in g.subjects(REC.linkOf, it)
        )
        pos = {ln: int(g.value(ln, REC.pos)) for ln in g.subjects(REC.linkOf, it)}
        hops = sorted(
            (pos[g.value(h, REC.fromLink)], pos[g.value(h, REC.toLink)], str(g.value(h, REC.word)))
            for h in g.subjects(REC.hopOf, it)
        )
        items[int(g.value(it, REC.line))] = {
            "linkCount": int(g.value(it, REC.linkCount)),
            "lead": str(g.value(it, REC.leadText))
            if g.value(it, REC.leadText) is not None
            else None,
            "trail": str(g.value(it, REC.trailText))
            if g.value(it, REC.trailText) is not None
            else None,
            "links": links,
            "hops": hops,
        }
    return dict(sorted(items.items()))


def occurrence(g, occ) -> tuple[str, str]:
    """(the narrative it is in, the page it is of) of an occurrence node, and the node's own name is checked by
    `l12` against `urn:occ:<ns><narrative>:<page>`."""
    return (page_name(g.value(occ, REC.occurrenceIn)), page_name(g.value(occ, REC.occurrenceOf)))


def l12(g):
    statements = {}
    for s in g.subjects(RDF.type, REC.Statement):
        hops = sorted(
            (
                str(g.value(h, REC.hopFrom)),
                str(g.value(h, REC.hopTo)),
            )
            for h in g.subjects(REC.inStatement, s)
        )
        statements[(page_name(g.value(s, REC.inNarrative)), int(g.value(s, REC.line)))] = {
            "n": int(g.value(s, REC.n)),
            "hops": hops,
        }
    occurrences = {str(o): occurrence(g, o) for o in g.subjects(RDF.type, REC.Occurrence)}
    return {
        "statements": dict(sorted(statements.items())),
        "occurrences": dict(sorted(occurrences.items())),
    }


def l13(g):
    return sorted(str(o) for o in g.objects(the_vault(g), REC.oldShapeRemnant))


SUMMARY = {
    "L1": l1,
    "L2": l2,
    "L3": l3,
    "L4": l4,
    "L5": l5,
    "L6": l6,
    "L7": l7,
    "L8": l8,
    "L9": l9,
    "L10": l10,
    "L11": l11,
    "L12": l12,
    "L13": l13,
}

# --- what the document says each probe's fact is (written by hand from the document) ----------------------

C1, C2, C3 = "concern/c1.md", "concern/c2.md", "concern/c3.md"
N1, N2 = "narrative/n1.md", "narrative/n2.md"


def occ(narrative: str, page: str) -> str:
    """The occurrence node of a page as a narrative tells it: `urn:occ:<ns><narrative>:<page>` (L12), no namespace."""
    q = urllib.parse.quote
    return f"urn:occ:{q(narrative, safe='')}:{q(page, safe='')}"


EXPECTED: dict[str, object] = {
    # L1: the mode when usable, the caps that are an integer of 1 or more (the 0 is not one), the verdict
    "L1": {
        "attribution": "required",
        "caps": {"stakeholder": 2, "concern": 5},
        "problem": None,
        "every page names the vault": True,
    },
    "L1-key-missing": {
        "attribution": None,
        "caps": {"concern": 5},
        "problem": "key-missing",
        "every page names the vault": True,
    },
    "L1-bad-value": {
        "attribution": None,
        "caps": {},
        "problem": "bad-value",
        "every page names the vault": True,
    },
    # L2: text as a plain literal, a null or blank as Empty, any other value as Structured (JSON text)
    "L2": {
        C1: {
            "title": [(None, "C1")],
            "nothing": [("Empty", "")],
            "blank": [("Empty", "")],
            "tags": [("Structured", '["a", "b"]')],
            "count": [("Structured", "3")],
            "mapping": [("Structured", '{"k": "v"}')],
            "empty_list": [("Empty", "")],
        },
        N1: {"attributed_to": [("Structured", '"text-not-a-list"')]},
    },
    # L3: the well formed row is an edge record with its cells; the row of three cells is a row and no more;
    # the narrative tells the nodes its rows and statements name
    "L3": {
        "rows": {
            1: {
                "line": 17,
                "column": 1,
                "well formed": True,
                "cells": {"from": "[[c1]]", "edge-type": "reinforces", "to": "[[c2]]"},
            },
            2: {"line": 18, "column": 1, "well formed": False, "cells": {}},
        },
        "tellsNode": [C1, C2, C3],
        "tells": [C1, C2, C3],
        "statementName": ["c1", "c3"],
    },
    # L4: the narrative whose header is out of order is marked; the other is not
    "L4": {N1: True, N2: False},
    # L5: records by path; a link to a name no page has is kept (`name:`); two pages of a name make it ambiguous;
    # the row's two ends are body links that are row ends, and the other links of the narrative are its account's
    "L5": {
        "pages": ["affordance/twin.md", C1, C2, N1, "technology/twin.md"],
        "named": {
            "affordance/twin.md": "twin",
            C1: "c1",
            C2: "c2",
            N1: "n1",
            "technology/twin.md": "twin",
        },
        "body links of c1": {"c2": (8, C2), "nowhere": (8, "name:nowhere")},
        "body links of the narrative": {
            "c1": C1,
            "c2": C2,
            "missing": "name:missing",
            "twin": "ambiguous",
        },
        "account links of the narrative": 3,
        "row ends of the narrative": ["c1", "c2"],
    },
    # L6: only the `broader` that reaches one page of its own type, not itself, is a hierarchy edge
    "L6": {
        "skos:broader": [(C1, C2)],
        "rec:broader": [(C1, C2), (C3, "stakeholder/s1.md"), ("concern/c4.md", "concern/c4.md")],
    },
    # L7: the parser's reason, and the line it names when it names one
    "L7": {
        "concern/bad-yaml.md": ("expected ',' or ']', but got ':'", 4),
        "concern/no-close.md": ("the closing --- line is missing", None),
    },
    # L8: two levels down, a folder ends with `/`, hidden names left out (`.hidden/` is not here)
    "L8": [
        "concern/",
        C1,
        "concern/deep/",
        "index/",
        "index/stakeholder.base",
        "narrative/",
        "narrative/notes.txt",
        "readme.txt",
        "scat.toml",
    ],
    "L8-no-config": ["concern/", C1],
    # L9: the keys of the parsed file, the kind of `caps`, each entry with the type TOML gave it
    "L9": {
        "parse": "ok",
        "keys": ["attribution", "caps", "edges"],
        "capsKind": "table",
        "capEntry": {
            "concern": ("double", "2.5"),
            "extra": (None, "x"),
            "stakeholder": ("boolean", "true"),
            "technology": ("integer", "3"),
        },
    },
    "L9-invalid": {"parse": "invalid", "keys": [], "capsKind": None, "capEntry": {}},
    # `caps` that is not a table states its TOML kind, whatever the kind is
    "L9-caps-string": {
        "parse": "ok",
        "keys": ["attribution", "caps"],
        "capsKind": "string",
        "capEntry": {},
    },
    "L9-caps-float": {
        "parse": "ok",
        "keys": ["attribution", "caps"],
        "capsKind": "float",
        "capEntry": {},
    },
    "L9-caps-bool": {
        "parse": "ok",
        "keys": ["attribution", "caps"],
        "capsKind": "boolean",
        "capEntry": {},
    },
    "L9-caps-list": {
        "parse": "ok",
        "keys": ["attribution", "caps"],
        "capsKind": "list",
        "capEntry": {},
    },
    # a cap entry that is a list is stated as the text TOML shows it
    "L9-entry-list": {
        "parse": "ok",
        "keys": ["attribution", "caps"],
        "capsKind": "table",
        "capEntry": {"concern": (None, "[1, 2]")},
    },
    "L9-caps-not-table": {
        "parse": "ok",
        "keys": ["attribution", "caps"],
        "capsKind": "integer",
        "capEntry": {},
    },
    # L10: the header cells and the cells of the line after it, in order; the count of cells and the closing bar of
    # each row (the fourth row has no closing bar); a table whose header has a fifth cell states it and has no rows
    "L10": {
        "header at": (15, 1),
        "header cells": [(0, "From"), (1, "Type"), (2, "To"), (3, "Note")],
        "separator cells": [(0, ":--"), (1, "---"), (2, "--:"), (3, ":-:")],
        "rows": [(1, 4, "true"), (2, 3, "true"), (3, 5, "true"), (4, 4, "false")],
    },
    "L10-extra-header-cell": {
        "header at": (15, 1),
        "header cells": [(0, "from"), (1, "type"), (2, "to"), (3, "note"), (4, "more")],
        "separator cells": [(0, "---"), (1, "---"), (2, "---"), (3, "---"), (4, "---")],
        "rows": [],
    },
    # L11: each item of the section by its line: the text before the first link and after the last, the links with
    # the name and what it reaches (an alias is not part of the name), the words between two links
    "L11": {
        15: {
            "linkCount": 2,
            "lead": "",
            "trail": "",
            "links": [(0, "c1", C1), (1, "c2", C2)],
            "hops": [(0, 1, "reinforces")],
        },
        16: {
            "linkCount": 2,
            "lead": "so",
            "trail": "indeed",
            "links": [(0, "c2", C2), (1, "c3", C3)],
            "hops": [(0, 1, "supports and then reinforces")],
        },
        17: {
            "linkCount": 2,
            "lead": "",
            "trail": "",
            "links": [(0, "c1", C1), (1, "c3", C3)],
            "hops": [(0, 1, "reinforces")],
        },
        18: {"linkCount": 0, "lead": None, "trail": None, "links": [], "hops": []},
        19: {
            "linkCount": 1,
            "lead": "",
            "trail": "",
            "links": [(0, "c1", C1)],
            "hops": [],
        },
    },
    # L12: only the statements the grammar accepts (the verb of the one at line 16 is no edge type), each hop between
    # two occurrence nodes of the narrative that tells it: another narrative's c2 is another node
    "L12": {
        "statements": {
            (N1, 15): {"n": 1, "hops": [(occ(N1, C1), occ(N1, C2))]},
            (N1, 17): {"n": 2, "hops": [(occ(N1, C2), occ(N1, C3)), (occ(N1, C3), occ(N1, C1))]},
            (N2, 15): {"n": 1, "hops": [(occ(N2, C2), occ(N2, C3))]},
        },
        "occurrences": {
            occ(N1, C1): (N1, C1),
            occ(N1, C2): (N1, C2),
            occ(N1, C3): (N1, C3),
            occ(N2, C2): (N2, C2),
            occ(N2, C3): (N2, C3),
        },
    },
    # L13: one text for each kind of old-shape remnant the vault holds
    "L13-clean": [],
    "L13": ["cap-key", "folder", "index-file", "page-type"],
    "L13-folder": ["folder"],
    "L13-page-type": ["page-type"],
    "L13-index-file": ["index-file"],
    "L13-cap-key": ["cap-key"],
}


# ---------------------------------------------------------------------------------------------------------
# The check of one probe, as a function that returns what is wrong (so a test can assert it is not, and a
# seeded defect can assert it is)
# ---------------------------------------------------------------------------------------------------------


def fact_triples(g: Graph, fact: str) -> set:
    """The triples of a graph that state a fact: those whose property, class or datatype the document names for it."""
    named = {n.split(":", 1)[1] for n in FACTS[fact] if "<" not in n}
    out = set()
    for s, p, o in g:
        by_property = p != RDF.type and local(p) in named
        by_class = p == RDF.type and local(o) in named
        by_datatype = (
            isinstance(o, Literal) and o.datatype is not None and local(o.datatype) in named
        )
        if by_property or by_class or by_datatype:
            out.add((s, p, o))
    return out


def problems(pid: str, standin: Graph, adapter: Graph) -> list[str]:
    """What is wrong with the two loaders' graphs of a probe: a difference between them (named by the fact when it is
    one of the fact's triples), and a graph that does not read back to what the document says."""
    fact = PROBES[pid]["fact"]
    found = []
    for label, a, b in (
        ("only the stand-in", standin, adapter),
        ("only the adapter", adapter, standin),
    ):
        mine = fact_triples(a, fact) - fact_triples(b, fact)
        if mine:
            found.append(f"{fact}: {label} states {sorted(map(str, mine))[:3]}")
        rest = set(a) - set(b)
        if rest and not mine:
            of = [f for f in FACTS if rest & fact_triples(a, f)] or ["no fact"]
            found.append(f"{pid}: {label} states {len(rest)} triple(s) the other does not, of {of}")
    for label, g in (("stand-in", standin), ("adapter", adapter)):
        got = SUMMARY[fact](g)
        if got != EXPECTED[pid]:
            found.append(f"{fact}: the {label} states {got!r}, the document says {EXPECTED[pid]!r}")
    return found


# ---------------------------------------------------------------------------------------------------------
# The tests
# ---------------------------------------------------------------------------------------------------------


def test_the_document_lists_l1_to_l13():
    assert list(FACTS) == [f"L{i}" for i in range(1, 14)], list(FACTS)
    assert all(FACTS[f] for f in FACTS), "a fact whose row names no property or class"


def test_every_fact_of_the_document_has_a_probe_and_every_probe_is_of_a_fact():
    """The document and the tests cannot drift."""
    assert {p["fact"] for p in PROBES.values()} == set(FACTS)
    assert set(PROBES) == set(EXPECTED), "a probe without what the document says, or the reverse"
    assert set(SUMMARY) == set(FACTS)


def test_the_recorded_probes_are_the_ones_the_generator_writes_now():
    spec = importlib.util.spec_from_file_location("loader_fact_probes", GENERATOR)
    assert spec is not None and spec.loader is not None
    generator = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(generator)
    assert gzip.decompress(RECORDED.read_bytes()) == gzip.decompress(generator.encoded()), (
        "run `uv run --frozen --all-packages python tests/domain/data/loader_fact_probes.py`"
    )


@pytest.mark.parametrize("pid", sorted(PROBES))
def test_both_loaders_state_the_fact_equal_and_as_the_document_says(graphs, pid):
    standin, adapter = graphs[pid]
    assert problems(pid, standin, adapter) == []
    assert set(standin) == set(adapter), "the two graphs are not the same triple for triple"


@pytest.mark.parametrize("fact", sorted(FACTS, key=lambda f: int(f[1:])))
@pytest.mark.parametrize("loader", ["stand-in", "adapter"])
def test_every_name_the_document_gives_the_fact_is_stated_by_the_loader(graphs, fact, loader):
    """A loader states the fact when every property, class and datatype its row names is in the graphs of its probes."""
    stated = set()
    for pid, probe in PROBES.items():
        if probe["fact"] == fact:
            stated |= terms_stated(graphs[pid][0 if loader == "stand-in" else 1])
    missing = [n for n in FACTS[fact] if not is_stated(n, stated)]
    assert not missing, f"{fact}: the {loader} does not state {missing}"


# --- seeded defects: a loader that drops a fact, and one that states a wrong value, is caught for each fact ---

# the probe of a fact and the property whose triples are dropped or changed (the one the shapes depend on)
SEEDED = {
    "L1": ("L1", REC.attribution),
    "L2": ("L2", REC.tags),
    "L3": ("L3", REC.tellsNode),
    "L4": ("L4", REC.tableMalformed),
    "L5": ("L5", REC.reaches),
    "L6": ("L6", SKOS.broader),
    "L7": ("L7", REC.frontmatterErrorLine),
    "L8": ("L8", REC.hasEntry),
    "L9": ("L9", REC.capEntry),
    "L10": ("L10", REC.cellCount),
    "L11": ("L11", REC.leadText),
    "L12": ("L12", REC.hopFrom),
    "L13": ("L13", REC.oldShapeRemnant),
}


def dropped(g: Graph, predicate) -> Graph:
    out = Graph()
    for t in g:
        if t[1] != predicate:
            out.add(t)
    return out


def wrong(g: Graph, predicate) -> Graph:
    """The same graph with each object of `predicate` changed: a number by one, any other value by a mark."""
    out = Graph()
    for s, p, o in g:
        if p == predicate:
            o = (
                Literal(int(o) + 1)
                if isinstance(o, Literal)
                and o.datatype is not None
                and local(o.datatype) == "integer"
                else Literal(str(o) + "~")
            )
        out.add((s, p, o))
    return out


def test_the_seeded_defects_name_one_of_each_fact():
    assert set(SEEDED) == set(FACTS)
    assert all(pid in PROBES and PROBES[pid]["fact"] == f for f, (pid, _) in SEEDED.items())


@pytest.mark.parametrize("seed", [dropped, wrong], ids=["a-dropped-fact", "a-wrong-value"])
@pytest.mark.parametrize("fact", sorted(SEEDED, key=lambda f: int(f[1:])))
@pytest.mark.parametrize("loader", ["stand-in", "adapter"])
def test_seeded_defect_in_a_loader_is_caught_for_each_fact(graphs, fact, loader, seed):
    pid, predicate = SEEDED[fact]
    standin, adapter = graphs[pid]
    assert predicate in set(adapter.predicates()), (
        "the seed changes nothing: the probe does not state it"
    )
    assert problems(pid, standin, adapter) == []  # control: the loaders are right
    broken = (
        (seed(standin, predicate), adapter)
        if loader == "stand-in"
        else (standin, seed(adapter, predicate))
    )
    found = problems(pid, *broken)
    assert found, f"a loader with {seed.__name__} {predicate} was not caught for {fact}"
    assert any(f.startswith(fact) for f in found), found
