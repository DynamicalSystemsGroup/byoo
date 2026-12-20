"""WP5e U6a: the adapter from SCAT's `read_vault` to the records graph, the real loader of the differential.

`load(root)` reads a vault directory with SCAT's own `read_vault` and nothing else (no file is opened here),
and builds the graph the domain conformance engine is run over, in the same form as the stand-in
(`scat_records.py`; the vocabulary is documented there): `rec:` names the properties and markers of a record, the
page types are the classes of `scat.ttl`.

What this module does not do (R-14, R-18): it imports nothing from `scat_tools.checks` and from the stand-in,
makes no call to SCAT's check context, and borrows no judgement from a check function. Where the stand-in asks
the check context a question (is the page typed, what is its status, what table does it tell, which links are
row ends), this module answers it from the page and the table reader as `read_vault`'s result and
`scat_tools.graph.read_table` give it; `docs/rule-form/circularity.md` lists each question and its answer. The
check logic stays on the oracle's side of the differential.

Facts of the page types (`scat.ttl`) come from `scat_tools.tbox`, the vocabulary, and are not a check.
"""

import json
import urllib.parse
from pathlib import Path

from rdflib import RDF, Graph, Literal, Namespace, URIRef
from rdflib.namespace import OWL, SKOS
from scat_tools import statements
from scat_tools.graph import account_links, read_table
from scat_tools.tbox import INDEX_TYPE, SCAT, TBOX, ttl_text
from scat_tools.vault import entry_target, link_entries, read_vault

REC = Namespace("https://w3id.org/scat/records#")

# The page types a Markdown file can have: every type of the T-box but the generated `index`; the layers
# first, then the others.
_KINDS = {k for k in TBOX.page_types if k != INDEX_TYPE}
PAGE_TYPES = (*(k for k in TBOX.layers if k in _KINDS), *sorted(_KINDS - set(TBOX.layers)))
NARRATIVE = TBOX.table_type.slug

_vocabulary = Graph().parse(data=ttl_text(), format="turtle")
CLASS_OF = {
    str(key): cls
    for cls, key in _vocabulary.subject_objects(SCAT.key)
    if str(key) in PAGE_TYPES and (cls, RDF.type, OWL.Class) in _vocabulary
}  # page type key -> its class
EDGE_CLASS = {str(slug): term for term, slug in _vocabulary.subject_objects(SCAT.slug)}

LINK_LISTS = ("attributed_to",)  # the link fields that hold a list of links
LINK_FIELDS = ("narrative", "node")  # the link fields that hold one link


# --- what a vault says of a page (the questions the stand-in puts to the check context) -----------------


def is_empty(v) -> bool:
    """L2: absent, null, blank text or an empty list: a key present with no content."""
    return v is None or (isinstance(v, str) and not v.strip()) or v == []


def typed(page) -> bool:
    """Readable front matter and a `type` that is the type of a Markdown page."""
    return page.frontmatter_error is None and page.type_key in PAGE_TYPES


def is_narrative(page) -> bool:
    return typed(page) and page.type_key == NARRATIVE


def judged_status(page, as_done):
    """The status a rule that follows status reads: the page's own when it is one of the statuses, or `done`
    for the page judged as it would stand at `done`; None otherwise."""
    if page is as_done:
        return "done"
    s = page.status
    return s if isinstance(s, str) and s in TBOX.statuses else None


def reading(page):
    """A narrative's table as the table reader reads it; None for a page that tells none."""
    if not is_narrative(page):
        return None
    return read_table(page.body.split("\n"), page.body_line)


def row_ends(table_reading) -> set[tuple[int, int]]:
    """(file line, column) of every character of the `from` and `to` cells of the rows read: the links there are
    row ends, not body links of the account."""
    if table_reading is None or table_reading.table is None:
        return set()
    spots = set()
    for row in table_reading.table.rows:
        for holds in ("from", "to"):
            cell = row.cell(holds)
            if cell is not None:
                spots |= {(cell.line, c) for c in range(cell.column, cell.column + len(cell.raw))}
    return spots


# --- the nodes of the graph ------------------------------------------------------------------------------


