"""A module of tests gives back the process-wide logging state it changed, whichever directory it is in (WP7-T1).

The one-process check of the whole tree runs the files of every directory in one process. Code that starts a
service in this process puts in a record factory and sends warnings through logging; a directory without its own
restoring fixture left both for every later file, and a directory's own conftest that saves the state a module
began with then saved the leaked one. The first mission's tests had a service to start (`lines.install`) and a
conftest of that kind (`tests/surface/conftest.py`); both were deleted by WP18, and the case keeps their shape
in the stand-ins below.

The case builds a small tree of its own and runs it in ONE separate pytest process (never in this one):

- `a_polluter`: a module whose module-scoped fixture starts the service and leaves it started;
- `b_plain`: a module whose own module-scoped fixture finds the state it began with;
- `surface`: a conftest that saves the state a module began with, as the deleted one did, and a test that
  finds the state it began with.

The root `tests/conftest.py` is copied in as the tree's root conftest.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

POLLUTER = """
import logging

import pytest


def install():
    # what starting the service did: warnings go through logging, and a marked record factory goes in
    logging.captureWarnings(True)
    current = logging.getLogRecordFactory()

    def factory(*args, **kwargs):
        return current(*args, **kwargs)

    factory.bounded = True
    logging.setLogRecordFactory(factory)


@pytest.fixture(scope="module")
def serving():
    install()
    yield  # and it leaves it started


def test_the_service_is_started_for_the_module(serving):
    assert getattr(logging.getLogRecordFactory(), "bounded", False)
"""

PLAIN = """
import logging

import pytest


@pytest.fixture(scope="module")
def begun():
    return getattr(logging.getLogRecordFactory(), "bounded", False), logging._warnings_showwarning


def test_a_module_scoped_fixture_finds_the_state_it_began_with(begun):
    assert begun == (False, None)
"""

SURFACE_CONFTEST = """
import logging

import pytest


@pytest.fixture(autouse=True, scope="module")
def _record_factory_restored_after_the_file():
    factory = logging.getLogRecordFactory()
    yield
    logging.setLogRecordFactory(factory)
    logging.captureWarnings(False)
"""

SURFACE = """
import logging


def test_a_test_under_the_surface_finds_the_state_it_began_with():
    assert not getattr(logging.getLogRecordFactory(), "bounded", False)
    assert logging._warnings_showwarning is None
"""


def test_a_module_that_starts_the_service_leaves_the_state_it_found_for_every_later_module(
    tmp_path,
):
    tests = tmp_path / "tests"
    for name, text in (
        ("a_polluter/test_polluter.py", POLLUTER),
        ("b_plain/test_plain.py", PLAIN),
        ("surface/test_surface_victim.py", SURFACE),
        ("surface/conftest.py", SURFACE_CONFTEST),
    ):
        (tests / name).parent.mkdir(parents=True, exist_ok=True)
        (tests / name).write_text(text, encoding="utf-8")
    root = ROOT / "tests" / "conftest.py"
    (tests / "conftest.py").write_text(
        root.read_text("utf-8") if root.exists() else "", encoding="utf-8"
    )
    done = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "-q",
            "-p",
            "no:cacheprovider",
            "-p",
            "no:randomly",
            "tests",
        ],
        check=False,
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert done.returncode == 0 and "3 passed" in done.stdout, done.stdout[-3000:]
