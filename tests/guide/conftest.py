"""The guide's tests: the process-wide state a test that starts the hosted service in this process changes.

`hosted` (from `tests/surface`) starts the service in this process, which puts in the bounded record factory
(`lines.install`) and sends warnings through logging. `tests/surface/conftest.py` gives that state back after
each of its own tests; a test here is outside it, so each test here gets back the factory it started with (and
warnings back on their own path), and no test of another directory sees it when all run in one process.
"""

import logging

import pytest


@pytest.fixture(autouse=True)
def _record_factory_restored():
    factory = logging.getLogRecordFactory()
    yield
    logging.setLogRecordFactory(factory)
    logging.captureWarnings(False)
