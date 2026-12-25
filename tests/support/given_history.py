"""A run record's pins of what the run was given, read from the repository's history.

A record of a run is the evidence of what it was given: each document by its git blob (in full or by a 12-hex
prefix) and the repository path it was given from, or each source at a commit the record names. A page edited
after the run leaves the record true, so a pin is checked against history, never against the working tree: the
prefix resolves to exactly one blob (`git rev-parse --verify --quiet <pin>^{blob}`), and that blob was the
content of the named path at some commit of HEAD's history (`git log -m --find-object=<blob> HEAD -- <path>` is
not empty; `-m` counts a blob a merge made). HEAD's history, not `--all`: the evidence is the branch's own, not a
stray ref's. The content is then the blob's own (`git cat-file blob`). A shallow clone cannot show history, so
every reading fails on one first, rather than passing on what it happens to hold.
"""

from __future__ import annotations

import functools
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SHALLOW = (
    "the repository's history is shallow: the pinned blobs cannot be checked; check out full history"
    " (fetch-depth: 0)"
)


def _git(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=root, capture_output=True, check=False)


def _full_history(root: Path) -> None:
    got = _git(root, "rev-parse", "--is-shallow-repository")
    if got.returncode != 0:
        pytest.fail(f"git reads no repository at {root}: {got.stderr.decode().strip()}")
    if got.stdout.decode().strip() != "false":
        pytest.fail(SHALLOW)


def resolve(pin: str, root: Path = ROOT) -> str:
    """The one blob the pin names, in full; fails on a shallow clone, or a pin naming no blob or several."""
    _full_history(root)
    got = _git(root, "rev-parse", "--verify", "--quiet", f"{pin}^{{blob}}")
    if got.returncode != 0:
        pytest.fail(
            f"the pin {pin} names no single blob of the repository (none, or more than one)"
        )
    return got.stdout.decode().strip()


@functools.cache  # a pin and HEAD's history do not change within a run
def pinned(pin: str, path: str, root: Path = ROOT) -> bytes:
    """The content of `path` as the pin gives it: a blob that was that path at some commit of HEAD's history."""
    blob = resolve(pin, root)
    found = _git(
        root, "log", "-m", "-n1", "--format=%H", f"--find-object={blob}", "HEAD", "--", path
    )
    if found.returncode != 0 or not found.stdout.strip():
        pytest.fail(f"the pin {pin} ({blob}) was never the content of {path} in HEAD's history")
    return _git(root, "cat-file", "blob", blob).stdout


def at_commit(commit: str, path: str, root: Path = ROOT) -> bytes:
    """The content of `path` at the commit a record names, which must be in HEAD's history."""
    _full_history(root)
    got = _git(root, "rev-parse", "--verify", "--quiet", f"{commit}^{{commit}}")
    if got.returncode != 0:
        pytest.fail(f"the record's commit {commit} names no single commit of the repository")
    full = got.stdout.decode().strip()
    if _git(root, "merge-base", "--is-ancestor", full, "HEAD").returncode != 0:
        pytest.fail(f"the record's commit {commit} is not in HEAD's history")
    shown = _git(root, "cat-file", "blob", f"{full}:{path}")
    if shown.returncode != 0:
        pytest.fail(f"{path} is not in the record's commit {commit}")
    return shown.stdout


def laid(files: dict[str, bytes], into: Path) -> list[Path]:
    """Writes each repository path's content under `into`, at that path; gives the files, in order."""
    out = []
    for path, content in files.items():
        (into / path).parent.mkdir(parents=True, exist_ok=True)
        (into / path).write_bytes(content)
        out.append(into / path)
    return out
