"""WP5e-U2: the SCAT side of the classification run (runs in SCAT's environment; read only).

    uv run --frozen --package scat-tools python docs/rule-form/scat_side.py OUT.json

For each probe vault (a clean vault with one thing changed, see PROBES) it writes: the findings SCAT's check
functions make for the eight rules (the oracle), and the records graph in two forms:

- `today`: the graph the stand-in loader (`tests/domain/scat_stand_in.py`) builds, unchanged;
- `facts`: that graph plus the facts the eight need and the stand-in does not state (L7 to L13 of
  `classification.md`). The facts are raw: positions, texts, counts, the entries of a folder, the entries of a
  parsed file, the tokens of a statement. A verdict is added only where a parser rejects the source (L7 line of a
  front matter error, L9 `configParse`, L12 the statements the grammar accepts), and `classification.md` says so.

Nothing here is imported by the base or by SCAT, and no shape is merged into `rules.shacl`.
"""

import itertools
import json
import sys
import tempfile
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tests" / "domain"))
sys.path.insert(0, str(ROOT / "packages" / "scat-tools" / "tests" / "checks"))

import helpers as H
import scat_stand_in
from rdflib import Literal
from scat_tools import statements
from scat_tools.checks import check_vault
from scat_tools.checks.ctx import NODE_TYPES, Ctx
from scat_tools.graph import _cells
from scat_tools.vault import blank_code, read_vault

REC = scat_stand_in.REC
EIGHT = {
    "SCAT-CAP-CONFIG",
    "SCAT-FM-PARSE",
    "SCAT-FM-SHAPE",
    "SCAT-NARRATIVE-PARTS",
    "SCAT-OLD-SHAPE",
    "SCAT-STATEMENT",
    "SCAT-TABLE-HEADER",
    "SCAT-TABLE-ROW",
}
DESK = H.DESK
GOOD_ACCOUNT = "The [[staff]] on the desk said [[safe-handling|safe handling]] matters.\n"
GOOD_ROW = H.row("holds", "staff", "safe-handling")
GOOD_ITEMS = (
    "- [[staff]] holds [[safe-handling]] reinforces [[quick-checkout]] is addressed by [[self-checkout]]",
    "  Said at the desk.",
    "- [[borrowers]] holds [[quick-checkout]]",
)

# ---- the probes: name -> (files changed, paths removed). Every probe starts from SCAT's clean vault (`base()`).

PROBES: dict[str, tuple[dict[str, str], tuple[str, ...]]] = {"control": ({}, ())}


def probe(name, files=None, remove=()):
    PROBES[name] = (files or {}, tuple(remove))


def narrow(status, section):
    return {DESK: H.narrative(status=status, section=section, account=GOOD_ACCOUNT)}


def stated(status, *items):
    return {DESK: H.narrative(status=status, section="## Statements\n\n" + "\n".join(items) + "\n")}


