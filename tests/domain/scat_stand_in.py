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

import itertools
import json
import re
import tomllib
import urllib.parse
from types import MappingProxyType

from rdflib import RDF, Graph, Literal, Namespace, URIRef
from rdflib.namespace import OWL, SKOS, XSD
from scat_tools import statements
from scat_tools.checks.ctx import NODE_TYPES, PAGE_TYPES, Ctx
from scat_tools.checks.text import is_missing
from scat_tools.graph import _cells, account_links
from scat_tools.tbox import SCAT, ttl_text
from scat_tools.vault import blank_code, entry_target, link_entries

REC = Namespace("https://w3id.org/scat/records#")


def _classes() -> tuple[MappingProxyType, MappingProxyType]:
    """From scat.ttl, read once: page type key -> class, and edge type slug -> its term (a row is a record of that
    class)."""
    g = Graph().parse(data=ttl_text(), format="turtle")
    keys = {
        str(key): cls
        for cls, key in g.subject_objects(SCAT.key)
        if str(key) in PAGE_TYPES and (cls, RDF.type, OWL.Class) in g
    }
    edges = {str(slug): term for term, slug in g.subject_objects(SCAT.slug)}
    return MappingProxyType(keys), MappingProxyType(edges)


KEYS, EDGE_CLASS = _classes()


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


# ---- WP5e-U5: the loader facts L7 to L13 (`docs/rule-form/loader-facts.md`), appended; nothing above is changed.
#
# The eight rules that `records()` alone cannot state (SCAT-FM-PARSE, SCAT-OLD-SHAPE, SCAT-CAP-CONFIG,
# SCAT-TABLE-HEADER, SCAT-TABLE-ROW, SCAT-STATEMENT, SCAT-NARRATIVE-PARTS) are plain shapes over these facts. Each is
# raw (a position, a text, a count, the entries of a folder, the entries of a parsed file, the tokens of a statement)
# except the verdicts of a parser that a relay repeats: L7 (the line a front matter error names, beside the shipped
# `rec:frontmatterError`), L9 `rec:configParse`, and L12 (a statement is told only if the grammar accepts it).
# Like the facts above, they decide nothing a rule decides.
#
#     rec:hasEntry            vault -> an entry of the vault folder, two levels down; a folder ends with `/`  (L8)
#     rec:configParse         vault -> `ok` or `invalid`: did `scat.toml` parse                                (L9)
#     rec:configKey           vault -> a top-level key of the parsed `scat.toml`                               (L9)
#     rec:capsKind            vault -> the TOML kind of `caps` (`table`, `integer`, ...)                       (L9)
#     rec:capEntry            vault -> a `[caps]` entry with `rec:layer` and `rec:value` (typed as TOML typed it) (L9)
#     rec:frontmatterErrorLine  page -> the line a front matter error names                                  (L7)
#     rec:tableHeaderLine/Column, rec:headerCell, rec:separatorCell (rec:at, rec:cellText), rec:cellCount, rec:closed (L10)
#     rec:StatementItem, rec:ItemLink, rec:Hop: the items of the `Statements` section and their tokens         (L11)
#     rec:Statement, rec:ToldHop, and the narrative-scoped occurrence nodes `urn:occ:<ns><narrative>:<page>` with
#     rec:occurrenceIn (the narrative) and rec:occurrenceOf (the page); `rec:hopFrom`, `rec:hopTo` name occurrences (L12)


def occurrence_node(ns: str, narrative_path: str, page_path: str) -> URIRef:
    """The node for a page as one narrative tells it (L12): one node for each (narrative, page), so that a path over
    the hops cannot leave the narrative that tells them. `ns` keeps the nodes of several vaults apart."""
    q = urllib.parse.quote
    return URIRef(f"urn:occ:{ns}{q(narrative_path, safe='')}:{q(page_path, safe='')}")


def toml_kind(v) -> str:
    return {bool: "boolean", int: "integer", float: "float", str: "string", dict: "table"}.get(
        type(v), type(v).__name__
    )


def typed_literal(v) -> Literal:
    return Literal(v) if isinstance(v, bool | int | float | str) else Literal(str(v))


def front_matter_facts(g: Graph, vault, ids: Ids) -> None:
    """L7: the line a front matter error names (the parser's output; `rec:frontmatterError` is the reason)."""
    for page in vault.pages:
        e = page.frontmatter_error
        if e is not None and e.line is not None:
            g.add((ids.page(page.path), REC.frontmatterErrorLine, Literal(e.line)))


