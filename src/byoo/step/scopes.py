"""Scope values on records (DC-7): the declaration, the check of a
written record, and the read restricted to a scope.

A pairing may declare scope dimensions (`DomainDeclaration.dimensions`: a dimension and the members it lists,
none listed meaning any one printable line) and, for each record type, the dimensions it uses (`TypeDecl.scopes`). A record of
a type that uses dimensions holds one value for each, in its one reserved key `SCOPES` (`scopes`): a dict of
dimension to value, each value one printable line of at most 1000 characters (a member, where the dimension lists any), or, for a
record shared between members (DC-8), a non-empty list of distinct such texts. A record of a type that uses
none holds no such key, and a pairing declaring no dimension has no such key on any record: there is one
implicit scope and nothing here is asked.

The state's records are plain data (a dict per record, held by the port as it holds every field), so the values
are an ordinary field: they travel with the record through the trial copy and the landed state, change the
state's version like any content, and are written nowhere else (X_P and the trajectory in the records store are
unchanged by them).

`ScopeDeclaration.refuse` is the step's check of a record it would write: it is exact about what it reads (only
a `dict`, only a `str` of its own kind: no method of a value is called) and says what it found as a refusal
(`DECLARATION_UNMET`, cause `scope-value`) naming the record and the field. `in_scope` is the read: a record
is in a scope when, for each dimension asked, its value is the member asked or its list holds it (the scope is
given as a `dict`, `OrderedDict`, `defaultdict` or `MappingProxyType`, one text for each dimension, or none for
every record: `scope_pairs`); a record that holds none, or malformed ones, is in no restricted scope and never
breaks a read: a value that is neither a text nor a list, an empty list, a list with a repeat, or a text or list
entry that is not one printable line of at most 1000 characters. Whether an entry is a member of the dimension is
judged only when a record is written, so a stored record holding an entry that was once a member stays readable
and in scope. Judging a rule per scope is not here.
"""

from __future__ import annotations

import collections
from collections.abc import Collection, Mapping
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import TYPE_CHECKING, Any

from byoo.process import Refusal, RefusalKind
from byoo.process.refusal import NAME_SHOWN
from byoo.records.kinds import LISTED
from byoo.shown import shown_name, shown_names, shown_repr
from byoo.step.canonical import kind_name

if TYPE_CHECKING:
    from byoo.assembly.domain import DomainDeclaration

SCOPES = "scopes"
"""The key of a record that holds its scope values (a dict of dimension to value)."""
CAUSE = "scope-value"
"""The `cause` of the refusal of a written record whose scope values are not one per declared dimension."""

LINE_LENGTH = 1000
"""The most characters of a scope value, a dimension, a member: one printable line (the length the base shows a name to)."""

_UNHELD = f"not one printable line of at most {LINE_LENGTH} characters"
_REQUIRED = (
    "a dict under the field `scopes` holding, for each scope dimension the record's type uses, one value that is "
    f"one printable line of at most {LINE_LENGTH} characters (one of the dimension's members, where it lists "
    "any) or, for a record shared between members, a non-empty list of distinct such values, and no such field "
    "for a type that uses none"
)
_PLAIN = (dict, collections.OrderedDict, collections.defaultdict)


def _text(value: Any) -> bool:
    """One printable line: an exact text of 1 to `LINE_LENGTH` characters, not blank, with no control character,
    line break, tab or lone surrogate."""
    return (
        type(value) is str
        and 0 < str.__len__(value) <= LINE_LENGTH
        and bool(str.strip(value))
        and str.isprintable(value)
    )


def _shown(value: Any) -> str:
    """What a refusal shows of a value: a text as one line (what is not printable written as an escape), whole up
    to `NAME_SHOWN` characters, else its first ones and its length; any other value by the name of its kind."""
    if type(value) is not str:
        return _kind(value).strip("`")
    n = str.__len__(value)
    head = str.__getitem__(value, slice(0, NAME_SHOWN))
    shown = "".join(c if str.isprintable(c) else ascii(c)[1:-1] for c in head)
    return shown if n <= NAME_SHOWN else f"{shown}... ({n} characters)"


def _kind(value: Any) -> str:
    return f"`{kind_name(type(value))}`"


