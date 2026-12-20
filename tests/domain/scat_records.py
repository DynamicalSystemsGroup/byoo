"""WP5b U4: the graph of a vault's records, built for the differential test (runs in SCAT's environment).

This is the test's stand-in for the loader facts L1 to L5 of `docs/domain-rules.md`: a graph a shape can be
run over, built from SCAT's reader and from nothing the check functions compute. It states facts about the
records: which page has which type, which fields it holds and with what raw value, which names its links name
and which pages those names reach. It decides nothing that a rule decides (a record's `status` is not judged
here, a link is not graded). Where a fact is derived (the one marked D in the code) the docs say so.

The vocabulary: `rec:` names the properties and the markers of a record; the page types are the classes of
`scat.ttl`.

    rec:Page              a page of the vault (a `.md` file read as a page), keyed by its path
    scat:<Type>           also, when the frontmatter is readable and the `type` is a page type
    rec:<key>             one property per frontmatter key, with the value as written:
                          a plain literal for text; `rec:Empty` ("") for a key present with no content
                          (null, blank text, an empty list); `rec:Structured` (the JSON text) for any
                          other value (a number, a list, a mapping)
    rec:judgedStatus      the status a rule that follows status is to read: the page's own, or `done` for
                          the page judged as it would stand at `done`. Process side (X-13 to X-16), handed
                          to the shapes by the runner
"""

import json
import re
import urllib.parse

from rdflib import RDF, Graph, Literal, Namespace, URIRef
from rdflib.namespace import OWL, SKOS, XSD
from scat_tools import statements
from scat_tools.checks.ctx import PAGE_TYPES, Ctx
from scat_tools.checks.text import is_missing
from scat_tools.graph import account_links
from scat_tools.tbox import SCAT, ttl_text
from scat_tools.vault import entry_target, link_entries

REC = Namespace("https://w3id.org/scat/records#")
KEYS = {}  # page type key -> class, from scat.ttl
EDGE_CLASS = {}  # edge type slug -> its term in scat.ttl: a row is a record of that class
_g = Graph().parse(data=ttl_text(), format="turtle")
for cls, key in _g.subject_objects(SCAT.key):
    if str(key) in PAGE_TYPES and (cls, RDF.type, OWL.Class) in _g:
        KEYS[str(key)] = cls


for term, slug in _g.subject_objects(SCAT.slug):
    EDGE_CLASS[str(slug)] = term


class Ids:
    """The nodes of one vault's graph. `ns` keeps the nodes of several vaults apart in one graph."""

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


def decode(iri) -> tuple[str, str, str]:
    """(namespace, kind, tail) of a node `Ids` made."""
    m = re.fullmatch(r"urn:scat:((?:g\d+:)?)([a-z]+):(.*)", str(iri))
    return m.group(1), m.group(2), urllib.parse.unquote(m.group(3))


LINK_LISTS = ("attributed_to",)  # the link fields that hold a list of links
LINK_FIELDS = ("narrative", "node")  # the link fields that hold one link


def prop(key: str) -> URIRef:
    return REC[urllib.parse.quote(str(key), safe="")]


def value(v) -> Literal:
    if is_missing(v):
        return Literal("", datatype=REC.Empty)
    if isinstance(v, str):
        return Literal(v)
    return Literal(json.dumps(v, default=str, sort_keys=True), datatype=REC.Structured)