def folder_facts(g: Graph, vault, ids: Ids) -> None:
    """L8: the entries of the vault folder, two levels down, hidden names left out; a folder ends with `/`."""
    root = vault.root
    for p in sorted(root.rglob("*")):
        rel = p.relative_to(root)
        if len(rel.parts) > 2 or any(part.startswith(".") for part in rel.parts):
            continue
        g.add((ids.vault, REC.hasEntry, Literal(rel.as_posix() + ("/" if p.is_dir() else ""))))


def config_facts(g: Graph, vault, ids: Ids) -> None:
    """L9: `scat.toml` as a TOML parser reads it: whether it parsed, its top-level keys, the kind of `caps`, and each
    entry of `caps` as written, with the type TOML gave it."""
    file = vault.root / "scat.toml"
    if not file.is_file():
        return
    v = ids.vault
    try:
        data = tomllib.loads(file.read_bytes().decode("utf-8", errors="replace"))
    except tomllib.TOMLDecodeError:
        g.add((v, REC.configParse, Literal("invalid")))
        return
    g.add((v, REC.configParse, Literal("ok")))
    for key in data:
        g.add((v, REC.configKey, Literal(key)))
    if "caps" in data:
        g.add((v, REC.capsKind, Literal(toml_kind(data["caps"]))))
        for layer, value in data["caps"].items() if isinstance(data["caps"], dict) else ():
            e = ids._node("cap", layer)
            g.add((v, REC.capEntry, e))
            g.add((e, REC.layer, Literal(layer)))
            g.add((e, REC.value, typed_literal(value)))


def table_layout_facts(g: Graph, ctx: Ctx, ids: Ids) -> None:
    """L10: the layout of a narrative's table: the header's line and column, its cells in order, the cells of the line
    after the header, and the count of cells and the closing bar of every row."""
    for page in ctx.vault.pages:
        reading = ctx.reading(page)
        table = reading.table if reading is not None else None
        if table is None:
            continue
        n = ids.page(page.path)
        g.add((n, REC.tableHeaderLine, Literal(table.header_line)))
        g.add((n, REC.tableHeaderColumn, Literal(table.header_column)))
        for i, cell in enumerate(table.header):
            c = ids._node("hcell", f"{page.path}:{i}")
            g.add((c, RDF.type, REC.HeaderCell))
            g.add((n, REC.headerCell, c))
            g.add((c, REC.inPage, n))
            g.add((c, REC.at, Literal(i)))
            g.add((c, REC.cellText, Literal(cell.text)))
        if table.last_line > table.header_line:
            line = page.body.split("\n")[table.header_line + 1 - page.body_line]
            for i, cell in enumerate(_cells(line, table.header_line + 1)[0]):
                c = ids._node("scell", f"{page.path}:{i}")
                g.add((c, RDF.type, REC.SeparatorCell))
                g.add((n, REC.separatorCell, c))
                g.add((c, REC.inPage, n))
                g.add((c, REC.at, Literal(i)))
                g.add((c, REC.cellText, Literal(cell.text)))
        for row in table.rows:
            rn = ids.row(page.path, row.n)
            g.add((rn, REC.cellCount, Literal(len(row.cells))))
            g.add((rn, REC.closed, Literal(row.closed)))


def statement_token_facts(g: Graph, ctx: Ctx, ids: Ids) -> None:
    """L11: the items of a narrative's `Statements` section as tokens: line, count of links, the text before the first
    and after the last, each link's name and what it reaches, each hop's words between two links."""
    for page in ctx.vault.pages:
        if ctx.reading(page) is None:
            continue
        n = ids.page(page.path)
        lines = blank_code(page.body).split("\n")
        found = statements.section(lines)
        for i in range(*found) if found else ():
            m = statements._ITEM.match(lines[i])
            if not m or m.group(1):
                continue
            item, line_no = m.group(2), page.body_line + i
            node = ids._node("stmt", f"{page.path}:{line_no}")
            links = list(statements._LINK.finditer(item))
            g.add((node, RDF.type, REC.StatementItem))
            g.add((node, REC.inPage, n))
            g.add((node, REC.line, Literal(line_no)))
            g.add((node, REC.linkCount, Literal(len(links))))
            if not links:
                continue
            g.add((node, REC.leadText, Literal(item[: links[0].start()].strip())))
            g.add((node, REC.trailText, Literal(item[links[-1].end() :].strip())))
            link_nodes = []
            for k, link in enumerate(links):
                ln = ids._node("slink", f"{page.path}:{line_no}:{k}")
                link_nodes.append(ln)
                name = statements.link_target(link.group(1))
                g.add((ln, RDF.type, REC.ItemLink))
                g.add((ln, REC.linkOf, node))
                g.add((ln, REC.pos, Literal(k)))
                if name is not None:
                    g.add((ln, REC.linkName, Literal(name)))
                    g.add((ln, REC.reaches, resolve(ctx, ids, name)))
            for k, (a, b) in enumerate(itertools.pairwise(links)):
                hn = ids._node("shop", f"{page.path}:{line_no}:{k}")
                g.add((hn, RDF.type, REC.Hop))
                g.add((hn, REC.hopOf, node))
                g.add((hn, REC.fromLink, link_nodes[k]))
                g.add((hn, REC.toLink, link_nodes[k + 1]))
                g.add((hn, REC.word, Literal(" ".join(item[a.end() : b.start()].split()))))


