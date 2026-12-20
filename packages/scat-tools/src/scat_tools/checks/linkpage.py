"""The one rule that guards a link page: SCAT-LINKPAGE.

A link page is optional and nothing is checked for its absence: no rule fires on a narrative or a node because it has
no link page. A page that exists must name one narrative in `narrative` and one node in `node`, each as one link, and
the node must be one the narrative tells: named by a statement, or an end of a row of its table.
"""

from scat_tools import statements
from scat_tools.checks import fixes
from scat_tools.checks.ctx import NARRATIVE, NODE_TYPES, Ctx, page_rule
from scat_tools.checks.text import is_missing
from scat_tools.fix import FixOption
from scat_tools.tbox import LINK_TYPE
from scat_tools.vault import Page, entry_target

RULE = "SCAT-LINKPAGE"


def _fix(page: Page, text: str) -> object:
    return fixes.alternatives(
        [
            FixOption("manual", text),
            fixes.option(
                "exact",
                f"delete the file {page.path}: a link page is optional, and nothing needs this one",
                fixes.delete_file(page.path),
            ),
        ]
    )


def _a(kind: str) -> str:
    return f"{'an' if kind[0] in 'aeiou' else 'a'} {kind} page"


def _field(ctx: Ctx, page: Page, key: str, kinds: tuple[str, ...], word: str):
    """(problem or None, the page the field's link reaches or None)."""
    v = page.fields.get(key)
    write = f'write `{key}: "[[<name>]]"` with the name of {_a(word)}'
    if is_missing(v):
        what, text = "missing", write
    elif not isinstance(v, str):
        what, text = "is not one link in text", write + " (one link, in quotes)"
    else:
        target = entry_target(v)
        pages = ctx.vault.by_name.get(target, ()) if target is not None else ()
        if target is None:
            what, text = f"`{v.strip()}` is not a link", write
        elif not pages:
            what, text = f"`[[{target}]]` reaches no page", write
        elif len(pages) > 1:
            return None, None  # the name is ambiguous: SCAT-NAME says so, once
        elif ctx.type_key(pages[0]) not in kinds:
            kind = ctx.type_key(pages[0])
            what = f"`[[{target}]]` reaches a page that is not {_a(word)}" + (
                f" (it is {_a(kind)})" if kind else ""
            )
            text = write
        else:
            return None, pages[0]
    problem = ctx.problem(
        RULE,
        page.path,
        f"field `{key}`",
        what,
        _fix(page, text),
        pos=ctx.pos(page, key),
        on=key,
    )
    return problem, None


@page_rule
def link_page(ctx: Ctx, page: Page):
    if not ctx.typed(page) or page.type_key != LINK_TYPE:
        return []
    out = []
    bad_n, narrative = _field(ctx, page, "narrative", (NARRATIVE,), "narrative")
    bad_x, node = _field(ctx, page, "node", NODE_TYPES, "node")
    out += [p for p in (bad_n, bad_x) if p is not None]
    if narrative is None or node is None:
        return out
    reading = ctx.reading(narrative)
    ends = {
        t
        for row in (reading.table.rows if reading and reading.table else ())
        for t in (row.from_target, row.to_target)
        if t
    } | statements.section_links(narrative)
    if node.name not in ends:
        text = (
            f"point `node` at a node that `{narrative.name}` tells, or record the statement "
            f"that names `{node.name}` in `{narrative.name}` (`scat record-statement`"
            + (
                f"; `{narrative.name}` is `done` and `record-statement` refuses a `done` narrative, so run "
                f"{fixes.phrase(fixes.set_status(narrative.name, 'draft'))} first and "
                f"{fixes.phrase(fixes.set_status(narrative.name, 'done'))} after"
                if ctx.status_of(narrative) == "done"
                else ""
            )
            + "), then run the check again"
        )
        out.append(
            ctx.problem(
                RULE,
                page.path,
                "field `node`",
                f"`[[{node.name}]]` is not a node that `[[{narrative.name}]]` tells",
                _fix(page, text),
                pos=ctx.pos(page, "node"),
                on="node",
            )
        )
    return out
