"""SCAT-UNCODED: a narrative that links no node page, so it is excluded; SCAT-NOEDGES: a `done` coded
narrative whose fingerprint has no edges. Catalogue, "SCAT-UNCODED" and "SCAT-NOEDGES"."""

from scat_tools import coupling, statements
from scat_tools.checks import fixes
from scat_tools.checks.ctx import NODE_TYPES, Ctx, page_rule
from scat_tools.fix import FixOption
from scat_tools.graph import account_links
from scat_tools.vault import Page

EDGE_ARGS = "<type> <from> <to>"


def record_phrase(page_name: str) -> str:
    """The command that writes a row, as text; the edge type and the ends are the coder's to fill."""
    return (
        f'`scat record-edge {EDGE_ARGS} --told-by {page_name}` (REPL: `scat_tools.record_edge("<type>", '
        f'"<from>", "<to>", ["{page_name}"])`)'
    )


def through_draft(page_name: str, status: str | None, middle: str) -> str:
    """`record-edge` refuses a `done` narrative: for one, the steps go through `draft` and back, and `middle` is the
    step between them; for any other status it is `middle` alone."""
    if status != "done":
        return f"run {middle}"
    draft = fixes.phrase(fixes.set_status(page_name, "draft"))
    done = fixes.phrase(fixes.set_status(page_name, "done"))
    return (
        f"this narrative is `done` and `record-edge` refuses a `done` narrative, so run {draft}, then "
        f"{middle}, then {done}"
    )


def account_nodes(ctx: Ctx, page: Page):
    """The account's links that reach exactly one node page, the first link of each node, in the order written."""
    out, seen = [], set()
    for link in account_links(page):
        target = link.target
        if target in seen:
            continue
        found = ctx.vault.by_name.get(target, ())
        if len(found) != 1 or found[0].frontmatter_error is not None:
            continue
        if ctx.type_key(found[0]) not in NODE_TYPES:
            continue
        seen.add(target)
        out.append(link)
    return out


def coded(ctx: Ctx, page: Page) -> bool:
    """Whether the page links at least one node page anywhere in its body (the graph's own reading)."""
    return any(ctx.type_of(l.target) in NODE_TYPES for l in page.links)


@page_rule
def uncoded(ctx: Ctx, page: Page):
    if not ctx.is_narrative(page) or coded(ctx, page):
        return []
    fix = fixes.alternatives(
        [
            FixOption(
                "advisory",
                "link a node page where the account names one, as `[[<node-name>]]`, and record its row"
                + (
                    ": this narrative is `done` and `record-edge` refuses a `done` narrative, so run "
                    f"{fixes.phrase(fixes.set_status(page.name, 'draft'))} first, and "
                    f"{fixes.phrase(fixes.set_status(page.name, 'done'))} after"
                    if ctx.status_of(page) == "done"
                    else ""
                ),
            ),
            FixOption(
                "advisory",
                "or tell an edge: a row of the table whose ends are links to node pages; if the "
                "node has no page, `scat stub <name> --type <type>` makes one",
            ),
        ]
    )
    return [
        ctx.problem(
            "SCAT-UNCODED",
            page.path,
            "body",
            "the narrative links no node page, so it is excluded from the knowledge graph and every view",
            fix,
        )
    ]


@page_rule
def no_edges(ctx: Ctx, page: Page):
    if not ctx.is_narrative(page) or not coded(ctx, page):
        return []  # an uncoded narrative is reported once, by SCAT-UNCODED
    status = ctx.status_of(page)
    if status is None or coupling.tier_at("SCAT-NOEDGES", status) is None:
        return []  # the rule exists only from the status its declaration names
    reading = ctx.reading(page)
    table = reading.table if reading else None
    if table is not None and (not table.well_formed or table.rows):
        return []  # a malformed table is reported once, by its own rule; a row tells an edge
    if statements.section_links(page):
        return []  # a statement tells an edge; a line that is no statement is reported by SCAT-STATEMENT
    if account_nodes(ctx, page):
        return []  # SCAT-LINK-NOTINTABLE reports each node the account links, with the fix, once
    fix = fixes.alternatives(
        [
            FixOption(
                "advisory",
                "record its edges: "
                + through_draft(
                    page.name,
                    "done",
                    f"{record_phrase(page.name)} for each edge the account tells (the coder chooses the "
                    "edge type and the ends)",
                ),
            ),
            FixOption(
                "advisory",
                "or leave it as intended: a narrative may tell no edge, and this warning does not "
                "block; nothing to change",
            ),
        ]
    )
    return [
        ctx.problem(
            "SCAT-NOEDGES",
            page.path,
            "table",
            "the narrative is `done` and tells no edge: its fingerprint has no edges",
            fix,
        )
    ]
