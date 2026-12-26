"""WP7 U4, D-13: every future-work row, routed need and listed observation has a ranked row in the record.

The record is `docs/recommended-future-work.md`. Its ranked table has the columns Rank, ID, Item, Why it
matters, Size, Depends on. The expected ids are read from the sources themselves, so a row added to a source
and not to the record is found:

- every `FW-n` row of `work-packages/future-work.md`;
- the needs `docs/ant/needs.md` routes to D-13 (`ANT-N-n`);
- the candidates of `docs/surface/needs.md` (`SN-n`), the needs it calls D-13 candidates, and the work on sets;
- the amendment candidates `docs/contracts/traceability.md` leaves open (`TR-AC-n` for a deferred AC row, and
  its flagged points 14 and 21);
- the open observations of `WP6b-1-review.md` (`R6B1-G-4a` to `f`) and `WP6f-review.md` (`R6F-...`).

A row is complete when its Rank is a positive whole number (no two rows share one, and the table is in rank
order), and its Why, Size (S, M, L, or `none` for an item with nothing left to build) and Depends cells are
not empty. The rows that wait on `WP6b-2-review.md` and `WP6e-review.md` are not invented: a marked pending
section names each of those two files while it does not exist or its Status row reads SKELETON, and is
refused once the file exists with any other status (a file with no Status row counts as filled).
"""

from __future__ import annotations

import re
from pathlib import Path

from support.ledgers import declared_ids

ROOT = Path(__file__).resolve().parents[2]
DOC = ROOT / "docs" / "recommended-future-work.md"
FUTURE = ROOT / "work-packages" / "future-work.md"
ANT_NEEDS = ROOT / "docs" / "ant" / "needs.md"
SURFACE_NEEDS = ROOT / "docs" / "surface" / "needs.md"
TRACE = ROOT / "docs" / "contracts" / "traceability.md"
REVIEW_6B1 = ROOT / "work-packages" / "WP6b-1-review.md"
REVIEW_6F = ROOT / "work-packages" / "WP6f-review.md"

PENDING_FILES = ("work-packages/WP6b-2-review.md", "work-packages/WP6e-review.md")
SIZES = {"S", "M", "L", "none"}
ID = re.compile(
    r"\b(?:FW-\d+|ANT-N-\d+|SN-\d+|SN-bulk|TR-AC-\d+|TR-\d+|R6B1-G-4[a-f]|R6F-[A-Za-z0-9-]+)\b"
)

# Items of WP6f-review.md that its text names but does not number: each is found by a phrase of the source.
R6F_NAMED = {
    "R6F-gap-9": "**Installed SCAT hosted and the real-entry image** (GAP 9",
    "R6F-gap-10": "**MCP `attributes` content** (GAP 10",
    "R6F-r20": "so R-20 is met on the reading",
    "R6F-privacy": "A privacy gate, a run report, further export forms, a data-only pairing",
    "R6F-runreport": "A privacy gate, a run report, further export forms, a data-only pairing",
    "R6F-exports": "A privacy gate, a run report, further export forms, a data-only pairing",
    "R6F-dataonly": "A privacy gate, a run report, further export forms, a data-only pairing",
    "R6F-roles": "role assignment as a governed act, snapshot by reference",
    "R6F-snapref": "role assignment as a governed act, snapshot by reference",
}


def read(path: Path) -> str:
    assert path.exists(), f"a source of the record is missing: {path.relative_to(ROOT)}"
    return path.read_text(encoding="utf-8")


def section(text: str, start: str, stop: str) -> str:
    """The lines from the one starting `start` up to the next one starting `stop` (or the end)."""
    lines = text.splitlines()
    begin = next((i for i, line in enumerate(lines) if line.startswith(start)), None)
    assert begin is not None, f"no line starts with {start!r}"
    end = next((i for i in range(begin + 1, len(lines)) if lines[i].startswith(stop)), len(lines))
    return "\n".join(lines[begin:end])


def observation_numbers(text: str) -> list[str]:
    """The numbers of the numbered observations (`1. **...`), of any number of digits."""
    return re.findall(r"^(\d+)\. \*\*", text, re.MULTILINE)


