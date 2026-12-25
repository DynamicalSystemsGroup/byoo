"""The chief engineer's walk: a one-page sheet he runs himself, and the record a recorder makes of it afterwards.

The scope's deliverable D-3 and the second half of its finish line: a one-page sheet, from the first-user
scenario and the worked use, that the chief engineer can run himself on a clean checkout, and its record
template. Protocol 7.9 governs both: no brief, no statement log, no fresh agent and no time are imposed on him,
and the record is made afterwards by a recorder (never him) from the instance's own records and his words.

- `walk/SHEET.txt` is one page, names only documents a user reads (and the disposable form's `up.sh`), uses only
  entry names `up.sh` accepts, and holds nothing of protocol 4.1's list of what a brief never holds. It is a
  `.txt` file because every `.md` file under the runs folder is read as a run record (`test_record.py`).
- `walk/RECORD.md` is a run record by `test_record.py`'s check, carries every field of the protocol in order with
  its name and sources, marks 7.9's rules field by field, and names for the walk exactly the criteria the finish
  line names, read from the scope.
"""

from __future__ import annotations

import json
import math
import re
from fnmatch import fnmatch
from pathlib import Path

from test_record import fields_of, problems, protocol_fields, protocol_sources, section, table

ROOT = Path(__file__).resolve().parents[2]
WALK = ROOT / "work-packages" / "WP6e-runs" / "walk"
SHEET = WALK / "SHEET.txt"
RECORD = WALK / "RECORD.md"
SCOPE = ROOT / "work-packages" / "WP6e-scope-of-work.md"
PROTOCOL = ROOT / "docs" / "user-testing" / "protocol.md"
UP = ROOT / "deploy" / "disposable" / "up.sh"
BINDINGS = ROOT / "deploy" / "disposable" / "operator" / "bindings-entries.json"

# The scope asks for "a one-page sheet". A printed page is taken as 66 lines of 80 columns: 11-inch paper at six
# lines an inch, and an 8-inch line at ten characters an inch (the typewriter's and the line printer's page). A
# longer line counts as the lines it wraps to.
PAGE_LINES, PAGE_COLUMNS = 66, 80

# The documents a user reads (the guide's set and the generated reference), and the disposable form's script.
USER_DOCUMENTS = ("docs/guide/*.md", "docs/reference/*.md", "deploy/disposable/up.sh")
USER_DOCUMENTS += ("deploy/disposable/README*",)

# Protocol 4.1's list of what a brief never holds, as it would appear in the sheet.
EXCLUDED = {
    "a criterion": r"\bUC-\d|\bcriteri",
    "a success test": r"\bsuccess tests?\b",
    "a verdict rule": r"\bverdict|\bV-\d",
    "a seeded condition": r"\bseeded\b|\bwithheld\b",
    "the evaluator's side": r"\bevaluator",
    "a test file": r"\btest_\w*\.py\b|\btests/|\bconftest\b",
    "a unit id": r"\bU\d+[a-z]?\d*\b|\bWP\d+[a-z]?(?:-\d+)?-U",
}

PATH = re.compile(
    r"(?<![\w./<-])(?:[\w.-]*\w(?:/[\w.-]+)+/?|[\w-]+\.(?:md|sh|py|txt|json|ya?ml|toml)\b)"
)


def sheet() -> str:
    assert SHEET.is_file(), f"{SHEET.relative_to(ROOT)} is missing"
    return SHEET.read_text()


def record() -> str:
    assert RECORD.is_file(), f"{RECORD.relative_to(ROOT)} is missing"
    return RECORD.read_text()


# ---- the sheet -----------------------------------------------------------------------------------------


def test_the_sheet_is_one_page():
    lines = sheet().splitlines()
    printed = sum(max(1, math.ceil(len(line) / PAGE_COLUMNS)) for line in lines)
    assert printed <= PAGE_LINES, f"the sheet prints to {printed} lines, a page holds {PAGE_LINES}"


def test_every_document_the_sheet_names_exists_and_is_one_a_user_reads():
    named = {p.rstrip(".") for p in PATH.findall(sheet())}
    assert {"docs/guide/README.md", "deploy/disposable/up.sh"} <= named, named
    for path in sorted(named):
        assert any(fnmatch(path, pattern) for pattern in USER_DOCUMENTS), (
            f"{path} is not a document a user reads"
        )
        assert (ROOT / path).is_file(), f"{path} does not exist"