def occurrence_facts(g: Graph, ctx: Ctx, ids: Ids) -> None:
    """L12: the statements the grammar accepts, each hop between two occurrences: a page as the narrative that tells it
    tells it. A hop of another narrative touches none of these nodes, so a path over the hops stays in the narrative."""

    def type_of(name: str) -> str | None:
        found = ctx.vault.by_name.get(name, ())
        if len(found) != 1 or found[0].frontmatter_error is not None:
            return None
        kind = ctx.type_key(found[0])
        return kind if kind in NODE_TYPES else None

    for page in ctx.vault.pages:
        if ctx.reading(page) is None:
            continue
        n = ids.page(page.path)

        def occurrence(name: str, n=n, page=page) -> URIRef:
            target = ctx.vault.by_name[name][0]
            occ = occurrence_node(ids.ns, page.path, target.path)
            g.add((occ, RDF.type, REC.Occurrence))
            g.add((occ, REC.occurrenceIn, n))
            g.add((occ, REC.occurrenceOf, ids.page(target.path)))
            return occ

        accepted, _ = statements.parse(page, type_of)
        for s in accepted:
            sn = ids._node("stat", f"{page.path}:{s.line}")
            g.add((sn, RDF.type, REC.Statement))
            g.add((sn, REC.inNarrative, n))
            g.add((sn, REC.line, Literal(s.line)))
            g.add((sn, REC.n, Literal(s.n)))
            for k, (a, b) in enumerate(itertools.pairwise(s.nodes)):
                hn = ids._node("thop", f"{page.path}:{s.line}:{k}")
                g.add((hn, RDF.type, REC.ToldHop))
                g.add((hn, REC.inStatement, sn))
                g.add((hn, REC.hopFrom, occurrence(a)))
                g.add((hn, REC.hopTo, occurrence(b)))


def old_shape_facts(g: Graph, vault, ids: Ids) -> None:
    """L13: the old-shape remnants a vault holds, one `rec:oldShapeRemnant` text for each kind (`folder`, `page-type`,
    `index-file`, `cap-key`). The loader reads the vault's folders, its page types and `scat.toml`, as it does for L8
    and L9, and states the verdict, so that the shape names no old word: the stakeholder guard scans the data files of
    SCAT (`tests/test_stakeholder_guard_data_files.py`) and has no exemption for them, and these four words are the
    only place the old name of the layer is written for it. A narrative's old key is not here (`rec:timeframe`, L2)."""
    root = vault.root
    if (root / "group").is_dir():
        g.add((ids.vault, REC.oldShapeRemnant, Literal("folder")))
    if any(page.type == "group" for page in vault.pages):
        g.add((ids.vault, REC.oldShapeRemnant, Literal("page-type")))
    if (root / "index" / "group.base").is_file():
        g.add((ids.vault, REC.oldShapeRemnant, Literal("index-file")))
    config = root / "scat.toml"
    if config.is_file():
        try:
            keys = tomllib.loads(config.read_text(encoding="utf-8"))
        except (tomllib.TOMLDecodeError, UnicodeDecodeError):
            keys = {}
        if "stakeholder_group_cap" in keys:
            g.add((ids.vault, REC.oldShapeRemnant, Literal("cap-key")))


def loader_facts(g: Graph, vault, as_done=None, ns: str = "") -> Graph:
    """Add the facts L7 to L13 to the records `g` of `vault` (built by `records` with the same `as_done` and `ns`)."""
    ids, ctx = Ids(ns), Ctx(vault, as_done)
    front_matter_facts(g, vault, ids)
    folder_facts(g, vault, ids)
    config_facts(g, vault, ids)
    old_shape_facts(g, vault, ids)
    table_layout_facts(g, ctx, ids)
    statement_token_facts(g, ctx, ids)
    occurrence_facts(g, ctx, ids)
    return g


def records_with_facts(vault, as_done=None, ns: str = "") -> Graph:
    """The records of the vault with the loader facts L7 to L13: what the eight shapes are run over."""
    return loader_facts(records(vault, as_done, ns), vault, as_done, ns)
