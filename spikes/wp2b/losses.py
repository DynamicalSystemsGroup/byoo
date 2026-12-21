"""WP2b-U3 (R-5): the loss inventory of a SCAT vault converted to a structure-only Turtle store.

Spike code, throwaway. It imports the merged converter `convert.py` (not edited) and measures, on real pages,
what a page carries that the store does not hold, holds only after a form change (normalised), or holds only
through a convention. Where the sample vaults have no occurrence of a construct, a synthetic probe page
(written to a scratch directory outside the repository) is run through the converter and labelled synthetic.

Categories: files and encodings; frontmatter keys by YAML type and by page type; quoting, flow and block forms,
comments, duplicate keys, key order; the status field as X_P; page bodies and links; the narratives' edge tables
and statements, and what holding them in the store would need.

Run (from the repository root; no change to pyproject or the lock):
    uv run --frozen --package scat-tools --with rdflib==7.6.0 python spikes/wp2b/losses.py
Writes spikes/wp2b/out/losses.json (git-ignored) and prints a summary. Exit 0 when every measure ran.
"""

from __future__ import annotations

import json
import re
import shutil
import sys
import tempfile
from collections import Counter
from pathlib import Path
from typing import Any

import convert as cv
import rdflib
import yaml
from rdflib import Graph, Literal, Namespace
from rdflib.namespace import RDF, XSD
from scat_tools import graph as scat_graph
from scat_tools import rdf as scat_rdf
from scat_tools import statements as scat_statements
from scat_tools.tbox import TBOX
from scat_tools.vault import Vault, read_vault

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
SCAT = REPO / "packages" / "scat-tools"
OUT = HERE / "out"

VAULTS = [
    ("contracts-examples", SCAT / "contracts" / "examples"),
    ("spike-20", SCAT / "research" / "toolchain" / "spike" / "vault"),
    ("koi-36", SCAT / "research" / "range" / "koi" / "vault"),
    ("node-pages-210", SCAT / "research" / "node-pages" / "vault"),
]
LABELS = [v[0] for v in VAULTS]
SC = Namespace("urn:byoo:spike:scat#")
SC_STATEMENT = rdflib.URIRef("https://w3id.org/scat#Statement")

_KEY = re.compile(r"""^(?P<k>"[^"]*"|'[^']*'|[^\s#:'"\-][^:]*?)\s*:(?:\s+(?P<v>.*))?$""")


# --------------------------------------------------------------------------- small helpers


def rel(p: Path) -> str:
    return p.relative_to(REPO).as_posix()


def raw_lines(raw: bytes) -> tuple[list[str], int | None]:
    """(lines of the file with BOM removed, index of the closing `---`)."""
    text = raw.decode("utf-8", errors="replace").removeprefix("\ufeff")
    lines = re.split(r"\r\n|\n", text)
    if not lines or lines[0] != "---":
        return lines, None
    for i in range(1, len(lines)):
        if lines[i] == "---":
            return lines, i
    return lines, None


def inline_comment(line: str) -> bool:
    s = d = False
    for i, c in enumerate(line):
        if c == "'" and not d:
            s = not s
        elif c == '"' and not s and (i == 0 or line[i - 1] != "\\"):
            d = not d
        elif c == "#" and not s and not d and (i == 0 or line[i - 1] in " \t"):
            return True
    return False


def value_style(v: str | None) -> str:
    if v is None or v == "":
        return "empty"
    if v[0] == '"':
        return "double-quoted"
    if v[0] == "'":
        return "single-quoted"
    if v[0] in "[{":
        return "flow"
    if v[0] in "|>":
        return "block-scalar"
    if v[0] in "&*!":
        return "anchor-alias-tag"
    return "plain"


def yaml_type(v: Any) -> str:
    if v is None:
        return "null"
    for t, n in ((bool, "bool"), (int, "int"), (float, "float")):
        if isinstance(v, t):
            return n
    from datetime import date, datetime

    if isinstance(v, datetime):
        return "datetime"
    if isinstance(v, date):
        return "date"
    if isinstance(v, str):
        return "str"
    if isinstance(v, list):
        return "list"
    if isinstance(v, dict):
        return "map"
    return type(v).__name__


def example(path: str, line: int | None, text: str) -> dict:
    return {"page": path, "line": line, "text": text[:160]}


class Tally:
    """Counts of one category in one vault: occurrences, pages, and up to two examples."""

    def __init__(self) -> None:
        self.n = 0
        self.pages: set[str] = set()
        self.ex: list[dict] = []

    def add(self, page: str, ex: dict | None = None, k: int = 1) -> None:
        self.n += k
        self.pages.add(page)
        if ex is not None and len(self.ex) < 2:
            self.ex.append(ex)

    def out(self) -> dict:
        return {"occurrences": self.n, "pages": len(self.pages), "examples": self.ex}


# --------------------------------------------------------------------------- per-vault scans


def convert_vault(root: Path) -> tuple[Vault, dict[str, bytes], cv.Report, Graph]:
    """Pages to store (as Turtle bytes, parsed back) to page bytes, using the converter as it is."""
    vault = read_vault(root)
    g, rep = cv.pages_to_graph(vault)
    g2 = cv.turtle_to_graph(cv.graph_to_turtle(g))
    texts = cv.graph_to_page_texts(g2, vault, rep)
    return vault, texts, rep, g2


def classify_removed(line: str) -> str:
    """Why a source frontmatter line has no identical line in the canonical output."""
    if not line.strip():
        return "blank-line"
    if line.lstrip().startswith("#"):
        return "comment-line"
    if line != line.rstrip():
        return "trailing-whitespace"
    if inline_comment(line):
        return "inline-comment"
    body = line.lstrip()
    if body.startswith("- "):
        item = body[2:]
        if len(line) - len(body) != 2:
            return "list-indent"
        st = value_style(item)
        return f"list-item-{st}"
    m = _KEY.match(line.strip()) if line == line.lstrip() else None
    if m:
        if m.group("k")[0] in "\"'":
            return "quoted-key"
        return f"value-{value_style(m.group('v'))}"
    return "other"


