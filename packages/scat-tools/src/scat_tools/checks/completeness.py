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
    status = ctx.status_of(
        page
    )  # None when the status is missing or invalid: the page is not judged
    if status is None:
        return []
    done = status == "done"
    out = []
    for f in TBOX.page_types[page.type_key].required:
        if (
            f.key == "type"
            or not coupling.graded_field(f.key)
            or not is_missing(page.fields.get(f.key))
        ):
            continue
        if coupling.tier_at("SCAT-FIELD", status) is None:
            continue  # the ladder is silent at this status: a field it has not reached is not asked for
        later = fixes.run_option(fixes.set_status(page.name), suffix=" if the page is not finished")
        slot = "<one sentence you write>"
        edit = fixes.put_field(
            ctx,
            page,
            f.key,
            slot,
            f'{f.key}: "{slot}"',
            tail=" (author)" if done else " (author) before you set status: done",
            slot=slot,
        )
        fix = Fix.choose("slot", [edit, later] if done else [edit])
        what = (
            "missing on a page with status: done"
            if done
            else "missing (required once the page is done)"
        )
        out.append(
            ctx.problem(
                "SCAT-FIELD",
                page.path,
                f"field `{f.key}`",
                what,
                fix,
                pos=ctx.pos(page, f.key),
                on=f.key,
            )
        )
    return out
