"""The file names the contracts records and the functional spec point to are files that exist.

The five records of `notes/mission-2/architecture/contracts/` cite one another and the folders around them by
file name, in backticks; the functional spec cites the contracts by path (`contracts/<file>.md`). A move of a
contracts file leaves such a name pointing at nothing. A name in a contracts record is read where the record's
own folders are (`unresolved`: the contracts folder, the architecture folder and its trade-studies, work-packages, the root), so
a stray file of the same name elsewhere does not satisfy it. A name in a spec line is read by `dangling`: the
path, or the tail of the path, of a Markdown file under `notes/`, `work-packages/` or the root. The last tests
plant a pointer to a file that is not there, and one that only a stray file satisfies, and show both red.
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CONTRACTS = ROOT / "notes" / "mission-2" / "architecture" / "contracts"
SPEC = ROOT / "notes" / "mission-2" / "functional" / "spec.md"
FILES = ("README.md", "bindings.md", "couplings.md", "parts.md", "adapter.md")
NAME = re.compile(r"`([^`\s]*\.md)`")
CONTRACT_PATH = re.compile(r"`contracts/[^`\s]*\.md`")
ARCHITECTURE = "notes/mission-2/architecture"
RECORD_FOLDERS = (
    f"{ARCHITECTURE}/contracts",
    ARCHITECTURE,
    f"{ARCHITECTURE}/trade-studies",
    "work-packages",
    ".",
)


def files_of(root: Path) -> set[str]:
    """The paths, from the root, of the Markdown files under its `notes/` and `work-packages/`, and at the root."""
    found = {
        p.relative_to(root).as_posix()
        for d in ("notes", "work-packages")
        for p in (root / d).rglob("*.md")
    }
    return found | {p.name for p in root.glob("*.md")}


def dangling(text: str, root: Path) -> list[str]:
    """Each backticked `*.md` name of the text that is the path, or the tail of the path, of no file of the root."""
    known = files_of(root)
    return sorted(
        {n for n in NAME.findall(text) if not any(p == n or p.endswith("/" + n) for p in known)}
    )


def unresolved(text: str, root: Path, folders: tuple[str, ...] = RECORD_FOLDERS) -> list[str]:
    """Each backticked `*.md` name of the text that is no file of any of the folders (named from the root)."""
    return sorted(
        {n for n in NAME.findall(text) if not any((root / f / n).is_file() for f in folders)}
    )


def spec_lines() -> dict[int, str]:
    """The lines of the functional spec that cite a contracts file by its path, found by that content, by number."""
    lines = SPEC.read_text(encoding="utf-8").splitlines()
    return {i: x for i, x in enumerate(lines, 1) if CONTRACT_PATH.search(x)}


def test_the_five_contracts_records_exist_and_the_old_name_is_gone():
    assert all((CONTRACTS / f).is_file() for f in FILES)
    assert not (CONTRACTS / "surface.md").exists()


def test_every_file_name_a_contracts_record_cites_exists():
    text = {f: (CONTRACTS / f).read_text(encoding="utf-8") for f in FILES}
    assert {f: unresolved(t, ROOT) for f, t in text.items() if unresolved(t, ROOT)} == {}


def test_every_contracts_path_the_functional_spec_cites_exists():
    lines = spec_lines()
    assert {i: dangling(x, ROOT) for i, x in lines.items() if dangling(x, ROOT)} == {}
    assert (
        sum("`contracts/adapter.md`" in x for x in lines.values()) == 2
    )  # the two lines the move changed


def test_a_pointer_to_a_file_that_is_not_there_is_red(tmp_path):
    (tmp_path / "notes" / "a" / "contracts").mkdir(parents=True)
    (tmp_path / "notes" / "a" / "contracts" / "adapter.md").write_text("x\n")
    (tmp_path / "README.md").write_text("x\n")
    assert dangling("`adapter.md`, `contracts/adapter.md`, `README.md`", tmp_path) == []
    assert dangling("see `surface.md` and `contracts/surface.md`", tmp_path) == [
        "contracts/surface.md",
        "surface.md",
    ]
    assert dangling("`adapter.md` and `no-such.md`, `x.py`", tmp_path) == ["no-such.md"]


def test_a_stray_file_of_the_same_name_elsewhere_does_not_satisfy_a_contracts_pointer(tmp_path):
    for folder in ("contracts", "trade-studies"):
        (tmp_path / ARCHITECTURE / folder).mkdir(parents=True)
    (tmp_path / ARCHITECTURE / "contracts" / "adapter.md").write_text("x\n")
    (tmp_path / ARCHITECTURE / "trade-studies" / "oracles.md").write_text("x\n")
    (tmp_path / "notes" / "x").mkdir(parents=True)
    (tmp_path / "notes" / "x" / "surface.md").write_text("x\n")
    (tmp_path / "MISSION-2.md").write_text("x\n")
    assert dangling("`surface.md`", tmp_path) == []  # the tail rule is satisfied by the stray file
    assert unresolved("`surface.md`", tmp_path) == ["surface.md"]
    assert unresolved("`adapter.md`, `oracles.md`, `MISSION-2.md`", tmp_path) == []
