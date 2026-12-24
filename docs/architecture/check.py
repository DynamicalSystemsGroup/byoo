"""The trace check of the architecture note (WP7 U2; mission R-8, WP7 R-2).

Run from anywhere:

    uv run --frozen docs/architecture/check.py              check the repository the script lives in
    uv run --frozen docs/architecture/check.py --root DIR   check a tree laid out like the repository

`docs/architecture/trace.md` holds one row for every element id of the architecture note: `SP-`, `MX-`,
`CTR-`, `ASM-`, `CPL-`, `IF-` and `PH-` ids, read from the first column of the tables of
`docs/architecture/logical.md`. The contract elements (`PC-`, `DC-`, `CC-`, `AX-`) keep the trace of table B of
`docs/contracts/traceability.md` and are not traced again.

The check fails when

- an id of the note has no row, a row names an id the note does not have, or an id has two rows;
- a cell of the Code or Instance data column is none of: `none: <reason>` or `none yet: <reason>` (a reason is
  required), or parts separated by `;`, each paths in backticks (each must exist in the tree) or
  `pending: <what it waits on>`;
- `pending` stands in a row of an id that is not in PENDING, the named list of ids whose rows wait on
  WP6b-2's entries and registry. Anything else missing is a failure, never pending.

Standard library only; nothing is added to pyproject.toml or uv.lock. Exit status 1 on any problem.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
LOGICAL = "docs/architecture/logical.md"
TRACE = "docs/architecture/trace.md"

# The ids whose rows may carry a `pending` part: what they wait on is WP6b-2's output, the matrix of the nine
# pairings (ASM-3, ASM-6: each outcome and reason, a pairing that differs in one rule), the registry's items
# with their name and version (ASM-7) and a coupling on a pairing other than SCAT's (CPL-2). When WP6b-2 is
# merged and its paths are in the rows, this set is emptied. The ids that U1's `pairings.md` adds are not here:
# they have no row until it lands, and a row they are missing is a failure.
PENDING = frozenset({"ASM-3", "ASM-6", "ASM-7", "CPL-2"})

ID = re.compile(r"^\|\s*\**((?:SP|MX|CTR|ASM|CPL|IF|PH)-\d+)\**\s*\|", re.MULTILINE)
HEADER = ["element", "code", "instance data"]
MIN_REASON = 8  # characters after `none:`; a bare "none" or a word is not a reason


def element_ids(logical_text: str) -> list[str]:
    """The element ids the note defines: the first column of its tables, in order, each once."""
    seen: list[str] = []
    for found in ID.findall(logical_text):
        if found not in seen:
            seen.append(found)
    return seen


def split_row(line: str) -> list[str]:
    s = line.strip().removeprefix("|")
    s = s[:-1] if s.endswith("|") and not s.endswith("\\|") else s
    return [c.strip() for c in re.split(r"(?<!\\)\|", s)]


def trace_rows(trace_text: str) -> dict[str, list[list[str]]]:
    """Rows of the trace table by element id; an id with two rows has two entries. The cells are those of
    the row, `Element` first."""
    rows: dict[str, list[list[str]]] = {}
    in_table = False
    for line in trace_text.splitlines():
        if not line.lstrip().startswith("|"):
            in_table = False
            continue
        cells = split_row(line)
        lowered = [c.lower().replace("*", "").replace("`", "") for c in cells]
        if lowered[: len(HEADER)] == HEADER:
            in_table = True
            continue
        if not in_table or all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
            continue
        eid = cells[0].replace("*", "").replace("`", "").strip()
        rows.setdefault(eid, []).append(cells)
    return rows


def part_problems(
    root: Path, where: str, eid: str, part: str, pending: frozenset[str]
) -> list[str]:
    text = part.strip()
    if text.lower().startswith("pending"):
        if eid not in pending:
            return [
                f"{where}: 'pending' for an id that is not on the named list ({sorted(pending)})"
            ]
        if not re.match(r"pending\s*:\s*\S", text, re.IGNORECASE):
            return [f"{where}: 'pending' must say what it waits on, as 'pending: WP6b-2 (...)'"]
        return []
    paths = re.findall(r"`([^`]+)`", text)
    if not paths:
        return [
            f"{where}: neither paths in backticks, 'none: <reason>' nor 'pending: <what>': {text[:60]!r}"
        ]
    out = []
    for p in paths:
        target = (root / p).resolve()
        if (
            p.startswith("/")
            or ".." in Path(p).parts
            or not (target.exists() and root.resolve() in target.parents)
        ):
            out.append(f"{where}: the path {p} does not exist")
    return out


def cell_problems(
    root: Path, eid: str, column: str, cell: str, pending: frozenset[str]
) -> list[str]:
    """A cell is `none: <reason>` as a whole, or parts separated by `;`, each paths in backticks or
    `pending: <what it waits on>` (an id on the named list only)."""
    where = f"{eid}, {column}"
    text = cell.strip()
    if text.lower().startswith("none"):
        reason = re.match(r"none(?:\s+yet)?\s*:\s*(.*)$", text, re.IGNORECASE | re.DOTALL)
        if not reason or len(reason.group(1).strip()) < MIN_REASON:
            return [f"{where}: 'none' needs a stated reason, as 'none yet: <why>'"]
        return []
    out: list[str] = []
    for part in text.split(";"):
        out += part_problems(root, where, eid, part, pending)
    return out


def problems(
    root: Path | str = REPO,
    trace_text: str | None = None,
    logical_text: str | None = None,
    pending: frozenset[str] = PENDING,
) -> list[str]:
    """Every problem of the trace of the tree at `root`; the two texts may be given in place of the files."""
    root = Path(root)
    if logical_text is None:
        f = root / LOGICAL
        logical_text = f.read_text(encoding="utf-8") if f.is_file() else None
    if trace_text is None:
        f = root / TRACE
        trace_text = f.read_text(encoding="utf-8") if f.is_file() else None
    if logical_text is None:
        return [f"{LOGICAL} does not exist"]
    if trace_text is None:
        return [f"{TRACE} does not exist"]
    ids = element_ids(logical_text)
    rows = trace_rows(trace_text)
    out: list[str] = []
    for eid in ids:
        if eid not in rows:
            out.append(f"{eid}: no row in {TRACE}")
    for eid, found in rows.items():
        if eid not in ids:
            out.append(f"{eid}: a row for an id {LOGICAL} does not have")
        if len(found) > 1:
            out.append(f"{eid}: the id has a row twice")
        for cells in found[:1]:
            if len(cells) < 3:
                out.append(f"{eid}: the row has {len(cells)} cells, the table has at least 3")
                continue
            out += cell_problems(root, eid, "Code", cells[1], pending)
            out += cell_problems(root, eid, "Instance data", cells[2], pending)
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--root", help="a tree laid out like the repository (default: this one)")
    a = ap.parse_args(argv)
    root = Path(a.root) if a.root else REPO
    found = problems(root)
    ids = (
        len(element_ids((root / LOGICAL).read_text(encoding="utf-8")))
        if (root / LOGICAL).is_file()
        else 0
    )
    print(
        f"{'ok  ' if not found else 'FAIL'} trace  every element id of the note has a row ({ids} ids)"
    )
    for p in found[:50]:
        print(f"       - {p}")
    if len(found) > 50:
        print(f"       ... and {len(found) - 50} more")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
