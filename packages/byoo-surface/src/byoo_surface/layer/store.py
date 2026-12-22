"""The store protocol: what the layer asks of whatever holds an instance (IF-5 and beyond it).

The base asks a store for the trial port (`TrialPort`: copy, version, replace, trajectory, process records).
The layer asks for that through a **view**: `Store.open(instance)` returns a `TrialPort` pinned to the version
it first reads (by `version()` or `copy()`, whichever comes first). Its reads give the state, X_P and the
trajectory at that version, never the live ones, and its `replace()` writes only if the instance is still at
that version (a conditional write), else raises `VersionMoved` and writes nothing. One view serves one surface
operation and is then dropped. `replace()` is the store's one write entry for state, X_P and the trajectory
(R-3); after a write, `written` holds the version it made.

A view also carries the operation's `Intent`, set by the layer before the step or the admission runs and read
by `replace()`: what the call cannot carry in its arguments.

The **version** is the value the step compares: it changes with every act, never repeats, and is the same for
every writer. The **digest** is the base's own `state_version` over the stage and X_D: equal for equal states.

Beside the state, a store keeps side data that is not state and never moves the version: the instance's
settings (its installed pairing and pairing version), the history of acts by version, and the trial table.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any, Protocol, runtime_checkable

from byoo.step import TrialCopy, TrialPort
from byoo.step.state import state_version


class VersionMoved(Exception):
    """The instance is no longer at the version the view was pinned to; nothing was written."""


@dataclass
class Intent:
    """What an operation tells the store's write entry beyond `replace`'s arguments: the settings of an
    instance being started, written with its first state."""

    settings: Mapping[str, Any] | None = field(default=None)


@dataclass(frozen=True)
class Act:
    """One act in an instance's history: the version it made, and the action, actor, role and time."""

    version: str
    action: str
    actor: str | None
    role: str | None
    at: str


@runtime_checkable
class View(TrialPort, Protocol):
    """A trial port pinned to one version of one instance, for one surface operation."""

    intent: Intent
    written: str | None


class Store(Protocol):
    """What the layer asks of a store."""

    def open(self, instance: str) -> View:
        """A fresh view of `instance`; an instance never written reads as empty, at its first version."""
        ...

    def settings(self, instance: str) -> Mapping[str, Any] | None:
        """The instance's settings, or None when it was never started."""
        ...

    def history(self, instance: str) -> tuple[Act, ...]:
        """The acts of the instance in order, each with the version it made."""
        ...

    def keep_trial(self, instance: str, handle: str, kept: Mapping[str, Any]) -> None:
        """Keep (or update) a trial under its handle; side data, never state."""
        ...

    def kept_trial(self, instance: str, handle: str) -> Mapping[str, Any] | None: ...

    def kept_trials(self, instance: str) -> tuple[tuple[str, Mapping[str, Any]], ...]: ...


def digest(copy: TrialCopy) -> str:
    """The base's own value for a state: equal for equal stage and X_D."""
    return state_version(copy.stage, copy.records)
