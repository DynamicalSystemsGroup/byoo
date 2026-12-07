"""SCAT-STATEMENT: a list item under a narrative's `Statements` heading that is no statement, so it tells no edge.
SCAT-NARRATIVE-PARTS: a warning when a narrative's statements make more than one connected part."""

from scat_tools import statements
from scat_tools.checks import fixes
from scat_tools.checks.ctx import NODE_TYPES, Ctx, page_rule
from scat_tools.fix import FixOption
from scat_tools.tbox import TBOX
from scat_tools.vault import Page


@page_rule
def statement(ctx: Ctx, page: Page):
    rule = ctx.by_status(page, "SCAT-STATEMENT") if ctx.is_narrative(page) else None
    if rule is None:
        return []

    def type_of(name: str) -> str | None:
        found = ctx.vault.by_name.get(name, ())
        if len(found) != 1 or found[0].frontmatter_error is not None:
            return None
        kind = ctx.type_key(found[0])
        return kind if kind in NODE_TYPES else None

    verbs = ", ".join(f"`{e.verb}`" for e in TBOX.edge_types.values())
    fix = fixes.single(
        FixOption(
            "advisory",
            "write the item as a path: page links with an edge type's verb between each pair "
            f"({verbs}), each link a node page, each hop between the node types its verb joins; "
            "the nodes and the verbs are the coder's",
        )
    )
    found, problems = statements.parse(page, type_of)
    out = [
        ctx.problem(rule, page.path, "statement", p.what, fix, line=p.line, column=1)
        for p in problems
    ]
    parts = statements.components(found)
    if len(parts) > 1:
        said = "; ".join(
            f"statement{'s' if len(ns) > 1 else ''} {', '.join(map(str, ns))} ({', '.join(f'`{x}`' for x in nodes[:3])}{f' and {len(nodes) - 3} more' if len(nodes) > 3 else ''})"
            for ns, nodes in parts
        )
        out.append(
            ctx.problem(
                "SCAT-NARRATIVE-PARTS",
                page.path,
                "statements",
                f"the statements make {len(parts)} parts that no hop joins: {said}",
                fixes.alternatives(
                    [
                        FixOption(
                            "advisory",
                            "write the statement that joins them, if the account relates a node of one part to a "
                            "node of another (often two concerns or two affordances that reinforce or pull against "
                            "each other)",
                        ),
                        FixOption(
                            "advisory",
                            "or leave the page as it is: a narrative need not be connected, and this warning does "
                            "not block; nothing to change",
                        ),
                    ]
                ),
                line=next(s.line for s in found if s.n == parts[1][0][0]),
                column=1,
            )
        )
    return out