def scan_vault(label: str, root: Path) -> dict:
    vault, texts, rep, g2 = convert_vault(root)
    cat: dict[str, Tally] = {}

    def T(name: str) -> Tally:
        return cat.setdefault(name, Tally())

    # ---- files and encodings
    suffixes: Counter = Counter()
    for f in sorted(root.rglob("*")):
        if f.is_file() and not any(
            part.startswith(".") and part != ".gitkeep" for part in f.relative_to(root).parts
        ):
            suffixes[f.suffix or f.name] += 1
    src_bytes = {p.path: (root / p.path).read_bytes() for p in vault.pages}
    unreadable_paths = set()
    for path, raw in sorted(src_bytes.items()):
        if raw.startswith(b"\xef\xbb\xbf"):
            T("bom").add(path, example(path, 1, "BOM at file start"))
        if b"\r\n" in raw:
            T("crlf").add(path, example(path, None, "CRLF line ending"), raw.count(b"\r\n"))
        if not raw.endswith(b"\n"):
            T("no-final-newline").add(path, example(path, None, "file does not end in a line feed"))
        lines, close = raw_lines(raw)
        if close is None:
            unreadable_paths.add(path)
            continue
        fm = lines[1:close]
        if any("\t" in x for x in fm):
            T("tab-in-frontmatter").add(path)
        keys_seen: list[str] = []
        for i, line in enumerate(fm, start=2):
            if not line.strip():
                T("blank-line-in-frontmatter").add(path, example(path, i, repr(line)))
            elif line.lstrip().startswith("#"):
                T("comment-line").add(path, example(path, i, line))
            elif inline_comment(line):
                T("inline-comment").add(path, example(path, i, line))
            if line != line.rstrip():
                T("trailing-whitespace").add(path, example(path, i, repr(line)))
            if line == line.lstrip() and not line.startswith("- "):
                m = _KEY.match(line)
                if m:
                    k = m.group("k").strip("\"'")
                    keys_seen.append(k)
                    st = value_style(m.group("v"))
                    T(f"value-{st}").add(path, example(path, i, line))
                    if m.group("k")[0] in "\"'":
                        T("quoted-key").add(path, example(path, i, line))
            elif line.startswith((" ", "-")):
                b = line.lstrip()
                if b.startswith("- "):
                    T(f"list-item-{value_style(b[2:])}").add(path, example(path, i, line))
                    T(
                        "list-indent-0"
                        if line.startswith("-")
                        else f"list-indent-{len(line) - len(b)}"
                    ).add(path)
        dup = [k for k, c in Counter(keys_seen).items() if c > 1]
        for k in dup:
            T("duplicate-key").add(
                path, example(path, None, f"key {k!r} written {keys_seen.count(k)} times")
            )

    # ---- frontmatter keys: by YAML type and by page type
    key_types: dict[str, Counter] = {}
    key_pages: dict[str, set] = {}
    key_by_page_type: dict[str, Counter] = {}
    orders: dict[str, Counter] = {}
    for p in vault.pages:
        if p.frontmatter_error:
            continue
        pt = str(p.type)
        orders.setdefault(pt, Counter())[tuple(p.fields)] += 1
        for k, v in p.fields.items():
            if not isinstance(k, str):
                T("non-string-key").add(p.path, example(p.path, None, f"key {k!r}"))
            key_types.setdefault(str(k), Counter())[yaml_type(v)] += 1
            key_pages.setdefault(str(k), set()).add(p.path)
            key_by_page_type.setdefault(str(k), Counter())[pt] += 1
    order_variants = {
        pt: {
            "distinct_orders": len(c),
            "pages_off_the_most_common_order": sum(c.values()) - max(c.values()),
        }
        for pt, c in sorted(orders.items())
    }

    # ---- what the canonical writer changes: source lines with no identical output line
    removed: Counter = Counter()
    removed_pages: dict[str, set] = {}
    removed_ex: dict[str, dict] = {}
    pages_changed = 0
    fields_equal = body_equal = checked = 0
    for p in vault.pages:
        if p.frontmatter_error:
            continue
        lines, close = raw_lines(src_bytes[p.path])
        src_fm = lines[1:close]
        out_lines, oclose = raw_lines(texts[p.path])
        out_fm = out_lines[1:oclose]
        checked += 1
        if src_fm != out_fm:
            pages_changed += 1
        gone = Counter(src_fm) - Counter(out_fm)
        for line, n in sorted(gone.items()):
            c = classify_removed(line)
            removed[c] += n
            removed_pages.setdefault(c, set()).add(p.path)
            removed_ex.setdefault(c, example(p.path, None, line))
        try:
            fields_equal += yaml.safe_load("\n".join(out_fm)) == p.fields
        except yaml.YAMLError:
            pass
        body_equal += p.body == "\n".join(out_lines[oclose + 1 :])

    # ---- status (X_P)
    vals: Counter = Counter()
    missing = notstr = off_lifecycle = 0
    by_type: dict[str, Counter] = {}
    for p in vault.pages:
        if p.frontmatter_error:
            continue
        if "status" not in p.fields:
            missing += 1
            continue
        v = p.fields["status"]
        vals[repr(v)] += 1
        by_type.setdefault(str(p.type), Counter())[repr(v)] += 1
        if not isinstance(v, str):
            notstr += 1
        elif v not in TBOX.statuses:
            off_lifecycle += 1
    status = {
        "lifecycle_order_in_tbox": list(TBOX.statuses),
        "values": dict(sorted(vals.items())),
        "by_page_type": {t: dict(sorted(c.items())) for t, c in sorted(by_type.items())},
        "pages_without_status": missing,
        "pages_with_non_string_status": notstr,
        "pages_with_string_status_outside_lifecycle": off_lifecycle,
        "status_facts_in_store": rep.status_facts,
        "history_depth_per_page": 1,
    }

    # ---- bodies and links
    heads = Counter()
    n_links = n_alias = 0
    body_bytes = body_lines_n = body_crlf = 0
    for p in vault.pages:
        if p.frontmatter_error:
            continue
        body_bytes += len(p.body.encode("utf-8"))
        body_lines_n += p.body.count("\n") + 1
        n_links += len(p.body_links)
        raw_body = src_bytes[p.path]
        if b"\r\n" in raw_body:
            body_crlf += 1
        for line in p.body.split("\n"):
            m = re.match(r"^ {0,3}(#{1,6})\s+(.*?)\s*#*\s*$", line)
            if m:
                heads[
                    m.group(2).casefold()
                    if m.group(2).casefold() in ("edges told", "statements")
                    else "other-heading"
                ] += 1
        for m in re.finditer(r"\[\[([^\[\]\n]*)\]\]", p.body):
            if "|" in m.group(1):
                n_alias += 1
    store_links = len(list(g2.subjects(cv.PG.target, None)))
    bodies = {
        "pages_with_body": sum(1 for p in vault.pages if not p.frontmatter_error),
        "body_bytes": body_bytes,
        "body_lines": body_lines_n,
        "headings": dict(sorted(heads.items())),
        "body_links_read_by_scat": n_links,
        "body_links_with_alias_text": n_alias,
        "links_held_in_store": store_links,
        "link_positions_held": "each held link carries its line and column (pg:line, pg:column)",
        "pages_with_crlf": body_crlf,
        "body_text_held_in_store": False,
        "bodies_equal_to_source_when_taken_from_source": body_equal,
    }

    # ---- files not held
    unmapped: Counter = Counter()
    unmapped_bytes: Counter = Counter()
    unmapped_ex: dict[str, str] = {}
    for f in rep.unmapped_files:
        s = Path(f).suffix or Path(f).name
        unmapped[s] += 1
        unmapped_bytes[s] += (root / f).stat().st_size
        unmapped_ex.setdefault(s, f)

    return {
        "label": label,
        "root": rel(root),
        "pages": len(vault.pages),
        "non_page_md": list(vault.non_pages),
        "unreadable_pages": [list(x) for x in rep.unreadable],
        "files_by_suffix": dict(sorted(suffixes.items())),
        "files_not_held": {
            s: {"files": unmapped[s], "bytes": unmapped_bytes[s], "example": unmapped_ex[s]}
            for s in sorted(unmapped)
        },
        "config_held_at_root": (root / "scat.toml").is_file(),
        "nested_scat_toml_not_held": sorted(
            f for f in rep.unmapped_files if f.endswith("scat.toml")
        ),
        "frontmatter_pages_checked": checked,
        "frontmatter_pages_whose_lines_change": pages_changed,
        "frontmatter_fields_equal_after_conversion": fields_equal,
        "constructs": {k: cat[k].out() for k in sorted(cat)},
        "source_lines_with_no_identical_output_line": {
            c: {"lines": removed[c], "pages": len(removed_pages[c]), "example": removed_ex[c]}
            for c in sorted(removed)
        },
        "key_types": {
            k: {
                "value_types": dict(sorted(key_types[k].items())),
                "pages": len(key_pages[k]),
                "by_page_type": dict(sorted(key_by_page_type[k].items())),
            }
            for k in sorted(key_types)
        },
        "key_order": order_variants,
        "status": status,
        "bodies": bodies,
    }


# --------------------------------------------------------------------------- tables and statements


