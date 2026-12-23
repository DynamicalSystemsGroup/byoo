"""Record kinds, their fields, the record and its id, and the pairing's declaration.

A record is a kind and a set of named fields. A kind is a `KindSpec` in a `KindRegistry`; the five kinds of
the base are in `KINDS`, and a pairing may add its own. A subject, a constraint, a status and a role are
opaque strings here: which statuses a subject may take and whether an actor is required are supplied by the
pairing in a `Declaration` (PC-4, PC-23), never held by the base.

Common fields, on every record: `at` (an instant in UTC to the second), `by` (the actor), `via` (where the
actor name came from), `role` (the actor's role, except on a kind that has a `role` of its own), `note`.
The id of a record is derived from every one of its fields, the actor and the time among them, so a
byte-identical record made in two clones is one record and the same content at another time is another.
"""

from __future__ import annotations

import collections
import errno
import hashlib
import json
import re
import types as _types
from collections.abc import Callable, Collection, Iterable, Iterator, Mapping
from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum
from pathlib import Path
from types import MappingProxyType
from typing import Any

from byoo.bounded import bound_refusal
from byoo.process import Attribution, Refusal, RefusalKind
from byoo.shown import (
    LISTED,  # re-exported: `byoo.records.kinds.LISTED` is `byoo.shown.LISTED`
    NAME_SHOWN,
    bounded_text,
    joined,
    shown_name,
    shown_repr,
    sorted_names,
    type_name,
)

CARRIES = "carries"
"""A renaming whose new name continues the history of the old one."""
RETIRES = "retires"
"""A renaming that retires the old name: its records stay as history and the new name reads its own."""

ID_PATTERN = re.compile(r"[0-9a-f]{32}")
_NAME = re.compile(r"[A-Za-z][A-Za-z0-9_]*")
_FORBIDDEN_CHARACTERS = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f\ud800-\udfff\ufffe\uffff]")

Value = str | tuple[str, ...]

_ALL = slice(None)


def _chars(text: str) -> str:
    """A text (a `str` subclass included) as a plain `str` of its own characters: no method of it runs."""
    return str.__getitem__(text, _ALL)


def _is_text(value: object) -> bool:
    """Whether `value` is a text, judged by its type alone (`isinstance` asks the value for its `__class__`)."""
    return issubclass(type(value), str)


UNUSABLE = (OSError, ValueError)
"""What the file system or the process can raise about a path."""


def unusable(err: BaseException) -> bool:
    """Whether `err` says the name cannot be held or passed on: a NUL or a lone surrogate (a `ValueError`) or a
    component too long. Any other failure (permission denied, an input or output error) is not about the name."""
    return isinstance(err, ValueError) or (
        isinstance(err, OSError) and err.errno == errno.ENAMETOOLONG
    )


def holds(test: Callable[[Path], bool], path: Path) -> bool:
    """`test(path)` (`Path.is_dir`, `Path.exists`), false for a name that cannot be held (it is no directory); a
    failure that is not about the name, permission denied among them, is raised."""
    try:
        return test(path)
    except UNUSABLE as err:
        if not unusable(err):
            raise
        return False


class Refused(Exception):
    """A refusal in the found, where, required form of PC-25.

    `kind` is set when the refusal is one of the closed set of PC-25 (a required actor missing, or a refusal
    a hook supplied); a record-level refusal (a malformed field) has none, as the scope's defaults say.
    """

    def __init__(
        self,
        found: str,
        where: str,
        required: str,
        kind: RefusalKind | None = None,
        cause: str | None = None,
        detail: Any = None,
    ):
        # bounded as a `Refusal` is (one budget, no raw control character), so that `Refused.of(r).refusal == r`
        found, where, required, cause, detail = bound_refusal(found, where, required, cause, detail)
        super().__init__(bounded_text(f"found: {found}; where: {where}; required: {required}"))
        self.found, self.where, self.required = found, where, required
        self.kind, self.cause, self.detail = kind, cause, detail

    @classmethod
    def of(cls, refusal: Refusal) -> Refused:
        return cls(
            refusal.found,
            refusal.where,
            refusal.required,
            refusal.kind,
            refusal.cause,
            refusal.detail,
        )

    @property
    def refusal(self) -> Refusal | None:
        """The PC-25 refusal, when this one has a kind of the closed set."""
        if self.kind is None:
            return None
        return Refusal(self.kind, self.found, self.where, self.required, self.cause, self.detail)


class StoreError(Exception):
    """The store holds something it should not (an altered, unreadable or colliding file). Its message is at most
    the bound of a text, on one printable line."""

    def __init__(self, message: object = ""):
        super().__init__(bounded_text(message))


