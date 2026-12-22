"""The release set built once per session, offline, into a temporary directory outside the repository."""

from __future__ import annotations

from pathlib import Path

import pytest
from release_kit import build


@pytest.fixture(scope="session")
def built(tmp_path_factory) -> Path:
    out = tmp_path_factory.mktemp("built")
    build(out)
    return out
