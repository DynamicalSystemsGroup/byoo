"""The grouping operation: put a node page under a wider node of its own type, or make it top-level again.

A node page names its wider node in the `broader` field of its frontmatter. Following `broader` gives the tiers
the views read at; no narrative and no statement changes, so a grouping is undone by one call.
"""

import re
from pathlib import Path

from scat_tools.ops.common import find_page, open_vault
from scat_tools.ops.files import NotUtf8, join_lines, line_ending, read_lines, replace_file
from scat_tools.ops.result import Refusal, Result, refused, reports_mode
from scat_tools.tbox import TBOX
from scat_tools.vault import Page, Vault, entry_target

OP = "set-broader"
KEY = "broader"
_LINE = re.compile(r"^broader[ \t]*:")


def _wider(vault: Vault, page: Page) -> Page | None:
    """The page `page` names in `broader`, when that is one page."""
    value = page.fields.get(KEY)
    target = entry_target(value) if isinstance(value, str) else None
    found = vault.by_name.get(target, ()) if target else ()
    return found[0] if len(found) == 1 else None


@reports_mode
def set_broader(name: str, under: str | None = None, *, root: str | Path = ".") -> Result:
    """Put node page `name` under the node page `under` (same type), or with no `under` make it top-level."""
    vault, bad = open_vault(OP, root)
    if bad:
        return bad
    page, bad = find_page(OP, vault, name)
    if bad:
        return bad
    if page.frontmatter_error or page.type not in TBOX.layers:
        return refused(
            OP, page.path, "this is not a node page", "name a node page: " + ", ".join(TBOX.layers)
        )
    wider = None
    if under:
        wider, bad = find_page(OP, vault, under)
        if bad:
            return bad
        if wider.path == page.path:
            return refused(
                OP,
                page.path,
                "a page cannot sit under itself",
                "name another page as the wider one",
            )
        if wider.type != page.type:
            return refused(
                OP,
                f"{page.name} and {wider.name}",
                f"`{page.name}` is a {page.type} and `{wider.name}` is a {wider.type}: a node sits under a node of its own type",
                f"name a {page.type} page as the wider one; `scat stub <name> --type {page.type}` makes a new one",
            )
        seen, at = {wider.path}, wider
        while (at := _wider(vault, at)) is not None and at.path not in seen:
            if at.path == page.path:
                return refused(
                    OP,
                    f"{page.name} and {wider.name}",
                    f"`{wider.name}` already sits under `{page.name}`, so this would make a loop",
                    f"make `{wider.name}` top-level first (`scat set-broader {wider.name} --top`), or name another page",
                )
            seen.add(at.path)
    path = vault.root / page.path
    try:
        lines, bom = read_lines(path)
    except NotUtf8 as e:
        return refused(OP, page.path, str(e), "save the file as UTF-8, then run this again")
    close = next(i for i in range(1, len(lines)) if lines[i][0] == "---")
    at = page.field_lines.get(KEY)
    was = _wider(vault, page)
    if at is not None:
        later = [n for n in page.field_lines.values() if n > at]
        end = (min(later) if later else close + 1) - 1  # 0-based index just past the key's lines
        if end - (at - 1) != 1 or not _LINE.match(lines[at - 1][0]):
            return refused(
                OP,
                f"{page.path}:{at} field `{KEY}`",
                "the value is written in a form this operation will not rewrite",
                f'write the line as `{KEY}: "[[<name>]]"` yourself, or delete it',
            )
    new = f'{KEY}: "[[{wider.name}]]"' if wider else None
    if (wider.path if wider else None) == (was.path if was else None) and (at is None) == (
        wider is None
    ):
        where = f"already sits under `{wider.name}`" if wider else "is already top-level"
        return Result(OP, unchanged=(page.path,), notes=(f"`{page.name}` {where}",))
    if at is not None and new is None:
        del lines[at - 1]
    elif at is not None:
        lines[at - 1] = (new, lines[at - 1][1])
    else:
        lines.insert(close, (new, line_ending(lines)))
    try:
        replace_file(path, join_lines(lines, bom))
    except OSError as e:
        return Result(
            OP,
            refused=(Refusal(page.path, f"could not write: {e}", "check the file's permissions"),),
        )
    said = (
        f"`{page.name}` now sits under `{wider.name}`"
        if wider
        else f"`{page.name}` is now top-level"
    )
    return Result(
        OP, changed=(page.path,), notes=(said + (f" (was under `{was.name}`)" if was else ""),)
    )