class Ids:
    """The nodes of one vault's graph; `ns` keeps the nodes of several vaults apart in one graph."""

    def __init__(self, ns: str = ""):
        self.ns = ns

    def _node(self, kind: str, tail: str = "") -> URIRef:
        return URIRef(f"urn:scat:{self.ns}{kind}:" + urllib.parse.quote(tail))

    def page(self, path: str) -> URIRef:
        return self._node("page", path)

    def name(self, name: str) -> URIRef:
        """The node a link to a name that no page has points at."""
        return self._node("name", name)

    def link(self, path: str, line: int, column: int) -> URIRef:
        return self._node("link", f"{path}:{line}:{column}")

    def row(self, path: str, n: int) -> URIRef:
        return self._node("row", f"{path}:{n}")

    def cell(self, path: str, n: int, holds: str) -> URIRef:
        return self._node("cell", f"{path}:{n}:{holds}")

    @property
    def ambiguous(self) -> URIRef:
        return self._node("marker", "ambiguous-name")

    @property
    def vault(self) -> URIRef:
        return self._node("vault")


def prop(key: str) -> URIRef:
    return REC[urllib.parse.quote(str(key), safe="")]


def value(v) -> Literal:
    """A field's value as written: text as text, no content as `rec:Empty`, anything else as `rec:Structured`."""
    if is_empty(v):
        return Literal("", datatype=REC.Empty)
    if isinstance(v, str):
        return Literal(v)
    return Literal(json.dumps(v, default=str, sort_keys=True), datatype=REC.Structured)


def resolve(vault, ids: Ids, name: str) -> URIRef:
    """What a name reaches: the one page of that name, a marker for a name several pages have, or the node of a
    name no page has."""
    found = vault.by_name.get(name, ())
    return (
        ids.page(found[0].path) if len(found) == 1 else ids.ambiguous if found else ids.name(name)
    )


def reference(vault, ids: Ids, v) -> Literal | URIRef:
    """What a link field's value is: what it names, or (not a link) the text as written."""
    if not isinstance(v, str):
        return value(v)
    target = entry_target(v)
    return value(v) if target is None else resolve(vault, ids, target)


def link_list(vault, ids: Ids, page, key: str) -> list:
    """The values of a link field that holds a list of links: one reference for each entry; `rec:Empty` when
    there is none; the value as written, marked `rec:Structured`, when it is not a list of text."""
    entries = link_entries(page, key)
    if entries is None:
        v = page.fields.get(key)
        return [Literal(json.dumps(v, default=str, sort_keys=True), datatype=REC.Structured)]
    if not entries:
        return [Literal("", datatype=REC.Empty)]
    return [reference(vault, ids, e) for e in entries]


def hierarchy_target(vault, page):
    """L6: the page a node's `broader` reaches when that is one page of its own type, not itself."""
    v = page.fields.get("broader")
    if not isinstance(v, str) or not typed(page):
        return None
    target = entry_target(v)
    pages = vault.by_name.get(target, ()) if target is not None else ()
    if len(pages) != 1 or pages[0] is page or pages[0].type_key != page.type_key:
        return None
    return pages[0]


def told_names(table_reading, page) -> set[str]:
    """The names a narrative tells: the ends of its table's rows (any row) and the nodes of its statements."""
    if table_reading is None:
        return set()
    rows = table_reading.table.rows if table_reading.table else ()
    names = {t for row in rows for t in (row.from_target, row.to_target) if t}
    return names | set(statements.section_links(page))


def table_facts(g: Graph, vault, ids: Ids, page, n: URIRef, table_reading) -> None:
    """L3, L4: a narrative's table as records, and the names its rows and statements tell."""
    if table_reading is None:
        return
    table = table_reading.table
    if table is not None and not table.well_formed:
        g.add((n, REC.tableMalformed, Literal(True)))
    told = set(statements.section_links(page))
    for name in told:
        g.add((n, REC.statementName, Literal(name)))
    for row in table.rows if table else ():
        rn = ids.row(page.path, row.n)
        g.add((n, REC.tableRow, rn))
        g.add((rn, RDF.type, REC.Row))
        g.add((rn, REC.inPage, n))
        g.add((rn, REC.n, Literal(row.n)))
        g.add((rn, REC.line, Literal(row.line)))
        g.add((rn, REC.column, Literal(row.column)))
        if not row.well_formed:
            continue
        g.add((rn, RDF.type, REC.WellFormedRow))
        if row.edge_type is not None:
            g.add((rn, RDF.type, EDGE_CLASS[row.edge_type]))
        for holds, target in (("from", row.from_target), ("to", row.to_target)):
            if target is not None:
                g.add((rn, prop(holds), resolve(vault, ids, target)))
                told.add(target)
        for holds in ("edge-type", "from", "to"):
            cell = row.cell(holds)
            cn = ids.cell(page.path, row.n, holds)
            g.add((cn, RDF.type, REC.Cell))
            g.add((cn, RDF.type, REC.TypeCell if holds == "edge-type" else REC.EndCell))
            g.add((cn, REC.inRow, rn))
            g.add((cn, REC.inPage, n))
            g.add((cn, REC.holds, Literal(holds)))
            g.add((cn, REC.line, Literal(cell.line)))
            g.add((cn, REC.column, Literal(cell.column)))
            g.add((cn, REC.cellText, Literal(cell.text)))
            if holds != "edge-type" and cell.target is not None:
                g.add((cn, REC.reaches, resolve(vault, ids, cell.target)))
    for name in told:
        g.add((n, REC.tellsNode, resolve(vault, ids, name)))
    for link in account_links(page):
        ln = ids.link(page.path, link.line, link.column)
        g.add((n, REC.accountLink, ln))
        g.add((ln, RDF.type, REC.AccountLink))