def expected_ids() -> set[str]:
    ids: set[str] = set()
    for line in read(FUTURE).splitlines():
        m = re.match(r"\| \[?(FW-\d+)\b", line)
        if m:
            ids.add(m.group(1))
    for line in read(ANT_NEEDS).splitlines():
        m = re.match(r"\| (N-\d+) \| route to WP7 \(D-13\)", line)
        if m:
            ids.add(f"ANT-{m.group(1)}")
    surface = read(SURFACE_NEEDS)
    for line in section(surface, "## Candidates for an amendment", "## ").splitlines():
        m = re.match(r"\| (SN-\d+) \|", line)
        if m:
            ids.add(m.group(1))
    for line in section(surface, "## The needs", "## Candidates").splitlines():
        m = re.match(r"\| (SN-\d+) \|", line)
        if m and "D-13" in line:
            ids.add(m.group(1))
    assert "D-13 candidate (ACE, on the work on sets)" in surface
    ids.add("SN-bulk")
    trace = read(TRACE)
    for line in trace.splitlines():
        m = re.match(r"\| AC-(\d+) \| deferred", line)
        if m:
            ids.add(f"TR-AC-{m.group(1)}")
    assert re.search(r"^14\. \*\*Open points the domain contract records", trace, re.MULTILINE)
    assert re.search(r"^21\. Conditions without a home", trace, re.MULTILINE)
    ids |= {"TR-14", "TR-21"}
    review_6b1 = read(REVIEW_6B1)
    g4 = next(line for line in review_6b1.splitlines() if line.startswith("G-4. Observations"))
    ids |= {f"R6B1-G-4{m}" for m in re.findall(r"\(([a-f])\) ", g4)}
    review_6f = read(REVIEW_6F)
    obs = section(review_6f, "Observations (new;", "## What the supervisor decides")
    ids |= {f"R6F-obs-{m}" for m in observation_numbers(obs)}
    for key, phrase in R6F_NAMED.items():
        assert phrase in review_6f, f"the source no longer holds {phrase!r}"
        ids.add(key)
    return ids


