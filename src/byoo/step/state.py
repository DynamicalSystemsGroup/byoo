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

The port holds plain data and refuses anything else (`plain_copy`): its kinds are a mapping, a list, a tuple, a set, a
frozen set, a deque and a byte array (copied) and the immutable standard kinds (held as they are); a value of any other
kind raises `Refused`, which the step returns as `DECLARATION_UNMET`, and no method of it runs.
"""

from __future__ import annotations

import hashlib
import ipaddress
import json
import pathlib
import uuid
from collections import OrderedDict, defaultdict, deque
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal
from fractions import Fraction
from typing import Any, Protocol, runtime_checkable

from byoo.process import STATUS_FIELD
from byoo.process.refusal import status_kind_refusal
from byoo.records.kinds import Refused
from byoo.shown import shown_name, type_name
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
        picked = {name: rec for name, rec in self.records.items() if in_scope(rec, asked)}
        return plain_records(picked, self.status_fields, "the records of the copy")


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
    held = (
        t is bytearray
        or _immutable(value)
        or (_one_of(t, (set, frozenset)) and all(_one_of(type(m), _MEMBERS) for m in value))
    )
    if held:
        try:
            return repr(value)
        except ValueError:
            # a whole number in it is past the interpreter's limit on digits of a text; a set is copied with its
            # members, so it is written by them (the other kinds are held by the copy, and keep their identity)
            if _one_of(t, (set, frozenset)):
                members = sorted(json.dumps(_tame(m)) for m in value)
                return f"<{type_name(value)} {', '.join(members)}>"
    return f"<{type_name(value)} at {id(value):#x}>"


_BITS = 14000
"""Whole numbers of at most this many bits (about 4200 digits) are written by JSON; a larger one is written in hex."""


def _tame(value: Any, path: tuple[int, ...] = ()) -> Any:
    """`value` with what JSON cannot write written as text, for a value `json.dumps` refused: a key that is not a
    text (the pairs of such a mapping are written whole, in one order), a whole number past the limit on digits, a
    list that holds itself (written as a cycle where it recurs), and any other value as `_written` says. Only the
    exact kinds of a mapping, a list and a tuple are walked: no method of any other value runs."""
    t = type(value)
    if t is int:
        return value if value.bit_length() <= _BITS else f"<int {hex(value)}>"
    if issubclass(t, str):
        return str.__str__(value)
    if _one_of(t, (float, bool, type(None))):
        return value
    if not _one_of(t, (dict, OrderedDict, defaultdict, list, tuple)):
        return _written(value)
    if id(value) in path:
        return "<a cycle>"
    path += (id(value),)
    if not issubclass(t, dict):
        return [_tame(m, path) for m in value]
    if all(issubclass(type(k), str) for k in value):
        return {str.__str__(k): _tame(m, path) for k, m in value.items()}
    pairs = ([_tame(k, path), _tame(m, path)] for k, m in value.items())
    return {"<pairs>": sorted(json.dumps(p, sort_keys=True, default=_written) for p in pairs)}


def _exact(value: Any) -> bool:
    """Whether every mapping, list and tuple in `value` is of exactly its kind (an ordered or a default mapping
    included), read from the type and with no method of any value run: `json` asks a subclass of a mapping or a
    tuple for its items, so a state that holds one is written by `_tame`, which does not. One pass."""
    seen: set[int] = set()
    todo = [value]
    while todo:
        v = todo.pop()
        t = type(v)
        if id(t) in _LEAF_IDS:
            continue
        if t is dict or t is OrderedDict or t is defaultdict:
            if id(v) not in seen:
                seen.add(id(v))
                todo.extend(v)
                todo.extend(v.values())
        elif t is list or t is tuple:
            if id(v) not in seen:
                seen.add(id(v))
                todo.extend(v)
        elif issubclass(t, (dict, list, tuple)):
            return False
    return True


def version_text(value: Any) -> str:
    """`value` as the canonical JSON text a version is the hash of: keys in order, a value JSON cannot hold written
    by `_written`; a state JSON cannot write as it is (a key that is not a text, keys that cannot be put in one
    order, a whole number past the limit on digits, a list that holds itself) or that holds a subclass of a mapping,
    a list or a tuple (which `json` would ask for its items) is written by `_tame`."""
    if _exact(value):
        try:
            return json.dumps(value, sort_keys=True, default=_written)
        except (TypeError, ValueError):
            pass
    return json.dumps(_tame(value), sort_keys=True, default=_written)


_COPIED = (dict, OrderedDict, defaultdict, list, tuple, set, frozenset, deque, bytearray)
_COPIED_IDS = frozenset(id(k) for k in _COPIED)
_DEFAULTS = (list, dict, set, frozenset, tuple, deque, str, bytes, int, float, bool, type(None))
_IMMUTABLE = (*(k for k in _HELD if k is not bytearray), str, int, float, bool, type(None))
_LEAF_IDS = frozenset(id(k) for k in _IMMUTABLE)

PLAIN_REQUIRED = (
    "a state of plain kinds: a text, a number, a truth value, none, bytes, a date, a time, a duration, an address, "
    "a path or another immutable standard value, or a mapping, list, tuple, set, frozen set, deque or byte array of these"
)


def _immutable(value: Any) -> bool:
    """Whether `value` is of exactly an immutable standard kind (the exact type is read, no method of the value runs):
    held as it is, by the port and by the version."""
    t = type(value)
    return (
        _one_of(t, _IMMUTABLE)
        or _from_ipaddress(value)
        or (_one_of(t, (datetime, time)) and _one_of(type(value.tzinfo), (type(None), timezone)))
        or (
            t is slice
            and all(
                _one_of(type(m), (int, type(None))) for m in (value.start, value.stop, value.step)
            )
        )
    )


def _unheld(value: Any, where: str) -> Refused:
    return Refused(
        f"a value of kind `{type_name(value)}`, which is not plain data", where, PLAIN_REQUIRED
    )


def plain_copy(value: Any, memo: dict[int, Any] | None = None, where: str = "the state") -> Any:
    """A copy of `value` made by its kind, or `Refused`. A mapping (and an ordered or a default one), a list, a tuple,
    a set, a frozen set, a deque and a byte array of exactly those kinds are copied into new ones, parts shared inside
    `value` stay shared in the copy and a list that holds itself holds its copy; the immutable standard kinds
    (`_immutable`) are held as they are. Any other value (an object of the author's class, a subclass of a standard
    kind, any other kind) is refused with a bounded reason that names its kind and says where it was (`where`): the
    state is plain data, and a copy neither shares a value it cannot copy nor asks it to copy itself (as
    `copy.deepcopy` does). The kind is read from the exact type; no method of the value runs. One pass."""
    t = type(value)
    if id(t) in _LEAF_IDS:
        return value
    memo = {} if memo is None else memo
    if id(t) not in _COPIED_IDS:
        if _immutable(value):
            return value
        raise _unheld(value, where)
    if t is defaultdict and not (
        value.default_factory is None or any(value.default_factory is k for k in _DEFAULTS)
    ):
        raise _unheld(value.default_factory, where)
    if (held := memo.get(id(value))) is not None:
        return held
    if _one_of(t, (tuple, frozenset)):
        out: Any = t(plain_copy(m, memo, where) for m in value)
    elif t is bytearray:
        out = bytearray(value)
    else:
        out = memo[id(value)] = (
            defaultdict(value.default_factory)
            if t is defaultdict
            else deque(maxlen=value.maxlen)
            if t is deque
            else t()
        )
        if isinstance(out, dict):
            for k, m in value.items():
                out[plain_copy(k, memo, where)] = plain_copy(m, memo, where)
        elif t is set:
            out.update(plain_copy(m, memo, where) for m in value)
        else:
            out.extend(plain_copy(m, memo, where) for m in value)
    memo[id(value)] = out
    return out


def plain_records(
    records: Mapping[str, Any], status_fields: Mapping[str, str], where: str
) -> dict[str, Any]:
    """`plain_copy` of `records`, after the statuses are asked: a status that `plain_copy` would refuse for its kind (an
    enumeration member, a text of a subclass, an object of the author's) is refused as the base refuses a status that is
    not exactly a `str` (`status_kind_refusal`, naming the record), whatever else the record holds and whichever field
    comes first; a status that is plain data and no text is left to the step, which asks it of the records a request
    names. `status_fields` says in which field a type holds its status (the default field for the others)."""
    if type(records) is dict:
        for name, rec in records.items():
            if type(rec) is not dict:
                continue
            kind = rec.get("type")
            status = rec.get(
                status_fields.get(kind, STATUS_FIELD) if type(kind) is str else STATUS_FIELD
            )
            if type(status) is not str and status is not None:
                try:
                    plain_copy(status, None, where)
                except Refused:
                    refusal = status_kind_refusal(
                        status, f"the status of record `{shown_name(name)}`"
                    )
                    raise Refused.of(refusal) from None  # type: ignore[arg-type]
    return plain_copy(records, None, where)


def state_version(stage: str, records: Mapping[str, Any]) -> str:
    return hashlib.sha256(version_text([stage, records]).encode()).hexdigest()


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
        return TrialCopy(
            self.stage,
            plain_records(self.records, self.status_fields, "the records the port holds"),
            self.status_fields,
        )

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
        where = f"record `{shown_name(name)}` to write"
        self.records[name] = plain_records({name: record}, self.status_fields, where)[name]

    def remove_record(self, name: str) -> None:
        del self.records[name]

    # the replacement
    def replace(
        self, copy: TrialCopy, records: Sequence[ProcessRecord], entry: TrajectoryEntry
    ) -> None:
        stage = self.stage
        held = plain_records(self.records, self.status_fields, "the records the port holds")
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
