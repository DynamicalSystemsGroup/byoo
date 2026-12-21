"""where-used: where one node page is used, so a coder can split it in two or move detail out of it. Writes nothing.

For each narrative (and node page) that links the page it gives every link (file, line) and, for a narrative, every
`Edges told` row that names the page. The coder assigns each narrative to the page or to a new page and edits by
hand. A contributor page is never listed. The output notes the layer's cap; a cap refuses nothing.
"""

from dataclasses import dataclass
from pathlib import Path

from scat_tools import coupling
from scat_tools.graph import load
from scat_tools.ops.common import open_vault
from scat_tools.ops.merge import (
    NARRATIVE,
    error_refusals,
    link_pages_of,
    linking_pages,
    resolve_node,
)
from scat_tools.ops.result import Result, reports_mode
from scat_tools.process import instance as process_instance

OP = "where-used"


@dataclass(frozen=True)
class UsedPage:
    file: str
    name: str
    type: str
    status: str | None
    links: tuple[tuple[int, int], ...]  # (line, column) of each link
    rows: tuple[
        tuple[int, int, str], ...
    ]  # (row number, line, text) of each row that names the page

    def to_dict(self) -> dict:
        return {
            "file": self.file,
            "name": self.name,
            "type": self.type,
            "status": self.status,
            "links": [{"line": ln, "column": c} for ln, c in self.links],
            "rows": [{"row": n, "line": ln, "text": t} for n, ln, t in self.rows],
        }


@dataclass(frozen=True)
class WhereUsed(Result):
    node: str = ""
    node_type: str = ""
    pages: tuple[UsedPage, ...] = ()

    def to_dict(self) -> dict:
        out = super().to_dict()
        if self.ok:
            out["node"] = self.node
            out["node_type"] = self.node_type
            out["pages"] = [p.to_dict() for p in self.pages]
        return out

    def lines(self) -> list[str]:
        if self.refused:
            return super().lines()
        links = sum(len(p.links) for p in self.pages)
        rows = sum(len(p.rows) for p in self.pages)
        out = [
            (
                f"where used: `{self.node}` ({self.node_type}) in {len(self.pages)} "
                f"page{'' if len(self.pages) == 1 else 's'}: {links} link{'' if links == 1 else 's'}, "
                f"{rows} row{'' if rows == 1 else 's'}; nothing is written"
            )
        ]
        for p in self.pages:
            at = ", ".join(str(ln) for ln, _ in p.links)
            out.append(f"  {p.file} ({p.type}, {p.status}): links at line {at}")
            out += [f"    row {n}, line {ln}: {t.strip()}" for n, ln, t in p.rows]
        out += [f"note: {n}" for n in self.notes]
        return out


@reports_mode
def where_used(a: str, *, root: str | Path = ".") -> Result:
    """Every place node page `a` is used: each page that links it, with the links and rows. Writes nothing."""
    vault, bad = open_vault(OP, root)
    if bad:
        return bad
    page, refusal = resolve_node(OP, vault, a)
    if refusal:
        return Result(OP, refused=(refusal,))
    pages, contributors = linking_pages(
        vault, page.name
    )  # contributor pages are never listed as places
    if bad := error_refusals(vault, {page.path} | {p.path for p in pages}):
        return Result(OP, refused=tuple(bad))
    graph = load(root)
    narratives = {n.path: n for n in graph.narratives}
    out = []
    for p in pages:
        n = narratives.get(p.path)
        rows = tuple(
            (r.n, r.line, r.text)
            for r in (n.rows if n else ())
            if any(page.name in c.links for c in r.cells)
        )
        links = tuple((link.line, link.column) for link in p.links if link.target == page.name)
        out.append(UsedPage(p.path, p.name, p.type, p.fields.get("status"), links, rows))
    notes = [
        (
            f"you assign each narrative to `{page.name}` or to a new page: make the new page with "
            f"`scat stub <name> --type {page.type}`, then edit each link and row by hand"
        )
    ]
    people = sorted({c.path for c, _ in contributors})
    if people:
        notes.append(
            "a contributor page links this page and is never changed by the tool: "
            + ", ".join(people)
        )
    links = link_pages_of(vault, page.name)
    if links:
        notes.append(
            "link pages for this node (their `node` field names it): "
            + ", ".join(p.path for p in links)
        )
    top, reopen = process_instance.TOP, coupling.reopened()  # as the edge operations read them
    done = [p.name for p in out if p.type == NARRATIVE and p.status == top]
    if done:
        notes.append(
            f"merge and rename keep {top} narratives {top}; to edit a {top} narrative by hand, "
            f"set it to {reopen} first: " + ", ".join(done)
        )
    cap = vault.config.caps.get(page.type)
    if cap is not None:
        have = len(vault.of_type(page.type))
        notes.append(
            f"the vault's cap for {page.type} pages: cap {cap}, now {have}"
            + (
                "; the check warns when a layer is over its cap, a planning figure"
                if have + 1 > cap
                else ""
            )
        )
    return WhereUsed(OP, notes=tuple(notes), node=page.name, node_type=page.type, pages=tuple(out))
