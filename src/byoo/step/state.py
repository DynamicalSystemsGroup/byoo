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
frozen set, a deque and a byte array (copied) and the immutable standard kinds (held as they are, when the type is
exactly that kind); a subclass of a mapping (of any of its kinds), a list, a tuple, a set, a frozen set, a deque, a byte
array, a text, a number, a float or bytes (an enumeration member of those included) is copied as the plain kind, read by
the base type's own operations, so that none of its methods runs and what it holds beside its value (its own
attributes) is not kept; a value of no plain kind, and a subclass of any other standard kind (a fraction, a decimal, a
date, an address, a path ...), raises `Refused`, which the step returns as `DECLARATION_UNMET`, and no method of it runs.
"""

from __future__ import annotations

import hashlib
import ipaddress
import json
import pathlib
import re
import uuid
from collections import Counter, OrderedDict, defaultdict, deque
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal
from fractions import Fraction
from typing import Any, Protocol, runtime_checkable
from zoneinfo import ZoneInfo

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


def carriers(entries: Sequence[TrajectoryEntry], count: int) -> tuple[int | None, ...]:
    """The index into `entries` of the entry that carries each of `count` process records, by the rule X_P is
    kept by: the records are appended in landing order, and each entry carries the next records, as many as
    the attachments it lists. A record past the last entry's share is carried by none (None); there is none
    such when X_P and the trajectory agree."""
    owned: list[int | None] = [i for i, e in enumerate(entries) for _ in e.attachments][:count]
    return (*owned, *([None] * (count - len(owned))))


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


_SHARED = 1024
"""A part held in more than one place whose text is longer than this is written once, as the hash of its text."""
_STR_ID = frozenset({id(str)})
_BOX_IDS = frozenset(
    id(k) for k in (dict, OrderedDict, defaultdict, Counter, list, tuple, set, frozenset, deque)
)
_STR = json.encoder.encode_basestring_ascii
_MARK = re.compile(
    r"(?:shared|pairs|tuple|Counter|OrderedDict|defaultdict|a cycle(?: \d+)?|int -?0x[0-9a-f]+|deque .*"
    r"|(?:Fraction|range|slice) .*|.* at 0x[0-9a-f]+)>",
    re.DOTALL,
)
_REPR = re.compile(
    r"(?:datetime\.(?:date|datetime|time|timedelta|timezone)|zoneinfo\.ZoneInfo|Decimal|Fraction|UUID"
    r"|(?:Pure)?(?:Posix|Windows)Path|IPv[46][A-Za-z]+|range|slice|bytearray|frozenset)\(.*\)"
    r"|set\(\)|datetime\.timezone\.utc|Ellipsis|NotImplemented|\(.*j\)|-?(?:\d[\d.e+-]*|nan|inf)j|b['\"].*['\"]"
    r"|\{(?:b?(?:'(?:[^'\\]|\\.)*+'|\"(?:[^\"\\]|\\.)*+\")|-?(?:\d[\d.e+-]*|inf)|nan|True|False|None)(?:, .*)?\}|\{\[.*\}",
    re.DOTALL,
)
_TAILS = frozenset(")}'\"j")
_WORDS = frozenset({"Ellipsis", "NotImplemented", "datetime.timezone.utc"})


def _esc(text: str) -> str:
    """A key or a text of an author's that has the shape of one of the texts the version writes for itself (a shared
    part, the pairs of a mapping, a tag of a kind, a cycle, a whole number past the limit, a deque, a value by its kind and
    identity) or the `repr` of a kind it writes by its `repr` (a set, a byte string, a decimal, a date ...) gets one more
    `<` in front, so that no data can have the version of another by looking like it. Other text is as it was. The run
    of `<` is taken off first (one pass), so that the shape is matched once and not at every length of the run. A quoted
    member is matched possessively (`*+`): each of its characters is plain or escaped in one way only, so the match is the
    same, and the matcher keeps no frame per character to go back to (about a hundred bytes each)."""
    body = text.lstrip("<")
    if len(body) < len(text) and _MARK.fullmatch(body):
        return "<" + text
    return "<" + text if (body[-1:] in _TAILS or body in _WORDS) and _REPR.fullmatch(body) else text


def _ordered(items: list[tuple[Any, Any]]) -> list[tuple[Any, Any]] | None:
    """`items` of a mapping in the order of their keys when the keys are all texts (the order JSON writes them in), else
    None: a key of any other kind is written in the pairs of the mapping, and the order of a key is never asked of it."""
    if all(type(k) is str for k, _ in items):
        return sorted(items, key=lambda item: item[0])
    return None


class _Text:
    """The text of a state, written by content and never by a method of anything the author wrote: what `json.dumps` writes
    of the states it can write (so that their versions are what they were), and for the rest a text that is a function of
    what the state holds, read through the base kind of each part, whatever its subclass."""

    def __init__(self, shared: set[int] | frozenset[int] = frozenset()):
        self.shared = shared  # ids of the parts held in more than one place
        self.memo: dict[int, str] = {}  # id -> the text of a shared part
        self.path: dict[int, int] = {}  # id -> its depth, of the parts being written

    def opaque(self, value: Any) -> str:
        """The text of a value JSON cannot hold: a deque or a set by its members (those of a set in the order of their
        texts), a byte array or an exact standard kind by its `repr`, anything else (an object of an author's class,
        which the port refuses) by its kind and identity. No method of the value runs."""
        t = type(value)
        if t is deque:
            bound = "" if value.maxlen is None else f" maxlen={value.maxlen}"
            return f"<deque [{', '.join([self.text(m) for m in value])}]{bound}>"
        if t is set or t is frozenset:
            body = ", ".join(sorted([self.member(m) for m in value]))
            if not body:
                return "set()" if t is set else "frozenset()"
            return f"{{{body}}}" if t is set else f"frozenset({{{body}}})"
        if t is bytearray or _immutable(value):
            try:
                return repr(value)
            except ValueError:
                # a whole number in it is past the interpreter's limit on digits of a text: written by its parts
                if _one_of(t, (Fraction, range, slice)):
                    names = (
                        ("numerator", "denominator") if t is Fraction else ("start", "stop", "step")
                    )
                    return f"<{type_name(value)} {', '.join([self.text(getattr(value, n)) for n in names])}>"
        return f"<{type_name(value)} at {id(value):#x}>"

    def member(self, value: Any) -> str:
        """The text of a member of a set: its `repr` when it is of exactly a kind whose `repr` is its value's (a text
        that has the shape of another kind's `repr` is escaped first)."""
        if _one_of(type(value), _MEMBERS):
            try:
                return repr(_esc(value) if type(value) is str else value)
            except ValueError:
                pass
        return self.text(value, True)

    def text(self, value: Any, key: bool = False) -> str:
        """The JSON text of `value` (keys in order, `", "` and `": "` as `json.dumps` writes them). A mapping with a key
        that is not a text is written as its pairs in the order of their texts; a tuple, and an exact `Counter`,
        `OrderedDict` or `defaultdict`, as a mapping with the one key `<tag>` (a tuple that is a key or a member of a
        set, which holds no list, as the list it would be); a part that holds an ancestor is written as `<a cycle n>`,
        `n` the number of parts between them; a part held in more than one place is written once (its text is kept; a
        long one is written as the hash of its text)."""
        t = type(value)
        if t is int:
            try:
                return int.__repr__(value)
            except ValueError:  # past the interpreter's limit on digits of a text
                return _STR(f"<int {hex(value)}>")
        if t is float or t is bool or value is None:
            return json.dumps(value)
        i = id(value)
        if id(t) not in _BOX_IDS:
            out = _STR(_esc(value)) if t is str else _STR(self.opaque(value))
            return _hashed(out) if len(out) > _SHARED and i in self.shared else out
        if (depth := self.path.get(i)) is not None:
            return f'"<a cycle {len(self.path) - 1 - depth}>"'
        if (done := self.memo.get(2 * i + key)) is not None:
            return done
        self.path[i] = len(self.path)
        if t is list or t is tuple:
            out = "[" + ", ".join([self.text(m, key) for m in value]) + "]"
            out = '{"<tuple>": ' + out + "}" if t is tuple and not key else out
        elif t is OrderedDict:
            pairs = [f"[{self.text(k, True)}, {self.text(m)}]" for k, m in OrderedDict.items(value)]
            out = '{"<OrderedDict>": [' + ", ".join(pairs) + "]}"
        elif issubclass(t, dict):
            items = _ordered(list(dict.items(value)))
            if items is None:
                pairs = sorted(
                    [f"[{self.text(k, True)}, {self.text(m)}]" for k, m in dict.items(value)]
                )
                out = '{"<pairs>": [' + ", ".join(map(_STR, pairs)) + "]}"
            else:
                out = "{" + ", ".join([f"{_STR(_esc(k))}: {self.text(m)}" for k, m in items]) + "}"
            if t is defaultdict:
                factory = defaultdict.default_factory.__get__(value)
                named = next((d.__name__ for d in _DEFAULTS if d is factory), None)
                name = "null" if factory is None else _STR(named or self.opaque(factory))
                out = f'{{"<defaultdict>": [{name}, {out}]}}'
            elif t is Counter:
                out = '{"<Counter>": ' + out + "}"
        else:
            out = _STR(self.opaque(value))
        del self.path[i]
        if i in self.shared:
            self.memo[2 * i + key] = out = _hashed(out) if len(out) > _SHARED else out
        return out


