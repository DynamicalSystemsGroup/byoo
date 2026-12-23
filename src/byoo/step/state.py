"""The trial port (IF-5) and the in-memory port, the reference implementation every test runs on.

What the step needs of whatever holds state, and no more: read the state as a trial copy it may change
freely; say whether the state is still the one a trial was made on (`version`); replace the state with a
trial copy whole or not at all, appending in the same act the process records that land and the one
trajectory record; read the trajectory and the process records back. Process records and trajectory
records are appended and never edited: the in-memory port hands out frozen values in tuples and has no call
that changes one.

The in-memory form of a state is plain data: a stage (a string, empty for a stageless process) and records,
a mapping of a record name to a dict with at least `type`; a status-bearing record holds its status under
`status`. That is this port's convention, not a rule of any process. A record of a type that uses scope
dimensions holds its values under `scopes` (`byoo.step.scopes`); `records_in` and `TrialCopy.scoped` read the
records of one scope.
"""

from __future__ import annotations

import copy as _copy
import hashlib
import ipaddress
import json
import pathlib
import uuid
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal
from fractions import Fraction
from typing import Any, Protocol, runtime_checkable

from byoo.process import STATUS_FIELD
from byoo.shown import type_name
from byoo.step.judge import Finding
from byoo.step.scopes import in_scope, scope_pairs


@dataclass
class TrialCopy:
    """A copy of the state an operation may change in place: the stage and the records."""

    stage: str
    records: dict[str, dict[str, Any]] = field(default_factory=dict)
    status_fields: Mapping[str, str] = field(default_factory=dict)
    """The field that holds the status, by record type (PC-3: `ProcessOntology.status_fields()`); a type not
    named here, and a record that has no type, holds it under `status`."""

    def status_of(self, name: str) -> Any:
        """The status of a record of the copy, or None when it has none or does not exist."""
        rec = self.records.get(name)
        if rec is None:
            return None
        kind = rec.get("type")
        # a type is a text of exactly that kind; anything else is no type and holds its status in the default field
        held = self.status_fields.get(kind, STATUS_FIELD) if type(kind) is str else STATUS_FIELD
        return rec.get(held)

    def scoped(self, scope: Mapping[str, str]) -> dict[str, dict[str, Any]]:
        """Copies of the records of one scope: those whose value for each of `scope`'s dimensions is its member
        or a list that holds it (all of them for an empty `scope`, or none given). A record that holds no scope values is in no restricted
        scope. `scope` is a `dict`, `OrderedDict`, `defaultdict` or `MappingProxyType`; any other kind is a
        `ValueError` (the same as `ScopeDeclaration.restriction` and `Step.records_in` say)."""
        asked = scope_pairs(scope)
        return {
            name: _copy.deepcopy(rec) for name, rec in self.records.items() if in_scope(rec, asked)
        }


@dataclass(frozen=True)
class ProcessRecord:
    """An attachment that landed in X_P (PC-32), appended and never edited.

    `name` and `content` are the attachment's; `action` is the action it landed with; `actor`, `role` and
    `at` say who supplied it and when. `attests` marks a signature (PC-26), and `over` says what it attests;
    `guidance_version` is PC-27's optional reference.
    """

    name: str
    content: Any
    action: str
    actor: str | None
    role: str | None
    at: str
    attests: bool = False
    over: str = ""
    guidance_version: str | None = None


@dataclass(frozen=True)
class TrajectoryEntry:
    """One landed action (MX-9): the action, the acting identity and role, whether the decider was
    `enforced` or only `claimed` (None for an action that has no decider), the time, the names of the
    attachments that landed, the findings of the state it made and its parameters (`params`, as canonical
    JSON text, empty when it had none; `parameters` reads them back), kept with what it lands (SN-15)."""

    action: str
    actor: str | None
    role: str | None
    decider: str | None
    at: str
    attachments: tuple[str, ...] = ()
    findings: tuple[Finding, ...] = ()
    params: str = ""

    @property
    def parameters(self) -> dict[str, Any]:
        return json.loads(self.params) if self.params else {}


def differs(a: Any, b: Any) -> bool:
    """Whether two records differ; a pair whose comparison raises (a value in it whose own comparison does) is
    counted as differing, so that no method of a value the state holds can stop a step."""
    try:
        return bool(a != b)
    except Exception:  # noqa: BLE001
        return True


def params_text(params: Mapping[str, Any]) -> str:
    """A landing's parameters as the trajectory keeps them: canonical JSON text, empty for none."""
    return json.dumps(dict(params), sort_keys=True, default=str) if params else ""


@runtime_checkable
class TrialPort(Protocol):
    """IF-5's operations, as the step uses them."""

    def copy(self) -> TrialCopy:
        """A trial copy of the current state; changing it changes nothing held."""
        ...

    def version(self) -> str:
        """A value that changes whenever the state does."""
        ...

    def replace(
        self, copy: TrialCopy, records: Sequence[ProcessRecord], entry: TrajectoryEntry
    ) -> None:
        """Make `copy` the state and append `records` and `entry`, whole or not at all: on any failure the
        state, X_P and the trajectory are left as they were and the failure is raised."""
        ...

    def trajectory(self) -> tuple[TrajectoryEntry, ...]: ...

    def process_records(self) -> tuple[ProcessRecord, ...]: ...


