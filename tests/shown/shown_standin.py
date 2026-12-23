"""A stand-in for a refusal, for the tests of `byoo.bounded`: the five parts of a refusal bounded at construction by
`bound_refusal`, as the base's `Refusal` does it (that class takes this one's place in the tests of its own slice).
"""

from __future__ import annotations

import enum
from dataclasses import dataclass
from typing import Any

from shown_api import bounded_module


class RefusalKind(enum.StrEnum):
    NOT_PERMITTED = "not-permitted"
    DECLARATION_UNMET = "declaration-unmet"


@dataclass(frozen=True)
class Refusal:
    kind: RefusalKind
    found: str
    where: str
    required: str
    cause: str | None = None
    detail: Any = None

    def __post_init__(self) -> None:
        parts = (self.found, self.where, self.required, self.cause, self.detail)
        bounded = bounded_module().bound_refusal(*parts)
        for name, before, after in zip(
            ("found", "where", "required", "cause", "detail"), parts, bounded, strict=True
        ):
            if after is not before:
                object.__setattr__(self, name, after)
