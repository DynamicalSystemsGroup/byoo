"""The ledger's entry and chain: the bundle, its byte forms, the content hash and id, the chain check and the heads.

Every event the base records is an :class:`Entry`: its :class:`Bundle` and its payload. The content hash is SHA-256
over the entry's text, the byte form of the bundle's schema version (C-B3.4, C-B3.14):

1. a value is None, a boolean, an integer, a finite float, a string, bytes, a dataclass, a mapping, a set or a
   sequence, nested at most :data:`BOUND` deep, of at most :data:`PARTS` parts, and holding no integer of more
   than :data:`INT_BITS` bits; anything else is refused, and nothing is written by ``repr``;
2. None, booleans, integers, floats and strings stand for themselves, so ``1`` and ``1.0``, ``True`` and ``1``,
   and ``0.0`` and ``-0.0`` give different text;
3. bytes are ``["bytes", hex]``, a dataclass ``["dc", name, [[field, value], ...]]`` in field order, a mapping
   ``["map", pairs]`` and a set ``["set", items]``, each sorted by the text of its items, a sequence
   ``["seq", items]``;
4. the text is JSON with ``,`` and ``:`` as separators, no spaces, every non-ASCII character escaped, and no NaN
   or infinity, encoded as UTF-8; a float's text is Python's shortest round-trip form;
5. the hash is over the text of ``[covered, payload]``, where ``covered`` lists ``[name, value]`` for each field
   :data:`COVERED` names for the schema version, in its order, then each covered extension the bundle declares;
6. the id is ``z-`` and the hash's first 16 hexadecimal digits;
7. the form's version is the bundle's schema version: a change to any rule or list is a new version, and an
   entry of an earlier version is read by that version's rules and list.

These are trade study S5's rules as ``spec/functional/base.py`` merged them, so a version 1 entry has the hash
and id ``spec/`` gives for the same covered values; the names in the text are ``spec/``'s. Version 2 adds the
sequence's five fields and the schema version (item (b)) and moves no version 1 hash.

The base keeps no entry: :func:`check_chain` reads only the entries its caller passes, and :class:`Heads` holds
one hash per chain (C-B3.17, C-P4.6).
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field, fields, is_dataclass, replace
from functools import partial
from types import MappingProxyType
from typing import ClassVar

PROVENANCES = ("actuated", "observed", "reported", "deviation")
"""What an entry's provenance may be (C-B3.2)."""

BOUND = 64
"""How deeply a value may nest: a dataclass, mapping, set or sequence counts one level (``spec/``'s bound)."""

PARTS = 100_000
"""The most parts a covered value or the payload may have, a part held in several places counted at each."""

INT_BITS = 2126
"""The most bits an integer may have: at most 640 digits, which JSON writes under any digit limit of the interpreter."""

SEQUENCE = ("sequence", "batch", "place", "arrived", "source")
"""Version 2's sequence fields: the item's index, its batch's number, its place in the batch, its two instants."""

V1 = ("case", "n", "actor", "roles", "versions", "kind", "provenance", "predecessor")
V2 = (*V1, *SEQUENCE, "schema")

COVERED: Mapping[int, tuple[str, ...]] = MappingProxyType({1: V1, 2: V2})
"""The bundle fields the hash covers, in order, per schema version (item (b)); from version 2 on, ``schema``."""


@dataclass(frozen=True)
class Bundle:
    """The bundle every entry carries (C-B3's table).

    The id and hash come from content (:func:`entry`). ``n`` is the resolution index, the base's time in
    versions 1 and 2; ``predecessor`` is the hash of the entry before in the entry's chain, None for a chain's
    first (C-B3.8); ``schema`` is the byte form's version. The five :data:`SEQUENCE` fields are version 2's and
    stay None under version 1. A subclass may add fields; the hash covers one only if ``covered_extra`` declares
    it, after the version's list (C-B3.4).
    """

    id: str
    case: str | None
    n: int
    actor: object
    roles: frozenset[str] | None
    versions: Mapping[str, str]
    kind: str
    hash: str
    provenance: str
    predecessor: str | None = None
    schema: int = 1
    sequence: int | None = None
    batch: int | None = None
    place: int | None = None
    arrived: int | None = None
    source: int | None = None
    covered_extra: ClassVar[tuple[str, ...]] = ()


@dataclass(frozen=True)
class Entry:
    """An entry: its bundle and its payload."""

    bundle: Bundle
    payload: Mapping[object, object]


def canonical(v: object) -> object:
    """The type-tagged, JSON-ready form of a value (rules 1 to 3).

    Raises
    ------
    TypeError
        For a value of no kind rule 1 names.
    ValueError
        For a value nested past :data:`BOUND` (one that holds itself among them), of more than :data:`PARTS`
        parts, or holding an integer of more than :data:`INT_BITS` bits.
    """
    return _walk(v, BOUND, [PARTS])


def _walk(v: object, depth: int, left: list[int]) -> object:
    left[0] -= 1
    if left[0] < 0:
        raise ValueError(f"a value of more than {PARTS} parts")
    if isinstance(v, int) and not isinstance(v, bool) and v.bit_length() > INT_BITS:
        raise ValueError(f"an integer of more than {INT_BITS} bits")
    if v is None or isinstance(v, str | bool | int | float):
        return v
    if isinstance(v, bytes):
        return ["bytes", v.hex()]
    record = is_dataclass(v) and not isinstance(v, type)
    if not (record or isinstance(v, Mapping | set | frozenset | tuple | list)):
        raise TypeError(f"{type(v).__name__} has no canonical form")
    if depth <= 0:
        raise ValueError(f"a value nested more than {BOUND} deep")
    c = partial(_walk, depth=depth - 1, left=left)
    if record:
        return ["dc", type(v).__name__, [[f.name, c(getattr(v, f.name))] for f in fields(v)]]
    if isinstance(v, Mapping):
        return ["map", sorted(([c(k), c(x)] for k, x in v.items()), key=_dump)]
    if isinstance(v, set | frozenset):
        return ["set", sorted(map(c, v), key=_dump)]
    return ["seq", [c(x) for x in v]]