def _hashed(text: str) -> str:
    return '{"<shared>": "' + hashlib.sha256(text.encode()).hexdigest() + '"}'


def _written(value: Any) -> str:
    """The text of a value JSON cannot hold, as the version writes it (see `_Text.opaque`)."""
    return _Text().opaque(value)


def _exact(value: Any, strict: bool = False) -> bool:
    """Whether no part of `value` is a subclass of a plain kind (a mapping, a list, a tuple, a set, a text, a number ...:
    `json` would ask a mapping or a tuple of them for its items, so such a state is written from its plain copy, and
    comparing two states would ask their members for their equality);
    `strict` also asks that no part is of a kind that is none of the plain ones. Read from the type, with no method of
    any value run; one pass."""
    seen: set[int] = set()
    todo = [value]
    while todo:
        v = todo.pop()
        t = type(v)
        if id(t) in _LEAF_IDS:
            continue
        if t is dict or t is OrderedDict or t is defaultdict or t is Counter:
            if id(v) not in seen:
                seen.add(id(v))
                todo.extend(v)
                todo.extend(v.values())
        elif t is list or t is tuple or t is set or t is frozenset or t is deque:
            if id(v) not in seen:
                seen.add(id(v))
                todo.extend(v)
        elif (base := _plain_base(t)) is None:
            if strict:
                return False
        elif base is not t:
            return False
    return True