# --- the graph --------------------------------------------------------------------------------------------


def graph_of(vault, as_done=None, ns: str = "") -> Graph:
    """The records of a vault `read_vault` returned, as a graph. `as_done` is the page judged as it would stand
    at `done`."""
    ids = Ids(ns)
    g = Graph()
    g.bind("rec", REC)
    g.bind("scat", SCAT)
    g.add((ids.ambiguous, RDF.type, REC.AmbiguousName))
    cfg = vault.config
    g.add((ids.vault, RDF.type, REC.Vault))
    if cfg.attribution is not None:
        g.add((ids.vault, REC.attribution, Literal(cfg.attribution)))
    for layer, limit in cfg.caps.items():
        g.add((ids.vault, prop(f"cap_{layer}"), Literal(limit)))
    if cfg.attribution_problem is not None:
        g.add((ids.vault, REC.attributionProblem, Literal(cfg.attribution_problem)))
    for page in vault.pages:
        n = ids.page(page.path)
        g.add((n, RDF.type, REC.Page))
        g.add((n, REC.path, Literal(page.path)))
        g.add((n, REC.name, Literal(page.name)))
        g.add((n, REC.vault, ids.vault))
        g.add((n, REC.named, ids.name(page.name)))
        if page.frontmatter_error is not None:
            g.add((n, REC.frontmatterError, Literal(page.frontmatter_error.reason)))
        if typed(page):
            g.add((n, RDF.type, CLASS_OF[page.type_key]))
        for key, v in page.fields.items():
            if key == "broader":
                continue  # a reference: below
            if key in LINK_FIELDS:
                empty = Literal("", datatype=REC.Empty)
                g.add((n, prop(key), empty if is_empty(v) else reference(vault, ids, v)))
            elif key in LINK_LISTS:
                for o in link_list(vault, ids, page, key):
                    g.add((n, prop(key), o))
            else:
                g.add((n, prop(key), value(v)))
        status = judged_status(page, as_done)
        if status is not None:
            g.add((n, REC.judgedStatus, Literal(status)))
        table_reading = reading(page)
        table_facts(g, vault, ids, page, n, table_reading)
        ends = row_ends(table_reading)
        for link in page.body_links:
            ln = ids.link(page.path, link.line, link.column)
            g.add((n, REC.bodyLink, ln))
            g.add((ln, RDF.type, REC.BodyLink))
            g.add((ln, REC.inPage, n))
            g.add((ln, REC.line, Literal(link.line)))
            g.add((ln, REC.column, Literal(link.column)))
            g.add((ln, REC.linkName, Literal(link.target)))
            g.add((ln, REC.reaches, resolve(vault, ids, link.target)))
            if (link.line, link.column) in ends and is_narrative(page):
                g.add((ln, REC.rowEnd, Literal(True)))
        for name in told_names(table_reading, page):
            g.add((n, REC.tells, resolve(vault, ids, name)))
        if "broader" in page.fields and not is_empty(page.fields["broader"]):
            g.add((n, REC.broader, reference(vault, ids, page.fields["broader"])))
            parent = hierarchy_target(vault, page)
            if parent is not None:
                g.add((n, SKOS.broader, ids.page(parent.path)))
    return g


def load(root: str | Path, as_done: str | None = None, ns: str = "") -> Graph:
    """The records graph of the vault at `root`, read by SCAT's `read_vault`. `as_done` is the vault-relative
    path of the page to judge as it would stand at `done`; `ns` keeps this graph's nodes apart from another's."""
    vault = read_vault(root)
    page = next((p for p in vault.pages if p.path == as_done), None) if as_done else None
    return graph_of(vault, page, ns)