def graph_roots(root: Path) -> list[Path]:
    """The folders SCAT loads as one vault: the root, or the nested folders that carry their own scat.toml."""
    if (root / "scat.toml").is_file():
        return [root]
    subs = sorted(d for d in root.iterdir() if d.is_dir() and (d / "scat.toml").is_file())
    return subs or [root]


def table_blocks(vault: Vault) -> list[dict]:
    """Every `Edges told` table of every narrative page, with its rows as SCAT reads them."""
    out = []
    for p in vault.pages:
        if p.frontmatter_error or p.type != TBOX.table_type.slug:
            continue
        body_lines = p.body.split("\n")
        rd = scat_graph.read_table(body_lines, 1)
        out.append({"page": p, "reading": rd, "lines": body_lines})
    return out


def canonical_header() -> list[str]:
    names = TBOX.table.names
    return ["| " + " | ".join(names) + " |", "|" + "---|" * len(names)]


def padding_class(lines: list[str], canonical: list[str]) -> str:
    """canonical-spacing: single-space cells and a bare separator; aligned-columns: every line's bars at the
    same offsets; other-spacing: neither (for example `|  |` for an empty note, or padded separators)."""
    if lines == canonical:
        return "canonical-spacing"

    def bars(x: str) -> tuple[int, ...]:
        masked = re.sub(r"\[\[[^\]]*\]\]", lambda m: "x" * len(m.group(0)), x.replace("\\|", "xx"))
        return tuple(m.start() for m in re.finditer(r"\|", masked))

    if len(lines) > 1 and len({bars(x) for x in lines}) == 1:
        return "aligned-columns"
    return "other-spacing"


def row_regen(row: Any) -> tuple[str, str]:
    """(semantic regeneration of the row from node, type slug, node, note; as-written regeneration from raw cells)."""
    sem = ""
    if row.edge_type and row.from_target and row.to_target:
        sem = scat_graph.format_row(row.edge_type, row.from_target, row.to_target, row.note)
    raws = [c.raw for c in row.cells]
    asw = "| " + " | ".join(raws) + " |"
    return sem, asw.replace("|  |", "| |")


def row_cause(row: Any, sem: str) -> str:
    """Why the semantic regeneration of a row differs from the page, beyond padding."""
    if not sem:
        return "row-tells-no-edge (no from/type/to to hold)"
    et = TBOX.edge_type_named(row.edge_type)
    if row.type_text != et.verb:
        return "edge-type-spelling (written as the slug or a variant, not the verb)"
    for c in (row.cell("from"), row.cell("to")):
        if c is not None and c.raw != f"[[{c.target}]]":
            return "link-alias-text"
    return "note-text (whitespace or escaping)"


def tables_for_vault(label: str, root: Path) -> dict:
    vault = read_vault(root)
    blocks = table_blocks(vault)
    n_narr = sum(
        1 for p in vault.pages if p.type == TBOX.table_type.slug and not p.frontmatter_error
    )
    tables = rows = 0
    pad: Counter = Counter()
    pad_ex: dict[str, dict] = {}
    sep_styles: Counter = Counter()
    ill_formed = 0
    rows_wf = rows_skipped_shape = 0
    esc_pipe = alias = empty_note = type_variant = multispace = 0
    block_exact_sem = block_exact_asw = block_norm_sem = block_norm_asw = 0
    row_exact = row_pad_only = 0
    causes: Counter = Counter()
    cause_ex: dict[str, dict] = {}
    for b in blocks:
        rd = b["reading"]
        t = rd.table
        if t is None:
            continue
        tables += 1
        if not t.well_formed:
            ill_formed += 1
            continue
        src = b["lines"][t.header_line - 1 : t.last_line]
        sem_c, asw_c = canonical_header(), canonical_header()
        for row in t.rows:
            sem_r, asw_r = row_regen(row)
            asw_c.append(asw_r)
            sem_c.append(sem_r or asw_r)
        pc = padding_class(src, asw_c)
        pad[pc] += 1
        if pc not in pad_ex:
            diff = next((x for x, y in zip(src, asw_c) if x != y), "")
            pad_ex[pc] = example(b["page"].path, None, diff)
        sep_styles[
            re.sub(r"-+", "-", src[1].replace(" ", "")) + (" padded" if " " in src[1] else "")
        ] += 1
        sem_lines, asw_lines = canonical_header(), canonical_header()
        exact_sem = exact_asw = norm_sem = norm_asw = True
        if src[:2] != canonical_header():
            exact_sem = exact_asw = False
        for row in t.rows:
            rows += 1
            if row.well_formed:
                rows_wf += 1
            else:
                rows_skipped_shape += 1
            if "\\|" in row.text:
                esc_pipe += 1
            if any(
                c.target and c.raw != f"[[{c.target}]]"
                for c in (row.cell("from"), row.cell("to"))
                if c
            ):
                alias += 1
            if not row.note:
                empty_note += 1
            et = TBOX.edge_type_named(row.type_text) if row.type_text else None
            if et is not None and row.type_text != et.verb:
                type_variant += 1
            if any("  " in c.raw for c in row.cells):
                multispace += 1
            sem, asw = row_regen(row)
            asw_lines.append(asw)
            sem_lines.append(sem or asw)
            if row.text == sem:
                row_exact += 1
            elif sem and [c.raw for c in row.cells] == [
                c.raw for c in scat_graph._row(1, sem, 0).cells
            ]:
                row_pad_only += 1
            else:
                cause = row_cause(row, sem)
                causes[cause] += 1
                cause_ex.setdefault(cause, example(b["page"].path, None, row.text))
            if row.text != asw:
                exact_asw = False
            if row.text != (sem or "\0"):
                exact_sem = False
            if [c.raw for c in row.cells] != [c.raw for c in scat_graph._row(1, asw, 0).cells]:
                norm_asw = False
            if not sem or [c.raw for c in row.cells] != [
                c.raw for c in scat_graph._row(1, sem, 0).cells
            ]:
                norm_sem = False
        block_exact_sem += exact_sem and len(sem_lines) == len(src)
        block_exact_asw += exact_asw and len(asw_lines) == len(src)
        block_norm_sem += norm_sem
        block_norm_asw += norm_asw
    # statements: none in the sample; a synthetic narrative shows how they parse
    n_statements = 0
    for p in vault.pages:
        if p.type != TBOX.table_type.slug or p.frontmatter_error:
            continue
        if scat_statements.section(p.body.split("\n")):
            n_statements += 1
    return {
        "label": label,
        "narrative_pages": n_narr,
        "narratives_with_an_edges_told_table": tables,
        "tables_ill_formed": ill_formed,
        "rows": rows,
        "rows_four_cells_closed": rows_wf,
        "rows_with_wrong_shape": rows_skipped_shape,
        "table_padding": dict(sorted(pad.items())),
        "table_padding_examples": pad_ex,
        "separator_styles": dict(sorted(sep_styles.items())),
        "rows_with_escaped_pipe": esc_pipe,
        "rows_with_link_alias_text": alias,
        "rows_with_empty_note": empty_note,
        "rows_with_edge_type_not_written_as_verb": type_variant,
        "rows_with_repeated_spaces_in_a_cell": multispace,
        "narratives_with_a_statements_section": n_statements,
        "regeneration_of_well_formed_tables": {
            "from_node_type_node_note (semantic store, canonical writer)": {
                "tables_byte_identical": block_exact_sem,
                "tables_identical_cell_for_cell": block_norm_sem,
                "rows_byte_identical": row_exact,
                "rows_identical_apart_from_padding": row_pad_only,
                "rows_differing_by": {
                    k: {"rows": v, "example": cause_ex[k]} for k, v in sorted(causes.items())
                },
            },
            "raw_cells_as_written (store keeps each cell's text)": {
                "tables_byte_identical": block_exact_asw,
                "tables_identical_cell_for_cell": block_norm_asw,
            },
            "of_tables": tables - ill_formed,
        },
    }


