"""Every reading the spec's example fillings build carries its procedure and the time the sensor took it (C-B1.5)."""

from __future__ import annotations

import pytest
from functional import base as ex
from functional.examples import eligibility, game, letters, minimal, sensing, traceability


def checked(*args):
    """``Read`` as the fillings call it, refusing a reading that lacks its procedure or its time."""
    r = ex.Read(*args)
    assert r.procedure and r.taken_at, f"a reading of {r.source!r} lacks its procedure or its time"
    return r


@pytest.fixture(autouse=True)
def fillings_build_complete_readings(monkeypatch):
    for module in (eligibility, game, letters, minimal, sensing, traceability):
        monkeypatch.setattr(module, "Read", checked)
