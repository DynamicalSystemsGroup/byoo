"""WP5e U6a, U6b: the adapter from SCAT's `read_vault` to the records graph, the real loader of the differential.

`load(root)` reads a vault directory with SCAT's own `read_vault` and builds the graph the domain conformance
engine is run over, in the same form as the stand-in (`scat_stand_in.py`; the vocabulary is documented there): `rec:`
names the properties and markers of a record, the page types are the classes of `scat.ttl`. It states the loader
facts L1 to L13 of `docs/rule-form/loader-facts.md`.

Where a fact comes from. L1 to L7, L10 to L12 come from what SCAT's loading layer returns: `read_vault`'s pages and
configuration, and the readers it and the loader call (`graph.read_table`, `graph._cells`, `statements`,
`vault.link_entries`). L8 (the entries of the vault's folder), L9 (`scat.toml` as a TOML parser reads it) and L13 (the
old-shape remnants) are about files that no reader of SCAT states whole: `read_vault` keeps the markdown pages and an
interpretation of `scat.toml`. They come from `vault_files`, the ONE function of this module that touches a file; it
takes the vault's root and nothing else, and `tests/domain/test_real_loader.py` scans for it. L9's verdict (does the
file parse) is `read_vault`'s own (`config.problem`). L13's words are SCAT's: `OLD`, `OLD_CAP_KEY` and `INDEX` of
`scat_tools.ops.migrate`, the migration, where SCAT's stakeholder guard exempts them (`tests/test_stakeholder_guard.py`,
its `ALLOWED` list); no old word is written here.

What this module does not do (R-14, R-18): it imports nothing from `scat_tools.checks` and from the stand-in,
makes no call to SCAT's check context, and borrows no judgement from a check function. Where the stand-in asks
the check context a question (is the page typed, what is its status, what table does it tell, which links are
row ends), this module answers it from the page and the table reader as `read_vault`'s result and
`scat_tools.graph.read_table` give it; `docs/rule-form/circularity.md` lists each question and its answer. The
check logic stays on the oracle's side of the differential.

Facts of the page types (`scat.ttl`) come from `scat_tools.tbox`, the vocabulary, and are not a check.
"""

import itertools
import json
import tomllib
import urllib.parse
from pathlib import Path

from rdflib import RDF, Graph, Literal, Namespace, URIRef
from rdflib.namespace import OWL, SKOS
from scat_tools import statements
from scat_tools.graph import _cells, account_links, read_table
from scat_tools.ops.migrate import INDEX, OLD, OLD_CAP_KEY
from scat_tools.tbox import INDEX_TYPE, SCAT, TBOX, ttl_text
from scat_tools.vault import blank_code, entry_target, link_entries, read_vault

REC = Namespace("https://w3id.org/scat/records#")

# The page types a Markdown file can have: every type of the T-box but the generated `index`; the layers
# first, then the others.
_KINDS = {k for k in TBOX.page_types if k != INDEX_TYPE}
PAGE_TYPES = (*(k for k in TBOX.layers if k in _KINDS), *sorted(_KINDS - set(TBOX.layers)))
NARRATIVE = TBOX.table_type.slug
NODE_TYPES = TBOX.layers  # the four layers, in order: the page types a statement's nodes may be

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


# --- the loader facts L7 to L13 (`docs/rule-form/loader-facts.md`) ---------------------------------------


def vault_files(root):
    """The one function that touches a file: (the entries of the vault folder, two levels down, hidden names left
    out, a folder ending with `/`; the bytes of `scat.toml`, None when the file is missing). Nothing else of the
    vault is read here: its pages and its configuration are `read_vault`'s."""
    entries = []
    for p in sorted(root.rglob("*")):
        rel = p.relative_to(root)
        if len(rel.parts) <= 2 and not any(part.startswith(".") for part in rel.parts):
            entries.append(rel.as_posix() + ("/" if p.is_dir() else ""))
    config = root / "scat.toml"
    return tuple(entries), (config.read_bytes() if config.is_file() else None)


def front_matter_facts(g: Graph, vault, ids: Ids) -> None:
    """L7: the line a front matter error names (the parser's output; `rec:frontmatterError` is the reason)."""
    for page in vault.pages:
        e = page.frontmatter_error
        if e is not None and e.line is not None:
            g.add((ids.page(page.path), REC.frontmatterErrorLine, Literal(e.line)))


def folder_facts(g: Graph, ids: Ids, entries) -> None:
    """L8: the entries of the vault folder, two levels down, hidden names left out; a folder ends with `/`."""
    for entry in entries:
        g.add((ids.vault, REC.hasEntry, Literal(entry)))


def toml_kind(v) -> str:
    return {bool: "boolean", int: "integer", float: "float", str: "string", dict: "table"}.get(
        type(v), type(v).__name__
    )


def typed_literal(v) -> Literal:
    return Literal(v) if isinstance(v, bool | int | float | str) else Literal(str(v))


