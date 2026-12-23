"""No two test files share a basename unless their directories are packages.

Where a directory has no `__init__.py`, pytest imports each test file under its basename alone (the default
`prepend` import mode), so two files of that name in different directories fail to collect in one run (`import file
mismatch`) though each directory runs alone. Every test file in a directory without an `__init__.py` therefore has
a basename no other such file has."""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path

TESTS = Path(__file__).resolve().parent


def unpackaged_test_files() -> dict[str, list[Path]]:
    by_name: dict[str, list[Path]] = defaultdict(list)
    for path in sorted(TESTS.rglob("test_*.py")):
        if "__pycache__" in path.parts or (path.parent / "__init__.py").exists():
            continue
        by_name[path.name].append(path.relative_to(TESTS.parent))
    return by_name


def test_no_two_test_files_of_directories_without_an_init_share_a_basename():
    clashes = {
        name: [str(p) for p in paths]
        for name, paths in unpackaged_test_files().items()
        if len(paths) > 1
    }
    assert not clashes, clashes