class AlteredRecord(StoreError):
    """A file whose content no longer gives the id it is named by."""


class FieldType(StrEnum):
    TEXT = "text"  # a non-empty string, opaque to the base
    ID = "id"  # the id of one record
    IDS = "ids"  # a set of record ids, written sorted; a one-element set stays a set
    INSTANT = "instant"  # an instant in UTC to the second, written as xsd:dateTime in +00:00 form


@dataclass(frozen=True)
class Field:
    type: FieldType
    choices: frozenset[str] | None = None
    """For TEXT: the values allowed."""
    refers: str | None = None
    """For ID and IDS: the kind of record named, which must exist when the record is appended."""
    after_at: bool = False
    """For INSTANT: the instant must be later than the record's own `at`."""


@dataclass(frozen=True)
class KindSpec:
    name: str
    required: Mapping[str, Field]
    optional: Mapping[str, Field] = field(default_factory=dict)
    actor_role: bool = True
    """Whether the common field `role` (the actor's role) is allowed; a kind with a `role` of its own says no."""

    def fields(self) -> dict[str, Field]:
        return {**self.optional, **self.required}


TEXT = Field(FieldType.TEXT)
COMMON: Mapping[str, Field] = MappingProxyType(
    {
        "at": Field(FieldType.INSTANT),
        "by": TEXT,
        "via": TEXT,
        "role": TEXT,
        "note": TEXT,
    }
)


class KindRegistry:
    """The kinds a store accepts, by name."""

    def __init__(self, specs: Iterable[KindSpec]):
        self._specs: dict[str, KindSpec] = {}
        for spec in specs:
            if not _NAME.fullmatch(spec.name) or spec.name in self._specs:
                raise ValueError(
                    bounded_text(
                        f"kind name {shown_repr(spec.name)} is not a fresh name of letters and digits"
                    )
                )
            for name in spec.fields():
                if not _NAME.fullmatch(name):
                    raise ValueError(
                        bounded_text(
                            f"field name {shown_repr(name)} of {shown_name(spec.name)} is not a plain name"
                        )
                    )
                if name in COMMON and not (name == "role" and not spec.actor_role):
                    raise ValueError(
                        bounded_text(
                            f"field {shown_repr(name)} of {shown_name(spec.name)} is a common field"
                        )
                    )
            self._specs[spec.name] = spec

    @staticmethod
    def _key(name: object) -> str:
        """The name to look up: the text of a text; a value that is no text is refused before it is hashed."""
        if _is_text(name):
            return _chars(name)  # type: ignore[arg-type]
        raise KeyError(shown_name(name))

    def _spec(self, name: object) -> KindSpec:
        """The spec of the kind `name`, or a `KeyError` that carries the name as given up to `NAME_SHOWN`
        characters, and as a bounded line beyond (a dict's own would carry the whole name)."""
        key = self._key(name)
        try:
            return self._specs[key]
        except KeyError:
            raise KeyError(key if len(key) <= NAME_SHOWN else shown_name(key)) from None

    def __getitem__(self, name: str) -> KindSpec:
        return self._spec(name)

    def __contains__(self, name: object) -> bool:
        return _is_text(name) and _chars(name) in self._specs  # type: ignore[arg-type]

    def __iter__(self) -> Iterator[KindSpec]:
        return iter(self._specs.values())

    def __len__(self) -> int:
        return len(self._specs)

    def names(self) -> tuple[str, ...]:
        return tuple(self._specs)

    def field_types(self, name: str) -> dict[str, Field]:
        """Every field a record of this kind may hold, the common fields included."""
        spec = self._spec(name)
        common = {k: v for k, v in COMMON.items() if k != "role" or spec.actor_role}
        return {**common, **spec.fields()}


KINDS = KindRegistry(
    [
        KindSpec(
            "StatusChange",
            required={"subject": TEXT, "to": TEXT},
            optional={
                "from": TEXT,
                "after": Field(FieldType.IDS, refers="StatusChange"),
                "reason": TEXT,
            },
        ),
        KindSpec("SignOff", required={"over": TEXT}, optional={"constraint": TEXT}),
        KindSpec(
            "Participation",
            required={
                "signoff": Field(FieldType.ID, refers="SignOff"),
                "who": TEXT,
                "role": TEXT,
            },
            actor_role=False,
        ),
        KindSpec(
            "Waiver",
            required={"constraint": TEXT, "subject": TEXT, "justification": TEXT},
            optional={"expires": Field(FieldType.INSTANT, after_at=True)},
        ),
        KindSpec(
            "Renaming",
            required={
                "from": TEXT,
                "to": TEXT,
                "how": Field(FieldType.TEXT, choices=frozenset({CARRIES, RETIRES})),
            },
        ),
    ]
)


