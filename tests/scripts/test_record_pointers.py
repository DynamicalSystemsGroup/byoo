"""The file names the contracts records and the functional spec point to are files that exist.

The five records of `notes/mission-2/architecture/contracts/` cite one another and the folders around them by
file name, in backticks; the functional spec cites the contracts by path (`contracts/<file>.md`). A move of a
contracts file leaves such a name pointing at nothing. `dangling` takes a text and a root and lists each
backticked `*.md` name that is no file of the root's `notes/` or `work-packages/` (by its path or the tail of
it) and no file at the root; the real tests run it on those records, the last tests plant a pointer to a
file that is not there and show it red.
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


def spec_lines() -> dict[int, str]:
    """The lines of the functional spec that cite a contracts file by its path, found by that content, by number."""
    lines = SPEC.read_text(encoding="utf-8").splitlines()
    return {i: x for i, x in enumerate(lines, 1) if CONTRACT_PATH.search(x)}


def test_the_five_contracts_records_exist_and_the_old_name_is_gone():
    assert all((CONTRACTS / f).is_file() for f in FILES)
    assert not (CONTRACTS / "surface.md").exists()


def test_every_file_name_a_contracts_record_cites_exists():
    text = {f: (CONTRACTS / f).read_text(encoding="utf-8") for f in FILES}
    assert {f: dangling(t, ROOT) for f, t in text.items() if dangling(t, ROOT)} == {}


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
