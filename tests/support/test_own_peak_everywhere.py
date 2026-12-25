"""Every memory watcher of the tests reads its peak through `own_peak.py`, and nothing else reads `ru_maxrss`.

`test_own_peak.py` holds this for the surface group; this file holds it for the rest of the tests (the step,
assembly, process, shown and domain groups). Children that a test writes out have `tests/support` on their path
(inherited through `PYTHONPATH`) and read `own_peak_bytes()`; a reading of `ru_maxrss` or `getrusage` is the old
one that, on Linux, a child of a large parent read as over a gigabyte at once. A file whose children run under the
shared watcher (`child.py`: `run_child(..., ceiling=...)` or `WATCHER`) reads it there.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from child import uses_the_watcher

TESTS = Path(__file__).resolve().parent.parent

FILES = (
    "step/test_named_scaling.py",
    "step/test_step_version_marker_hostile.py",
    "step/test_shared_parts.py",
    "step/test_step_version_shared.py",
    "step/test_step_version_escape_linear.py",
    "step/test_shared_parts_budget.py",
    "step/test_shared_parts_codecs.py",
    "step/test_status_kind_refused.py",
    "assembly/test_declared_kinds_shapes.py",
    "assembly/test_declaration_entry_kinds.py",
    "assembly/test_declared_name_kinds.py",
    "assembly/declared_flags_support.py",
    "process/test_process_scaling.py",
    "shown/test_shown_echo_cost.py",
    "domain/test_shared_identity_cost.py",
)
# the helper, its tests, and the docstring of the pool test that names the old reading in words
ALLOWED = {
    "own_peak.py",
    "test_own_peak.py",
    "test_own_peak_everywhere.py",
    "test_pool_recycling_held.py",
}
OLD = ("ru_maxrss", "RUSAGE", "getrusage")


def _readers(path: Path) -> list[str]:
    return [
        f"{path.name}:{number}"
        for number, line in enumerate(path.read_text().splitlines(), 1)
        if any(word in line for word in OLD)
    ]


@pytest.mark.parametrize("name", FILES)
def test_the_file_does_not_read_ru_maxrss_or_rusage_itself(name):
    assert not _readers(TESTS / name), _readers(TESTS / name)


@pytest.mark.parametrize("name", FILES)
def test_the_file_reads_the_shared_helper(name):
    text = (TESTS / name).read_text()
    assert "own_peak_bytes" in text or uses_the_watcher(text), name


def test_the_pool_test_names_the_old_reading_only_in_words():
    text = (TESTS / "support" / "test_pool_recycling_held.py").read_text()
    assert "getrusage" not in text and "RUSAGE" not in text


def test_no_file_of_the_tests_but_the_helper_and_its_tests_reads_ru_maxrss_or_rusage():
    found = [
        f"{path.relative_to(TESTS)}:{n}"
        for path in sorted(TESTS.rglob("*.py"))
        if path.name not in ALLOWED
        for n, line in enumerate(path.read_text().splitlines(), 1)
        if any(word in line for word in OLD)
    ]
    assert not found, found
