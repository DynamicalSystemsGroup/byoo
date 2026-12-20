"""WP49-R1 to R3 and R6: the review of the fixes (research/fixes/review.md) has a row for every rule id of the
catalogue, every fix kind and every edit type of the schema, and no others; each row has its verdicts; an `ok` row
cites a seeded defect that exists, and a `changed` row names a file that exists. The schema's kinds and edits are the
ones it had when the review began."""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REVIEW = ROOT / "research" / "fixes" / "review.md"
SCHEMA = ROOT / "contracts" / "machine-interface.schema.json"
CATALOGUE = ROOT / "contracts" / "rule-catalogue.md"

sys.path.insert(0, str(ROOT / "tests" / "independent"))
sys.path.insert(0, str(ROOT / "tests" / "scripts"))

# R6: the schema's shape as it stood when WP49 began.
FIX_KINDS = {"exact", "options", "slot", "advisory", "manual"}
EDIT_TYPES = {
    "set-field",
    "delete-field",
    "replace-text",
    "delete-line",
    "rename-file",
    "delete-file",
}
SCHEMA_VERSION = 3

COLUMNS = ["Item", "Kind", "Guard", "Remedy", "Decides", "Instruction", "Verdict", "Evidence"]


def tables() -> dict[str, list[dict[str, str]]]:
    """The rows of each table of the review, by the heading above it."""
    out: dict[str, list[dict[str, str]]] = {}
    heading = None
    for line in REVIEW.read_text(encoding="utf-8").split("\n"):
        if line.startswith("## "):
            heading = line[3:].strip()
        elif heading and line.startswith("| `"):
            cells = [c.strip() for c in re.split(r"(?<!\\)\|", line.strip())[1:-1]]
            assert len(cells) == len(COLUMNS), f"a row with {len(cells)} cells: {line[:80]}"
            row = dict(zip(COLUMNS, cells, strict=True))
            row["Item"] = row["Item"].strip("`")
            out.setdefault(heading, []).append(row)
    return out


def catalogue() -> list[tuple[str, str]]:
    """(rule id, least exact kind) of section 3's table, then the refusal of section 5."""
    text = CATALOGUE.read_text(encoding="utf-8")
    rows = re.findall(
        r"^\| (SCAT-[A-Z-]+) \| (?:error|warning|by status) \|.*\| (exact|options|slot|advisory|manual) \|$",
        text,
        re.MULTILINE,
    )
    return [*rows, ("SCAT-DONE-REFUSED", "options")]


def test_the_schema_has_the_kinds_edits_and_version_it_began_with():
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    assert set(schema["$defs"]["Fix"]["properties"]["kind"]["enum"]) == FIX_KINDS
    actions = set(
        re.findall(r'"action": \{ "const": "([a-z-]+)" \}', SCHEMA.read_text(encoding="utf-8"))
    )
    assert actions == EDIT_TYPES
    assert f"schema_version {SCHEMA_VERSION}" in schema["title"]


def test_the_review_has_a_row_for_every_rule_kind_and_edit_and_no_others():
    t = tables()
    assert [r["Item"] for r in t["Rules"]] == [i for i, _ in catalogue()]
    assert {r["Item"] for r in t["Fix kinds"]} == FIX_KINDS
    assert {r["Item"] for r in t["Edit types"]} == EDIT_TYPES
    assert len(t["Fix kinds"]) == len(FIX_KINDS) and len(t["Edit types"]) == len(EDIT_TYPES)


def test_a_rules_kind_in_the_review_is_its_kind_in_the_catalogue():
    kinds = dict(catalogue())
    for row in tables()["Rules"]:
        assert row["Kind"] == kinds[row["Item"]], row["Item"]


def test_every_row_says_who_decides_and_has_a_verdict():
    for rows in tables().values():
        for row in rows:
            assert row["Verdict"] in ("ok", "changed"), row["Item"]
            assert re.search(r"\b(tool|coder)\b", row["Decides"]), row["Item"]
            for key in ("Guard", "Remedy", "Instruction"):
                assert row[key], f"{row['Item']}: no {key}"


def test_an_exact_rule_is_decided_by_the_tool_and_the_others_by_the_coder_in_part():
    for row in tables()["Rules"]:
        if row["Kind"] == "exact":
            assert row["Decides"] == "tool", row["Item"]
        else:
            assert "coder" in row["Decides"], row["Item"]


def test_an_ok_row_cites_an_existing_seed_and_a_changed_row_names_a_file():
    from test_seeded_defects import SEEDS

    seeds = {p.id.split("@")[0] for p in SEEDS}
    for rows in tables().values():
        for row in rows:
            ev = row["Evidence"]
            cited = re.findall(r"seed: ([A-Za-z0-9-]+)", ev)
            for name in cited:
                assert name in seeds, f"{row['Item']}: no seed {name}"
            tests = re.findall(r"test: (\S+)", ev)
            for path in tests:
                assert (ROOT / path).exists(), f"{row['Item']}: no file {path}"
            if row["Verdict"] == "ok":
                assert cited or tests, f"{row['Item']}: an ok row cites no seeded defect"
            else:
                files = re.findall(r"changed: `([^`]+)`", ev)
                assert files, f"{row['Item']}: a changed row names no file"
                for path in files:
                    assert (ROOT / path).exists(), f"{row['Item']}: no file {path}"