def _survey(value: Any, copied: bool = False) -> tuple[bool, bool, set[int], bool]:
    """One pass over `value`, no method of any value run: whether no part of it is of a subclass of a plain kind (a
    mapping, a list, a tuple, a set, a text, a number ...: `json` would ask a mapping or a tuple of them for its items, and
    comparing two states would ask their members for their equality); whether `json.dumps` can write it as it is, in
    time linear in its size once its tuples are written as mappings (`_tagged`: the keys of each mapping are texts, no text
    has the shape of what is written for a kind, and no part is held in two places); the ids of the parts held in more than
    one place that have members or are long; and whether it holds a tuple. `copied` says `value` is a plain copy:
    what is left of a subclass in it (a time with a zone of the author's) is written by identity."""
    seen: set[int] = set()
    shared: set[int] = set()
    todo = [value]
    simple, tuples = True, False
    while todo:
        v = todo.pop()
        t = type(v)
        kind = _KINDS.get(id(t))
        if kind is _LEAF:
            continue
        if t is tuple:
            tuples = True
        elif simple and kind is _MAPPING and t is not dict:
            simple = (
                False  # an exact `Counter`, `OrderedDict` or `defaultdict` is written by its kind
            )
        if kind is _LONG:
            if t is str and (v[:1] == "<" or v[-1:] in _TAILS or v in _WORDS) and _esc(v) is not v:
                simple = False  # a text with the shape of what is written for a kind is written apart (`_esc`)
            if len(v) > _SHARED:
                (shared if id(v) in seen else seen).add(id(v))
        elif kind is None:
            if (base := _plain_base(t)) is not None and base is not t and not copied:
                return False, False, shared, tuples
        elif v:  # a part with members, and no other
            if id(v) in seen:
                shared.add(id(v))
                continue
            seen.add(id(v))
            todo.extend(v)
            if kind is _MAPPING:
                todo.extend(v.values())
                if simple:
                    simple = _STR_ID.issuperset(map(id, map(type, v)))
    return True, simple and not shared, shared, tuples


