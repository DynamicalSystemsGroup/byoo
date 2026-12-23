"""The surface's tests: the hosted-form marker (R-18), registered here so that no `pyproject.toml` edit is needed.

`hosted` marks a test that runs a client against the service in its hosted form (streamable HTTP, a token
per identity, in the disposable environment); `pytest -m hosted` selects them.

The record factory the hosted entry point puts in (`lines.install`) is process-wide; each test here gets back
the factory it started with (and warnings back on their own path), so no other test sees it.
"""

import logging

import pytest


@pytest.fixture(autouse=True)
def _record_factory_restored():
    factory = logging.getLogRecordFactory()
    yield
    logging.setLogRecordFactory(factory)
    logging.captureWarnings(False)


def pytest_configure(config):
    config.addinivalue_line(
        "markers",
        "hosted: a client test run against the service in its hosted form (R-18)",
    )