def test_every_entry_name_the_sheet_gives_up_sh_is_one_it_accepts():
    accepted = re.search(r'^names="([^"]+)"$', UP.read_text(), re.MULTILINE)
    assert accepted, "up.sh no longer lists the names it accepts"
    names = set(accepted.group(1).split("|"))
    given = re.findall(r"--entries[ =](\S+)", sheet())
    assert given, "the sheet does not say how to bring up the hosted instance"
    for value in given:
        assert set(re.split(r"[,|]", value.strip("`.,;)"))) <= names, (value, sorted(names))


def test_the_sheet_holds_nothing_a_brief_never_holds():
    text = sheet()
    held = {what: re.findall(rule, text, re.IGNORECASE) for what, rule in EXCLUDED.items()}
    assert {what: hits for what, hits in held.items() if hits} == {}


# ---- the record ----------------------------------------------------------------------------------------


def walk_column() -> dict[str, str]:
    """Each field's entry in the record's column for the walk (protocol 7.9), by field id."""
    rows = table(record(), "field", "filled by", "from", "in the walk (protocol 7.9)")
    return {row["field"]: row["in the walk (protocol 7.9)"] for row in rows}


def test_the_walk_record_passes_the_run_record_check():
    assert problems(record()) == []


def test_the_walk_record_has_every_field_in_order_with_its_name_and_sources():
    text = record()
    headings = re.findall(r"^## (E-\d+)\b(.*)$", text, re.MULTILINE)
    assert [f for f, _ in headings] == protocol_fields()
    sources = protocol_sources()
    for f, rest in headings:
        name, by, source = sources[f]
        assert name.strip() in rest, (f, rest)
        row = re.search(rf"^\| {f} \|(.*)$", text, re.MULTILINE)
        assert row and by in row.group(1) and source in row.group(1), (f, by, source)


def test_the_walk_record_is_a_real_run_under_his_own_identity():
    e1 = fields_of(record()).get("E-1", "")
    assert re.search(r"Real or synthetic run:\s*real\b", e1), "the walk is a real run"
    classes = [row["class"].lower() for row in table(e1, "id", "role", "class")]
    assert "real person" in classes and set(classes) <= {"real person", "machine"}, classes
    tests = {b["subject"] for b in json.loads(BINDINGS.read_text())["bindings"] if b["test"]}
    ids = {row["id"].strip("`") for row in table(e1, "id", "role", "class")}
    assert not ids & tests, f"a test identity in the walk: {sorted(ids & tests)}"


def test_the_recorder_fills_every_field_and_never_he():
    column = walk_column()
    assert set(column) == set(protocol_fields()), sorted(column)
    assert all("recorder" in entry for entry in column.values()), column
    rule = section(PROTOCOL.read_text(), "7.9")
    assert "never the participant" in rule and "never the participant" in record()


def test_the_fields_7_9_takes_from_the_instance_or_leaves_not_recorded_say_so():
    rule = section(PROTOCOL.read_text(), "7.9")
    recorded = re.search(r"^1\. \*\*What is recorded\.\*\*.*$", rule, re.MULTILINE)
    limited = re.search(r"^3\. \*\*What cannot be recorded.*$", rule, re.MULTILINE)
    assert recorded and limited, "protocol 7.9 no longer has its items 1 and 3"
    from_instance = set(re.findall(r"E-\d+", recorded.group(0)))
    measures = next(f for f, (name, _, _) in protocol_sources().items() if name == "The measures")
    left = set(re.findall(r"E-\d+", limited.group(0))) | {measures}
    column = walk_column()
    assert {f for f in from_instance if "instance's own records" not in column[f]} == set()
    assert {f for f in left if "not recorded" not in column[f]} == set()
    assert "not tested" in fields_of(record())["E-7"]


def criteria_named(text: str) -> set[str]:
    """The criteria `text` names, a range such as "UC-1a to UC-1d" read as every criterion in it."""
    found: set[str] = set()
    for first, last in re.findall(r"\b(UC-\d+[a-z]?)(?: to (UC-\d+[a-z]?))?", text):
        if not last:
            found.add(first)
            continue
        (n, a), (m, b) = (re.match(r"UC-(\d+)([a-z]?)", c).groups() for c in (first, last))
        assert n == m and a and b, f"a range the check does not read: {first} to {last}"
        found |= {f"UC-{n}{chr(c)}" for c in range(ord(a), ord(b) + 1)}
    return found