_HELD = (
    bytes,
    bytearray,
    complex,
    Decimal,
    Fraction,
    date,
    timedelta,
    timezone,
    range,
    uuid.UUID,
    pathlib.PurePosixPath,
    pathlib.PureWindowsPath,
    pathlib.PosixPath,
    type(...),
    type(NotImplemented),
)
_MEMBERS = (str, int, float, bool, type(None), bytes)


def _from_ipaddress(value: Any) -> bool:
    """Whether `value` is of exactly a kind `ipaddress` holds under the name of an address, an interface or a block
    of them (the module's own names, `IPv4...` and `IPv6...`): a kind of an author's is none of them."""
    name = type_name(value)
    return name.startswith("IPv") and vars(ipaddress).get(name) is type(value)


def _one_of(t: type, kinds: tuple[type, ...]) -> bool:
    """Whether `t` is one of `kinds` exactly (by identity: no `__eq__` or `__hash__` of a metaclass runs)."""
    return any(t is k for k in kinds)


def _written(value: Any) -> str:
    """The text of a value JSON cannot hold, as the version writes it: the `repr` of an exact standard kind whose
    `repr` is a function of its value and runs no method of anything the author wrote (bytes, a number, a date, a
    zone, a range, an address, a path, a set of plain members, a slice of plain bounds), else the value's kind and
    identity: a value of an author's class is written so, and a state that holds one has a version that does not
    survive a copy of the state (as an object with the default `repr` already did). No method of the value runs."""
    t = type(value)
    if (
        _one_of(t, _HELD)
        or _from_ipaddress(value)
        or (_one_of(t, (datetime, time)) and _one_of(type(value.tzinfo), (type(None), timezone)))
    ):
        return repr(value)
    if _one_of(t, (set, frozenset)) and all(_one_of(type(m), _MEMBERS) for m in value):
        return repr(value)
    if _one_of(t, (slice,)) and all(
        _one_of(type(m), (int, type(None))) for m in (value.start, value.stop, value.step)
    ):
        return repr(value)
    return f"<{type_name(value)} at {id(value):#x}>"


def state_version(stage: str, records: Mapping[str, Any]) -> str:
    blob = json.dumps([stage, records], sort_keys=True, default=_written)
    return hashlib.sha256(blob.encode()).hexdigest()


class InMemoryTrialPort:
    """A state held in plain Python values: `stage` and `records` (name -> dict), read and written in place.

    `write_record` and `remove_record` are the single writes a replacement is made of, so that a test can
    make one of them fail; a replacement that fails part way is undone.
    """

    def __init__(
        self,
        stage: str = "",
        records: dict[str, dict[str, Any]] | None = None,
        status_fields: Mapping[str, str] | None = None,
    ):
        self.stage = stage
        self.status_fields: Mapping[str, str] = dict(status_fields or {})
        self.records: dict[str, dict[str, Any]] = {} if records is None else records
        self._trajectory: list[TrajectoryEntry] = []
        self._process: list[ProcessRecord] = []

    # reads
    def copy(self) -> TrialCopy:
        return TrialCopy(self.stage, _copy.deepcopy(self.records), self.status_fields)

    def version(self) -> str:
        return state_version(self.stage, self.records)

    def records_in(self, scope: Mapping[str, str]) -> dict[str, dict[str, Any]]:
        """Copies of the records of one scope (`TrialCopy.scoped`), read from the state held."""
        return TrialCopy(self.stage, self.records).scoped(scope)

    def trajectory(self) -> tuple[TrajectoryEntry, ...]:
        return tuple(self._trajectory)

    def process_records(self) -> tuple[ProcessRecord, ...]:
        return tuple(self._process)

    # the single writes
    def write_record(self, name: str, record: dict[str, Any]) -> None:
        self.records[name] = _copy.deepcopy(record)

    def remove_record(self, name: str) -> None:
        del self.records[name]

    # the replacement
    def replace(
        self, copy: TrialCopy, records: Sequence[ProcessRecord], entry: TrajectoryEntry
    ) -> None:
        stage, held = self.stage, _copy.deepcopy(self.records)
        process, trajectory = len(self._process), len(self._trajectory)
        try:
            self._apply_state(copy)
            self._append(records, entry)
        except BaseException:
            self.stage = stage
            self.records.clear()
            self.records.update(held)
            del self._process[process:]
            del self._trajectory[trajectory:]
            raise

    def _apply_state(self, copy: TrialCopy) -> None:
        for name in sorted(set(self.records) - set(copy.records)):
            self.remove_record(name)
        for name, record in copy.records.items():
            if differs(self.records.get(name), record):
                self.write_record(name, record)
        self.stage = copy.stage

    def _append(self, records: Sequence[ProcessRecord], entry: TrajectoryEntry) -> None:
        self._process.extend(records)
        self._trajectory.append(entry)
