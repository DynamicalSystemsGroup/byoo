"""The logging and warnings state of the process, given back after every module of tests.

Tests run in one process in the whole-tree check. Code that starts the hosted service in this process
(`byoo_surface.mcp.lines.install`) puts in a record factory and sends warnings through logging; a module of any
directory that does so and does not restore it leaves it for the files after it, and `tests/surface/conftest.py`,
which saves the state a module began with, would then save the leaked one. This fixture is at the root, so it is set
up before the module-scoped fixtures of a test file and of a sub-conftest (autouse fixtures of a higher
conftest come first among those of one scope): each module begins with the state the process began with, and
gives it back after.

A child process a test starts imports the tests' helpers as the test does: when the session starts, the folders
pytest's `pythonpath` puts on this process's path go first on `PYTHONPATH`, ahead of the entries already there,
so every child that inherits the environment has them (a child given an environment of its own sets its own).
"""

import logging
import os
import warnings

import pytest


@pytest.fixture(autouse=True, scope="module")
def _logging_and_warnings_state_given_back_after_the_module():
    factory = logging.getLogRecordFactory()
    filters = warnings.filters[:]
    showwarning = warnings.showwarning
    captured = logging._warnings_showwarning is not None
    yield
    logging.setLogRecordFactory(factory)
    if not captured:
        logging.captureWarnings(False)
    warnings.filters[:] = filters
    warnings.showwarning = showwarning


def pytest_sessionstart(session):
    roots = [str(path) for path in session.config.getini("pythonpath")]
    if roots:
        inherited = os.environ.get("PYTHONPATH", "")
        kept = [entry for entry in inherited.split(os.pathsep) if inherited and entry not in roots]
        os.environ["PYTHONPATH"] = os.pathsep.join(roots + kept)
