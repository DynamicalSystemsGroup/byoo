"""Every outcome the surface returns, and one encoder for them (F-4, R-9).

A refusal the base made (`Refusal`, `StateSpaceRefusal`, the step's `STATE_CHANGED`, an assembly `Rejection`)
reaches the caller as the base's own object; the layer wraps a landing's refusal in `Refused` only to carry,
beside it and never inside it, the acts landed since the trial. The encoder writes such an object field for
field: kind, found, where, required, cause, detail and, for a domain refusal, its findings and present
findings. Nothing is reworded, merged or dropped.

After a write, the surface's observers may report the product not current (`NotCurrent`); the operation's
result carries the reports in its `not_current` field, or, for an outcome with no such field, beside it
(`Answered`).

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
from byoo.bounded import bound_fields, bound_refusal
from byoo.kinds_of import kind_among
from byoo.process import Refusal
from byoo.shown import plain_text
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

    def __post_init__(self) -> None:
        """Its found, where and required are plain texts of at most `TEXT_BOUND` characters, and the whole, with
        its detail, is within the refusal's budget, however they were built."""
        found, where, required, _, detail = bound_refusal(
            self.found, self.where, self.required, None, self.detail
        )
        for name, value in (
            ("found", found),
            ("where", where),
            ("required", required),
            ("detail", detail),
        ):
            if value is not object.__getattribute__(self, name):
                object.__setattr__(self, name, value)


class Stop(Exception):
    """Carries a surface error out of nested layer code to the operation that returns it."""

    def __init__(self, error: SurfaceError):
        super().__init__(f"{error.kind}: {error.found}")
        self.error = error


def stop(kind: str, found: str, where: str, required: str, detail: Any = None) -> Stop:
    return Stop(SurfaceError(kind, found, where, required, detail))


@dataclass(frozen=True)
class NotCurrent:
    """A product that is not current after a write: the version written, the observer that says so (its
    name), and why (an observer that raised says what it raised)."""

    version: str
    observer: str
    reason: str
    detail: Any = None

    def __post_init__(self) -> None:
        """Its observer and reason are plain texts of at most `TEXT_BOUND` characters, one printable line each."""
        bound_fields(self, "observer", "reason")


@dataclass(frozen=True)
class Answered:
    """An outcome that cannot carry the reports of the writes made under it (`not_current`), with them."""

    outcome: Any
    not_current: tuple[NotCurrent, ...]


ANSWERED: list[Callable[..., Any]] = []
"""Every public operation (each function `answers` wraps), as written."""


def answers[**P, R](operation: Callable[P, R]) -> Callable[P, R | SurfaceError]:
    """A public operation: a surface error raised inside it is returned as a value.

    An operation whose first argument is a session (anything with `settle`) is also where the session's
    writes are reported: when the outermost public operation of the session returns, the session calls its
    surface's after-write observers for each version written under it and puts what they report into the
    result (`settle`), whatever came back."""
    ANSWERED.append(operation)

    @functools.wraps(operation)
    def run(*args: P.args, **kwargs: P.kwargs) -> R | SurfaceError:
        settle = getattr(args[0], "settle", None) if args else None
        if not callable(settle):
            try:
                return operation(*args, **kwargs)
            except Stop as stopped:
                return stopped.error
        with args[0].answering() as outermost:  # type: ignore[attr-defined]
            try:
                result: Any = operation(*args, **kwargs)
            except Stop as stopped:
                result = stopped.error
            return settle(result) if outermost else result

    return run


@dataclass(frozen=True)
class Refused:
    """A base refusal, unchanged, and beside it the acts landed since the trial it answers (empty unless the
    refusal is the step's `STATE_CHANGED`)."""

    refusal: Refusal
    since: tuple[Any, ...] = ()


def _key(key: Any) -> str:
    """A mapping's key as text: a text as it is (no method of a subclass runs), any other by `str`, a number or a
    name the layer holds (a key that is no such value is shown by its kind)."""
    if issubclass(type(key), str):
        return str.__str__(key)
    return (
        str(key)
        if kind_among(type(key), (int, float, bool, type(None))) or isinstance(key, Enum)
        else plain_text(key)
    )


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
        return {_key(k): data(v) for k, v in value.items()}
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
    if isinstance(outcome, Answered):
        return {**encode(outcome.outcome), "not_current": data(outcome.not_current)}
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
