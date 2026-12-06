"""The one rule that guards a node's `broader` field: SCAT-BROADER.

The field is optional. A node page that carries it names one node of its own type, as one link in text; that node is
the wider concept this one is a narrower case of (skos:broader). Following `broader` from any node must end at a
top-level node: a node is never its own ancestor.
"""

from scat_tools.checks import fixes
from scat_tools.checks.ctx import NODE_TYPES, Ctx, page_rule
from scat_tools.checks.text import is_missing
from scat_tools.fix import FixOption
from scat_tools.vault import Page, entry_target

RULE = "SCAT-BROADER"
KEY = "broader"


def broader_of(ctx: Ctx, page: Page) -> Page | None:
    """The page this node's `broader` reaches, when it is one node page of the same type; else None."""
    v = page.fields.get(KEY)
    if not isinstance(v, str):
        return None
    target = entry_target(v)
    pages = ctx.vault.by_name.get(target, ()) if target is not None else ()
    if len(pages) != 1 or ctx.type_key(pages[0]) != page.type_key or pages[0] is page:
        return None
    return pages[0]


def top_level(ctx: Ctx, pages: list[Page]) -> list[Page]:
    """The pages that are not a narrower case of another page of their type."""
    return [p for p in pages if broader_of(ctx, p) is None]


@page_rule
def broader(ctx: Ctx, page: Page):
    if not ctx.typed(page) or page.type_key not in NODE_TYPES:
        return []
    v = page.fields.get(KEY)
    if is_missing(v):
        return []
    kind = page.type_key
    write = f'write `{KEY}: "[[<name>]]"` with the name of one {kind} page that this one is a narrower case of'
    what = None
    if not isinstance(v, str):
        what = "is not one link in text"
    else:
        target = entry_target(v)
        pages = ctx.vault.by_name.get(target, ()) if target is not None else ()
        if target is None:
            what = f"`{v.strip()}` is not a link"
        elif not pages:
            what = f"`[[{target}]]` reaches no page"
        elif len(pages) > 1:
            return []  # the name is ambiguous: SCAT-NAME says so, once
        elif pages[0] is page:
            what = "the page names itself"
        elif ctx.type_key(pages[0]) != kind:
            other = ctx.type_key(pages[0])
            what = f"`[[{target}]]` reaches a page that is not a {kind} page" + (
                f" (its type is {other})" if other else ""
            )
        else:
            seen, at = set(), pages[0]
            while at is not None and at is not page and at.name not in seen:
                seen.add(at.name)
                at = broader_of(ctx, at)
            if at is page:
                what = f"following `{KEY}` from `[[{target}]]` comes back to this page"
                write = f"point `{KEY}` at a {kind} page outside the loop"
    if what is None:
        return []
    fix = fixes.alternatives(
        [
            FixOption("manual", write),
            fixes.option(
                "exact",
                f"or delete the line `{KEY}`, which makes this a top-level {kind}",
                fixes.delete_field(page.path, KEY),
            ),
        ]
    )
    return [
        ctx.problem(RULE, page.path, f"field `{KEY}`", what, fix, pos=ctx.pos(page, KEY), on=KEY)
    ]