def _tagged(value: Any) -> Any:
    """`value`, of mappings, lists and tuples (and parts that JSON writes by `default`), with each tuple as the mapping
    `{"<tuple>": [...]}` that `_Text` writes for it."""
    t = type(value)
    if t is dict:
        return {k: m if id(type(m)) in _LEAF_IDS else _tagged(m) for k, m in value.items()}
    if t is list:
        return [m if id(type(m)) in _LEAF_IDS else _tagged(m) for m in value]
    return {"<tuple>": _tagged(list(value))} if t is tuple else value


def version_text(value: Any) -> str:
    """`value` as the canonical text a version is the hash of: the JSON text of a state JSON can write (keys in order, a
    tuple as `{"<tuple>": [...]}`, a value JSON cannot hold written by `_written`), else `_Text`'s. A state that holds a
    subclass of a plain kind is written from its plain copy (`plain_copy`, which reads it by the base type's own
    operations, so that no method of the subclass runs): a state and its copy have one version. A state JSON cannot write as it is
    (a key that is not a text, an exact `Counter`, `OrderedDict` or `defaultdict`, a text of the shape of what is written
    for a kind, a whole number past the limit on digits, a list that holds itself) or that holds a part in more than one
    place (its text would be as long as the parts are many) is written by `_Text`. The version of a state tells apart a tuple from a list, a text key from a number, truth or none
    key, a text from the repr a kind is written by, an exact Counter, OrderedDict or defaultdict from a mapping, and a cycle
    by the ancestor it holds; a state of text keys, lists, mappings, numbers, texts, none and truth values has the version
    it always had; a state holding any of the others has a new version once, from this change."""
    exact, simple, shared, tuples = _survey(value)
    if not exact:
        value = plain_copy(value, None, "the state", True)
        _, simple, shared, tuples = _survey(value, True)
    if simple:
        try:
            return json.dumps(_tagged(value) if tuples else value, sort_keys=True, default=_written)
        except (TypeError, ValueError):
            pass
    return _Text(shared).text(value)


_COPIED = (dict, OrderedDict, defaultdict, Counter, list, tuple, set, frozenset, deque, bytearray)
_COPIED_IDS = frozenset(id(k) for k in _COPIED)
_DEFAULTS = (
    *(list, dict, set, frozenset, tuple, deque, str, bytes, int, float, bool, type(None)),
    *(OrderedDict, defaultdict, Counter, bytearray, complex, Decimal, Fraction),
)
_IMMUTABLE = (*(k for k in _HELD if k is not bytearray), str, int, float, bool, type(None))
_LEAF_IDS = frozenset(id(k) for k in _IMMUTABLE)
_LEAF, _LONG, _MAPPING, _BOX = range(4)
_KINDS = {
    **dict.fromkeys(_LEAF_IDS, _LEAF),
    **dict.fromkeys((id(str), id(bytes)), _LONG),
    **dict.fromkeys((id(k) for k in (dict, OrderedDict, defaultdict, Counter)), _MAPPING),
    **dict.fromkeys((id(k) for k in (list, tuple, set, frozenset, deque)), _BOX),
}

PLAIN_REQUIRED = (
    "a state of plain kinds: a text, a number, a truth value, none, bytes, a date, a time, a duration, an address, "
    "a path or another immutable standard value, or a mapping, list, tuple, set, frozen set, deque or byte array of these"
)