def test_the_criteria_the_walk_record_names_are_the_finish_lines():
    line = section(SCOPE.read_text(), "The finish line")
    walk = re.search(r"^2\. .*", line, re.MULTILINE | re.DOTALL)
    assert walk, "the scope's finish line has no item 2 (the chief engineer's walk)"
    expected = criteria_named(walk.group(0))
    assert expected, "the finish line's item 2 names no criterion"
    verdicts = table(fields_of(record()).get("E-7", ""), "criterion", "verdict")
    assert {row["criterion"] for row in verdicts} == expected


# ---- the finish line's walk, on one instance -----------------------------------------------------------

# Words too common to say whether an act is in the sheet.
COMMON = {"the", "and", "its", "his", "with", "from", "was", "one", "why"}


def words(text: str) -> set[str]:
    return set(re.findall(r"[a-z]+", re.sub(r"'s\b|'", "", text.lower()))) - COMMON


def finish_line_steps() -> dict[str, list[str]]:
    """Each step of the finish line's item 2 (Set, Operate, Produce, Maintain) and the acts listed under it,
    read from the scope. A step's own condition (Maintain's "a later day, a fresh session") is one of its acts.
    What an act must show, after a semicolon or in brackets inside an act, is a check on it, which protocol 4.1
    keeps out of the sheet, so it is not asked of the sheet."""
    line = section(SCOPE.read_text(), "The finish line")
    steps = re.findall(r"^\s*- \*\*(\w+)(?: \(([^)]*)\))?:\*\* (.*)$", line, re.MULTILINE)
    assert [s for s, _, _ in steps] == ["Set", "Operate", "Produce", "Maintain"], steps
    acts = {}
    for step, condition, body in steps:
        body = re.sub(r"\s*\([^)]*\)", "", body.split(";")[0]).rstrip(".")
        acts[step] = [condition] * bool(condition) + re.split(r", (?:and )?", body)
    return acts


def sheet_steps() -> dict[str, str]:
    """The sheet's numbered parts by the first word of their heading."""
    parts = re.split(r"^\d+\. ", sheet(), flags=re.MULTILINE)[1:]
    return {part.split()[0].strip(":").upper(): part for part in parts}


def test_every_step_and_act_of_the_finish_line_walk_is_in_the_sheet():
    parts = sheet_steps()
    missing = {}
    for step, acts in finish_line_steps().items():
        assert step.upper() in parts, f"the sheet has no part for {step}"
        have = words(parts[step.upper()])
        missing |= {
            f"{step}: {act}": sorted(words(act) - have) for act in acts if words(act) - have
        }
    assert missing == {}


def test_the_seed_the_attribute_and_the_attachments_are_where_their_steps_are():
    parts = sheet_steps()
    assert {"seed", "attribute"} <= words(parts.get("SET", "")), "Set: the seed, the attribute"
    assert "attachments" in words(parts.get("OPERATE", "")), "Operate: the attachments"


def test_the_sheet_fixes_no_pairing_for_a_part_and_keeps_one_instance_throughout():
    accepted = re.search(r'^names="([^"]+)"$', UP.read_text(), re.MULTILINE)
    assert accepted, "up.sh no longer lists the names it accepts"
    names = accepted.group(1).split("|")
    text = PATH.sub("", sheet())
    bring_up = [line for line in text.splitlines() if "--entries" in line]
    assert len(bring_up) == 1, "one bring-up, for the one instance"
    named = re.compile(rf"(?<![\w-])(?:{'|'.join(map(re.escape, names))})(?![\w-])")
    fixed = [
        line.strip() for line in text.splitlines() if "--entries" not in line and named.search(line)
    ]
    assert fixed == [], "an entry named outside the bring-up line fixes it for a part"
    other = r"\binstances\b|\b(?:another|second|new|other|different|each) instance\b"
    assert not re.findall(other, text, re.IGNORECASE), "the walk keeps one instance"
    parts = sheet_steps()
    starts = [
        p
        for p, body in parts.items()
        if re.search(r"\bstart\b[^.]*\binstance\b", body, re.IGNORECASE)
    ]
    assert starts == ["SET"], f"the instance is started once, in Set: {starts}"
    assert "same instance" in parts.get("MAINTAIN", ""), "Maintain is on the same instance"