def telling_graph(vault: Vault, base: str) -> Graph:
    """The smallest store of a vault's tables: one record per row, with a deterministic IRI (no blank nodes)."""
    g = Graph()
    g.bind("sc", SC)
    g.bind("xsd", XSD)
    pages = {p.name: p for p in vault.pages}
    for b in table_blocks(vault):
        t = b["reading"].table
        if t is None or not t.well_formed:
            continue
        pg = b["page"]
        for row in t.rows:
            if not (row.edge_type and row.from_target in pages and row.to_target in pages):
                continue
            s = cv.URIRef(f"{base}telling/{pg.path.removesuffix('.md')}/{row.n}")
            g.add((s, RDF.type, SC.Telling))
            g.add((s, SC.narrative, cv.page_iri(base, pg.path)))
            g.add((s, SC.row, Literal(row.n)))
            g.add((s, SC["from"], cv.page_iri(base, pages[row.from_target].path)))
            g.add((s, SC.edgeType, Literal(row.edge_type)))
            g.add((s, SC.to, cv.page_iri(base, pages[row.to_target].path)))
            if row.note:
                g.add((s, SC.note, Literal(row.note)))
    return g


def regen_from_graph(g: Graph, vault: Vault, base: str) -> dict[str, list[str]]:
    """Table row text per narrative path, rebuilt from the parsed store alone."""
    path_of = {cv.page_iri(base, p.path): p for p in vault.pages}
    out: dict[str, list[tuple[int, str]]] = {}
    for s in g.subjects(RDF.type, SC.Telling):

        def one(pr: Any, s: Any = s) -> Any:
            return next(iter(g.objects(s, pr)))

        n = int(one(SC.row))
        note = str(next(iter(g.objects(s, SC.note)), ""))
        row = scat_graph.format_row(
            str(one(SC.edgeType)), path_of[one(SC["from"])].name, path_of[one(SC.to)].name, note
        )
        out.setdefault(path_of[one(SC.narrative)].path, []).append((n, row))
    return {k: [r for _, r in sorted(v)] for k, v in out.items()}


def export_vs_need(label: str, root: Path) -> dict:
    """What SCAT's own RDF export holds of the tables, and what a store of the tables needs."""
    res: dict[str, Any] = {"label": label, "units": []}
    tot = Counter()
    for unit in graph_roots(root):
        loaded = scat_graph.load(unit)
        if not loaded.ok:
            res["units"].append({"unit": rel(unit), "loaded": False})
            continue
        gx = scat_rdf.build(unit)
        bn = sum(1 for s in gx.subjects(RDF.type, RDF.Statement))
        rows = sum(len(n.rows) for n in loaded.narratives)
        tellings = sum(len(e.tellings) for e in loaded.edges)
        notes = sum(1 for e in loaded.edges for t in e.tellings if t.note)
        sts = sum(len(n.statements) for n in loaded.narratives)
        st_notes = sum(1 for n in loaded.narratives for s in n.statements if s.note)
        reif_comment = sum(
            1 for s in gx.subjects(RDF.type, RDF.Statement) if (s, rdflib.RDFS.comment, None) in gx
        )
        vault = read_vault(unit)
        base = f"urn:scat:{unit.name}:"
        tg = telling_graph(vault, base)
        data = tg.serialize(format="turtle", encoding="utf-8")
        tg2 = Graph().parse(data=data, format="turtle")
        regen = regen_from_graph(tg2, vault, base)
        same_cells = same_bytes = total = 0
        for b in table_blocks(vault):
            t = b["reading"].table
            if t is None or not t.well_formed or not t.rows:
                continue
            total += 1
            kept = [r for r in t.rows if r.edge_type and r.from_target and r.to_target]
            back = regen.get(b["page"].path, [])
            same_bytes += back == [r.text for r in kept]
            same_cells += len(back) == len(kept) and all(
                [c.raw for c in scat_graph._row(1, x, 0).cells] == [c.raw for c in r.cells]
                for x, r in zip(back, kept)
            )
        stmt_preds = {
            str(p_).rsplit("#", 1)[-1].rsplit("/", 1)[-1]
            for st in gx.subjects(RDF.type, SC_STATEMENT)
            for p_ in gx.predicates(st, None)
        }
        tell_preds = {
            str(p_).rsplit("#", 1)[-1].rsplit("/", 1)[-1]
            for st in gx.subjects(RDF.type, RDF.Statement)
            for p_ in gx.predicates(st, None)
        }
        u = {
            "unit": rel(unit),
            "loaded": True,
            "rows_in_tables": rows,
            "edges": len(loaded.edges),
            "tellings_(rows_that_tell_an_edge)": tellings,
            "rows_that_tell_no_edge_(skipped_or_repeats)": rows - tellings,
            "rows_skipped_reported_by_scat": len(loaded.skipped),
            "scat_export_triples": len(gx),
            "scat_export_telling_reifications_(blank_nodes)": bn,
            "scat_export_reifications_with_the_note": reif_comment,
            "tellings_with_a_note": notes,
            "statements": sts,
            "statements_with_a_note": st_notes,
            "scat_export_predicates_on_a_telling": sorted(tell_preds),
            "scat_export_predicates_on_a_statement": sorted(stmt_preds),
            "scat_export_holds_row_number": any("row" in x.lower() for x in tell_preds),
            "scat_export_holds_statement_note": any(
                "note" in x.lower() or "comment" in x.lower() for x in stmt_preds
            ),
            "minimal_telling_store_triples": len(tg),
            "minimal_telling_store_turtle_bytes": len(data),
            "tables_regenerated_cell_for_cell_in_row_order": same_cells,
            "tables_regenerated_byte_identical": same_bytes,
            "tables_with_rows": total,
        }
        res["units"].append(u)
        for k, v in u.items():
            if isinstance(v, int) and not isinstance(v, bool):
                tot[k] += v
    res["totals"] = dict(sorted(tot.items()))
    return res


# --------------------------------------------------------------------------- synthetic probes


