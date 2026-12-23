"""The in-memory store: the store protocol held in plain Python values, for the layer's unit tests.

Each instance holds its stage, X_D, X_P, trajectory, version, settings and history. Its version is a hash
chain over the previous version and the act, so it changes with every act and never repeats, even when an act
brings the state back to an earlier one. A view pins the version and takes a copy of everything at its first
read; `replace()` checks under a lock that the instance is still at the pinned version, then applies the new
state, appends the records and the entry, and moves the version, all at once, or raises `VersionMoved` and
changes nothing. It keeps the state made at each version (`state_at`), and a view's `replace_whole` lands a
whole set at one version, with one act per landing, all at that version.
The state it holds is plain data, as the base's own port holds it (`byoo.step.state.plain_copy`): a landing that would put
any other value in it is refused (`Refused`), whole, before anything is changed.
"""

from __future__ import annotations

import hashlib
import threading
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

from byoo.step import ProcessRecord, TrajectoryEntry, TrialCopy
from byoo.step.state import plain_copy, plain_records, version_text
from byoo_surface import forms
from byoo_surface.layer.refusals import data
from byoo_surface.layer.store import Act, Intent, VersionMoved

WHERE = "the records the store holds"


def _first(instance: str) -> str:
    name = str.__str__(instance) if issubclass(type(instance), str) else str(instance)
    return hashlib.sha256(("instance:" + name).encode("utf-8", "surrogatepass")).hexdigest()


def _next(version: str, copy: TrialCopy, records: Sequence[Any], entry: TrajectoryEntry) -> str:
    blob = version_text([version, data(entry), data(tuple(records)), copy.stage, copy.records])
    return hashlib.sha256(blob.encode()).hexdigest()


@dataclass
class _Held:
    version: str
    stage: str = ""
    records: dict[str, dict[str, Any]] = field(default_factory=dict)
    process: tuple[ProcessRecord, ...] = ()
    trajectory: tuple[TrajectoryEntry, ...] = ()
    settings: Mapping[str, Any] | None = None
    history: tuple[Act, ...] = ()
    trials: dict[str, Mapping[str, Any]] = field(default_factory=dict)


def _moved(instance: str, held: str, pinned: str) -> VersionMoved:
    """The error of a write pinned at a version the instance has left (both versions the store made)."""
    return VersionMoved(
        f"instance {forms.shown(instance, forms.NAME_SHOWN)} is at {held[:12]}, not {pinned[:12]}"
    )


class MemoryView:
    """A view of one instance of a `MemoryStore`, pinned at its first read."""

    def __init__(self, store: MemoryStore, instance: str):
        self._store = store
        self._instance = instance
        self._pinned: _Held | None = None
        self.intent = Intent()
        self.written: str | None = None

    def _pin(self) -> _Held:
        if self._pinned is None:
            self._pinned = self._store._snapshot(self._instance)
        return self._pinned

    def version(self) -> str:
        return self._pin().version

    def copy(self) -> TrialCopy:
        held = self._pin()
        return TrialCopy(held.stage, plain_copy(held.records, None, WHERE))

    def trajectory(self) -> tuple[TrajectoryEntry, ...]:
        return self._pin().trajectory

    def process_records(self) -> tuple[ProcessRecord, ...]:
        return self._pin().process

    def replace(
        self, copy: TrialCopy, records: Sequence[ProcessRecord], entry: TrajectoryEntry
    ) -> None:
        pinned = self._pin().version
        self.written = self._store._write(self._instance, pinned, copy, records, entry, self.intent)

    def replace_whole(
        self,
        copy: TrialCopy,
        records: Sequence[ProcessRecord],
        entries: Sequence[TrajectoryEntry],
    ) -> None:
        pinned = self._pin().version
        self.written = self._store._write_whole(
            self._instance, pinned, copy, records, entries, self.intent
        )


