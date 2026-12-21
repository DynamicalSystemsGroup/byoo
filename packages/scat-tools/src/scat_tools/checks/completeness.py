"""What `draft` and `done` require: SCAT-FIELD. The narrative marks (`claim_type`, `kind`) are required at no status."""

from scat_tools import coupling
from scat_tools.checks import fixes
from scat_tools.checks.ctx import Ctx, page_rule
from scat_tools.checks.text import is_missing
from scat_tools.fix import Fix
from scat_tools.tbox import TBOX
from scat_tools.vault import Page


@page_rule
def done_and_draft(ctx: Ctx, page: Page):
    if not ctx.typed(page):
        return []
    # None when the status is missing or invalid (the page is not judged) or the ladder is silent at it: a field it
    # has not reached is not asked for. The status the evaluator judges is the hypothetical one when one is held.
    rule = ctx.by_status(page, "SCAT-FIELD")
    if rule is None:
        return []
    words = coupling.wording(
        rule, ctx.severity(rule, page.path)
    )  # the wording of the rung that gives the tier
    out = []
    for f in TBOX.page_types[page.type_key].required:
        if (
            f.key == "type"
            or not coupling.graded_field(f.key)
            or not is_missing(page.fields.get(f.key))
        ):
            continue
        later = fixes.run_option(
            fixes.set_status(page.name, coupling.reopened()), suffix=" if the page is not finished"
        )
        slot = "<one sentence you write>"
        edit = fixes.put_field(
            ctx,
            page,
            f.key,
            slot,
            f'{f.key}: "{slot}"',
            tail=f" {words.tail}",
            slot=slot,
        )
        fix = Fix.choose("slot", [edit, later] if words.later else [edit])
        out.append(
            ctx.problem(
                "SCAT-FIELD",
                page.path,
                f"field `{f.key}`",
                words.what,
                fix,
                pos=ctx.pos(page, f.key),
                on=f.key,
            )
        )
    return out
