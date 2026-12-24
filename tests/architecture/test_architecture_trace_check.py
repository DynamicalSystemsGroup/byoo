"""The trace check of the architecture note (WP7 U2, R-2, R-8): every element id of D-7 has a row in
`docs/architecture/trace.md`, every cited path exists, `pending` stands only for a named list of ids, and the
check runs in the fast tier. The check is `docs/architecture/check.py`; each test plants one error in the real
trace and asks that the check name it."""

from __future__ import annotations

import importlib.util
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CHECK = REPO / "docs" / "architecture" / "check.py"
TRACE = REPO / "docs" / "architecture" / "trace.md"
LOGICAL = REPO / "docs" / "architecture" / "logical.md"


def load():
    assert CHECK.is_file(), "docs/architecture/check.py does not exist"
    spec = importlib.util.spec_from_file_location("architecture_check_under_test", CHECK)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def trace_text() -> str:
    assert TRACE.is_file(), "docs/architecture/trace.md does not exist"
    return TRACE.read_text(encoding="utf-8")


def row_index(text: str, eid: str) -> int:
    lines = text.splitlines()
    for n, line in enumerate(lines):
        if re.match(rf"^\|\s*{re.escape(eid)}\s*\|", line):
            return n
    raise AssertionError(f"no row for {eid} in trace.md")


def with_cell(text: str, eid: str, column: int, value: str) -> str:
    """The trace with one cell of one row replaced (column 1 is code, 2 is instance data)."""
    lines = text.splitlines()
    n = row_index(text, eid)
    cells = [c.strip() for c in lines[n].strip().strip("|").split("|")]
    cells[column] = value
    lines[n] = "| " + " | ".join(cells) + " |"
    return "\n".join(lines) + "\n"


def without_row(text: str, eid: str) -> str:
    lines = text.splitlines()
    del lines[row_index(text, eid)]
    return "\n".join(lines) + "\n"


def test_the_repository_trace_passes():
    found = load().problems(REPO)
    assert found == [], "\n".join(found)


def test_every_element_id_of_the_note_has_a_row():
    mod = load()
    ids = mod.element_ids(LOGICAL.read_text(encoding="utf-8"))
    assert len(ids) >= 71, f"the note's ids were not read: {len(ids)}"
    rows = mod.trace_rows(trace_text())
    missing = [i for i in ids if i not in rows]
    assert missing == [], f"ids with no row: {missing}"


def test_a_planted_missing_row_fails():
    found = load().problems(REPO, trace_text=without_row(trace_text(), "MX-4"))
    assert any("MX-4" in p and "no row" in p for p in found), found


def test_a_planted_bad_path_fails():
    mod = load()
    text = with_cell(trace_text(), "MX-1", 1, "`src/byoo/step/step_that_is_not_there.py`")
    found = mod.problems(REPO, trace_text=text)
    assert any("MX-1" in p and "step_that_is_not_there.py" in p for p in found), found


def test_a_bad_path_in_the_instance_data_column_fails():
    text = with_cell(
        trace_text(), "SP-2", 2, "`packages/ant-entry/src/ant_entry/domain/nothing.ttl`"
    )
    found = load().problems(REPO, trace_text=text)
    assert any("SP-2" in p and "nothing.ttl" in p for p in found), found


def test_pending_is_not_accepted_for_an_id_off_the_named_list():
    mod = load()
    off_list = next(
        i for i in mod.element_ids(LOGICAL.read_text(encoding="utf-8")) if i not in mod.PENDING
    )
    text = with_cell(trace_text(), off_list, 2, "pending: WP6b-2 (the registry)")
    found = mod.problems(REPO, trace_text=text)
    assert any(off_list in p and "pending" in p for p in found), found


def test_pending_is_accepted_for_the_named_ids():
    mod = load()
    assert mod.PENDING, "the named list of pending ids is empty"
    ids = set(mod.element_ids(LOGICAL.read_text(encoding="utf-8")))
    assert set(mod.PENDING) <= ids, sorted(set(mod.PENDING) - ids)
    text = trace_text()
    for eid in mod.PENDING:
        text = with_cell(text, eid, 2, "pending: WP6b-2 (the entries and registry)")
    assert mod.problems(REPO, trace_text=text) == []


def test_none_needs_a_stated_reason():
    mod = load()
    for bare in ("none", "none yet", "none yet:", "none yet:   "):
        found = mod.problems(REPO, trace_text=with_cell(trace_text(), "PH-19", 2, bare))
        assert any("PH-19" in p and "reason" in p for p in found), (bare, found)
    ok = with_cell(trace_text(), "PH-19", 2, "none yet: nothing of an entry states a bound")
    assert mod.problems(REPO, trace_text=ok) == []


def test_a_cell_that_is_neither_paths_nor_none_nor_pending_fails():
    found = load().problems(REPO, trace_text=with_cell(trace_text(), "IF-2", 1, "see the code"))
    assert any("IF-2" in p for p in found), found


def test_a_row_for_an_id_the_note_does_not_have_fails():
    text = (
        trace_text().rstrip("\n")
        + "\n| MX-99 | `src/byoo/step/step.py` | none yet: no such element |  |\n"
    )
    found = load().problems(REPO, trace_text=text)
    assert any("MX-99" in p for p in found), found


def test_a_second_row_for_one_id_fails():
    text = trace_text()
    line = text.splitlines()[row_index(text, "SP-1")]
    found = load().problems(REPO, trace_text=text.rstrip("\n") + "\n" + line + "\n")
    assert any("SP-1" in p and "twice" in p for p in found), found


def test_the_command_exits_0_on_the_repository_and_1_on_a_tree_without_the_note(tmp_path):
    assert CHECK.is_file(), "docs/architecture/check.py does not exist"
    ok = subprocess.run([sys.executable, str(CHECK)], capture_output=True, text=True, check=False)
    assert ok.returncode == 0, ok.stdout + ok.stderr
    bad = subprocess.run(
        [sys.executable, str(CHECK), "--root", str(tmp_path)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert bad.returncode == 1, bad.stdout + bad.stderr


def test_the_check_runs_in_the_fast_tier():
    script = (REPO / "scripts" / "check.sh").read_text(encoding="utf-8")
    steps = re.findall(r'^step "([^"]*)" (.*)$', script, re.MULTILINE)
    wired = [name for name, command in steps if "docs/architecture/check.py" in command]
    assert wired, "scripts/check.sh has no step that runs docs/architecture/check.py"
    before_full = script.index("docs/architecture/check.py") < script.index('if [ "$full" -eq 1 ]')
    assert before_full, "the step is inside the --full branch"