def probes() -> list[tuple[str, str, bytes]]:
    def page(fm: str, body: str = "Body links [[a-node]].\n") -> bytes:
        return f"---\ntype: concern\nstatus: draft\n{fm}---\n{body}".encode()

    return [
        (
            "comment-line",
            "a comment line in the frontmatter",
            page("title: T\n# an author's note\ndescription: D\n"),
        ),
        ("inline-comment", "a comment after a value", page("title: T  # keep short\n")),
        ("single-quoted", "a single-quoted value", page("title: 'It''s here'\n")),
        (
            "double-quoted-safe",
            "a double-quoted value that needs no quotes",
            page('title: "Funders meeting"\n'),
        ),
        ("flow-list", "a flow-style list", page("tags: [a, b]\n")),
        (
            "block-scalar",
            "a literal block scalar",
            page("description: |\n  line one\n  line two\n"),
        ),
        (
            "folded-scalar",
            "a folded block scalar",
            page("description: >\n  line one\n  line two\n"),
        ),
        ("duplicate-key", "the same key written twice", page("title: First\ntitle: Second\n")),
        ("quoted-key", "a quoted key", page('"title": T\n')),
        ("anchor-alias", "a YAML anchor and alias", page("a: &x [1, 2]\nb: *x\n")),
        (
            "trailing-space-blank-line",
            "trailing space and a blank line",
            page("title: T \n\ndescription: D\n"),
        ),
        ("non-ascii", "non-ASCII and emoji text", page("title: Caf\u00e9 \u2615 \u00fcber\n")),
        (
            "date-vs-string",
            "an unquoted date and a quoted date-like string",
            page('when: 2026-12-20\nlabel: "2026-12-20"\n'),
        ),
        ("boolean-key", "a key that YAML 1.1 reads as a boolean (on)", page("on: 1\n")),
        (
            "yaml-words",
            "strings that YAML would read as booleans or numbers when plain",
            page('a: "yes"\nb: "007"\nc: "null"\n'),
        ),
        ("null-value", "an empty value", page("title:\n")),
        ("list-indent-4", "a block list indented by four", page("tags:\n    - a\n    - b\n")),
        (
            "key-order",
            "keys in an unusual order",
            b"---\nstatus: draft\ntitle: T\ntype: concern\n---\nBody.\n",
        ),
        (
            "crlf-file",
            "CRLF line endings throughout",
            b"---\r\ntype: concern\r\nstatus: draft\r\ntitle: T\r\n---\r\nBody [[a-node]].\r\nSecond line.\r\n",
        ),
        (
            "bom",
            "a byte order mark at the start",
            b"\xef\xbb\xbf---\ntype: concern\nstatus: draft\n---\nBody.\n",
        ),
        (
            "no-final-newline",
            "no line feed at the end of the file",
            b"---\ntype: concern\nstatus: draft\n---\nBody.",
        ),
        (
            "status-null",
            "a status that is empty (not a string)",
            b"---\ntype: concern\nstatus:\n---\nBody.\n",
        ),
        (
            "bad-yaml",
            "frontmatter YAML that does not parse",
            b"---\ntype: concern\ntitle: [unclosed\n---\nBody.\n",
        ),
        ("no-closing-fence", "no closing --- line", b"---\ntype: concern\ntitle: T\nBody.\n"),
    ]


LOST = {
    "boolean-key": lambda s, o: (
        "the key `on` is written back as `true` (PyYAML reads `on` as the boolean True)"
        if any(x.startswith("on:") for x in s) and not any(x.startswith("on:") for x in o)
        else None
    ),
    "comment-line": lambda s, o: (
        "the comment line is dropped"
        if any(x.lstrip().startswith("#") for x in s) and not any("#" in x for x in o)
        else None
    ),
    "inline-comment": lambda s, o: (
        "the trailing comment is dropped"
        if any("#" in x for x in s) and not any("#" in x for x in o)
        else None
    ),
    "duplicate-key": lambda s, o: (
        "the first of two `title` values is gone (YAML keeps the last)"
        if sum(x.startswith("title:") for x in s) > sum(x.startswith("title:") for x in o)
        else None
    ),
}


def run_probes() -> list[dict]:
    res = []
    tmp = Path(tempfile.mkdtemp(prefix="wp2b-probes-"))
    try:
        for pid, label, data in probes():
            d = tmp / pid
            (d / "concern").mkdir(parents=True)
            (d / "concern" / f"{pid}.md").write_bytes(data)
            src = read_vault(d)
            g, rep = cv.pages_to_graph(src)
            g2 = cv.turtle_to_graph(cv.graph_to_turtle(g))
            texts = cv.graph_to_page_texts(g2, src, rep)
            outb = next(iter(texts.values()), None)
            r: dict[str, Any] = {
                "id": pid,
                "what": label,
                "synthetic": True,
                "source": data.decode("utf-8", "replace"),
            }
            if outb is None:
                r.update(verdict="lost: not a page for SCAT, nothing held", output=None)
            else:
                r["output"] = outb.decode("utf-8", "replace")
                out_dir = tmp / (pid + "-out")
                (out_dir / "concern").mkdir(parents=True)
                (out_dir / "concern" / f"{pid}.md").write_bytes(outb)
                back = read_vault(out_dir)
                a = src.pages[0] if src.pages else None
                b = back.pages[0] if back.pages else None
                sfm = raw_lines(data)
                ofm = raw_lines(outb)
                s_fm = sfm[0][1 : sfm[1]] if sfm[1] is not None else []
                o_fm = ofm[0][1 : ofm[1]] if ofm[1] is not None else []
                lost = LOST.get(pid, lambda _s, _o: None)(s_fm, o_fm)
                eol = b"\r\n" in data or data.startswith(b"\xef\xbb\xbf")
                if a is not None and a.frontmatter_error is not None:
                    v = "kept (unreadable page copied as bytes)" if outb == data else "changed"
                elif lost:
                    v = "lost: " + lost
                elif a is None or b is None or a.fields != b.fields:
                    v = "lost: fields differ after conversion"
                elif outb == data:
                    v = "kept as is (bytes identical)"
                elif eol:
                    v = "normalised: CRLF becomes LF and the BOM is dropped, body too (the digest is of the LF body, so it cannot see it)"
                else:
                    v = "normalised: same fields and body, different bytes (quoting or layout)"
                r["verdict"] = v
                r["fields_equal"] = bool(a and b and a.fields == b.fields)
                r["body_equal"] = bool(a and b and a.body == b.body)
            res.append(r)
        # a template page and a non-md file: held or not?
        d = tmp / "tmpl"
        (d / "templates").mkdir(parents=True)
        (d / "concern").mkdir()
        (d / "templates" / "concern.md").write_text(
            "---\ntype: concern\ntitle: TEMPLATE\n---\nbody\n"
        )
        (d / "concern" / "x.md").write_text("---\ntype: concern\nstatus: draft\n---\nBody.\n")
        (d / "index.base").write_text("filters: {}\n")
        v = read_vault(d)
        g, rep = cv.pages_to_graph(v)
        res.append(
            {
                "id": "template-page",
                "what": "a page in the templates folder (SCAT's reader skips it)",
                "synthetic": True,
                "pages_read": len(v.pages),
                "listed_as_not_held": rep.unmapped_files,
                "verdict": "lost: not read by SCAT, not held; listed in the converter's report only",
            }
        )
        # statements section: how SCAT reads it (no sample vault uses one)
        stm = tmp / "stm"
        (stm / "narrative").mkdir(parents=True)
        (stm / "concern").mkdir()
        (stm / "narrative" / "n.md").write_text(
            "---\ntype: narrative\nstatus: draft\n---\nA [[c1]] and [[c2]].\n\n## Statements\n\n"
            "- [[c1]] holds [[c2]]\n  Said twice at the desk.\n"
        )
        (stm / "concern" / "c1.md").write_text("---\ntype: concern\nstatus: draft\n---\n")
        (stm / "concern" / "c2.md").write_text("---\ntype: concern\nstatus: draft\n---\n")
        v = read_vault(stm)
        n = next(p for p in v.pages if p.name == "n")
        found, problems = scat_statements.parse(
            n, lambda name: "concern" if name in ("c1", "c2") else None
        )
        res.append(
            {
                "id": "statements-section",
                "what": "a Statements list with a note line (no sample vault has one)",
                "synthetic": True,
                "statements_parsed": [
                    {"nodes": list(s.nodes), "types": list(s.types), "note": s.note} for s in found
                ],
                "problems": [x.what for x in problems],
                "verdict": "lost from the store: only the body links are held, not the path, its verbs or its note",
            }
        )
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return res


# --------------------------------------------------------------------------- status hand edit


