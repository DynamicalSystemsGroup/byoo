"""link-page: make the optional page for one narrative's account of one node, with room for notes.

`link_page(narrative, node)` writes `link/<name>.md` with the two frontmatter links and an empty body. The page is
optional: nothing requires it, and no check fires because it is absent. The operation refuses, writing nothing, when
the check's rule for a link page (SCAT-LINKPAGE) would fire on the page it would make: the narrative or the node
does not exist, or the narrative does not tell the node. It never writes an existing page.
"""

from pathlib import Path

from scat_tools import statements
from scat_tools.graph import read_table
from scat_tools.ops.common import find_page, open_vault, taken_names
from scat_tools.ops.names import derive_name
from scat_tools.ops.result import Refusal, Result, reports_mode
from scat_tools.ops.stub import write_new
from scat_tools.tbox import LINK_TYPE, TBOX
from scat_tools.vault import Page, entry_target

OP = "link-page"
FOLDER = LINK_TYPE
NARRATIVE = TBOX.table_type.slug


def link_text(narrative: str, node: str) -> str:
    """The empty link page: the two links, and no body."""
    return f'---\ntype: {LINK_TYPE}\nnarrative: "[[{narrative}]]"\nnode: "[[{node}]]"\n---\n'


def _existing(vault, narrative: Page, node: Page) -> list[Page]:
    return [
        p
        for p in vault.pages
        if p.type == LINK_TYPE
        and isinstance(p.fields.get("narrative"), str)
        and isinstance(p.fields.get("node"), str)
        and entry_target(p.fields["narrative"]) == narrative.name
        and entry_target(p.fields["node"]) == node.name
    ]


@reports_mode
def link_page(narrative: str, node: str, *, root: str | Path = ".") -> Result:
    """Create the link page for `narrative` and `node` (names or paths). Never writes an existing page."""
    vault, bad = open_vault(OP, root)
    if bad:
        return bad
    refusals: list[Refusal] = []
    pages: list[Page | None] = []
    for ref, what in ((narrative, "narrative"), (node, "node")):
        if not isinstance(ref, str):
            refusals.append(
                Refusal(repr(ref), "a page is named by a string", "pass the page's name")
            )
            pages.append(None)
            continue
        page, found = find_page(OP, vault, ref)
        if found:
            refusals += list(found.refused)
            pages.append(None)
            continue
        want = (NARRATIVE,) if what == "narrative" else TBOX.layers
        if page.type not in want:
            refusals.append(
                Refusal(
                    page.path,
                    f"this is not a {what} page",
                    f"name a {what} page: "
                    + ("a narrative" if what == "narrative" else ", ".join(TBOX.layers)),
                )
            )
            pages.append(None)
            continue
        pages.append(page)
    if refusals:
        return Result(OP, refused=tuple(refusals))
    nar, nod = pages
    table = read_table(nar.body.split("\n"), nar.body_line).table
    ends = {
        t for row in (table.rows if table else ()) for t in (row.from_target, row.to_target) if t
    } | statements.section_links(nar)
    if nod.name not in ends:
        return Result(
            OP,
            refused=(
                Refusal(
                    nod.path,
                    f"`{nod.name}` is not a node that `{nar.name}` tells",
                    "record the statement in the narrative first (`scat record-statement`), or name a node the "
                    "narrative tells",
                ),
            ),
        )
    if same := _existing(vault, nar, nod):
        return Result(
            OP,
            unchanged=tuple(p.path for p in same),
            notes=(
                f"{same[0].path} already holds this narrative and this node, so nothing was written",
            ),
        )
    name = derive_name(f"{nar.name} {nod.name}", taken_names(vault))
    if name is None:
        return Result(
            OP,
            refused=(
                Refusal(
                    OP,
                    "no legal name could be made",
                    "name the narrative and the node by their pages",
                ),
            ),
        )
    return write_new(OP, vault, [(f"{FOLDER}/{name}.md", link_text(nar.name, nod.name))])
