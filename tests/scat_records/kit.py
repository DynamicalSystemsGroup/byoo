"""Shared fixtures for the SCAT adoption tests (WP5d-U7): copies of SCAT's sample vaults, a fixed actor and a
ticking clock, and a git repository around a copy so that `git diff` can say no page changed.

Every test works on a COPY of a sample vault (under `tmp_path`): the vaults in `packages/scat-tools` are
never written. The samples are the 13-page vault (`contracts/examples`), the 36-page vault (`koi`) and the
three sub-vaults of `node-pages` (68 + 71 + 71 = 210 pages); the sub-vaults each have their own `scat.toml`,
so each gets its own store.
"""

from __future__ import annotations

import dataclasses
import subprocess
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path

SCAT = Path(__file__).resolve().parents[2] / "packages" / "scat-tools"
SAMPLES = {
    "examples": (SCAT / "contracts" / "examples", ("",), 13),
    "koi": (SCAT / "research" / "range" / "koi" / "vault", ("",), 36),
    "node-pages": (
        SCAT / "research" / "node-pages" / "vault",
        ("disallowed", "optional", "required"),
        210,
    ),
}

ACTOR = "adopter"
START = "2026-12-21T10:00:00+00:00"


class Ticker:
    """An injectable clock: each call is one second after the last."""

    def __init__(self, start: str = START):
        self.now = datetime.fromisoformat(start)

    def __call__(self) -> datetime:
        out = self.now
        self.now = self.now + timedelta(seconds=1)
        return out.astimezone(UTC)


@dataclass(frozen=True)
class Sample:
    base: Path
    """The copy's top folder (the git repository)."""
    roots: tuple[Path, ...]
    """Each vault of the copy: a folder with its own `scat.toml`."""
    pages: int


def git(base: Path, *args: str) -> str:
    done = subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@example.org", *args],
        cwd=base,
        capture_output=True,
        text=True,
        check=True,
    )
    return done.stdout


def vault_state(vault) -> tuple:
    """Every field of what `read_vault` gives, comparable (a `Page` compares by identity, so by its fields)."""
    pages = tuple(
        tuple(
            repr(getattr(p, f.name)) if f.name == "model_error" else getattr(p, f.name)
            for f in dataclasses.fields(p)
        )
        for p in vault.pages
    )
    return (
        vault.root,
        pages,
        {k: tuple(p.path for p in v) for k, v in vault.by_name.items()},
        vault.non_pages,
        vault.config,
        vault.backlinks,
    )


def tree(root: Path) -> dict[str, bytes]:
    """Every file under `root` (relative path to bytes), for byte comparisons of a vault."""
    return {
        p.relative_to(root).as_posix(): p.read_bytes()
        for p in sorted(root.rglob("*"))
        if p.is_file()
    }
