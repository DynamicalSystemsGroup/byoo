"""Scratch vaults for the reconciliation and read-together tests: built in tmp_path from plain data.

A vault here is a directory of `<name>.md` files whose frontmatter may hold a `status`. `FilePages` is the
test's adapter that hands them to the base as a `PagePort`; it reads nothing of SCAT. `move` is `status_change` with the correct `from`; `make_fork` makes the
history a merge of two clones leaves: two status changes of one subject that follow the same head.
"""

from __future__ import annotations

import shutil
from collections.abc import Mapping
from pathlib import Path

from byoo.records import Record, RecordStore
from byoo.records.reconcile import heads_of


def write_vault(root: Path, pages: Mapping[str, str | None]) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    for name, status in pages.items():
        head = "---\ntype: note\n" + (f"status: {status}\n" if status is not None else "") + "---\n"
        (root / f"{name}.md").write_text(head + f"# {name}\n", encoding="utf-8")
    return root


def set_page_status(root: Path, name: str, status: str) -> None:
    """A hand edit of one page's `status` line."""
    path = root / f"{name}.md"
    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
    path.write_text(
        "".join(f"status: {status}\n" if ln.startswith("status:") else ln for ln in lines),
        encoding="utf-8",
    )


class FilePages:
    """A `PagePort` over a scratch vault directory: page name to its frontmatter `status` (None if none)."""

    def __init__(self, root: Path):
        self.root = Path(root)

    def pages(self) -> dict[str, str | None]:
        out: dict[str, str | None] = {}
        for path in sorted(self.root.glob("*.md")):
            status = None
            for line in path.read_text(encoding="utf-8").split("---")[1].splitlines():
                if line.startswith("status:"):
                    status = line.split(":", 1)[1].strip()
            out[path.stem] = status
        return out


def move(store: RecordStore, subject: str, to: str, **fields) -> Record:
    """`store.status_change` with the correct `from`: the `to` of the subject's one head (none for a first record).

    The store fills nothing in (WP5d-F2): a test that is not about `from` names the head it moves from here.
    """
    if "from_" not in fields:
        heads = heads_of(store.records(), subject)
        assert len(heads) <= 1, (
            "a fork has no one head to move from: name a `from_` to a head's `to`"
        )
        fields["from_"] = str(heads[0]["to"]) if heads else None
    return store.status_change(subject, to, **fields)


def make_fork(make_store, store: RecordStore, subject: str, to_a: str, to_b: str) -> RecordStore:
    """Make `subject`'s history in `store` fork: two clones each add one status change after the same head."""
    side = make_store(name="side-clone")
    shutil.copytree(store.directory, side.directory, dirs_exist_ok=True)
    move(store, subject, to_a)
    added = move(side, subject, to_b)
    shutil.copy(side.directory / f"{added.id}.ttl", store.directory / f"{added.id}.ttl")
    return store
