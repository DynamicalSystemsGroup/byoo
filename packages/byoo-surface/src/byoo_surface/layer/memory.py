"""The in-memory store: the store protocol held in plain Python values, for the layer's unit tests.

Each instance holds its stage, X_D, X_P, trajectory, version, settings and history. Its version is a hash
chain over the previous version and the act, so it changes with every act and never repeats, even when an act
brings the state back to an earlier one. A view pins the version and takes a copy of everything at its first
read; `replace()` checks under a lock that the instance is still at the pinned version, then applies the new
state, appends the records and the entry, and moves the version, all at once, or raises `VersionMoved` and
changes nothing.
"""

from __future__ import annotations

import copy as _copy
import hashlib
import json
import threading
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

from byoo.step import ProcessRecord, TrajectoryEntry, TrialCopy
from byoo_surface.layer.refusals import data
from byoo_surface.layer.store import Act, Intent, VersionMoved


def _first(instance: str) -> str:
    return hashlib.sha256(f"instance:{instance}".encode()).hexdigest()


def _next(version: str, copy: TrialCopy, records: Sequence[Any], entry: TrajectoryEntry) -> str:
    blob = json.dumps(
        [version, data(entry), data(tuple(records)), copy.stage, copy.records],
        sort_keys=True,
        default=repr,
    )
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
        return TrialCopy(held.stage, _copy.deepcopy(held.records))

    def trajectory(self) -> tuple[TrajectoryEntry, ...]:
        return self._pin().trajectory

    def process_records(self) -> tuple[ProcessRecord, ...]:
        return self._pin().process

    def replace(
        self, copy: TrialCopy, records: Sequence[ProcessRecord], entry: TrajectoryEntry
    ) -> None:
        pinned = self._pin().version
        self.written = self._store._write(self._instance, pinned, copy, records, entry, self.intent)


class MemoryStore:
    """Instances held in memory; the store protocol."""

    def __init__(self) -> None:
        self._held: dict[str, _Held] = {}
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
                _copy.deepcopy(held.records),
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
                raise VersionMoved(
                    f"instance {instance!r} is at {held.version[:12]}, not {pinned[:12]}"
                )
            version = _next(pinned, copy, records, entry)
            state = _copy.deepcopy(copy.records)
            held.stage = copy.stage
            held.records = state
            held.process = (*held.process, *records)
            held.trajectory = (*held.trajectory, entry)
            if intent.settings is not None:
                held.settings = dict(intent.settings)
            act = Act(version, entry.action, entry.actor, entry.role, entry.at)
            held.history = (*held.history, act)
            held.version = version
            return version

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

    def keep_trial(self, instance: str, handle: str, kept: Mapping[str, Any]) -> None:
        with self._lock:
            self._get(instance).trials[handle] = _copy.deepcopy(dict(kept))

    def kept_trial(self, instance: str, handle: str) -> Mapping[str, Any] | None:
        with self._lock:
            held = self._held.get(instance)
            got = None if held is None else held.trials.get(handle)
            return None if got is None else _copy.deepcopy(got)

    def kept_trials(self, instance: str) -> tuple[tuple[str, Mapping[str, Any]], ...]:
        with self._lock:
            held = self._held.get(instance)
            if held is None:
                return ()
            return tuple((h, _copy.deepcopy(t)) for h, t in held.trials.items())