@dataclass(frozen=True)
class Declaration:
    """What the pairing declares to the store: nothing here is a default of the base.

    `attribution` maps a kind name to whether its actor is required, optional or not recorded (PC-23);
    a kind not listed has `default_attribution`. `statuses` gives, for a subject name, the status set of its
    type (PC-4), or None when the pairing declares none; a `to` outside it is refused. `kinds` is the registry
    (the five kinds of the base when None).
    """

    attribution: Mapping[str, Attribution] = field(default_factory=dict)
    default_attribution: Attribution = Attribution.OPTIONAL
    statuses: Callable[[str], Collection[str] | None] | None = None
    kinds: KindRegistry | None = None

    @property
    def registry(self) -> KindRegistry:
        return self.kinds if self.kinds is not None else KINDS

    def attribution_of(self, kind: str) -> Attribution:
        return self.attribution.get(kind, self.default_attribution)


def normalise_instant(value: str | datetime) -> str:
    """An instant as `YYYY-MM-DDTHH:MM:SS+00:00`: UTC, whole seconds. Raises `Refused` otherwise."""
    if issubclass(type(value), datetime):
        moment = value
    else:
        try:
            # a text is read as its own characters: the interpreter's error for a text that is no time shows
            # the `repr` of the text it was given
            moment = datetime.fromisoformat(_chars(value) if _is_text(value) else value)  # type: ignore[arg-type]
        except (TypeError, ValueError):
            raise Refused(
                shown_repr(value), "an instant", "an ISO 8601 time with a UTC offset, to the second"
            ) from None
    if moment.tzinfo is None or moment.utcoffset() is None:
        raise Refused(
            f"{shown_repr(value)} with no UTC offset", "an instant", "an instant with a UTC offset"
        )
    if moment.microsecond:
        raise Refused(
            f"{shown_repr(value)} below the second", "an instant", "an instant to the second"
        )
    return moment.astimezone(UTC).isoformat()


def _plain(value: Any) -> Any:
    """What a record holds for `value`: a text as plain characters; a list or tuple as a tuple of its members
    (a text among them as plain characters), read by the base type's own iterator; any other value as it is."""
    t = type(value)
    if issubclass(t, str):
        return _chars(value)
    if issubclass(t, list):
        return tuple(_plain_member(x) for x in list.__iter__(value))
    if issubclass(t, tuple):
        return tuple(_plain_member(x) for x in tuple.__iter__(value))
    return value


def _plain_member(value: Any) -> Any:
    return _chars(value) if _is_text(value) else value


@dataclass(frozen=True, eq=False)
class Record:
    """One record: a kind and its fields (a text, a tuple of ids for a set of ids, an instant as text)."""

    kind: str
    fields: Mapping[str, Value]

    def __post_init__(self) -> None:
        # a record holds plain texts and tuples, whatever it was given: nothing later runs a method of the value
        if _is_text(self.kind):
            object.__setattr__(self, "kind", _chars(self.kind))
        given = self.fields
        items = dict.items(given) if issubclass(type(given), dict) else dict(given).items()
        frozen = dict(sorted((_plain(k), _plain(v)) for k, v in items))
        object.__setattr__(self, "fields", MappingProxyType(frozen))

    def __getitem__(self, name: str) -> Value:
        return self.fields[name]

    def get(self, name: str, default: Any = None) -> Any:
        return self.fields.get(name, default)

    def __eq__(self, other: object) -> bool:
        return issubclass(type(other), Record) and (self.kind, dict(self.fields)) == (
            other.kind,
            dict(other.fields),
        )

    def __hash__(self) -> int:
        return hash((self.kind, tuple(self.fields.items())))

    @property
    def id(self) -> str:
        """32 hex digits of sha256 over the kind and every field (the actor and the time included)."""
        body = json.dumps(
            {
                "kind": self.kind,
                "fields": {
                    k: list(v) if isinstance(v, tuple) else v for k, v in self.fields.items()
                },
            },
            sort_keys=True,
            ensure_ascii=True,
            separators=(",", ":"),
        )
        return hashlib.sha256(body.encode("ascii")).hexdigest()[:32]