def status_hand_edit(root: Path) -> dict:
    """A hand edit of `status` on a page, converted again: what the store shows about it."""
    tmp = Path(tempfile.mkdtemp(prefix="wp2b-status-"))
    try:
        d = tmp / "v"
        shutil.copytree(root, d)
        v0 = read_vault(d)
        page = next(
            p for p in v0.pages if p.fields.get("status") == "draft" and p.type == "narrative"
        )
        g0, _ = cv.pages_to_graph(v0)
        f = d / page.path
        f.write_text(f.read_text().replace("status: draft", "status: done", 1))
        v1 = read_vault(d)
        g1, _ = cv.pages_to_graph(v1)
        sub = cv._status_iri(cv.default_base(d), page.path)
        before = sorted(str(o) for o in g0.objects(sub, cv.PX.status))
        after = sorted(str(o) for o in g1.objects(sub, cv.PX.status))
        seq0 = sorted(str(o) for o in g0.objects(sub, cv.PX.seq))
        seq1 = sorted(str(o) for o in g1.objects(sub, cv.PX.seq))
        removed = sorted(f"{s.n3()} {p.n3()} {o.n3()}" for s, p, o in (g0 - g1))
        added = sorted(f"{s.n3()} {p.n3()} {o.n3()}" for s, p, o in (g1 - g0))
        # the same edit, written as an appended record (what attributable writes would need)
        rec = cv.ProcessRecord(
            "StatusChange",
            f"{page.name}-2",
            {
                "subject": cv.Ref(page=page.path),
                "from": "draft",
                "to": "done",
                "seq": 2,
                "by": "(not on the page)",
            },
        )
        g2, _ = cv.pages_to_graph(v1, records=[rec])
        return {
            "page": page.path,
            "edit": "status: draft -> status: done (hand edit of the page)",
            "status_fact_before": {"status": before, "seq": seq0},
            "status_fact_after": {"status": after, "seq": seq1},
            "triples_removed_by_the_edit": removed,
            "triples_added_by_the_edit": added,
            "reads_as": "the same record is overwritten: seq stays 1, no previous value, no actor, no time",
            "history_kept_only_in": "git history of the page",
            "append_form_triples_for_the_same_change": sorted(
                f"{p.n3()} {o.n3()}"
                for p, o in g2.predicate_objects(cv._record_iri(cv.default_base(d), rec))
            ),
            "append_form_needs": "a write path that compares the page's status with the store's latest fact, mints "
            "StatusChange(seq+1, from, to) and takes `by` and `at` from outside the page (commit author and time)",
        }
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def body_edit_churn(root: Path) -> dict:
    """A one-line edit at the top of a body: how many store triples change (links hold line and column)."""
    tmp = Path(tempfile.mkdtemp(prefix="wp2b-churn-"))
    try:
        d = tmp / "v"
        shutil.copytree(root, d)
        v0 = read_vault(d)
        page = max(v0.pages, key=lambda p: len(p.body_links))
        g0, _ = cv.pages_to_graph(v0)
        f = d / page.path
        text = f.read_text()
        head, sep, body = text.partition("\n---\n")
        f.write_text(head + sep + "A new first line, no link in it.\n\n" + body)
        g1, _ = cv.pages_to_graph(read_vault(d))
        gone, new = g0 - g1, g1 - g0
        links = len(page.body_links)
        link_nodes = {s for s, _, _ in new if "#l/" in str(s)}
        return {
            "page": page.path,
            "edit": "two lines inserted before the first body line; no link added, removed or changed",
            "body_links_on_the_page": links,
            "triples_removed": len(gone),
            "triples_added": len(new),
            "link_nodes_touched": len(link_nodes),
            "triples_that_are_not_link_positions_or_the_body_digest": sum(
                1 for _, p_, _ in new if p_ not in (cv.PG.line, cv.PG.column, cv.PG.bodySha256)
            ),
            "reads_as": "every held link position moves; the store changes for an edit that changes no structure",
        }
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# --------------------------------------------------------------------------- the inventory


def total(per: dict[str, dict], key: str, sub: str = "occurrences") -> list[int]:
    return [per[v]["constructs"].get(key, {}).get(sub, 0) for v in LABELS]


