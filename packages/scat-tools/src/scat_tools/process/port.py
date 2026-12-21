"""SCAT's adapter for the base's state port: the stage lives in `lifecycle.toml`, read and written by the
functions that already do it (`read_state`, `write_state`); the adapter only delegates to them.

Storage is not changed here. A record's status is read from the vault's status rows.
"""

from collections.abc import Callable
from pathlib import Path
from typing import Any

import scat_tools
from scat_tools.process.instance import UNKNOWN


class LifecyclePort:
    """The base's `StatePort` over a vault root.

    `read` and `write` are the stage file's reader and writer (`stage.read_state`, `stage.write_state`),
    handed in so the adapter owns no storage. `by` is the name a move is signed with (`set_by`), `role` the
    role the front-end binds the acting identity to.
    """

    def __init__(
        self,
        root: Path,
        read: Callable[[Path], Any],
        write: Callable[[Path, str | None, str | None], None],
        by: str | None = None,
        role: str = "",
    ):
        self.root = Path(root)
        self._read = read
        self._write = write
        self.by = by
        self.role = role

    def read_stage(self) -> str:
        return self._read(self.root).stage or UNKNOWN

    def write_stage(self, stage: str) -> None:
        self._write(self.root, stage, self.by)

    def read_status(self, record: str) -> str | None:
        for r in scat_tools.status(root=self.root).rows:
            if r.name == record:
                return r.status if isinstance(r.status, str) else None
        raise KeyError(f"record {record!r} is not in the vault")

    def records_of(self, record_type: str) -> tuple[str, ...]:
        return tuple(
            r.name for r in scat_tools.status(root=self.root).rows if r.type == record_type
        )

    def acting_role(self) -> str:
        return self.role