def takes_text(raw: object) -> bool:
    """Whether a text field takes `raw` as it is: a string that is not blank and holds no control character
    the store refuses (C0 controls but tab, line feed and carriage return; DEL; a lone surrogate; U+FFFE and
    U+FFFF). A field that limits its values to `choices` also asks that."""
    # never raises: `type`, not `isinstance` (a value whose `__class__` raises is not a text), and `str`'s own
    # `strip`, not the value's (an override is never called)
    return (
        issubclass(type(raw), str)
        and bool(str.strip(raw))
        and not _FORBIDDEN_CHARACTERS.search(raw)
    )


def build(registry: KindRegistry, kind: str, given: Mapping[str, Any]) -> Record:
    """Check the fields of one record against its kind and make the record, or refuse in found, where, required form.

    Structural only: references to other records and the pairing's declarations are the store's.
    """
    if kind not in registry:
        raise Refused(
            f"kind {shown_repr(kind)}", "record", f"one of {joined(registry.names(), limit=LISTED)}"
        )
    types = registry.field_types(kind)
    spec = registry[kind]
    shown_kind = shown_name(kind)
    values: dict[str, Value] = {}
    for name, raw in given.items():
        if raw is None:
            continue
        if name not in types:
            raise Refused(
                f"field {shown_repr(name)}, which the kind does not have",
                f"{shown_kind} record",
                f"fields {joined(sorted_names(types), limit=LISTED)}",
            )
        values[name] = _value(kind, name, types[name], raw)
        if values[name] == ():
            del values[name]
    for name in ("at", *spec.required):
        if name not in values:
            raise Refused(
                f"no `{shown_name(name)}`",
                f"{shown_kind} record",
                f"a non-empty `{shown_name(name)}`",
            )
    for name, spec_field in types.items():
        if spec_field.after_at and name in values and values[name] <= values["at"]:
            raise Refused(
                shown_repr(values[name]),
                f"{shown_kind} field `{shown_name(name)}`",
                f"an instant later than `at` ({shown_name(values['at'])})",
            )
    return Record(kind, values)


_ID_ITERABLES = (
    list,
    tuple,
    set,
    frozenset,
    collections.deque,
    type({}.keys()),
    type({}.values()),
    bytes,
    bytearray,
    range,
)
"""The exact standard kinds a list of ids may be, each read by its own iterator (bytes and a range hold ints, so
they are refused as ids that are no ids)."""


def _id_items(raw: Any) -> list[Any] | None:
    """The members of a list of ids: a value of one of the exact standard kinds (`_ID_ITERABLES`, or a `dict`, whose
    members are its keys) read by its own type's iterator, or a generator; any other value, a subclass of one of
    these or an author's own iterable included, is not a list of ids (its own `__iter__` would run), and None is
    returned. The items of a dict are pairs, not ids."""
    t = type(raw)
    if t is dict:
        return list(dict.__iter__(raw))
    if any(t is kind for kind in _ID_ITERABLES):
        return list(t.__iter__(raw))
    if t is _types.GeneratorType:
        return list(raw)
    return None


def _value(kind: str, name: str, spec: Field, raw: Any) -> Value:
    where = f"{shown_name(kind)} field `{shown_name(name)}`"
    match spec.type:
        case FieldType.TEXT:
            if not takes_text(raw):
                if not _is_text(raw):
                    raise Refused(f"{type_name(raw)} {shown_repr(raw)}", where, "a text")
                if not str.strip(raw):
                    raise Refused("an empty text", where, "a non-empty text")
                raise Refused(
                    f"{shown_repr(raw)} with a control character",
                    where,
                    "text without control characters",
                )
            text = _chars(
                raw
            )  # the plain text is what is tested against the choices and what is stored
            if spec.choices is not None and text not in spec.choices:
                raise Refused(
                    shown_repr(raw),
                    where,
                    f"one of {joined(sorted_names(spec.choices), limit=LISTED)}",
                )
            return text
        case FieldType.ID:
            if not _is_text(raw) or not ID_PATTERN.fullmatch(raw):
                raise Refused(shown_repr(raw), where, "a record id (32 hex digits)")
            return _chars(raw)
        case FieldType.IDS:
            items = _id_items(raw)
            if items is None:
                raise Refused(shown_repr(raw), where, "a list of record ids")
            bad = [i for i in items if not _is_text(i) or not ID_PATTERN.fullmatch(i)]
            if bad:
                raise Refused(shown_repr(sorted_names(bad)[0]), where, "record ids (32 hex digits)")
            return tuple(sorted({_chars(i) for i in items}))
        case FieldType.INSTANT:
            try:
                return normalise_instant(raw)
            except Refused as err:
                raise Refused(err.found, where, err.required) from None
    raise AssertionError(spec.type)  # pragma: no cover