def build_inventory(
    per: dict[str, dict], tabs: dict[str, dict], probe_res: list[dict], status_demo: dict
) -> list[dict]:
    pv = {p["id"]: p for p in probe_res}

    def lines(c: str) -> list[int]:
        return [
            per[v]["source_lines_with_no_identical_output_line"].get(c, {}).get("lines", 0)
            for v in LABELS
        ]

    def ex(c: str) -> str:
        for v in LABELS:
            e = per[v]["source_lines_with_no_identical_output_line"].get(c)
            if e:
                return f"{e['example']['page']}: {e['example']['text']}"
        return "none in the sample"

    def cex(c: str) -> str:
        for v in LABELS:
            e = per[v]["constructs"].get(c)
            if e and e["examples"]:
                x = e["examples"][0]
                return f"{x['page']}: {x['text']}"
        return "none in the sample"

    inv = []

    def add(
        cid: str,
        category: str,
        counts: list[int],
        unit: str,
        disp: str,
        note: str,
        example_text: str,
        convention: str = "",
    ) -> None:
        inv.append(
            {
                "id": cid,
                "category": category,
                "counts_by_vault": dict(zip(LABELS, counts)),
                "unit": unit,
                "disposition": disp,
                "note": note,
                "convention": convention,
                "example": example_text,
            }
        )

    nonmd = [
        sum(x["files"] for k, x in per[v]["files_not_held"].items() if k != "scat.toml")
        for v in LABELS
    ]
    nested = [len(per[v]["nested_scat_toml_not_held"]) for v in LABELS]
    add(
        "F1",
        "non-md files: Obsidian .base views and .gitkeep",
        nonmd,
        "files",
        "lost",
        "listed in the converter's report, not held; views are regenerable by hand only",
        per["koi-36"]["files_not_held"].get(".base", {}).get("example", ""),
        "a store of files must either carry them as blobs or exclude them by rule",
    )
    add(
        "F2",
        "nested scat.toml (caps, attribution)",
        nested,
        "files",
        "lost",
        "only the root's scat.toml is held; node-pages/vault is three vaults and its three configs are not held",
        (per["node-pages-210"]["nested_scat_toml_not_held"] or [""])[0],
        "one store per scat.toml root, or a config record per root",
    )
    add(
        "F3",
        "md files that are not pages (README)",
        [len(per[v]["non_page_md"]) for v in LABELS],
        "files",
        "kept",
        "listed by path only (pg:nonPage); content not held",
        (per["contracts-examples"]["non_page_md"] or [""])[0],
    )
    add(
        "F4",
        "template pages (templates folder)",
        [0, 0, 0, 0],
        "pages",
        "lost",
        pv["template-page"]["verdict"] + "; none in the sample vaults",
        "synthetic probe template-page",
        "exclude by rule, as SCAT's reader does",
    )
    add(
        "F5",
        "unreadable frontmatter",
        [len(per[v]["unreadable_pages"]) for v in LABELS],
        "pages",
        "kept",
        "held as a digest and copied as bytes (probe bad-yaml); none in the sample",
        "synthetic probe bad-yaml",
    )
    add(
        "E1",
        "byte order mark",
        total(per, "bom"),
        "files",
        "normalised",
        pv["bom"]["verdict"],
        "synthetic probe bom",
    )
    add(
        "E2",
        "CRLF line endings (whole file)",
        total(per, "crlf", "pages"),
        "pages",
        "normalised",
        pv["crlf-file"]["verdict"] + "; the body is also rewritten with LF",
        "synthetic probe crlf-file",
    )
    add(
        "E3",
        "no final newline",
        total(per, "no-final-newline", "pages"),
        "pages",
        "kept",
        "the body is taken from the source with its end as it is",
        cex("no-final-newline"),
    )
    add(
        "E4",
        "tabs, trailing whitespace, blank lines in frontmatter",
        [
            a + b + c
            for a, b, c in zip(
                total(per, "tab-in-frontmatter", "pages"),
                total(per, "trailing-whitespace", "pages"),
                total(per, "blank-line-in-frontmatter", "pages"),
            )
        ],
        "pages",
        "normalised",
        "dropped by the canonical writer; fields unchanged",
        "synthetic probe trailing-space-blank-line",
    )
    key_n = [sum(1 for _ in per[v]["key_types"]) for v in LABELS]
    add(
        "K1",
        "frontmatter keys (distinct) with typed values (str, list, map, date, bool, int, null)",
        key_n,
        "distinct keys",
        "kept",
        "every key, in page order, with its YAML type; lists and maps indexed; fields equal after conversion on "
        + ", ".join(
            f"{per[v]['frontmatter_fields_equal_after_conversion']}/{per[v]['frontmatter_pages_checked']}"
            for v in LABELS
        )
        + " pages",
        "see keys table in losses.json (key_types)",
    )
    add(
        "K3",
        "keys YAML reads as non-strings (on, yes, no, y, n)",
        total(per, "non-string-key", "pages"),
        "pages",
        "lost",
        pv["boolean-key"]["verdict"]
        + "; none in the sample (converter defect, reported not fixed)",
        "synthetic probe boolean-key",
        "quote such keys, or refuse them at read",
    )
    add(
        "K2",
        "key order within a page",
        [
            sum(d["pages_off_the_most_common_order"] for d in per[v]["key_order"].values())
            for v in LABELS
        ],
        "pages off the most common order of their type",
        "kept",
        "order is held per field (pg:order); a fixed canonical order would be a normalisation",
        "",
    )
    add(
        "Q1",
        "double-quoted values the canonical writer writes plain",
        lines("value-double-quoted"),
        "lines",
        "normalised",
        "title and description quoting is not preserved where YAML allows plain",
        ex("value-double-quoted"),
    )
    add(
        "Q2",
        "single-quoted values",
        lines("value-single-quoted")
        if any(lines("value-single-quoted"))
        else total(per, "value-single-quoted"),
        "lines",
        "normalised",
        pv["single-quoted"]["verdict"],
        cex("value-single-quoted")
        if any(total(per, "value-single-quoted"))
        else "synthetic probe single-quoted",
    )
    add(
        "Q3",
        "flow lists written inline (`[a, b]`) or lists indented other than two",
        [a + b for a, b in zip(lines("value-flow"), lines("list-indent"))],
        "lines",
        "normalised",
        "written as block lists indented by two",
        ex("value-flow")
        if any(lines("value-flow"))
        else "synthetic probe flow-list / list-indent-4",
    )
    add(
        "Q4",
        "list items quoted in the source and quoted again",
        total(per, "list-item-double-quoted"),
        "lines",
        "kept",
        'link entries such as `"[[x]]"` need quotes in YAML, so the writer quotes them too',
        cex("list-item-double-quoted"),
    )
    add(
        "Q5",
        "block scalars and anchors",
        [
            a + b
            for a, b in zip(total(per, "value-block-scalar"), total(per, "value-anchor-alias-tag"))
        ],
        "lines",
        "normalised",
        pv["block-scalar"]["verdict"] + " (multi-line text becomes one quoted string with escapes)",
        "synthetic probe block-scalar, anchor-alias",
    )
    add(
        "C1",
        "comments in the frontmatter",
        [a + b for a, b in zip(total(per, "comment-line"), total(per, "inline-comment"))],
        "lines",
        "lost",
        "YAML comments are not held and are dropped; "
        + pv["comment-line"]["verdict"]
        + "; none in the sample",
        "synthetic probes comment-line, inline-comment",
        "keep prose notes in the body, or hold comments as a field",
    )
    add(
        "C2",
        "duplicate keys",
        total(per, "duplicate-key", "pages"),
        "pages",
        "lost",
        pv["duplicate-key"]["verdict"]
        + " (YAML keeps the last; the first is gone); none in the sample",
        "synthetic probe duplicate-key",
    )
    add(
        "S1",
        "status field as X_P: one fact per page, seq 1",
        [per[v]["status"]["status_facts_in_store"] for v in LABELS],
        "pages",
        "convention",
        "the field is held as a reference to a px:StatusFact; the lifecycle order ("
        + " < ".join(TBOX.statuses)
        + ") lives in the TBox, not the store",
        "status_hand_edit in losses.json",
        "an append-only StatusChange record with seq, from, to, by, at; by and at come from outside the page",
    )
    add(
        "S2",
        "status history",
        [0, 0, 0, 0],
        "events",
        "lost",
        "a hand edit overwrites the one fact: " + status_demo["reads_as"],
        status_demo["page"] + ": " + status_demo["edit"],
        "history stays in git until a write path mints StatusChange records",
    )
    add(
        "S3",
        "status that is not a string, or outside the lifecycle",
        [
            per[v]["status"]["pages_with_non_string_status"]
            + per[v]["status"]["pages_with_string_status_outside_lifecycle"]
            for v in LABELS
        ],
        "pages",
        "kept",
        "held as an ordinary field (not an X_P fact); a non-string status gets no X_P fact",
        "",
        "decide whether an invalid status is still a process fact",
    )
    add(
        "S4",
        "pages with no status",
        [per[v]["status"]["pages_without_status"] for v in LABELS],
        "pages",
        "kept",
        "no fact; a store cannot tell 'not set' from 'not yet read' without the page",
        "",
    )
    add(
        "B1",
        "page bodies (prose)",
        [per[v]["bodies"]["body_bytes"] for v in LABELS],
        "bytes",
        "lost",
        "not held by decision OD2 (structure only): only a SHA-256 is; the pages stay needed to rebuild a page",
        "all pages",
        "pages remain the home of prose; or hold prose in the store (a D-6 hybrid option)",
    )
    add(
        "B2",
        "body links read by SCAT",
        [per[v]["bodies"]["body_links_read_by_scat"] for v in LABELS],
        "links",
        "kept",
        "target, line and column held; the line and column change on any edit above the link",
        "",
        "drop line and column from the store (they derive from the body)",
    )
    add(
        "B3",
        "links with alias text `[[a|b]]`",
        [per[v]["bodies"]["body_links_with_alias_text"] for v in LABELS],
        "links",
        "lost",
        "only the target is held; the alias lives in the body",
        "",
    )
    add(
        "B4",
        "body CRLF",
        [per[v]["bodies"]["pages_with_crlf"] for v in LABELS],
        "pages",
        "normalised",
        pv["crlf-file"]["verdict"],
        "",
    )
    ts = [tabs[v] for v in LABELS]
    add(
        "T1",
        "Edges told tables",
        [t["narratives_with_an_edges_told_table"] for t in ts],
        "tables",
        "lost",
        "the converter holds no table content; the edges exist only in the body; SCAT's export holds tellings but not row order (see TR)",
        "see tables in losses.json",
        "a telling record per row, with row number (see TR)",
    )
    add("T2", "table rows", [t["rows"] for t in ts], "rows", "lost", "as T1", "")
    pex = next(
        (t["table_padding_examples"] for t in ts if "other-spacing" in t["table_padding_examples"]),
        {},
    )
    add(
        "T3",
        "table spacing that is not the canonical writer's (aligned columns; `|  |` for an empty note)",
        [
            t["table_padding"].get("aligned-columns", 0)
            + t["table_padding"].get("other-spacing", 0)
            for t in ts
        ],
        "tables",
        "normalised",
        "a canonical writer pads one way (single space, `| |` for an empty cell); the author's spacing is not held",
        (pex.get("other-spacing") or {}).get("text", "")
        and f"{pex['other-spacing']['page']}: {pex['other-spacing']['text']}",
    )
    add(
        "T4",
        "link alias text in table cells",
        [t["rows_with_link_alias_text"] for t in ts],
        "rows",
        "convention",
        "a semantic row (node, type, node, note) regenerates without the alias; keep each cell's text as written, or accept normalisation",
        "",
        "store raw cell text, or drop aliases on write",
    )
    add(
        "T5",
        "edge type not written as the verb",
        [t["rows_with_edge_type_not_written_as_verb"] for t in ts],
        "rows",
        "convention",
        "the slug and the verb both read; the writer picks the verb",
        "",
        "write the verb; accept the change",
    )
    add(
        "T6",
        "escaped pipes in cells",
        [t["rows_with_escaped_pipe"] for t in ts],
        "rows",
        "kept",
        "a note with `|` regenerates with `\\|` as SCAT's own writer does",
        "",
    )
    add(
        "T7",
        "rows that tell no edge (shape, repeats, bad ends)",
        [t["rows_with_wrong_shape"] for t in ts],
        "rows",
        "lost",
        "no from/type/to to hold; SCAT reports them, the store has no place for them",
        "",
        "keep the table in the page; the store holds only the rows that tell an edge",
    )
    stm = pv["statements-section"]
    add(
        "ST1",
        "Statements sections (paths with verbs and notes)",
        [t["narratives_with_a_statements_section"] for t in ts],
        "narratives",
        "lost",
        stm["verdict"] + "; none in the sample vaults",
        "synthetic probe statements-section: " + json.dumps(stm["statements_parsed"]),
        "a Statement record with ordered nodes and types, and the note",
    )
    return inv


