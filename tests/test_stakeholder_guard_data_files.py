"""WP5b-F1: SCAT's stakeholder word rule, applied to the data files its own guard does not scan.

SCAT's guard (`packages/scat-tools/tests/test_stakeholder_guard.py`) scans only files whose suffix is in its
`SUFFIXES`. The guidance text that moved out of `prompts.py` into `.piece` files, and the `.ini` and `.shacl`
data, fall outside it. This test reuses the guard's own patterns, scanned roots and file-naming predicate by
importing them from the guard module (SCAT's guard is not changed), and applies them to every text file under
those roots whose suffix the guard does not cover. The file set is computed from the files present, so a new
data file is covered automatically.
"""

import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCAT = ROOT / "packages" / "scat-tools"
GUARD_PATH = SCAT / "tests" / "test_stakeholder_guard.py"

_spec = importlib.util.spec_from_file_location("scat_stakeholder_guard", GUARD_PATH)
assert _spec is not None and _spec.loader is not None
guard = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(guard)

PATTERN = guard.PATTERN  # the guard's own regex for the old spellings of the S layer
REQUIRED_SUFFIXES = {".piece", ".ini", ".shacl"}


def is_text(path: Path) -> bool:
    try:
        path.read_bytes().decode("utf-8")
    except UnicodeDecodeError:
        return False
    return True


def data_files() -> list[Path]:
    """Text files under the guard's scanned roots whose suffix the guard does not cover."""
    found = []
    for name in guard.SCANNED:
        base = SCAT / name
        for path in [base] if base.is_file() else sorted(base.rglob("*")):
            if (
                path.is_file()
                and path.suffix not in guard.SUFFIXES
                and "__pycache__" not in path.parts
                and is_text(path)
            ):
                found.append(path)
    return found


FILES = data_files()


def rel(path: Path) -> str:
    return path.relative_to(SCAT).as_posix()


def old_word_hits(lines: list[str], label: str) -> list[str]:
    return [
        f"{label}:{n}: {line.strip()[:120]}"
        for n, line in enumerate(lines, 1)
        if PATTERN.search(line)
    ]


def old_name(name: str) -> bool:
    # The guard's file-naming predicate (test_no_folder_or_file_is_named_for_the_old_layer).
    return name in {"group", "group.base"} or name.startswith("group.")


def test_the_data_file_set_is_computed_and_covers_the_moved_files():
    suffixes = {p.suffix for p in FILES}
    assert FILES
    assert REQUIRED_SUFFIXES <= suffixes, REQUIRED_SUFFIXES - suffixes
    assert not suffixes & guard.SUFFIXES


@pytest.mark.parametrize("path", FILES, ids=rel)
def test_the_old_word_does_not_name_the_s_layer_in_a_data_file(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    assert old_word_hits(lines, rel(path)) == []


@pytest.mark.parametrize("path", FILES, ids=rel)
def test_no_data_file_is_named_for_the_old_layer(path):
    assert not old_name(path.name), rel(path)


def test_the_patterns_catch_the_old_spellings():
    # Mirrors the guard's test_the_patterns_catch_the_old_spellings, on the same patterns.
    for text in (
        "scat:Group a owl:Class",
        "type: group",
        "see group/borrowers.md",
        "the stakeholder groups",
    ):
        assert old_word_hits([text], "x"), text
    for text in (
        "a group of narratives",
        "m.group(1)",
        "uv sync --group docs",
        "plain guidance text",
    ):
        assert not old_word_hits([text], "x"), text
    for name in ("group", "group.base", "group.piece"):
        assert old_name(name), name
    for name in ("groups.piece", "narrative.piece", "ungroup.ini"):
        assert not old_name(name), name