class MemoryStore:
    """Instances held in memory; the store protocol."""

    def __init__(self) -> None:
        self._held: dict[str, _Held] = {}
        self._states: dict[tuple[str, str], TrialCopy] = {}
        self._lock = threading.Lock()

    def _get(self, instance: str) -> _Held:
        if instance not in self._held:
            self._held[instance] = _Held(_first(instance))
        return self._held[instance]

    def _snapshot(self, instance: str) -> _Held:
        with self._lock:
            held = self._get(instance)
            return _Held(
                held.version,
                held.stage,
                plain_copy(held.records, None, WHERE),
                held.process,
                held.trajectory,
                held.settings,
                held.history,
            )

    def _write(
        self,
        instance: str,
        pinned: str,
        copy: TrialCopy,
        records: Sequence[ProcessRecord],
        entry: TrajectoryEntry,
        intent: Intent,
    ) -> str:
        with self._lock:
            held = self._get(instance)
            if held.version != pinned:
                raise _moved(instance, held.version, pinned)
            version = _next(pinned, copy, records, entry)
            self._apply(instance, held, version, copy, records, (entry,), intent)
            return version

    def _write_whole(
        self,
        instance: str,
        pinned: str,
        copy: TrialCopy,
        records: Sequence[ProcessRecord],
        entries: Sequence[TrajectoryEntry],
        intent: Intent,
    ) -> str:
        with self._lock:
            held = self._get(instance)
            if held.version != pinned:
                raise _moved(instance, held.version, pinned)
            version = pinned
            for entry in entries:
                version = _next(version, copy, records, entry)
            self._apply(instance, held, version, copy, records, tuple(entries), intent)
            return version

    def _apply(
        self,
        instance: str,
        held: _Held,
        version: str,
        copy: TrialCopy,
        records: Sequence[ProcessRecord],
        entries: tuple[TrajectoryEntry, ...],
        intent: Intent,
    ) -> None:
        """Make `copy` the state at `version`, appending the records and entries (under the lock)."""
        kept = plain_records(
            copy.records, copy.status_fields, WHERE
        )  # refused before anything is changed
        held.stage = copy.stage
        held.records = kept
        held.process = (*held.process, *records)
        held.trajectory = (*held.trajectory, *entries)
        if intent.settings is not None:
            held.settings = dict(intent.settings)
        acts = tuple(Act(version, e.action, e.actor, e.role, e.at) for e in entries)
        held.history = (*held.history, *acts)
        held.version = version
        self._states[(instance, version)] = TrialCopy(copy.stage, plain_copy(kept, None, WHERE))

    def open(self, instance: str) -> MemoryView:
        return MemoryView(self, instance)

    def settings(self, instance: str) -> Mapping[str, Any] | None:
        with self._lock:
            held = self._held.get(instance)
            return None if held is None else held.settings

    def history(self, instance: str) -> tuple[Act, ...]:
        with self._lock:
            held = self._held.get(instance)
            return () if held is None else held.history

    def state_at(self, instance: str, version: str) -> TrialCopy | None:
        with self._lock:
            got = self._states.get((instance, version))
            return (
                None if got is None else TrialCopy(got.stage, plain_copy(got.records, None, WHERE))
            )

    def keep_trial(self, instance: str, handle: str, kept: Mapping[str, Any]) -> None:
        # a kept trial is plain data (`data`): copied by kind, a value of no plain kind (a rarity) is left as it is
        with self._lock:
            self._get(instance).trials[handle] = plain_copy(dict(kept), None, WHERE, True)

    def kept_trial(self, instance: str, handle: str) -> Mapping[str, Any] | None:
        with self._lock:
            held = self._held.get(instance)
            got = None if held is None else held.trials.get(handle)
            return None if got is None else plain_copy(got, None, WHERE, True)

    def kept_trials(self, instance: str) -> tuple[tuple[str, Mapping[str, Any]], ...]:
        with self._lock:
            held = self._held.get(instance)
            if held is None:
                return ()
            return tuple((h, plain_copy(t, None, WHERE, True)) for h, t in held.trials.items())
