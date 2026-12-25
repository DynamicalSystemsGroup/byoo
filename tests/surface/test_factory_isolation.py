"""The record factory the hosted service puts in (`lines.install`) is process-wide: no test, and no module whose
fixtures start the service once for all its tests, may leave it installed for the tests of another file.

The check runs two small files under the surface's own `conftest.py`: the first starts the service in a
module-scoped fixture (as a file of tests that serves once does), the second finds the factory it began with.
"""

from __future__ import annotations

from pathlib import Path

pytest_plugins = ["pytester"]

FIRST = """
import pytest
from byoo_surface.mcp import lines


@pytest.fixture(scope="module")
def serving():
    lines.install()  # what starting the service does
    yield


def test_the_service_is_started_for_the_module(serving):
    assert getattr(__import__("logging").getLogRecordFactory(), "bounded", False)
"""

SECOND = """
import logging
import warnings


def test_the_next_file_finds_the_factory_and_the_warnings_it_began_with():
    assert not getattr(logging.getLogRecordFactory(), "bounded", False)
    assert warnings.showwarning.__module__ != "logging"
"""


def test_a_module_that_starts_the_service_leaves_no_factory_for_the_next_file(pytester):
    pytester.makeconftest((Path(__file__).parent / "conftest.py").read_text(encoding="utf-8"))
    pytester.makepyfile(test_a_first=FIRST, test_b_second=SECOND)
    result = pytester.runpytest("-p", "no:cacheprovider", "-q")
    result.assert_outcomes(passed=2)
