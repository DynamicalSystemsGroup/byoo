"""The base's repo-wide net (`tests/test_bounded_everywhere.py`) drives every registered driver, the surface's
included, so it must hold the same cases whether collected alone, after a surface file or in the whole tree: a
case of the surface's drivers that a child process (which imports the base file only) cannot find is a failure of
the file, not of the driver."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
BASE = "tests/test_bounded_everywhere.py"
SURFACE = "tests/surface/test_surface_checks_self.py"
WITH_SURFACE = 932
"""The cases of the file once the surface's drivers are registered (506 of the base's own)."""


def _ids(*files: str) -> list[str]:
    done = subprocess.run(
        [sys.executable, "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider", *files],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=180,
        check=False,
    )
    assert done.returncode == 0, done.stdout[-600:] + done.stderr[-600:]
    return sorted(line for line in done.stdout.splitlines() if line.startswith(BASE + "::"))


@pytest.fixture(scope="module")
def alone() -> list[str]:
    return _ids(BASE)


@pytest.mark.parametrize(
    "order", [(SURFACE, BASE), (BASE, SURFACE)], ids=["after a surface file", "before one"]
)
def test_the_file_holds_the_same_cases_alone_and_with_a_surface_file(alone, order):
    assert _ids(*order) == alone


def test_the_file_alone_holds_the_cases_of_the_surface_drivers_too():
    got = _ids(BASE)
    assert len(got) >= WITH_SURFACE, f"{len(got)} cases: the surface's drivers are not registered"
    assert any("[codec-write-" in i for i in got) and any("[layer-call-data-" in i for i in got)
