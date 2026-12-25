"""A run record's pins of what the run was given, read from the repository's history.

A record of a run is the evidence of what it was given: each document by its git blob (in full or by a 12-hex
prefix) and the repository path it was given from, or each source at a commit the record names. A page edited
after the run leaves the record true, so a pin is checked against history, never against the working tree, and
against the record that pins it: the prefix resolves to exactly one blob (`git rev-parse --verify --quiet
<pin>^{blob}`), and at C, the commit that wrote the record's line holding the pin (`git blame --line-porcelain`
of the record as it stands), the path is that blob (`git rev-parse C:<path>`). So a version the path had at
another time fails, as does an uncommitted pin, and the path is literal, never a pattern. The content is then
the blob's own (`git cat-file blob`). A shallow clone cannot show history, so every reading fails on one first,
rather than passing on what it happens to hold.

A caller that reads many pins may pass `memo`, a dict it holds (a test module's, emptied after the module):
each reading is kept there under what it depends on (the record's text and HEAD), and only once it has
succeeded; this module holds nothing between calls.
"""

from __future__ import annotations

import re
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


def _kept(memo: dict | None, key: tuple, make):
    """`make()`, kept in the caller's `memo` under `key`; a failure raises before anything is kept."""
    if memo is None:
        return make()
    if key not in memo:
        memo[key] = make()
    return memo[key]


def _full_history(root: Path, memo: dict | None = None) -> None:
    _kept(memo, ("full history", root), lambda: _not_shallow(root))


def _not_shallow(root: Path) -> bool:
    got = _git(root, "rev-parse", "--is-shallow-repository")
    if got.returncode != 0:
        pytest.fail(f"git reads no repository at {root}: {got.stderr.decode().strip()}")
    if got.stdout.decode().strip() != "false":
        pytest.fail(SHALLOW)
    return True


def resolve(pin: str, root: Path = ROOT) -> str:
    """The one blob the pin names, in full; fails on a shallow clone, or a pin naming no blob or several."""
    _full_history(root)
    got = _git(root, "rev-parse", "--verify", "--quiet", f"{pin}^{{blob}}")
    if got.returncode != 0:
        pytest.fail(
            f"the pin {pin} names no single blob of the repository (none, or more than one)"
        )
    return got.stdout.decode().strip()


NOT_COMMITTED = "0" * 40
"""The commit `git blame` gives a line not yet committed."""


def _blame(
    root: Path, record: str, text: str, head: str, memo: dict | None
) -> tuple[tuple[str, str], ...]:
    key = ("blame", root, record, text, head)
    return _kept(memo, key, lambda: _blamed(root, record))


def _blamed(root: Path, record: str) -> tuple[tuple[str, str], ...]:
    got = _git(root, "blame", "--line-porcelain", "--", record)
    if got.returncode != 0:
        pytest.fail(f"git blames no record {record}: {got.stderr.decode().strip()}")
    commit, out = "", []
    for line in got.stdout.decode().splitlines():
        if line.startswith("\t"):
            out.append((commit, line[1:]))
        elif re.match(r"[0-9a-f]{40} \d+ \d+", line):
            commit = line[:40]
    return tuple(out)


def _state(record: Path, root: Path, memo: dict | None) -> tuple[str, str, str]:
    """The record's repository path, its text as it stands, and HEAD: what a reading of it depends on."""
    _full_history(root, memo)
    head = _git(root, "rev-parse", "HEAD").stdout.decode().strip()
    return record.resolve().relative_to(root.resolve()).as_posix(), record.read_text(), head


def _writers(
    needle: str, rel: str, text: str, head: str, root: Path, memo: dict | None
) -> list[str]:
    found = [c for c, line in _blame(root, rel, text, head, memo) if needle in line]
    if not found:
        pytest.fail(f"{rel} holds no line with {needle}")
    if NOT_COMMITTED in found:
        pytest.fail(
            f"the line of {rel} holding {needle} is not committed, so no commit is tied to it"
        )
    return found


def pinned(pin: str, path: str, record: Path, root: Path = ROOT, memo: dict | None = None) -> bytes:
    """The content of `path` as the record's pin gives it: the blob that was that path at the commit that
    wrote the pin into the record."""
    rel, text, head = _state(record, root, memo)
    key = ("pinned", pin, path, rel, text, head, root)
    return _kept(memo, key, lambda: _pinned(pin, path, rel, text, head, root, memo))


def _pinned(
    pin: str, path: str, rel: str, text: str, head: str, root: Path, memo: dict | None
) -> bytes:
    blob = resolve(pin, root)
    for commit in _writers(pin, rel, text, head, root, memo):
        got = _git(root, "rev-parse", "--verify", "--quiet", f"{commit}:{path}")
        if got.returncode != 0 or got.stdout.decode().strip() != blob:
            pytest.fail(
                f"the pin {pin} is not the content of {path} at {commit[:12]}, the commit that wrote it"
                f" into {rel}"
            )
    return _git(root, "cat-file", "blob", blob).stdout


def written_at(
    needle: str, path: str, record: Path, root: Path = ROOT, memo: dict | None = None
) -> bytes:
    """The content of `path` at the commit that wrote the record's line holding `needle`: one content, where
    several lines hold it."""
    rel, text, head = _state(record, root, memo)
    shown = {}
    for commit in set(_writers(needle, rel, text, head, root, memo)):
        got = _git(root, "cat-file", "blob", f"{commit}:{path}")
        if got.returncode != 0:
            pytest.fail(
                f"{path} is not in {commit[:12]}, the commit that wrote {needle} into {rel}"
            )
        shown[commit] = got.stdout
    if len(set(shown.values())) != 1:
        pytest.fail(f"the lines of {rel} holding {needle} were written over different {path}")
    return next(iter(shown.values()))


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