# --------------------------------------------------------------------------- main


def print_inventory(inv: list[dict]) -> None:
    print("\nLOSS INVENTORY (occurrences per vault: " + " | ".join(LABELS) + ")\n")
    for r in inv:
        c = " | ".join(str(r["counts_by_vault"][v]) for v in LABELS)
        print(f"{r['id']:>3}  {r['disposition']:<10} {c:<22} {r['unit']:<12} {r['category']}")
        print(f"       {r['note']}")
        if r["convention"]:
            print(f"       convention: {r['convention']}")
        if r["example"]:
            print(f"       example: {r['example'][:170]}")


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    per = {label: scan_vault(label, root) for label, root in VAULTS}
    tabs = {label: tables_for_vault(label, root) for label, root in VAULTS}
    exports = {label: export_vs_need(label, root) for label, root in VAULTS}
    probe_res = run_probes()
    status_demo = status_hand_edit(SCAT / "contracts" / "examples")
    churn_demo = body_edit_churn(SCAT / "research" / "range" / "koi" / "vault")
    inv = build_inventory(per, tabs, probe_res, status_demo)
    result = {
        "script": "losses.py",
        "rdflib": rdflib.__version__,
        "vaults": {v: {"root": rel(r), "pages": per[v]["pages"]} for v, r in VAULTS},
        "inventory": inv,
        "per_vault": per,
        "tables": tabs,
        "table_content_in_the_store": exports,
        "synthetic_probes": probe_res,
        "status_hand_edit": status_demo,
        "body_edit_churn": churn_demo,
    }
    (OUT / "losses.json").write_text(
        json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    print(
        "WP2b-U3 losses: structure-only store, canonical-form converter (convert.py), rdflib",
        rdflib.__version__,
    )
    for v, r in VAULTS:
        p = per[v]
        print(
            f"  {v}: {p['pages']} pages ({rel(r)}); frontmatter fields equal after conversion on {p['frontmatter_fields_equal_after_conversion']} of {p['frontmatter_pages_checked']} pages; {p['frontmatter_pages_whose_lines_change']} pages have frontmatter lines that change"
        )
    print_inventory(inv)

    print("\nSOURCE FRONTMATTER LINES WITH NO IDENTICAL OUTPUT LINE, BY CAUSE (lines / pages)")
    causes = sorted(
        {c for v in LABELS for c in per[v]["source_lines_with_no_identical_output_line"]}
    )
    for c in causes:
        print(
            f"  {c:<26}"
            + "  ".join(
                f"{per[v]['source_lines_with_no_identical_output_line'].get(c, {}).get('lines', 0)}/{per[v]['source_lines_with_no_identical_output_line'].get(c, {}).get('pages', 0)}"
                for v in LABELS
            )
        )

    print("\nTABLES: regeneration of well-formed Edges told tables from the store")
    for v in LABELS:
        t = tabs[v]
        rg = t["regeneration_of_well_formed_tables"]
        sem = rg["from_node_type_node_note (semantic store, canonical writer)"]
        asw = rg["raw_cells_as_written (store keeps each cell's text)"]
        differing = {k: x["rows"] for k, x in sem["rows_differing_by"].items()}
        print(
            f"  {v}: {t['narratives_with_an_edges_told_table']} tables, {t['rows']} rows, padding {t['table_padding']}; "
            f"semantic store: rows {sem['rows_byte_identical']} byte-identical, {sem['rows_identical_apart_from_padding']} padding only; {sem['tables_byte_identical']} tables byte-identical, {sem['tables_identical_cell_for_cell']} cell-for-cell, rows differing {differing}; "
            f"raw-cell store: {asw['tables_byte_identical']} byte-identical, {asw['tables_identical_cell_for_cell']} cell-for-cell of {rg['of_tables']}"
        )
    print("\nWHAT SCAT'S RDF EXPORT HOLDS OF THE TABLES, AND WHAT A STORE OF THEM NEEDS")
    for v in LABELS:
        for u in exports[v]["units"]:
            if not u["loaded"]:
                print(f"  {u['unit']}: SCAT refuses to load it")
                continue
            print(
                f"  {u['unit']}: rows {u['rows_in_tables']}, edges {u['edges']}, tellings {u['tellings_(rows_that_tell_an_edge)']}, "
                f"rows telling no edge {u['rows_that_tell_no_edge_(skipped_or_repeats)']}; export {u['scat_export_triples']} triples with "
                f"{u['scat_export_telling_reifications_(blank_nodes)']} blank-node reifications and no row number; "
                f"minimal telling store {u['minimal_telling_store_triples']} triples / {u['minimal_telling_store_turtle_bytes']} bytes, "
                f"{u['tables_regenerated_cell_for_cell_in_row_order']}/{u['tables_with_rows']} tables regenerate cell-for-cell in row order, {u['tables_regenerated_byte_identical']} byte-identical"
            )
    print(
        "\nSYNTHETIC PROBES (no occurrence in the sample vaults; scratch pages through convert.py)"
    )
    for r in probe_res:
        print(f"  {r['id']:<26} {r['verdict']}")
    print("\nSTATUS HAND EDIT (contracts examples, scratch copy)")
    s = status_demo
    print(f"  {s['page']}: {s['edit']}")
    print(f"  status fact before {s['status_fact_before']}, after {s['status_fact_after']}")
    print(f"  triples removed {s['triples_removed_by_the_edit']}")
    print(f"  triples added   {s['triples_added_by_the_edit']}")
    print(f"  {s['reads_as']}")
    print(f"  as an appended record: {s['append_form_triples_for_the_same_change']}")
    print(f"  needs: {s['append_form_needs']}")
    c = churn_demo
    print("\nBODY EDIT CHURN (koi, scratch copy)")
    print(
        f"  {c['page']} ({c['body_links_on_the_page']} links): {c['edit']}: "
        f"{c['triples_removed']} triples removed, {c['triples_added']} added, "
        f"{c['triples_that_are_not_link_positions_or_the_body_digest']} of the added are not link positions or the body digest"
    )
    print(f"\nwrote {rel(OUT / 'losses.json')}")
    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(HERE))
    sys.exit(main())
