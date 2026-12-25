"""Stub."""

from __future__ import annotations

from dataclasses import dataclass

STOPPED = 97
WATCHER = ""


@dataclass(frozen=True)
class ChildResult:
    outcome: str
    data: object
    stdout: str
    stderr: str
    returncode: int | None


def run_child(code, *, args=(), timeout=None, ceiling=None, paths=(), env=None):
    return ChildResult("", None, "", "", None)
