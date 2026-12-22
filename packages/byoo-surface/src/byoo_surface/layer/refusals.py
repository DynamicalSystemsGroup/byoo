"""Every outcome the surface returns, and one encoder for them (F-4, R-9).

A refusal the base made (`Refusal`, `StateSpaceRefusal`, the step's `STATE_CHANGED`, an assembly `Rejection`)
reaches the caller as the base's own object; the layer wraps a landing's refusal in `Refused` only to carry,
beside it and never inside it, the acts landed since the trial. The encoder writes such an object field for
field: kind, found, where, required, cause, detail and, for a domain refusal, its findings and present
findings. Nothing is reworded, merged or dropped.

The surface's own errors are `SurfaceError` values whose kind is in the `surface:` namespace. They have the
same form (found, where, required: MX-7, PH-14) and never take a base kind. Inside the layer one is carried
out of nested code by raising `Stop`; every public operation returns it as a value.
"""

from __future__ import annotations

import dataclasses
import functools
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from enum import Enum
from typing import Any

from byoo.assembly import Outcome, Rejection
from byoo.process import Refusal
from byoo.step import StateSpaceRefusal

UNBOUND = "surface:unbound"
NOT_GRANTED = "surface:not-granted"
BUSY = "surface:busy"
VERSION_MOVED = "surface:version-moved"
NOT_IN_STATE_SPACE = "surface:not-in-state-space"
NO_INSTANCE = "surface:unknown-instance"
NOT_INSTALLED = "surface:not-installed"
INSTANCE_EXISTS = "surface:instance-exists"
NO_TRIAL = "surface:unknown-trial"
NO_OPERATION = "surface:unknown-operation"
BAD_ARGUMENTS = "surface:bad-arguments"
RAISED = "surface:raised"
SNAPSHOT_EXISTS = "surface:snapshot-exists"
"""A snapshot name already taken: found by the layer in X_P, or by a store at its write entry."""

REFUSED = "refused"
ERROR = "error"
RESULT = "result"


@dataclass(frozen=True)
class SurfaceError:
    """An error of the surface's own: its kind (`surface:...`), what was found, where, what is required,
    and the data it rests on."""

    kind: str
    found: str
    where: str
    required: str
    detail: Any = None


class Stop(Exception):
    """Carries a surface error out of nested layer code to the operation that returns it."""

    def __init__(self, error: SurfaceError):
        super().__init__(f"{error.kind}: {error.found}")
        self.error = error


def stop(kind: str, found: str, where: str, required: str, detail: Any = None) -> Stop:
    return Stop(SurfaceError(kind, found, where, required, detail))


def answers[**P, R](operation: Callable[P, R]) -> Callable[P, R | SurfaceError]:
    """A public operation: a surface error raised inside it is returned as a value."""

    @functools.wraps(operation)
    def run(*args: P.args, **kwargs: P.kwargs) -> R | SurfaceError:
        try:
            return operation(*args, **kwargs)
        except Stop as stopped:
            return stopped.error

    return run


@dataclass(frozen=True)
class Refused:
    """A base refusal, unchanged, and beside it the acts landed since the trial it answers (empty unless the
    refusal is the step's `STATE_CHANGED`)."""

    refusal: Refusal
    since: tuple[Any, ...] = ()


def data(value: Any) -> Any:
    """`value` as plain data: dataclasses and named tuples as mappings of their fields, enumerations as
    their values, sets in a fixed order; a value of no such form as its text."""
    if value is None or isinstance(value, bool | int | float | str):
        return value
    if isinstance(value, Enum):
        return value.value
    if dataclasses.is_dataclass(value) and not isinstance(value, type):
        return {f.name: data(getattr(value, f.name)) for f in dataclasses.fields(value)}
    if isinstance(value, tuple) and hasattr(value, "_asdict"):
        return {k: data(v) for k, v in value._asdict().items()}
    if isinstance(value, Mapping):
        return {str(k): data(v) for k, v in value.items()}
    if isinstance(value, set | frozenset):
        return sorted((data(v) for v in value), key=repr)
    if isinstance(value, list | tuple):
        return [data(v) for v in value]
    return str(value)


def refusal_fields(refusal: Refusal) -> dict[str, Any]:
    """A base refusal, field for field."""
    out = {
        "kind": refusal.kind.value,
        "found": refusal.found,
        "where": refusal.where,
        "required": refusal.required,
        "cause": refusal.cause,
        "detail": data(refusal.detail),
    }
    if isinstance(refusal, StateSpaceRefusal):
        out["findings"] = data(refusal.findings)
        out["present"] = data(refusal.present)
    return out


def rejection_fields(rejection: Rejection) -> dict[str, str]:
    """An assembly reason, field for field (its `RR-n` id among them)."""
    return {
        "id": rejection.id,
        "found": rejection.found,
        "where": rejection.where,
        "required": rejection.required,
    }


def outcome_fields(outcome: Outcome) -> dict[str, Any]:
    """An assembly run: accepted or not, every reason in order, and the line saying whether check 3 ran."""
    return {
        "accepted": outcome.accepted,
        "reasons": [rejection_fields(r) for r in outcome.reasons],
        "note": outcome.note,
    }


def encode(outcome: Any) -> dict[str, Any]:
    """Any outcome of a surface operation as plain data, for every adapter alike."""
    if isinstance(outcome, Refused):
        return {
            "outcome": REFUSED,
            **refusal_fields(outcome.refusal),
            "since": data(outcome.since),
        }
    if isinstance(outcome, Refusal):
        return {"outcome": REFUSED, **refusal_fields(outcome)}
    if isinstance(outcome, SurfaceError):
        return {"outcome": ERROR, **data(outcome)}
    if isinstance(outcome, Rejection):
        return {"outcome": REFUSED, **rejection_fields(outcome)}
    if isinstance(outcome, Outcome):
        return {"outcome": RESULT, **outcome_fields(outcome)}
    return {"outcome": RESULT, "value": data(outcome)}
