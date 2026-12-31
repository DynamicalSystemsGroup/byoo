"""The emulated log sink: it records the lines it is handed, and is test support only (C-B3.17, mission R-17)."""

from __future__ import annotations


class Sink:
    """A callable that keeps each line it receives, in order, in ``lines``."""

    def __init__(self) -> None:
        self.lines: list[str] = []

    def __call__(self, line: str) -> None:
        self.lines.append(line)
