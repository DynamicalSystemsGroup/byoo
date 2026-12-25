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


def unpackaged_helper_modules() -> dict[str, list[Path]]:
    by_name: dict[str, list[Path]] = defaultdict(list)
    for path in sorted(TESTS.rglob("*.py")):
        if "__pycache__" in path.parts or (path.parent / "__init__.py").exists():
            continue
        if path.name.startswith("test_") or path.name == "conftest.py":
            continue
        by_name[path.name].append(path.relative_to(TESTS.parent))
    return by_name


def test_no_two_helper_modules_of_directories_without_an_init_share_a_basename():
    """The shared folders are on the path for the whole run (pytest's `pythonpath`), and each test file's folder
    joins them as it is imported: a second module of a name a helper has would be the one some file gets, by the
    order of the path. (`conftest.py` is imported by pytest by its path, not by its name.)"""
    clashes = {
        name: [str(p) for p in paths]
        for name, paths in unpackaged_helper_modules().items()
        if len(paths) > 1
    }
    assert not clashes, clashes


KNOWN_FOLDER_CLASHES = {
    "scat_records.py": "tests/domain/scat_records.py and the folder tests/scat_records: the module is imported by "
    "its name from docs/rule-form/scat_side.py and the folder is named in docs/ and in scat-tools' tests, so a "
    "rename crosses files this suite does not own; the module is found before the folder (a regular module wins "
    "over a namespace package) wherever tests/domain is on the path, which is wherever it is imported",
}
"""A clash found when the case was written, held by name until its rename lands; the case fails on any other and
on this one once it is gone, so the entry cannot outlive it."""


def test_no_helper_module_has_the_name_of_a_folder():
    """A folder of `tests` is a namespace package of its name for every folder on the path (`tests` itself is on
    pytest's `pythonpath`), and a module of the same name is found before it, or not, by what else is on the path:
    a module and a folder of one name are the same clash as two modules."""
    folders = {p.name for p in TESTS.rglob("*") if p.is_dir() and "__pycache__" not in p.parts}
    clashes = {
        name: [str(p) for p in paths]
        for name, paths in unpackaged_helper_modules().items()
        if name.removesuffix(".py") in folders
    }
    assert set(clashes) == set(KNOWN_FOLDER_CLASHES), clashes