def _dump(v: object) -> str:
    return json.dumps(v, separators=(",", ":"), allow_nan=False)


def text(z: Entry) -> str:
    """The text an entry's hash is over, by its schema version's rules and list (rules 4 and 5).

    A reader with ``json`` and ``hashlib`` alone recomputes the hash and id from it.

    Raises
    ------
    KeyError
        If the bundle's schema names no version.
    TypeError, ValueError
        If its content has no text.
    """
    names = (*COVERED[z.bundle.schema], *z.bundle.covered_extra)
    covered = [["seq", [n, canonical(getattr(z.bundle, n))]] for n in names]
    return _dump(["seq", [["seq", covered], canonical(z.payload)]])


def entry(
    *,
    kind: str,
    case: str | None,
    n: int,
    provenance: str,
    payload: Mapping[object, object],
    actor: object = None,
    roles: frozenset[str] | None = None,
    versions: Mapping[str, str] | None = None,
    predecessor: str | None = None,
    schema: int = 1,
    bundle: type[Bundle] = Bundle,
    **more: object,
) -> Entry:
    """Build an entry from the covered values and payload (C-B3's table, item (b)): its bundle, of type ``bundle``,
    with the hash and id from content, and a copy of the payload. ``more`` holds version 2's :data:`SEQUENCE`
    fields and a bundle subclass's own fields.

    Raises
    ------
    ValueError
        For a provenance not in :data:`PROVENANCES`, a schema not in :data:`COVERED`, a sequence field under
        version 1, a value nested past :data:`BOUND`, of more than :data:`PARTS` parts, or holding an integer of
        more than :data:`INT_BITS` bits, or a float that is not finite.
    TypeError
        For a value with no canonical form, or a field the bundle's type lacks.
    """
    if provenance not in PROVENANCES:
        raise ValueError(f"provenance {provenance!r} is not one of {PROVENANCES}")
    if schema not in COVERED:
        raise ValueError(f"schema {schema!r} is not a known version {tuple(COVERED)}")
    if schema == 1 and any(more.get(f) is not None for f in SEQUENCE):
        raise ValueError("version 1 covers no sequence field")
    values = dict(versions or {})
    b = bundle("", case, n, actor, roles, values, kind, "", provenance, predecessor, schema, **more)
    h = hashlib.sha256(text(z := Entry(b, dict(payload))).encode()).hexdigest()
    return replace(z, bundle=replace(b, id=f"z-{h[:16]}", hash=h))


def intact(z: Entry) -> bool:
    """Whether an entry's bundle and payload still give its hash and id; one with no text, or of no known
    schema version, is not intact."""
    try:
        h = hashlib.sha256(text(z).encode()).hexdigest()
    except (KeyError, TypeError, ValueError):
        return False
    return z.bundle.hash == h and z.bundle.id == f"z-{h[:16]}"


@dataclass(frozen=True)
class Chain:
    """What :func:`check_chain` says: whether the chain holds, the position of the first failure (None if none),
    and whether the last entry is the one the anchor names (None with no anchor). It holds no content."""

    ok: bool
    position: int | None = None
    anchored: bool | None = None


def check_chain(entries: Sequence[Entry], anchor: str | None = None) -> Chain:
    """Check one chain's entries, in the order written, and nothing else: each is intact and links to the one
    before, the first to none (C-B3.9). The chain is a case's or the chain of no case, which may hold entries of
    cases the rig does not hold, so cases are not compared.

    With an ``anchor``, a hash the custodian holds, the last entry must also be the one it names, which no check
    of the entries alone can say of a remade or dropped last entry: where the links hold and it is not, the check
    fails at the last position (0 for no entries) with ``anchored`` False. The anchor is never kept.
    """
    position = None
    for i, z in enumerate(entries):
        before = entries[i - 1].bundle.hash if i else None
        if not intact(z) or z.bundle.predecessor != before:
            position = i
            break
    anchored = None if anchor is None else bool(entries) and entries[-1].bundle.hash == anchor
    if position is None and anchored is False:
        position = max(len(entries) - 1, 0)
    return Chain(position is None, position, anchored)


@dataclass(frozen=True)
class Heads:
    """The chains' heads, one plain value: the hash of each chain's last entry, keyed by its case, None for the
    chain of no case. A chain with no head has no entry yet; the value holds no entry."""

    last: Mapping[str | None, str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        object.__setattr__(self, "last", MappingProxyType(dict(self.last)))

    def __reduce__(self) -> tuple[type[Heads], tuple[dict[str | None, str]]]:
        return Heads, (dict(self.last),)

    def of(self, chain: str | None) -> str | None:
        """The predecessor's hash for the chain's next entry: its head, or None for a chain with none."""
        return self.last.get(chain)

    def moved(self, chain: str | None, z: Entry) -> Heads:
        """The heads with the chain's head moved to ``z``.

        Raises
        ------
        ValueError
            If ``z`` does not link from the chain's head.
        """
        if z.bundle.predecessor != self.of(chain):
            raise ValueError("the entry does not link from its chain's head")
        return Heads({**self.last, chain: z.bundle.hash})
