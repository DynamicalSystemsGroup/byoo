"""Fixtures for the SCAT adoption tests (WP5d-U7): copies of SCAT's sample vaults, a fixed actor and a ticking
clock. Helpers are in `kit.py`."""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest
from adoptkit import ACTOR, SAMPLES, Sample, Ticker, git


@pytest.fixture(autouse=True)
def fixed_actor(monkeypatch):
    """The actor of the SCAT calls: the environment source the command reads (`BYOO_ACTOR`)."""
    monkeypatch.setenv("BYOO_ACTOR", ACTOR)
    monkeypatch.delenv("BYOO_NOW", raising=False)


@pytest.fixture
def ticker() -> Ticker:
    return Ticker()


@pytest.fixture(params=sorted(SAMPLES))
def sample(request, tmp_path) -> Sample:
    """A copy of each sample vault, committed in a git repository of its own."""
    source, subs, pages = SAMPLES[request.param]
    base = tmp_path / request.param
    shutil.copytree(source, base)
    git(base, "init", "-q")
    git(base, "add", "-A")
    git(base, "commit", "-q", "-m", "sample")
    return Sample(base, tuple(base / s for s in subs), pages)


@pytest.fixture
def examples(tmp_path) -> Path:
    """A copy of the 13-page vault (not a repository), for tests that change it."""
    source, _, _ = SAMPLES["examples"]
    root = tmp_path / "examples"
    shutil.copytree(source, root)
    return root


@pytest.fixture
def examples_pair(tmp_path) -> tuple[Path, Path]:
    """Two copies of the 13-page vault, to run one operation with a store and one without."""
    source, _, _ = SAMPLES["examples"]
    out = []
    for name in ("with-store", "no-store"):
        root = tmp_path / name / "vault"
        shutil.copytree(source, root)
        out.append(root)
    return out[0], out[1]
