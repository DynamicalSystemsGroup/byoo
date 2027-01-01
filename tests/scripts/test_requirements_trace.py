"""The requirements trace (notes/mission-3/design/requirements-trace.md) has a row for each requirement.

Every R-n of MISSION-3.md has exactly one row, no row is for a requirement that is not there, each row says
whether it is shown, shown in part or not shown, and every test the table cites (path::name) exists at the head.
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MISSION = ROOT / "MISSION-3.md"
TRACE = ROOT / "notes" / "mission-3" / "design" / "requirements-trace.md"
STATUSES = ("shown in part", "shown", "not shown")
ROW = re.compile(r"^\| (R-\d+) \|(.*)\|\s*$")
CITE = re.compile(r"`(tests/[\w./-]+\.py)(?:::(\w+))?`")


def rows(path: Path) -> list[tuple[str, list[str]]]:
    found = []
    for line in path.read_text().splitlines():
        match = ROW.match(line)
        if match:
            found.append((match.group(1), [c.strip() for c in match.group(2).split("|")]))
    return found


def test_each_requirement_of_the_mission_has_exactly_one_row():
    wanted = [r for r, _ in rows(MISSION)]
    assert wanted == [f"R-{n}" for n in range(1, 22)]
    assert sorted(r for r, _ in rows(TRACE)) == sorted(wanted)


def test_each_row_has_its_cells_and_a_status():
    for rid, cells in rows(TRACE):
        assert len(cells) == 4, rid
        assert cells[3].startswith(STATUSES), (rid, cells[3])
        if cells[3].startswith("shown"):
            assert CITE.search(cells[2]), (rid, "shown with no test cited")


def test_every_test_the_table_cites_exists():
    cited = 0
    for rid, cells in rows(TRACE):
        for path, name in CITE.findall(cells[2]):
            cited += 1
            assert (ROOT / path).is_file(), (rid, path)
            if name:
                assert re.search(rf"^\s*def {name}\(", (ROOT / path).read_text(), re.MULTILINE), (
                    rid,
                    path,
                    name,
                )
    assert cited > 0