def _held_zone(value: Any) -> bool:
    """Whether the zone of `value`, a date and time or a time of exactly its kind, is none, exactly `timezone` or exactly
    `ZoneInfo` (the zone's kind is read from its type: nothing of a zone of another kind runs)."""
    return _one_of(type(value.tzinfo), (type(None), timezone, ZoneInfo))


def _immutable(value: Any) -> bool:
    """Whether `value` is of exactly an immutable standard kind (the exact type is read, no method of the value runs):
    held as it is, by the port and by the version."""
    t = type(value)
    return (
        _one_of(t, _IMMUTABLE)
        or _from_ipaddress(value)
        or (_one_of(t, (datetime, time)) and _held_zone(value))
        or (
            t is slice
            and all(
                _one_of(type(m), (int, type(None))) for m in (value.start, value.stop, value.step)
            )
        )
    )


def _unheld(value: Any, where: str, noun: str = "a value") -> Refused:
    return Refused(
        f"{noun} of kind `{type_name(value)}`, which is not plain data", where, PLAIN_REQUIRED
    )


_MRO = type.__dict__["__mro__"]
_BASES = {
    id(k): k
    for k in (
        *(k for k in _COPIED if k is not Counter),
        str,
        int,
        float,
        bytes,
    )  # a subclass of a counter is a mapping
}


def _plain_base(t: type) -> type | None:
    """The plain kind a type is, or is a subclass of (the first of its bases that is one), read from the type's own
    list of bases: nothing the type or its metaclass defines runs."""
    for k in _MRO.__get__(t):
        if id(k) in _BASES:
            return k  # type: ignore[no-any-return]
    return None


def _leaf(value: Any, base: type) -> Any:
    """The plain value of `value`, a value of a subclass of the plain kind `base`, as a value of exactly `base`: read by
    the base type's own operations (`str.__str__`, `int.__int__`, `float.__float__`, `bytes.__getitem__`), so no method
    the subclass defines runs and nothing is looked up on the value itself."""
    if base is str:
        return str.__str__(value)
    if base is int:
        return int.__int__(value)
    if base is float:
        return float.__float__(value)
    return bytes.__getitem__(value, slice(None))


def _refuse(value: Any, where: str, lenient: bool, zoned: bool = False) -> Any:
    """`value` as it is when `lenient`, else `Refused`: for a date and time or a time of day that is held but for its
    zone (`zoned`) it is the zone that is refused."""
    if lenient:
        return value
    if zoned:
        raise _unheld(value.tzinfo, where, "a time zone")
    raise _unheld(value, where)


def _held(value: Any) -> bool:
    """Whether `value` is of a held kind: of exactly an immutable standard kind, or a tuple or a frozen set of those."""
    todo = [value]
    while todo:
        v = todo.pop()
        if _one_of(type(v), (tuple, frozenset)):
            todo.extend(type(v).__iter__(v))
        elif not _immutable(v):
            return False
    return True


def _member(value: Any, memo: dict[int, Any], where: str, lenient: bool) -> Any:
    """`plain_copy` of a key or a member of a set: when `lenient`, one that is not of a held kind (it holds a value of no
    plain kind) is written as that kind's text, as the version writes it, rather than asked for its hash."""
    got = plain_copy(value, memo, where, lenient)
    return got if not lenient or _held(got) else _written(got)


