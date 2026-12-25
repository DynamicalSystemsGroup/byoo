"""The shared catalogue of impostors (to be filled)."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any

CALLS: list[str] = []
IMPOSTORS: dict[str, Callable[[object], object]] = {}


def quiet() -> None:
    CALLS.clear()


def impostor(name: str, right: object = "x") -> object:
    return right


def grid(sites: Mapping[str, Any], values: Mapping[str, Any], sep: str = "-") -> list:
    return []