# SCAT-FM-PARSE: a YAML error (with a line), a missing closing line, a front matter that is not a mapping
probe(
    "fm-parse",
    {
        "stakeholder/broken.md": '---\ntype: stakeholder\ntitle: ["unclosed\n---\nBody.\n',
        "concern/open.md": '---\ntype: concern\ntitle: "Open"\n',
        "concern/list.md": "---\n- a\n- b\n---\nBody.\n",
    },
)
# SCAT-FM-SHAPE
probe(
    "fm-shape-1",
    {
        "stakeholder/staff.md": H.doc("stakeholder", "Staff").replace(
            'title: "Staff"', 'title: ["Staff"]'
        ),
        "concern/safe-handling.md": H.doc("concern", "Safe handling").replace(
            "status: done", "status: 3"
        ),
        "affordance/briefing.md": H.doc("affordance", "Briefing", extra="description: {a: b}"),
        "stakeholder/typed.md": "---\ntype: [stakeholder]\nstatus: done\ntitle: T\n---\n",
    },
)
LIST_FIELD = {
    "narrative/a.md": H.narrative("A", extra="").replace(
        'description: "D"', 'description: "D"\nattributed_to: "[[ada]]"'
    ),
    "narrative/b.md": H.narrative("B").replace(
        'description: "D"', 'description: "D"\nattributed_to: [[ada-quill]]'
    ),
    "narrative/c.md": H.narrative("C").replace(
        'description: "D"', 'description: "D"\nattributed_to: ["[[ada]]", 3]'
    ),
    "narrative/d.md": H.narrative("D").replace(
        'description: "D"', 'description: "D"\nattributed_to: ["[[ada]]"]'
    ),
}
probe(
    "fm-shape-2", {**LIST_FIELD, "scat.toml": "attribution = 'optional'\n[caps]\nstakeholder = 3\n"}
)
probe("fm-shape-2-off", LIST_FIELD)  # mode disallowed: the field is not judged for its shape
# SCAT-OLD-SHAPE: each old thing alone, then all of them together
OLD_PAGE = (
    '---\ntype: narrative\nstatus: draft\ntitle: "Desk"\ntimeframe: past\n---\nA short account.\n'
)
probe("old-1", {"narrative/old.md": OLD_PAGE})
probe(
    "old-2",
    {"stakeholder/g.md": H.doc("stakeholder", "G").replace("type: stakeholder", "type: group")},
)
probe("old-3", {"group/readme.txt": "x\n"})
probe("old-4", {"index/group.base": "filters:\n"})
probe(
    "old-5",
    {
        "scat.toml": "attribution = 'disallowed'\nstakeholder_group_cap = 3\n[caps]\nstakeholder = 3\n"
    },
)
probe(
    "old-all",
    {
        "narrative/old.md": OLD_PAGE,
        "stakeholder/g.md": H.doc("stakeholder", "G").replace("type: stakeholder", "type: group"),
        "stakeholder/h.md": H.doc("stakeholder", "H").replace("type: stakeholder", "type: group"),
        "group/readme.txt": "x\n",
        "index/group.base": "filters:\n",
        "scat.toml": "attribution = 'disallowed'\nstakeholder_group_cap = 3\n[caps]\nstakeholder = 3\n",
    },
)
# SCAT-CAP-CONFIG
probe("cap-1", remove=("scat.toml",))
probe("cap-2", {"scat.toml": "attribution = [\n"})
probe("cap-3", {"scat.toml": "attribution = 'disallowed'\ncaps = 3\n"})
probe(
    "cap-4",
    {
        "scat.toml": "attribution = 'disallowed'\n[caps]\nstakeholder = 0\nconcern = \"3\"\n"
        "affordance = true\ntechnology = 2.5\n"
    },
)
# the by-status rules run at each status the severity depends on
for st in ("draft", "done"):
    # SCAT-TABLE-HEADER
    probe(
        f"header-names@{st}",
        narrow(st, H.table(GOOD_ROW, header="| from | kind | to | note |")),
    )
    probe(
        f"header-order@{st}",
        narrow(st, H.table(GOOD_ROW, header="| from | to | type | note |")),
    )
    probe(f"header-sep-row@{st}", narrow(st, H.table(GOOD_ROW, sep=None)))
    probe(f"header-sep-alone@{st}", narrow(st, H.table(header=H.HEADER, sep=None)))
    probe(
        f"header-both@{st}",
        narrow(st, H.table(GOOD_ROW, header="| from | kind | to | note |", sep="| a | b |")),
    )
    # SCAT-TABLE-ROW
    probe(
        f"row-unclosed@{st}",
        narrow(st, H.table(GOOD_ROW, "| [[staff]] | holds | [[safe-handling]] | n")),
    )
    probe(
        f"row-extra@{st}",
        narrow(st, H.table(GOOD_ROW, "| [[staff]] | holds | [[safe-handling]] | n | extra |")),
    )
    probe(
        f"row-missing-note@{st}",
        narrow(st, H.table(GOOD_ROW, "| [[staff]] | holds | [[safe-handling]] |")),
    )
    probe(
        f"row-missing-note-unclosed@{st}",
        narrow(st, H.table(GOOD_ROW, "| [[staff]] | holds | [[safe-handling]]")),
    )
    probe(f"row-too-few@{st}", narrow(st, H.table(GOOD_ROW, "| [[staff]] | holds |")))
    # SCAT-STATEMENT
    for name, item in {
        "one-link": "- [[borrowers]]",
        "outer-text": "- words [[staff]] holds [[safe-handling]]",
        "not-node": "- [[staff]] holds [[nowhere]]",
        "not-node-two": "- [[nowhere-a]] holds [[nowhere-b]]",
        "not-node-page": "- [[staff]] holds [[desk-day]]",
        "bad-verb": "- [[staff]] cares for [[safe-handling]]",
        "bad-join": "- [[staff]] is addressed by [[safe-handling]]",
        "layer-jump": "- [[staff]] holds [[self-checkout]]",
        "same-page": "- [[safe-handling]] reinforces [[safe-handling]]",
        "conflict": "- [[safe-handling]] reinforces [[quick-checkout]] pulls against [[safe-handling]]",
    }.items():
        probe(f"stmt-{name}@{st}", stated(st, *GOOD_ITEMS, item))
    probe(f"stmt-good@{st}", stated(st, *GOOD_ITEMS))
