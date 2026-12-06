"""The rules of a narrative's table: SCAT-TABLE-* (catalogue, "The table").

Each is one condition: a warning while the narrative is `stub` or `draft`, an error at `done`.
A table with a malformed header is reported once and its rows are read by no row rule (cascade guard).
"""

from scat_tools.checks import fixes
from scat_tools.checks.ctx import Ctx, page_rule
from scat_tools.checks.rows import (
    delete_row,
    fill_edit,
    header_text,
    node_layer,
    separator_text,
)
from scat_tools.checks.text import article, near_match
from scat_tools.fix import FixOption
from scat_tools.graph import Row, TableProblem, _bars, _cells
from scat_tools.tbox import TBOX
from scat_tools.vault import Page

NAMES = ", ".join(TBOX.table.names)  # from, type, to, note


def _spellings() -> list[str]:
    return [s for e in TBOX.edge_types.values() for s in e.spellings]


def _verbs() -> str:
    return ", ".join(e.verb for e in TBOX.edge_types.values())


def _is_row(line: str) -> bool:
    """Whether the line after a header is a row (it links something or starts with an edge type), not a bad separator."""
    cells, _, _ = _cells(line, 0)
    i = TBOX.table.index_of("edge-type")
    return "[[" in line or bool(len(cells) > i and TBOX.edge_type_named(cells[i].text))


def _header(ctx: Ctx, page: Page, rule: str, tp: TableProblem):
    header = ctx.body_text(page, tp.line).strip()
    names_wrong, order_wrong = tp.variant.startswith("names"), tp.variant.startswith("order")
    sep_wrong = "separator" in tp.variant
    second = None if tp.detail == "alone" else ctx.body_text(page, tp.line + 1).strip()
    right, sep = header_text(), separator_text()
    if names_wrong or order_wrong:
        what = f"the header row is `{header}`, not `{right}`"
    elif second is None:
        what = "there is no separator row after the header row"
    else:
        what = f"the line after the header row is `{second}`, not a separator row"
    if order_wrong:
        fix = fixes.single(
            FixOption(
                "advisory",
                f"reorder the columns to {', '.join(f'`{n}`' for n in TBOX.table.names)}: in the "
                "header and in every row, move the cells into this order; the tool never moves cells",
            )
        )
    elif sep_wrong and (
        second is None or _is_row(second)
    ):  # no separator row: the second line is a row
        head = right if names_wrong else header
        fix = fixes.single(
            fixes.option(
                "exact",
                f"replace the line `{header}` with two lines, `{head}` then `{sep}`",
                fixes.replace_text(page.path, tp.line, header, f"{head}\n{sep}"),
            )
        )
    elif sep_wrong:  # a separator row that is not one
        edits = [fixes.replace_text(page.path, tp.line + 1, second or "", sep)]
        text = f"replace the line `{second}` with `{sep}`"
        if names_wrong:
            edits.insert(0, fixes.replace_text(page.path, tp.line, header, right))
            text = (
                f"replace the line `{header}` with `{right}` and the line `{second}` with `{sep}`"
            )
        fix = fixes.single(fixes.option("exact", text, *edits))
    else:
        fix = fixes.single(
            fixes.option(
                "exact",
                f"replace the line `{header}` with `{right}`",
                fixes.replace_text(page.path, tp.line, header, right),
            )
        )
    return ctx.problem(rule, page.path, "table header", what, fix, line=tp.line, column=tp.column)


def _row_problem(ctx: Ctx, page: Page, rule: str, tp: TableProblem, row: Row):
    k, v = len(row.cells), tp.variant
    what = (
        "the row does not end with `|`"
        if v == "unclosed"
        else f"the row has {k} cells, not {len(TBOX.table.columns)} ({NAMES})"
    )
    delete = delete_row(page, row)
    if v == "missing-note":
        end = len(row.text.rstrip())  # the column of the final `|`
        fix = fixes.single(
            fixes.option(
                "exact",
                "add an empty note: replace the final `|` with `| |`",
                fixes.replace_text(page.path, row.line, "|", "| |", column=end),
            )
        )
    elif v in ("unclosed", "missing-note-unclosed"):
        last = row.cells[-1].raw
        tail, why = (
            (" |", "")
            if v == "unclosed"
            else (" | |", ", which adds the empty note and the closing bar")
        )
        fix = fixes.single(
            fixes.option(
                "exact",
                f"write `{tail}` after the last cell{why}: replace `{last}` with `{last}{tail}`",
                fixes.replace_text(
                    page.path, row.line, last, last + tail, column=row.cells[-1].column
                ),
            )
        )
    elif v == "extra-cells":
        bars = _bars(row.text)
        extra = bars[len(TBOX.table.columns) :]
        if row.closed:
            extra = extra[:-1]
        edits = [
            fixes.replace_text(page.path, row.line, "|", "\\|", column=b + 1)
            for b in reversed(extra)
        ]
        fix = fixes.alternatives(
            [
                fixes.option(
                    "exact",
                    "a `|` inside the note is written `\\|`: replace the `|` that opens cell "
                    f"{len(TBOX.table.columns) + 1} and the ones after it with `\\|`",
                    *edits,
                ),
                delete,
            ]
        )
    else:  # too few cells
        fix = fixes.alternatives(
            [
                delete,
                FixOption(
                    "advisory",
                    "write the row again with its four cells, in the order "
                    f"{', '.join(TBOX.table.names)}, and a closing `|`; the cells' content is the coder's",
                ),
            ]
        )
    return ctx.problem(rule, page.path, f"row {row.n}", what, fix, line=row.line, column=row.column)


