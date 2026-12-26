"""The parent differential's child reaches what a cases file imports beside it, and gives it a scratch folder.

`work-packages/briefs/parent-differential/differential.py` records what the parent and the head do with each case
of a cases file (`tests/process/engine_matrix_a14e.py`, `tests/domain/domain_matrix_cases.py`), each side in a
`-c` child whose PYTHONPATH is only the sources. A cases file imports a kit beside it by its plain name, and the
test folders are on pytest's `pythonpath`, which that child, given its own environment, does not inherit; a cases
file that reads files of its own makes no folder at import and says so with `write_scratch(folder)` and `SCRATCH`.
The case runs the recorder's child on a small cases file of both kinds, with the head's sources.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECORDER = ROOT / "work-packages" / "briefs" / "parent-differential" / "differential.py"

KIT = 'WORD = "beside"\n'
CASES = """
from pathlib import Path

import recorder_kit  # beside this file, imported by its plain name

SCRATCH = None


def write_scratch(folder):
    (Path(folder) / "note.txt").write_text("written")


def scratch():
    assert SCRATCH is not None, "no scratch folder was given"
    return SCRATCH


CASES = {
    "a kit beside the cases": lambda: recorder_kit.WORD,
    "a file of the scratch folder": lambda: (scratch() / "note.txt").read_text(),
}
"""


def recorder():
    spec = importlib.util.spec_from_file_location("parent_differential_recorder", RECORDER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_recorders_child_reaches_the_kit_beside_the_cases_and_gives_them_a_scratch_folder(
    tmp_path,
):
    folder = tmp_path / "cases"
    folder.mkdir()
    (folder / "recorder_kit.py").write_text(KIT)
    (folder / "small_cases.py").write_text(CASES)
    sources = [str(ROOT / "src"), *sorted(str(p) for p in (ROOT / "packages").glob("*/src"))]
    try:
        got = recorder().run_side(
            sys.executable, sources, str(folder / "small_cases.py"), str(ROOT)
        )
    except SystemExit as stop:  # the recorder stops when a side's child fails
        got = {"the child failed": str(stop)[-400:]}
    assert {k: v for k, v in got.items() if k != "__byoo_file__"} == {
        "a kit beside the cases": ["ok", "'beside'"],
        "a file of the scratch folder": ["ok", "'written'"],
    }