def records(vault, as_done=None, ns: str = "") -> Graph:
    """The records of the vault as a graph. `as_done` is the page judged as it would stand at `done`."""
    ctx = Ctx(vault, as_done)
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
        if ctx.typed(page):
            g.add((n, RDF.type, KEYS[page.type_key]))
        for key, v in page.fields.items():
            if key == "broader":
                continue  # a reference: below
            if key in LINK_FIELDS:
                g.add(
                    (
                        n,
                        prop(key),
                        Literal("", datatype=REC.Empty)
                        if is_missing(v)
                        else reference(ctx, ids, v),
                    )
                )
            elif key in LINK_LISTS:
                for o in link_list(ctx, ids, page, key):
                    g.add((n, prop(key), o))
            else:
                g.add((n, prop(key), value(v)))
        if ctx.status_of(page) is not None:
            g.add((n, REC.judgedStatus, Literal(ctx.status_of(page))))
        table_facts(g, ctx, ids, page, n)
        row_ends = ctx.row_ends(page)
        for link in page.body_links:
            ln = ids.link(page.path, link.line, link.column)
            g.add((n, REC.bodyLink, ln))
            g.add((ln, RDF.type, REC.BodyLink))
            g.add((ln, REC.inPage, n))
            g.add((ln, REC.line, Literal(link.line)))
            g.add((ln, REC.column, Literal(link.column)))
            g.add((ln, REC.linkName, Literal(link.target)))
            pages = vault.by_name.get(link.target, ())
            g.add(
                (
                    ln,
                    REC.reaches,
                    ids.page(pages[0].path)
                    if len(pages) == 1
                    else ids.ambiguous
                    if pages
                    else ids.name(link.target),
                )
            )
            if (link.line, link.column) in row_ends and ctx.is_narrative(page):
                g.add((ln, REC.rowEnd, Literal(True)))
        for name in told_names(ctx, page):
            found = vault.by_name.get(name, ())
            g.add(
                (
                    n,
                    REC.tells,
                    ids.page(found[0].path)
                    if len(found) == 1
                    else ids.ambiguous
                    if found
                    else ids.name(name),
                )
            )
        if "broader" in page.fields and not is_missing(page.fields["broader"]):
            g.add((n, REC.broader, reference(ctx, ids, page.fields["broader"])))
            valid = broader_valid(ctx, page)
            if valid is not None:
                g.add((n, SKOS.broader, ids.page(valid.path)))
    return g


def resolve(ctx, ids, name):
    found = ctx.vault.by_name.get(name, ())
    return (
        ids.page(found[0].path) if len(found) == 1 else ids.ambiguous if found else ids.name(name)
    )


def table_facts(g, ctx, ids, page, n):
    """L3, L4: a narrative's table as records. A row is a record of the page (every row of a well-formed table);
    a row that is well formed has cells, and a cell that is exactly one link reaches what the link names. A table
    that is not well formed is marked and has no rows. The names the table's rows and the statements tell are
    `rec:tellsNode` (the rows that are well formed) and `rec:statementName`; the account's links are the body
    links outside the table section."""
    reading = ctx.reading(page)
    if reading is None:
        return
    table = reading.table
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
                g.add((rn, prop(holds), resolve(ctx, ids, target)))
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
                g.add((cn, REC.reaches, resolve(ctx, ids, cell.target)))
    for name in told:
        g.add((n, REC.tellsNode, resolve(ctx, ids, name)))
    for link in account_links(page):
        ln = ids.link(page.path, link.line, link.column)
        g.add((n, REC.accountLink, ln))
        g.add((ln, RDF.type, REC.AccountLink))


def told_names(ctx, page) -> set[str]:
    """The names a narrative tells: the ends of its table's rows (any row) and the nodes of its statements."""
    reading = ctx.reading(page)
    if reading is None:
        return set()
    rows = reading.table.rows if reading.table else ()
    names = {t for row in rows for t in (row.from_target, row.to_target) if t}
    return names | set(statements.section_links(page))


def link_list(ctx, ids, page, key):
    """The values of a link field that holds a list of links: one reference for each entry; `rec:Empty` when
    there is none; the value as written, marked `rec:Structured`, when it is not a list of text."""
    entries = link_entries(page, key)
    v = page.fields.get(key)
    if entries is None:
        return [Literal(json.dumps(v, default=str, sort_keys=True), datatype=REC.Structured)]
    if not entries:
        return [Literal("", datatype=REC.Empty)]
    return [reference(ctx, ids, e) for e in entries]


def reference(ctx, ids, v):
    """What a link field's value is in the graph: the page it names, a name no page has, a marker for a name
    several pages have, or (not a link) the text as written."""
    if not isinstance(v, str):
        return value(v)
    target = entry_target(v)
    if target is None:
        return value(v)
    pages = ctx.vault.by_name.get(target, ())
    if len(pages) == 1:
        return ids.page(pages[0].path)
    return ids.ambiguous if pages else ids.name(target)


def broader_valid(ctx, page):
    """D: the page a node's `broader` reaches when that is one node page of its own type, not itself: the
    knowledge graph's `skos:broader` edge. (A cycle is a cycle of these.)"""
    v = page.fields.get("broader")
    if not isinstance(v, str) or not ctx.typed(page):
        return None
    target = entry_target(v)
    pages = ctx.vault.by_name.get(target, ()) if target is not None else ()
    if len(pages) != 1 or ctx.type_key(pages[0]) != page.type_key or pages[0] is page:
        return None
    return pages[0]


assert XSD  # (imported for the shapes' datatypes)