@dataclass(frozen=True)
class ScopeDeclaration:
    """The declared dimensions (name to the members it lists, none listed for any text) and, for each record
    type, the dimensions it uses. Built from a domain declaration by `of`; malformed (a name that is not a
    text the records hold, a repeated member or dimension, a type using an undeclared dimension) is a
    `ValueError` when it is made."""

    dimensions: Mapping[str, tuple[str, ...]] = field(default_factory=dict)
    uses: Mapping[str, tuple[str, ...]] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not isinstance(self.dimensions, Mapping) or not isinstance(self.uses, Mapping):
            raise ValueError(  # noqa: TRY004 (one error for every malformed declaration)
                "a scope declaration is two mappings: dimensions and the types' uses"
            )
        dims: dict[str, tuple[str, ...]] = {}
        for name, members in self.dimensions.items():
            if not _text(name):
                raise ValueError(
                    f"a scope dimension that is not a text the records hold: {shown_repr(name)}"
                )
            if isinstance(members, str) or not isinstance(members, Collection):
                raise ValueError(  # noqa: TRY004
                    f"the members of dimension {shown_repr(name)} are not a collection of texts"
                )
            kept = tuple(members)
            if not all(_text(m) for m in kept) or len(set(kept)) != len(kept):
                raise ValueError(
                    f"the members of dimension {shown_repr(name)} are not distinct texts"
                )
            dims[name] = kept
        used: dict[str, tuple[str, ...]] = {}
        for record_type, names in self.uses.items():
            if not _text(record_type):
                raise ValueError(
                    f"a record type that is not a text the records hold: {shown_repr(record_type)}"
                )
            if isinstance(names, str) or not isinstance(names, Collection):
                raise ValueError(  # noqa: TRY004
                    f"the dimensions of type {shown_repr(record_type)} are not a collection"
                )
            kept = tuple(names)
            if len(set(kept)) != len(kept) or any(n not in dims for n in kept):
                raise ValueError(
                    f"type {shown_repr(record_type)} uses a dimension twice, or one that is not declared"
                )
            used[record_type] = kept
        object.__setattr__(self, "dimensions", dims)
        object.__setattr__(self, "uses", used)

    @classmethod
    def of(cls, domain: DomainDeclaration) -> ScopeDeclaration:
        """What a domain declaration declares: its dimensions and, for each type that uses any, which."""
        return cls(
            dict(domain.dimensions),
            {t.key: tuple(t.scopes) for t in domain.types if t.scopes},
        )

    # ---- the step's check of what a trial copy changed

    def refuse(
        self,
        names: Collection[Any],
        records: Mapping[Any, Any],
        record_names: Mapping[str, str] | None = None,
    ) -> Refusal | None:
        """The refusal of the first (in order of name) of the records `names` of `records` whose values are not
        the ones its type asks for, else None. Records that are not held (removed) are not read. A record's type
        is read through `record_names` (the record-type part of the pairing's name map, PC-35: a process side's
        name to the domain's): the type the declaration asks about is the image of the name the record holds, a
        name with no entry being its own image."""
        if not self.dimensions:
            return None
        for name in sorted(names):
            if name not in records:
                continue
            problems = self._problems(records[name], record_names)
            if problems:
                return self._refusal(name, records[name], problems)
        return None

    def _problems(self, record: Any, record_names: Mapping[str, str] | None = None) -> list[str]:
        if not isinstance(record, dict):
            return ["a record that is not a dict, so it holds no `scopes` field"]
        kind = dict.get(record, "type")
        image = record_names.get(kind, kind) if record_names and type(kind) is str else kind
        expected = self.uses.get(image, ()) if type(image) is str else ()
        if not dict.__contains__(record, SCOPES):
            ours = shown_names(expected, ", ", LISTED)
            return [f"no `scopes` field; a value is needed for {ours}"] if expected else []
        held = dict.get(record, SCOPES)
        if not expected:
            return ["a `scopes` field on a record of a type that uses no scope dimension"]
        if type(held) is not dict:
            return [f"the field `scopes` is {_kind(held)}, not a dict of dimension to value"]
        out: list[str] = []
        pairs = list(dict.items(held))
        keys = [k for k, _ in pairs if type(k) is str]
        for k, _ in pairs:
            if type(k) is not str:
                out.append(f"a key of the field `scopes` that is {_kind(k)}, not a text")
        for d in sorted(set(keys) - set(expected)):
            out.append(
                f"`scopes` holds a value for `{_shown(d)}`, a dimension the type does not use"
            )
        for d in sorted(set(expected) - set(keys)):
            out.append(f"`scopes` holds no value for `{d}`")
        for key, value in sorted(
            ((k, v) for k, v in pairs if type(k) is str and k in expected), key=lambda p: p[0]
        ):
            problem = self._value_problem(key, value)
            if problem:
                out.append(problem)
        return out

    def _value_problem(
        self, dimension: str, value: Any, holds: str = "`scopes` holds, for", shared: bool = True
    ) -> str | None:
        if shared and type(value) is list:
            return self._list_problem(dimension, value, holds)
        if type(value) is not str:
            of = "a text or a list of texts" if shared else "a text"
            return f"{holds} `{dimension}`, {_kind(value)}, not {of}"
        if not _text(value):
            return f"{holds} `{dimension}`, {_UNHELD}"
        members = self.dimensions[dimension]
        if members and value not in members:
            return f"{holds} `{dimension}`, `{_shown(value)}`, not one of its members"
        return None

    def _list_problem(self, dimension: str, value: list[Any], holds: str) -> str | None:
        """Why a list is not a shared value: it is empty, or an entry is no text, not one printable line, not a
        member, or repeats an earlier one. The first problem only, so that a refusal is the same size whatever the
        list's length; no method of an entry is called."""
        if not value:
            return f"{holds} `{dimension}`, an empty list, not a text or a non-empty list of distinct texts"
        members = self.dimensions[dimension]
        first: dict[str, int] = {}
        for at, entry in enumerate(value, 1):
            of = f"{holds} `{dimension}`, a list whose entry {at}"
            if type(entry) is not str:
                return f"{of} is {_kind(entry)}, not a text"
            if not _text(entry):
                return f"{of} is {_UNHELD}"
            if members and entry not in members:
                return f"{of}, `{shown_name(entry)}`, is not one of its members"
            if entry in first:
                return (
                    f"{holds} `{dimension}`, a list that holds `{shown_name(entry)}` twice "
                    f"(entry {at} repeats entry {first[entry]})"
                )
            first[entry] = at
        return None

    def _refusal(self, name: Any, record: Any, problems: list[str]) -> Refusal:
        shown = _shown(name)
        kind = dict.get(record, "type") if isinstance(record, dict) else None
        of_type = f" of type `{_shown(kind)}`" if type(kind) is str else ""
        more = f" and {len(problems) - LISTED} more" if len(problems) > LISTED else ""
        return Refusal(
            RefusalKind.DECLARATION_UNMET,
            found=f"record `{shown}`{of_type}: " + "; ".join(problems[:LISTED]) + more,
            where=f"record `{shown}`, field `{SCOPES}`",
            required=_REQUIRED,
            cause=CAUSE,
            detail=name if type(name) is str else None,
        )

    # ---- a read restricted to a scope

    def restriction(self, scope: Any) -> dict[str, str]:
        """`scope` (dimension to value) as a read may be restricted by it: every dimension declared, every value
        one printable line (a member, where the dimension lists any); else a `ValueError` saying which."""
        out: dict[str, str] = {}
        for dimension, value in scope_pairs(scope).items():
            if type(dimension) is not str or dimension not in self.dimensions:
                raise ValueError(
                    f"scope dimension {_shown(dimension)} is not one the pairing declares"
                )
            problem = self._value_problem(dimension, value, "the scope value for", shared=False)
            if problem:
                raise ValueError(problem)
            out[dimension] = value
        return out


