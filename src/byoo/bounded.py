"""Stub of the bound of a refusal (the red commit of WP6b-A6c-2b-i): every public name exists and answers wrongly."""

from __future__ import annotations

from typing import Any


def json_bytes(text: str) -> int:
    return 0


def bound(value: Any, size: int = 0, nodes: int = 0) -> Any:
    return value


def bound_texts(*parts: object) -> tuple[str | None, ...]:
    return parts  # type: ignore[return-value]


def bound_fields(obj: object, *names: str) -> None:
    return None


def bound_refusal(
    found: object, where: object, required: object, cause: object, detail: object
) -> tuple[str, str, str, str | None, Any]:
    return found, where, required, cause, detail  # type: ignore[return-value]
