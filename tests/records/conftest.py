"""Shared fixtures for the records tests: a ticking clock and a store factory."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from byoo.records import RecordStore


class Ticker:
    """An injectable clock: each call is one second after the last."""

    def __init__(self, start: str = "2026-01-01T00:00:00+00:00"):
        self.now = datetime.fromisoformat(start)

    def __call__(self) -> datetime:
        out = self.now
        self.now = self.now + timedelta(seconds=1)
        return out.astimezone(UTC)


@pytest.fixture
def ticker() -> Ticker:
    return Ticker()


@pytest.fixture
def make_store(tmp_path, ticker):
    count = []

    def make(declaration=None, name=None, **kwargs) -> RecordStore:
        count.append(1)
        directory = tmp_path / (name or f"records-{len(count)}")
        kwargs.setdefault("clock", ticker)
        kwargs.setdefault("actor", lambda: "alice")
        return RecordStore(directory, declaration, **kwargs)

    return make


@pytest.fixture
def store(make_store) -> RecordStore:
    return make_store()