def scope_pairs(scope: Any) -> dict[Any, Any]:
    """A scope to read (dimension to value) as a plain dict, whichever mapping it was given in: a `dict`,
    `OrderedDict`, `defaultdict` or `MappingProxyType`, read through the dict's own operations; none is no
    restriction. Any other kind of mapping is a `ValueError` (no method of it is called)."""
    if scope is None:
        return {}
    kind = type(scope)
    try:
        if kind in _PLAIN:
            return dict(dict.items(scope))
        if kind is MappingProxyType:
            return dict(scope)
    except Exception:  # noqa: BLE001 (a mapping that cannot be read)
        raise ValueError("a scope to read is a mapping that could not be read") from None
    raise ValueError(
        f"a scope to read is a dict of dimension to value (or a mapping read as one), not {_kind(scope)}"
    )


def _holds(got: Any, member: str) -> bool:
    """Whether a record's value for a dimension is `member` (a text) or holds it (a list). A value of any other
    kind is in no scope, and so is a text that is not one printable line (`_text`, the check of a write) and a
    list that is no shared value: empty, or with an entry that is no such text, or a repeat of an earlier one."""
    if type(got) is str:
        return _text(got) and str.__eq__(got, member)
    if type(got) is not list or not got:
        return False
    found = False
    seen: set[str] = set()
    for entry in got:
        if not _text(entry) or entry in seen:
            return False
        seen.add(entry)
        found = found or str.__eq__(entry, member)
    return found


def in_scope(record: Any, scope: Mapping[str, str]) -> bool:
    """Whether `record` is in `scope`: for each of its dimensions the record's value is the member asked, or a
    list that holds it (a record shared between members). A record with no values, or with malformed ones, is in
    no restricted scope; no method of a value is called and nothing is raised."""
    try:
        if not scope:
            return True  # no restriction: every record, the one implicit scope
        if not isinstance(record, dict):
            return False
        held = dict.get(record, SCOPES)
        if type(held) is not dict:
            return False
        for dimension, value in scope.items():
            if type(value) is not str or not _holds(dict.get(held, dimension), value):
                return False
        return True
    except Exception:  # noqa: BLE001 (a record that cannot be read is in no scope)
        return False


__all__ = ["CAUSE", "SCOPES", "ScopeDeclaration", "in_scope", "scope_pairs"]
