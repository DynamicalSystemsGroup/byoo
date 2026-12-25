"""The bindings of pass 1 hold while the pages given are edited later, and fail on a wrong pin.

Each run record of pass 1 (`work-packages/WP6e-runs/pass-1/`) is the evidence of what the run was given: every
document by its git blob and the repository path it was given from, and every brief by the sha256 of its text.
An edit to a page after pass 1 leaves those records true, so the bindings read each pinned document from the
repository's history, not from the working tree. Here the two binding files run, as pytest itself, in a copy of
the tracked files read against this repository's history: once with a given page edited (they pass), and once
with a record's pin swapped for a blob that was never that path (they fail, naming it).
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
BINDINGS = ("tests/usertest/test_binding_glossary.py", "tests/usertest/test_binding_rest.py")
EDITED = "docs/guide/user.md"
"""A page given in every run the two files bind."""
RECORD = "work-packages/WP6e-runs/pass-1/SC-3.1.md"
PINNED = "- documents/docs/guide/user.md (a9ae08648e85), from docs/guide/user.md"


def _git(*args: str, cwd: Path = ROOT) -> str:
    return subprocess.run(
        ["git", *args], cwd=cwd, capture_output=True, text=True, check=True
    ).stdout.strip()


@pytest.fixture(scope="module")
def tree(tmp_path_factory) -> tuple[Path, dict[str, str]]:
    """The tracked files as they stand, copied, with git pointed at this repository's history."""
    out = tmp_path_factory.mktemp("tree")
    for name in _git("ls-files", "-z").split("\0"):
        if name and (ROOT / name).is_file():
            (out / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / name, out / name)
    env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "PYTHONPATH"))}
    env |= {"GIT_DIR": _git("rev-parse", "--absolute-git-dir"), "GIT_WORK_TREE": str(out)}
    return out, env


def pytest_in(tree, *args: str) -> subprocess.CompletedProcess:
    out, env = tree
    return subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-rfE", *args],
        cwd=out,
        env=env,
        capture_output=True,
        text=True,
        timeout=600,
        check=False,
    )


def test_the_bindings_pass_with_a_page_given_in_pass_1_edited_since(tree):
    page = tree[0] / EDITED
    page.write_text(page.read_text() + "\nA line added after pass 1.\n")
    got = pytest_in(tree, *BINDINGS)
    assert got.returncode == 0, got.stdout[-4000:] + got.stderr[-2000:]


def test_a_pin_to_a_blob_that_was_never_its_path_fails_naming_the_pin(tree):
    record = tree[0] / RECORD
    text = record.read_text()
    assert PINNED in text
    wrong = _git("rev-parse", "HEAD:docs/guide/light.md")[:12]
    record.write_text(text.replace(PINNED, PINNED.replace("a9ae08648e85", wrong)))
    try:
        got = pytest_in(tree, BINDINGS[0], "-k", "SC-3.1 and document")
    finally:
        record.write_text(text)
    failed = {line.split(" ")[1] for line in got.stdout.splitlines() if line.startswith("FAILED")}
    for test in (
        "test_each_document_given_is_named_by_its_path_and_versioned_by_its_contents",
        "test_each_document_is_named_by_the_path_the_harness_gives_its_set",
    ):
        assert f"{BINDINGS[0]}::{test}[SC-3.1]" in failed, got.stdout[-4000:]
    assert wrong in got.stdout, got.stdout[-4000:]