def split_row(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def ranked_rows(text: str) -> list[dict[str, str]]:
    """The rows of the ranked table (the table whose header starts `| Rank |`), keyed by column name."""
    lines = text.splitlines()
    head = next((i for i, line in enumerate(lines) if line.startswith("| Rank |")), None)
    assert head is not None, "the record has no ranked table (a header starting '| Rank |')"
    cols = split_row(lines[head])
    rows = []
    for line in lines[head + 2 :]:
        if not line.startswith("|"):
            break
        cells = split_row(line)
        rows.append(dict(zip(cols, cells, strict=False)) | {"_n": str(len(cells))})
    return rows


def pending_section(text: str) -> str:
    lines = text.splitlines()
    begin = next((i for i, line in enumerate(lines) if re.match(r"## Pending\b", line)), None)
    if begin is None:
        return ""
    end = next((i for i in range(begin + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
    return "\n".join(lines[begin:end])


STATUS_ROW = re.compile(r"^\|[ \t]*\**Status\**[ \t]*\|([^|\n]*)\|", re.MULTILINE)


def review_status(text: str) -> str | None:
    """The Status cell of a review's head table, or None when it has no Status row."""
    m = STATUS_ROW.search(text)
    return m.group(1).strip() if m else None


def is_skeleton(status: str | None) -> bool:
    """Whether a Status cell reads SKELETON. A missing Status row (None) counts as filled, not skeleton."""
    return status is not None and re.match(r"\**SKELETON\b", status) is not None


def status_on_disk(path: str) -> str | None:
    return review_status((ROOT / path).read_text(encoding="utf-8"))


def problems(text: str, expected: set[str], exists, status=lambda path: None) -> list[str]:
    """Everything wrong with the record `text`.

    `exists(path)` says whether a review file is there; `status(path)` gives its Status cell (None for none).
    """
    found: list[str] = []
    rows = ranked_rows(text)
    seen: dict[str, str] = {}
    ranks: list[int] = []
    for row in rows:
        label = row.get("ID", "?")
        ids = ID.findall(label)
        if not ids:
            found.append(f"row {label!r} names no id")
        if row["_n"] != "6":
            found.append(f"row {label!r} does not have six cells")
        for key in ("Why it matters", "Size", "Depends on", "Rank"):
            if not row.get(key):
                found.append(f"row {label!r}: the {key} cell is empty")
        if row.get("Size") and row["Size"] not in SIZES:
            found.append(f"row {label!r}: size {row['Size']!r} is not one of S, M, L, none")
        rank = row.get("Rank", "")
        if rank.isdigit() and int(rank) > 0:
            ranks.append(int(rank))
        else:
            found.append(f"row {label!r}: rank {rank!r} is not a positive whole number")
        for i in ids:
            if i in seen:
                found.append(f"{i} has two rows")
            seen[i] = rank
    if len(set(ranks)) != len(ranks):
        found.append("two rows share a rank")
    if ranks != sorted(ranks):
        found.append("the table is not in rank order")
    for missing in sorted(expected - set(seen)):
        found.append(f"no row for {missing}")
    for extra in sorted(set(seen) - expected):
        found.append(f"a row for {extra}, which no source holds")
    pend = pending_section(text)
    named = re.findall(r"^- pending: (\S+)", pend, re.MULTILINE)
    for path in named:
        if path not in PENDING_FILES:
            found.append(f"pending names {path}, which is not one of the two review files")
        elif exists(path) and not is_skeleton(status(path)):
            found.append(
                f"{path} exists now: its rows belong in the ranked table, not under pending"
            )
    for path in PENDING_FILES:
        if not exists(path) and path not in named:
            found.append(f"{path} does not exist yet and the pending section does not name it")
    return found


def real_text() -> str:
    assert DOC.exists(), "docs/recommended-future-work.md does not exist"
    return DOC.read_text(encoding="utf-8")


def on_disk(path: str) -> bool:
    return (ROOT / path).exists()


def test_every_source_row_need_and_observation_has_a_complete_ranked_row():
    assert problems(real_text(), expected_ids(), on_disk, status_on_disk) == []


def test_the_sources_yield_the_whole_expected_set():
    ids = expected_ids()
    # The whole set of each kind is the record's ledger line (an id that leaves the record leaves the ledger line).
    assert {i for i in ids if i.startswith("FW-")} == declared_ids(FUTURE, "FW")
    assert {"ANT-N-3", "ANT-N-5", "ANT-N-7", "ANT-N-8"} <= ids
    assert {
        "SN-1",
        "SN-19",
        "SN-11",
        "SN-bulk",
        "TR-AC-5",
        "TR-AC-10",
        "R6B1-G-4a",
        "R6B1-G-4f",
    } <= ids
    assert {i for i in ids if i.startswith("R6F-obs-")} == declared_ids(REVIEW_6F, "R6F-obs")


def test_a_planted_missing_row_fails():
    lines = real_text().splitlines()
    cut = next(
        i for i, line in enumerate(lines) if line.startswith("|") and "FW-17" in line.split("|")[2]
    )
    text = "\n".join(lines[:cut] + lines[cut + 1 :])
    assert "no row for FW-17" in problems(text, expected_ids(), on_disk)


def test_a_planted_missing_need_and_observation_row_fail():
    lines = real_text().splitlines()
    kept = [x for x in lines if not (x.startswith("|") and ("ANT-N-7" in x or "R6F-obs-3" in x))]
    found = problems("\n".join(kept), expected_ids(), on_disk)
    assert "no row for ANT-N-7" in found and "no row for R6F-obs-3" in found


def test_a_planted_empty_field_fails():
    lines = real_text().splitlines()
    i = next(
        i for i, line in enumerate(lines) if line.startswith("|") and "FW-33" in line.split("|")[2]
    )
    cells = lines[i].split("|")
    cells[4] = "  "  # the Why cell
    lines[i] = "|".join(cells)
    assert any(
        "Why it matters cell is empty" in p
        for p in problems("\n".join(lines), expected_ids(), on_disk)
    )


def test_a_planted_bad_size_and_a_repeated_rank_fail():
    lines = real_text().splitlines()
    rows = [i for i, line in enumerate(lines) if line.startswith(("| 1 |", "| 2 |"))]
    assert len(rows) == 2
    first = lines[rows[0]].split("|")
    first[5] = " XL "
    lines[rows[0]] = "|".join(first)
    second = lines[rows[1]].split("|")
    second[1] = " 1 "
    lines[rows[1]] = "|".join(second)
    found = problems("\n".join(lines), expected_ids(), on_disk)
    assert any("is not one of S, M, L, none" in p for p in found)
    assert "two rows share a rank" in found


def test_a_row_for_a_thing_no_source_holds_fails():
    lines = real_text().splitlines()
    last = max(i for i, line in enumerate(lines) if re.match(r"\| \d+ \|", line))
    lines.insert(last + 1, "| 999 | FW-99 | invented | why | S | nothing |")
    assert "a row for FW-99, which no source holds" in problems(
        "\n".join(lines), expected_ids(), on_disk
    )


PENDING = """## Pending: rows that wait on reviews not written yet

- pending: work-packages/WP6b-2-review.md
- pending: work-packages/WP6e-review.md
"""
TABLE = "| Rank | ID | Item | Why it matters | Size | Depends on |\n|---|---|---|---|---|---|\n"


def test_pending_is_accepted_for_the_two_files_that_do_not_exist_and_for_nothing_else():
    assert problems(TABLE + "\n" + PENDING, set(), lambda p: False) == []


def test_pending_fails_once_a_named_review_file_exists():
    found = problems(TABLE + "\n" + PENDING, set(), lambda p: p.endswith("WP6e-review.md"))
    assert found == [
        "work-packages/WP6e-review.md exists now: its rows belong in the ranked table, not under pending"
    ]


SKELETON_REVIEW = "# WPx review\n\n| Field | Value |\n|---|---|\n| **Status** | **SKELETON**, filled before any run |\n"
FILLED_REVIEW = SKELETON_REVIEW.replace("**SKELETON**, filled before any run", "Filled; verdict GO")
NO_STATUS_REVIEW = "# WPx review\n\n| Field | Value |\n|---|---|\n| **Scope** | WPx |\n"


def test_the_status_row_of_a_review_is_read():
    assert review_status(SKELETON_REVIEW) == "**SKELETON**, filled before any run"
    assert review_status(FILLED_REVIEW) == "Filled; verdict GO"
    assert review_status(NO_STATUS_REVIEW) is None
    assert is_skeleton(review_status(SKELETON_REVIEW))
    assert not is_skeleton(review_status(FILLED_REVIEW))
    assert not is_skeleton(None)


def test_pending_is_accepted_for_a_named_review_file_that_exists_as_a_skeleton():
    found = problems(
        TABLE + "\n" + PENDING,
        set(),
        lambda p: p.endswith("WP6e-review.md"),
        lambda p: review_status(SKELETON_REVIEW),
    )
    assert found == []


def test_pending_fails_for_a_named_review_file_that_exists_and_is_filled():
    found = problems(
        TABLE + "\n" + PENDING,
        set(),
        lambda p: p.endswith("WP6e-review.md"),
        lambda p: review_status(FILLED_REVIEW),
    )
    assert found == [
        "work-packages/WP6e-review.md exists now: its rows belong in the ranked table, not under pending"
    ]


def test_pending_fails_for_a_named_review_file_that_exists_without_a_status_row():
    # A review with no Status row counts as filled, so its pending line fires: dropping the row cannot keep
    # a review pending.
    found = problems(
        TABLE + "\n" + PENDING,
        set(),
        lambda p: p.endswith("WP6e-review.md"),
        lambda p: review_status(NO_STATUS_REVIEW),
    )
    assert found == [
        "work-packages/WP6e-review.md exists now: its rows belong in the ranked table, not under pending"
    ]


def test_pending_must_name_each_missing_review_file_and_no_other_file():
    only_one = PENDING.replace("- pending: work-packages/WP6e-review.md\n", "")
    assert any(
        "WP6e-review.md does not exist yet" in p
        for p in problems(TABLE + only_one, set(), lambda p: False)
    )
    third = PENDING + "- pending: work-packages/WP7-review.md\n"
    assert any(
        "not one of the two review files" in p
        for p in problems(TABLE + third, set(), lambda p: False)
    )


def test_the_pending_section_of_the_record_stands_only_while_the_two_files_do_not_exist():
    # The same rule on the real record and the real tree: once either file exists and its Status row no
    # longer reads SKELETON this fails, which is the signal to move its rows into the ranked table and
    # delete its pending line.
    text = real_text()
    named = re.findall(r"^- pending: (\S+)", pending_section(text), re.MULTILINE)
    assert set(named) <= set(PENDING_FILES)
    assert not [p for p in named if on_disk(p) and not is_skeleton(status_on_disk(p))], (
        "a named review file exists and is filled: replace its pending line by rows"
    )


def test_observation_numbers_of_more_than_one_digit_are_read():
    text = "1. **a** x\n9. **b** y\n10. **c** z\n"
    assert observation_numbers(text) == ["1", "9", "10"]