def config_facts(g: Graph, vault, ids: Ids, config: bytes | None) -> None:
    """L9: `scat.toml` as a TOML parser reads it: whether it parsed (`read_vault`'s verdict, `config.problem`), its
    top-level keys, the kind of `caps`, and each entry of `caps` as written, with the type TOML gave it."""
    problem = vault.config.problem
    if config is None or problem == "missing":
        return
    v = ids.vault
    if problem == "invalid-toml":
        g.add((v, REC.configParse, Literal("invalid")))
        return
    g.add((v, REC.configParse, Literal("ok")))
    data = tomllib.loads(
        config.decode("utf-8", errors="replace")
    )  # as `read_vault` read it: it parsed
    for key in data:
        g.add((v, REC.configKey, Literal(key)))
    if "caps" in data:
        g.add((v, REC.capsKind, Literal(toml_kind(data["caps"]))))
        for layer, entry in data["caps"].items() if isinstance(data["caps"], dict) else ():
            e = ids._node("cap", layer)
            g.add((v, REC.capEntry, e))
            g.add((e, REC.layer, Literal(layer)))
            g.add((e, REC.value, typed_literal(entry)))


def old_shape_facts(g: Graph, vault, ids: Ids, entries, config: bytes | None) -> None:
    """L13: the old-shape remnants a vault holds, one `rec:oldShapeRemnant` text for each kind (`folder`, `page-type`,
    `index-file`, `cap-key`), read from the vault's entries, its pages' types and `scat.toml`. The old names are
    SCAT's (`OLD`, `OLD_CAP_KEY`, `INDEX` of its migration); this module writes none."""
    if f"{OLD}/" in entries:
        g.add((ids.vault, REC.oldShapeRemnant, Literal("folder")))
    if any(page.type == OLD for page in vault.pages):
        g.add((ids.vault, REC.oldShapeRemnant, Literal("page-type")))
    if f"{INDEX}/{OLD}.base" in entries:
        g.add((ids.vault, REC.oldShapeRemnant, Literal("index-file")))
    if config is not None:
        try:
            keys = tomllib.loads(config.decode("utf-8"))
        except (tomllib.TOMLDecodeError, UnicodeDecodeError):
            keys = {}
        if OLD_CAP_KEY in keys:
            g.add((ids.vault, REC.oldShapeRemnant, Literal("cap-key")))


def table_layout_facts(g: Graph, vault, ids: Ids) -> None:
    """L10: the layout of a narrative's table: the header's line and column, its cells in order, the cells of the line
    after the header, and the count of cells and the closing bar of every row."""
    for page in vault.pages:
        table_reading = reading(page)
        table = table_reading.table if table_reading is not None else None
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


def statement_token_facts(g: Graph, vault, ids: Ids) -> None:
    """L11: the items of a narrative's `Statements` section as tokens: line, count of links, the text before the first
    and after the last, each link's name and what it reaches, each hop's words between two links."""
    for page in vault.pages:
        if reading(page) is None:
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
                    g.add((ln, REC.reaches, resolve(vault, ids, name)))
            for k, (a, b) in enumerate(itertools.pairwise(links)):
                hn = ids._node("shop", f"{page.path}:{line_no}:{k}")
                g.add((hn, RDF.type, REC.Hop))
                g.add((hn, REC.hopOf, node))
                g.add((hn, REC.fromLink, link_nodes[k]))
                g.add((hn, REC.toLink, link_nodes[k + 1]))
                g.add((hn, REC.word, Literal(" ".join(item[a.end() : b.start()].split()))))


def occurrence_node(ns: str, narrative_path: str, page_path: str) -> URIRef:
    """The node for a page as one narrative tells it (L12): one node for each (narrative, page), so that a path over
    the hops cannot leave the narrative that tells them. `ns` keeps the nodes of several vaults apart."""
    q = urllib.parse.quote
    return URIRef(f"urn:occ:{ns}{q(narrative_path, safe='')}:{q(page_path, safe='')}")


def occurrence_facts(g: Graph, vault, ids: Ids) -> None:
    """L12: the statements the grammar accepts, each hop between two occurrences: a page as the narrative that tells it
    tells it. A hop of another narrative touches none of these nodes, so a path over the hops stays in the narrative."""

    def type_of(name: str) -> str | None:
        found = vault.by_name.get(name, ())
        if len(found) != 1 or found[0].frontmatter_error is not None:
            return None
        kind = found[0].type_key if found[0].type_key in PAGE_TYPES else None
        return kind if kind in NODE_TYPES else None

    for page in vault.pages:
        if reading(page) is None:
            continue
        n = ids.page(page.path)

        def occurrence(name: str, n=n, page=page) -> URIRef:
            target = vault.by_name[name][0]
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


def loader_facts(g: Graph, vault, ids: Ids) -> None:
    """Add the facts L7 to L13 to the records `g` of `vault`."""
    entries, config = vault_files(vault.root)
    front_matter_facts(g, vault, ids)
    folder_facts(g, ids, entries)
    config_facts(g, vault, ids, config)
    old_shape_facts(g, vault, ids, entries, config)
    table_layout_facts(g, vault, ids)
    statement_token_facts(g, vault, ids)
    occurrence_facts(g, vault, ids)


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
    loader_facts(g, vault, ids)
    return g


def load(root: str | Path, as_done: str | None = None, ns: str = "") -> Graph:
    """The records graph of the vault at `root`, read by SCAT's `read_vault`. `as_done` is the vault-relative
    path of the page to judge as it would stand at `done`; `ns` keeps this graph's nodes apart from another's."""
    vault = read_vault(root)
    page = next((p for p in vault.pages if p.path == as_done), None) if as_done else None
    return graph_of(vault, page, ns)