# SCAT-NARRATIVE-PARTS (a warning at any status)
CONCERNS = {f"concern/c{i}.md": H.doc("concern", f"C{i}") for i in range(1, 7)}
probe(
    "parts-two",
    stated(
        "done", "- [[staff]] holds [[safe-handling]]", "- [[borrowers]] holds [[quick-checkout]]"
    ),
)
probe(
    "parts-one",
    stated("done", "- [[staff]] holds [[safe-handling]]", "- [[staff]] holds [[quick-checkout]]"),
)
# another narrative joins the two parts: connected in the vault, two parts in the narrative
probe(
    "parts-cross",
    {
        **stated(
            "done",
            "- [[staff]] holds [[safe-handling]]",
            "- [[borrowers]] holds [[quick-checkout]]",
        ),
        H.KIOSK: H.narrative(
            "Kiosk pitch",
            status="done",
            section="## Statements\n\n- [[safe-handling]] reinforces [[quick-checkout]]\n",
        ),
    },
)
# one part, but only through a chain of five hops written out of order
probe(
    "parts-chain",
    {
        **CONCERNS,
        **stated(
            "done",
            "- [[c1]] reinforces [[c2]]",
            "- [[c3]] reinforces [[c4]]",
            "- [[c5]] reinforces [[c6]]",
            "- [[c2]] reinforces [[c3]]",
            "- [[c4]] reinforces [[c5]]",
        ),
    },
)
# three parts, the third written between the first two: the finding names the second part's first statement
probe(
    "parts-three",
    {
        **CONCERNS,
        **stated(
            "done",
            "- [[c1]] reinforces [[c2]]",
            "- [[c3]] reinforces [[c4]]",
            "- [[c2]] reinforces [[c1]]",
            "- [[c5]] reinforces [[c6]]",
        ),
    },
)
# a chain of seven hops written in reverse and out of order: one part (the shape must reach 7 hops)
CONCERNS8 = {f"concern/c{i}.md": H.doc("concern", f"C{i}") for i in range(1, 9)}
probe(
    "parts-rev7",
    {
        **CONCERNS8,
        **stated("done", *[f"- [[c{i + 1}]] reinforces [[c{i}]]" for i in (7, 5, 3, 1, 2, 4, 6)]),
    },
)
# a chain that needs five hops to join, and a hop of another narrative that joins two of its parts: two parts
probe(
    "parts-chain-cross",
    {
        **CONCERNS8,
        **stated(
            "done",
            "- [[c1]] reinforces [[c2]]",
            "- [[c3]] reinforces [[c4]]",
            "- [[c5]] reinforces [[c6]]",
            "- [[c2]] reinforces [[c3]]",
            "- [[c4]] reinforces [[c5]]",
            "- [[c7]] reinforces [[c8]]",
        ),
        H.KIOSK: H.narrative(
            "Kiosk pitch",
            status="done",
            section="## Statements\n\n- [[c6]] reinforces [[c7]]\n",
        ),
    },
)
# two narratives, each of one part, telling hops between the same pages
probe(
    "parts-two-narratives",
    {
        **stated("done", "- [[staff]] holds [[safe-handling]]"),
        H.KIOSK: H.narrative(
            "Kiosk pitch",
            status="done",
            section="## Statements\n\n- [[staff]] holds [[safe-handling]]\n",
        ),
    },
)