def plain_copy(
    value: Any, memo: dict[int, Any] | None = None, where: str = "the state", lenient: bool = False
) -> Any:
    """A copy of `value` made by its kind, or `Refused`. A mapping (and an ordered or a default one), a list, a tuple,
    a set, a frozen set, a deque and a byte array are copied into new ones of exactly those kinds, parts shared inside
    `value` stay shared in the copy and a list that holds itself holds its copy; the immutable standard kinds
    (`_immutable`) are held as they are, when the type is exactly that kind. A subclass of a plain kind (a mapping of any
    of its kinds, a list, a tuple, a set, a frozen set, a deque, a byte array, a text, a number, a float or bytes; an
    enumeration member of those included) is copied as the plain kind: read by the base type's own operations (`dict.items`, `list.__iter__`,
    `str.__str__`, `int.__int__` ...), so that none of its methods runs, and the copy is a new value of exactly the plain
    kind that shares nothing with it; what the subclass holds beside its value (its own attributes) is not kept. Any
    other value (an object of the author's class that is no subclass of a plain kind, a subclass of any other standard
    kind, a time with a zone of the author's, a function) is refused with a bounded reason that names its kind and says where it was (`where`): the
    state is plain data, and a copy neither shares a value it cannot copy nor asks it to copy itself (as
    `copy.deepcopy` does). `lenient` leaves such a value as it is instead of refusing it (a version is written of a
    state that holds one). The kind is read from the type; no method of the value runs. One pass."""
    t = type(value)
    if id(t) in _LEAF_IDS:
        return value
    memo = {} if memo is None else memo
    k = t
    if id(t) not in _COPIED_IDS:
        if _immutable(value):
            return value
        k = _plain_base(t)  # type: ignore[assignment]
        if k is None or k is t:
            return _refuse(value, where, lenient, _one_of(t, (datetime, time)))
        if id(k) not in _COPIED_IDS:
            return _leaf(value, k)
    factory = defaultdict.default_factory.__get__(value) if k is defaultdict else None
    if k is defaultdict and not (factory is None or any(factory is d for d in _DEFAULTS)):
        return _refuse(factory, where, lenient)
    if (held := memo.get(id(value))) is not None:
        return held
    if _one_of(k, (tuple, frozenset)):
        member = _member if k is frozenset else plain_copy
        out: Any = k(member(m, memo, where, lenient) for m in k.__iter__(value))
    elif k is bytearray:
        out = bytearray(bytearray.__getitem__(value, slice(None)))
    else:
        out = memo[id(value)] = (
            defaultdict(factory)
            if k is defaultdict
            else deque(maxlen=deque.maxlen.__get__(value))
            if k is deque
            else k()
        )
        if issubclass(k, dict):
            for key, m in (OrderedDict if k is OrderedDict else dict).items(value):
                out[_member(key, memo, where, lenient)] = plain_copy(m, memo, where, lenient)
        elif k is set:
            out.update(_member(m, memo, where, lenient) for m in set.__iter__(value))
        else:
            out.extend(plain_copy(m, memo, where, lenient) for m in k.__iter__(value))
    memo[id(value)] = out
    return out


def plain_records(
    records: Mapping[str, Any], status_fields: Mapping[str, str], where: str
) -> dict[str, Any]:
    """`plain_copy` of `records`, after the statuses are asked: a status that is of a kind `plain_copy` would refuse or
    would read as another (an enumeration member, a text of a subclass, an object of the author's) is refused as the base
    refuses a status that is not exactly a `str` (`status_kind_refusal`, naming the record), whatever else the record holds and whichever field
    comes first; a status that is plain data and no text is left to the step, which asks it of the records a request
    names. `status_fields` says in which field a type holds its status (the default field for the others)."""
    if issubclass(type(records), dict):
        for name, rec in dict.items(records):
            if not issubclass(type(rec), dict):
                continue
            kind = dict.get(rec, "type")
            text = str.__str__(kind) if issubclass(type(kind), str) else None
            status = dict.get(
                rec, STATUS_FIELD if text is None else status_fields.get(text, STATUS_FIELD)
            )
            if type(status) is not str and status is not None:
                try:
                    unchanged = type(plain_copy(status, None, where)) is type(status)
                except Refused:
                    unchanged = False
                if not unchanged:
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
            held = self.records.get(name)
            # a record that holds anything but exact plain kinds (set there by a test) is written, not compared:
            # no method of what it holds runs
            if not _exact(held, True) or differs(held, record):
                self.write_record(name, record)
        self.stage = copy.stage

    def _append(self, records: Sequence[ProcessRecord], entry: TrajectoryEntry) -> None:
        self._process.extend(records)
        self._trajectory.append(entry)