def _type(ctx: Ctx, page: Page, rule: str, row: Row):
    cell = row.cell("edge-type")
    value = cell.raw
    what = (
        f"`{value}` is not an edge type ({_verbs()})"
        if value
        else f"the value is empty, which is not an edge type ({_verbs()})"
    )
    spec = TBOX.table

    def put(verb: str) -> FixOption:
        if value:
            edit = fixes.replace_text(page.path, cell.line, value, verb, column=cell.column)
            return fixes.option("exact", f"replace `{value}` with `{verb}`", edit)
        index = spec.index_of("edge-type")
        return fixes.option(
            "exact", f"replace the empty cell with `{verb}`", fill_edit(page, row, index, verb)
        )

    a, b = node_layer(ctx, row.from_target), node_layer(ctx, row.to_target)
    spelled = []
    et = TBOX.edge_type_between(a, b) if a and b else None
    if et is not None:
        spelled.append(et.verb)
    near = near_match(value, _spellings()) if value else None
    if near:
        spelled.append(near)
    if not spelled:
        spelled = [e.verb for e in TBOX.edge_types.values()]
    opts = [put(v) for v in dict.fromkeys(spelled)]
    opts.append(delete_row(page, row))
    return ctx.problem(
        rule,
        page.path,
        f"row {row.n} cell `type`",
        what,
        fixes.alternatives(opts),
        line=cell.line,
        column=cell.column,
    )


def _layers(ctx: Ctx, page: Page, rule: str, row: Row):
    et = TBOX.edge_types[row.edge_type]
    want = {"from": et.from_type, "to": et.to_type}
    have = {"from": node_layer(ctx, row.from_target), "to": node_layer(ctx, row.to_target)}
    if have["from"] is not None and have["to"] is not None:
        if et.joins(have["from"], have["to"]):
            return None
        wrong = [h for h in ("from", "to") if have[h] != want[h]]
    else:
        wrong = [
            h
            for h in ("from", "to")
            if have[h] is not None and not any(have[h] == pair[h == "to"] for pair in et.ends)
        ]
    if not wrong:
        return None
    ends = {"from": row.from_target, "to": row.to_target}
    said = [f"[[{ends[h]}]] is {article(have[h])} {have[h]} page" for h in wrong]
    what = (
        f"`{et.verb}` joins {et.reads}, but {', and '.join(said)}"
    )
    opts: list[FixOption] = []
    a, b = have["from"], have["to"]
    swap = et.chains and (a is None or a == want["to"]) and (b is None or b == want["from"])
    f_cell, t_cell = row.cell("from"), row.cell("to")
    if swap:
        find = row.text[f_cell.start : t_cell.end]
        new = t_cell.raw + row.text[f_cell.end : t_cell.start] + f_cell.raw
        opts.append(
            fixes.option(
                "exact",
                f"swap the two ends: replace `{find}` with `{new}`",
                fixes.replace_text(page.path, row.line, find, new, column=f_cell.column),
            )
        )
    other = TBOX.edge_type_between(a, b) if a and b else None
    if other is not None and not swap:
        tc = row.cell("edge-type")
        opts.append(
            fixes.option(
                "exact",
                f"replace `{tc.raw}` with `{other.verb}`",
                fixes.replace_text(page.path, tc.line, tc.raw, other.verb, column=tc.column),
            )
        )
    if not opts:
        x, y = a or want["from"], b or want["to"]
        opts.append(
            FixOption(
                "advisory",
                f"none of the three edge types joins {article(x)} {x} to {article(y)} {y}: "
                "tell it as two rows through a node between them",
            )
        )
    opts.append(delete_row(page, row))
    return ctx.problem(
        rule,
        page.path,
        f"row {row.n}",
        what,
        fixes.alternatives(opts),
        line=row.line,
        column=row.column,
    )


@page_rule
def table_rules(ctx: Ctx, page: Page):
    reading = ctx.reading(page)
    if reading is None:
        return []
    out = []
    table = reading.table
    rows = {r.n: r for r in table.rows} if table else {}
    for tp in reading.problems:
        if tp.kind == "second":
            continue  # only the first table is read; a second one is no rule's business
        rule = ctx.by_status(
            page, {"header": "SCAT-TABLE-HEADER", "row": "SCAT-TABLE-ROW"}[tp.kind]
        )
        if rule is None:
            continue
        if tp.kind == "header":
            out.append(_header(ctx, page, rule, tp))
        else:
            out.append(_row_problem(ctx, page, rule, tp, rows[tp.row]))
    if table is None or not table.well_formed:
        return out
    for row in table.rows:
        if not row.well_formed:
            continue
        if row.edge_type is None:
            rule = ctx.by_status(page, "SCAT-TABLE-TYPE")
            if rule:
                out.append(_type(ctx, page, rule, row))
            continue
        rule = ctx.by_status(page, "SCAT-TABLE-LAYERS")
        if rule:
            problem = _layers(ctx, page, rule, row)
            if problem:
                out.append(problem)
    return out
