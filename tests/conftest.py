"""The logging and warnings state of the process, given back after every module of tests.

Tests run in one process in the whole-tree check. Code that puts a record factory into logging, or sends
warnings through logging, in this process leaves them for the files after it unless its module restores them;
a sub-conftest that saves the state a module began with would then save the leaked one. This fixture is at the
root, so it is set up before the module-scoped fixtures of a test file and of a sub-conftest (autouse fixtures of
a higher conftest come first among those of one scope): each module begins with the state the process began
with, and gives it back after.

A child process a test starts imports the tests' helpers as the test does: when the session starts, the folders
pytest's `pythonpath` puts on this process's path go first on `PYTHONPATH`, ahead of the entries already there,
so every child that inherits the environment has them (a child given an environment of its own sets its own).
"""

import logging
import os
import warnings
from pathlib import Path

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


def pytest_configure(config):
    config.addinivalue_line(
        "markers", "conformance: a test of the contract suite (tests/conformance)"
    )


@pytest.hookimpl(tryfirst=True)
def pytest_collection_modifyitems(config, items):
    """The conformance suite's marks, from ``tests/conformance/registry.yaml`` (WP41, default 7).

    The ``conformance`` mark goes to every test the registry names and to every test under ``tests/conformance``;
    a failing entry's written test runs strict-xfail, naming the clause and the package that closes it, unless it
    already carries its own xfail mark. It runs first, so that ``-m conformance`` selects what it marks. A tree with
    no registry (this file copied into a scratch tree) is marked by nothing.
    """
    import yaml

    registry = Path(__file__).parent / "conformance" / "registry.yaml"
    named = {}
    text = registry.read_text(encoding="utf-8") if registry.exists() else "clauses: []"
    for entry in yaml.safe_load(text)["clauses"]:
        for test in entry.get("tests", []):
            if test not in named or entry["status"] == "failing":
                named[test] = (
                    entry  # a test a failing entry names runs strict-xfail, whoever else names it
                )
    for item in items:
        entry = named.get(item.nodeid.split("[")[0])
        if entry or item.nodeid.startswith("tests/conformance/"):
            item.add_marker(pytest.mark.conformance)
        if entry and entry["status"] == "failing" and not item.get_closest_marker("xfail"):
            why = f"{entry['id']} fails against {entry['subject']}; {entry['closes']} closes it"
            item.add_marker(pytest.mark.xfail(strict=True, reason=why))
