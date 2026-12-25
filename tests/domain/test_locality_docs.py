"""WP5f R-11: `docs/domain-rules.py` fails on a rule without a locality, on a malformed one and on a global one
with no reason, and on a table that disagrees with `rules.ini`. One seeded mismatch for each, in a scratch copy of
the document (the script reads `rules.ini` in place, so the forms of a bad statement are put to its checker)."""

import importlib.util
import re
import subprocess
import sys
from pathlib import Path

import pytest
from support.records import declared_ids

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "docs" / "domain-rules.py"
DOC = ROOT / "docs" / "domain-rules.md"
INI = ROOT / "packages" / "scat-tools" / "src" / "scat_tools" / "checks" / "rules.ini"


def run(table: Path | None = None) -> subprocess.CompletedProcess:
    cmd = [sys.executable, str(SCRIPT)] + (["--table", str(table)] if table else [])
    return subprocess.run(cmd, capture_output=True, text=True, check=False)


def seeded(tmp_path: Path, old: str, new: str) -> Path:
    text = DOC.read_text(encoding="utf-8")
    assert text.count(old) == 1, old
    copy = tmp_path / "domain-rules.md"
    copy.write_text(text.replace(old, new), encoding="utf-8")
    return copy


@pytest.fixture(scope="module")
def script():
    spec = importlib.util.spec_from_file_location("domain_rules_script", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_every_rule_of_the_table_states_a_locality_and_the_script_passes():
    done = run()
    assert done.returncode == 0, done.stderr
    rows = re.findall(
        r"^\| `(SCAT-[A-Z-]+)` .*\| (record|neighbourhood \d+|global: .+) \|$",
        DOC.read_text(),
        re.MULTILINE,
    )
    assert len(rows) == len(declared_ids(DOC, "SCAT"))


def test_a_table_that_disagrees_with_rules_ini_fails(tmp_path):
    row = re.search(r"^\| `SCAT-FM-TYPE` .*$", DOC.read_text(), re.MULTILINE).group(0)
    assert row.endswith("| record |")
    done = run(seeded(tmp_path, row, row[: -len("| record |")] + "| neighbourhood 1 |"))
    assert done.returncode == 1
    assert "SCAT-FM-TYPE: the table says `neighbourhood 1`, rules.ini says `record`" in done.stderr


def test_a_global_whose_reason_is_cut_to_nothing_fails(tmp_path):
    row = re.search(r"^\| `SCAT-CAP` .*$", DOC.read_text(), re.MULTILINE).group(0)
    done = run(seeded(tmp_path, row, row[: row.index("| global: ")] + "| global: |"))
    assert done.returncode == 1
    assert "SCAT-CAP" in done.stderr


def test_a_rule_with_no_row_in_the_locality_section_fails(tmp_path):
    row = re.search(r"^\| SCAT-STATEMENT \|.*$", DOC.read_text(), re.MULTILINE).group(0)
    done = run(seeded(tmp_path, row + "\n", ""))
    assert done.returncode == 1
    assert "SCAT-STATEMENT: no row in the table of the section Locality" in done.stderr


def test_a_locality_section_that_does_not_say_what_the_rule_reads_fails(tmp_path):
    row = re.search(r"^\| SCAT-FIELD \|.*$", DOC.read_text(), re.MULTILINE).group(0)
    done = run(seeded(tmp_path, row, "| SCAT-FIELD | record | page |"))
    assert done.returncode == 1
    assert "SCAT-FIELD: the section Locality does not say what the rule reads" in done.stderr


@pytest.mark.parametrize(
    ("value", "complaint"),
    [
        ("", "no locality"),
        ("local", "none of record, neighbourhood"),
        ("record 1", "none of record, neighbourhood"),
        ("neighbourhood", "none of record, neighbourhood"),
        ("global", "none of record, neighbourhood"),
        ("global: short", "under 20 characters"),
    ],
)
def test_the_checker_names_a_rule_without_a_locality_or_with_a_bad_one(script, value, complaint):
    problems = script.locality_problems("SCAT-X", value, "rules.ini")
    assert len(problems) == 1 and "SCAT-X" in problems[0] and complaint in problems[0]


@pytest.mark.parametrize(
    "value", ["record", "neighbourhood 2", "global: it reads every page of the vault"]
)
def test_the_checker_accepts_the_three_forms(script, value):
    assert script.locality_problems("SCAT-X", value, "rules.ini") == []


def test_the_ini_of_scat_states_one_locality_key_in_each_section():
    sections = re.findall(r"^\[(SCAT-[A-Z-]+)\]$", INI.read_text(), re.MULTILINE)
    keys = re.findall(r"^locality = ", INI.read_text(), re.MULTILINE)
    assert len(sections) == len(keys) == 32