# ---- the oracle


def oracle(vault) -> list[list]:
    out = []
    for p in check_vault(vault).problems:
        if p.rule in EIGHT:
            out.append([p.rule, p.file, p.where, p.severity, p.line, p.column, p.repeat])
    return sorted(out, key=str)


# ---- the facts the stand-in does not state


def typed_literal(value) -> Literal:
    return Literal(value) if isinstance(value, bool | int | float | str) else Literal(str(value))


def toml_kind(value) -> str:
    return {bool: "boolean", int: "integer", float: "float", str: "string", dict: "table"}.get(
        type(value), type(value).__name__
    )


def extra_facts(g, vault, root: Path) -> None:
    ctx = Ctx(vault, None)
    ids = scat_stand_in.Ids()
    v = ids.vault
    # L7: the line a front matter error names
    for page in vault.pages:
        e = page.frontmatter_error
        if e is not None and e.line is not None:
            g.add((ids.page(page.path), REC.frontmatterErrorLine, Literal(e.line)))
    # L8: the entries of the vault folder, two levels down (a folder ends with a slash)
    for p in sorted(root.rglob("*")):
        rel = p.relative_to(root)
        if len(rel.parts) > 2 or any(part.startswith(".") for part in rel.parts):
            continue
        g.add((v, REC.hasEntry, Literal(rel.as_posix() + ("/" if p.is_dir() else ""))))
    # L9: scat.toml as a parser reads it: did it parse, its top-level keys, the kind of `caps`, its entries
    cfg = root / "scat.toml"
    if cfg.is_file():
        try:
            data = tomllib.loads(cfg.read_bytes().decode("utf-8", errors="replace"))
        except tomllib.TOMLDecodeError:
            g.add((v, REC.configParse, Literal("invalid")))
        else:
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
    for page in vault.pages:
        reading = ctx.reading(page)
        if reading is None:
            continue
        n = ids.page(page.path)
        table = reading.table
        # L10: the layout of the table: header cells, the cells of the line after the header, each row's count
        if table is not None:
            g.add((n, REC.tableHeaderLine, Literal(table.header_line)))
            g.add((n, REC.tableHeaderColumn, Literal(table.header_column)))
            for i, cell in enumerate(table.header):
                c = ids._node("hcell", f"{page.path}:{i}")
                g.add((c, scat_stand_in.RDF.type, REC.HeaderCell))
                g.add((c, REC.inPage, n))
                g.add((c, REC.at, Literal(i)))
                g.add((c, REC.cellText, Literal(cell.text)))
            if table.last_line > table.header_line:
                line = page.body.split("\n")[table.header_line + 1 - page.body_line]
                for i, cell in enumerate(_cells(line, table.header_line + 1)[0]):
                    c = ids._node("scell", f"{page.path}:{i}")
                    g.add((c, scat_stand_in.RDF.type, REC.SeparatorCell))
                    g.add((c, REC.inPage, n))
                    g.add((c, REC.at, Literal(i)))
                    g.add((c, REC.cellText, Literal(cell.text)))
            for row in table.rows:
                rn = ids.row(page.path, row.n)
                g.add((rn, REC.cellCount, Literal(len(row.cells))))
                g.add((rn, REC.closed, Literal(row.closed)))
        # L11: the items of the Statements section, their links and the words between them
        lines = blank_code(page.body).split("\n")
        found = statements.section(lines)
        for i in range(*found) if found else ():
            m = statements._ITEM.match(lines[i])
            if not m or m.group(1):
                continue
            item, line_no = m.group(2), page.body_line + i
            node = ids._node("stmt", f"{page.path}:{line_no}")
            links = list(statements._LINK.finditer(item))
            g.add((node, scat_stand_in.RDF.type, REC.StatementItem))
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
                g.add((ln, scat_stand_in.RDF.type, REC.ItemLink))
                g.add((ln, REC.linkOf, node))
                g.add((ln, REC.pos, Literal(k)))
                if name is not None:
                    g.add((ln, REC.linkName, Literal(name)))
                    g.add((ln, REC.reaches, scat_stand_in.resolve(ctx, ids, name)))
            for k, (a, b) in enumerate(itertools.pairwise(links)):
                hn = ids._node("shop", f"{page.path}:{line_no}:{k}")
                g.add((hn, scat_stand_in.RDF.type, REC.Hop))
                g.add((hn, REC.hopOf, node))
                g.add((hn, REC.fromLink, link_nodes[k]))
                g.add((hn, REC.toLink, link_nodes[k + 1]))
                g.add((hn, REC.word, Literal(" ".join(item[a.end() : b.start()].split()))))

        # L12: the statements the grammar accepts, each with its hops between pages as the narrative tells them (an
        # occurrence of a page in a narrative is a node of its own)
        def type_of(name, ctx=ctx):
            f = ctx.vault.by_name.get(name, ())
            if len(f) != 1 or f[0].frontmatter_error is not None:
                return None
            kind = ctx.type_key(f[0])
            return kind if kind in NODE_TYPES else None

        def occurrence(name, n=n, page=page, ctx=ctx):
            """The page as this narrative tells it: one node for each (narrative, page), so that a path over the
            hops cannot leave the narrative that tells them."""
            target = scat_stand_in.resolve(ctx, ids, name)
            occ = ids._node("occ", f"{page.path}|{target}")
            g.add((occ, scat_stand_in.RDF.type, REC.Occurrence))
            g.add((occ, REC.occurrenceIn, n))
            g.add((occ, REC.occurrenceOf, target))
            return occ

        accepted, _ = statements.parse(page, type_of)
        for s in accepted:
            sn = ids._node("stat", f"{page.path}:{s.line}")
            g.add((sn, scat_stand_in.RDF.type, REC.Statement))
            g.add((sn, REC.inNarrative, n))
            g.add((sn, REC.line, Literal(s.line)))
            g.add((sn, REC.n, Literal(s.n)))
            for k, (a, b) in enumerate(zip(s.nodes, s.nodes[1:])):
                hn = ids._node("thop", f"{page.path}:{s.line}:{k}")
                g.add((hn, scat_stand_in.RDF.type, REC.ToldHop))
                g.add((hn, REC.inStatement, sn))
                g.add((hn, REC.hopFrom, occurrence(a)))
                g.add((hn, REC.hopTo, occurrence(b)))


def main(out_path: str) -> None:
    out = {}
    tmp = Path(tempfile.mkdtemp(prefix="rule-form-"))
    for name, (files, remove) in PROBES.items():
        root = tmp / name
        merged = H.base()
        merged.update(files)
        for r in remove:
            merged.pop(r)
        for rel, text in merged.items():
            p = root / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf-8")
        vault = read_vault(root)
        today = scat_stand_in.records(vault)
        facts = scat_stand_in.records(vault)
        extra_facts(facts, vault, root)
        scat_stand_in.old_shape_facts(
            facts, vault, scat_stand_in.Ids()
        )  # L13, added in the WP5e-U5 review
        out[name] = {
            "oracle": oracle(vault),
            "today": today.serialize(format="nt"),
            "facts": facts.serialize(format="nt"),
        }
    Path(out_path).write_text(json.dumps(out))


if __name__ == "__main__":
    main(sys.argv[1])
