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


def lock_steps(form: str, action: str, name: str, status: str | None, **parts: str) -> str | None:
    """The steps that make `action` admissible for the page `name` at `status`, worded as the declared `form`
    (`coupling.STEPS_WORDS`): the status to go away to is read from the process instance's admissibility table
    (`coupling.steps`), and the two commands are the page set to it and set back. None where the process does not
    refuse `action` at `status`."""
    got = coupling.steps(action, status)
    if got is None:
        return None
    return coupling.STEPS_WORDS[form].format(
        status=got.status,
        command=got.command,
        name=name,
        away=fixes.phrase(fixes.set_status(name, got.away)),
        back=fixes.phrase(fixes.set_status(name, got.back)),
        **parts,
    )


def around_lock(page_name: str, status: str | None, middle: str) -> str:
    """`record-edge` is refused for a narrative at some statuses: there the steps go away from that status and back,
    and `middle` is the step between them; at any other status it is `middle` alone."""
    return (
        lock_steps("with-middle", "record_edge", page_name, status, middle=middle)
        or f"run {middle}"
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
                + (lock_steps("advisory", "record_edge", page.name, ctx.status_of(page)) or ""),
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
    if ctx.by_status(page, "SCAT-NOEDGES") is None:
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
                + around_lock(
                    page.name,
                    ctx.status_of(page),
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
