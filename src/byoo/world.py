"""The world model's declaration and its assembly check (WP42, D-3; C-P1).

A game declares one :class:`World`: its name and comparable version, its kinds of fact (each with one authority,
what byoo does with it, a write's refused-confirm status, a derived kind's inputs, a starting value and a shape), the
event kinds its facts undergo, and its three updates, each possibly empty, with their declared reads and writes
(C-P1.9; default 13: held as declared, checked by name, run by WP45). :func:`refusals` reads it against the names the
other parts declare; :func:`with_names` adds its kinds and event kinds to them. Neither runs anything of the
author's: values are read by ``type``, and no refusal shows one (LR-6). The base holds no form of uncertainty about a
fact (C-P1.12).
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, fields, is_dataclass, replace

from byoo.declared import DeclaredNames, Refusal
from byoo.values import comparable, finite, is_name

__all__ = ["DOES", "STATUSES", "EventKind", "Kind", "Update", "World", "refusals", "with_names"]

DOES = ("read", "write", "observation")
"""What byoo does with a kind of fact (C-P1.3)."""
STATUSES = ("deferred", "staged", "compensated")
"""What a refused confirm of a write leaves (C-P1.3)."""
PART = "world model"
TRIGGERS = frozenset({"trigger", "stage", "action", "variable"})
"""Fields that would carry a trigger, which is C-K6's (C-P1.5)."""
TRIGGERED = "a declaration of the world model carries no trigger (C-K6's)"
OTHERS = (
    *(("roles", "role"), ("stages", "stage"), ("aicc", "AICC step"), ("actions", "action")),
    *(("conditions", "condition"), ("process_event_kinds", "process event kind")),
    *(("places", "deviation place"), ("metrics", "metric"), ("metric_rules", "metric rule")),
    ("couplings", "coupling"),
)
"""The other parts' names the world model may not name (C-P1.4), with the word each refusal says."""
SCALARS = (type(None), bool, int, float, str)
"""The exact types a starting value's leaves may have: a start is one of them or a tuple of them (default 10)."""


@dataclass(frozen=True)
class Kind:
    """A kind of fact (C-P1.2, C-P1.3, C-P1.8): its `name`; its `authority`, a tuple of exactly one system of record;
    what byoo `does` with it (:data:`DOES`); for a write, what a `refused` confirm leaves (:data:`STATUSES`); for a
    derived kind, the kinds it is `derived_from` (observed, never written); a `start` value, where one is declared
    (exact scalars or tuples of them, each number finite); and its `shape`, a test of a value that the state check
    applies (C-P1.13)."""

    name: str
    authority: tuple[str, ...]
    does: str
    refused: str | None = None
    derived_from: tuple[str, ...] | None = None
    start: object = None
    shape: Callable[[object], bool] | None = None


@dataclass(frozen=True)
class EventKind:
    """An event kind the facts undergo (C-P1.5): a `name` unique in the world model, and its `payload`, the kinds of
    fact it carries, in the world model's own terms. It carries no trigger (C-K6's)."""

    name: str
    payload: tuple[str, ...] = ()


@dataclass(frozen=True)
class Update:
    """One of the world model's updates (C-P1.9), under a `name` of its own: the kinds of fact it `reads` and
    `writes`, and the call that `apply` it, ``None`` for the empty update."""

    name: str
    reads: tuple[str, ...] = ()
    writes: tuple[str, ...] = ()
    apply: Callable[..., object] | None = None


@dataclass(frozen=True)
class World:
    """The world model (C-P1): its `name` and comparable `version` (C-P1.6), its `kinds` of fact, its `event_kinds`,
    and its three updates (C-P1.9): a move's updates (`moves`), the `forecast` and the `observation`."""

    name: str
    version: object = None
    kinds: tuple[Kind, ...] = ()
    event_kinds: tuple[EventKind, ...] = ()
    moves: tuple[Update, ...] = ()
    forecast: Update | None = None
    observation: Update | None = None


def _entries(values: object, place: str, form: type, what: str, out: list[Refusal]) -> list:
    """Each entry of `form` at `place`, exactly a tuple, with its place; each other value refused."""
    if type(values) is not tuple:
        out.append(Refusal(f"the {place} are a tuple", PART, (place,)))
        return []
    found = []
    for k, value in enumerate(values):  # type: ignore[arg-type]
        kind, where = type(value), f"{place}[{k}]"
        if kind is form:
            found.append((where, value))
        elif is_dataclass(kind) and TRIGGERS & {f.name for f in fields(kind)}:
            out.append(Refusal(TRIGGERED, PART, (where,)))
        else:
            out.append(Refusal(f"an entry is {what}", PART, (where,)))
    return found


def _named(found: list, seen: set[str], names: DeclaredNames, out: list[Refusal]) -> list:
    """Each entry with the label its refusals give it and its place: named once in the world model, and for no other
    part."""
    labelled = []
    for where, entry in found:
        if not is_name(label := entry.name):
            out.append(Refusal("a declared name is exact text", PART, (f"{where}.name",)))
            labelled.append((where, where, entry))
            continue
        if label in seen:
            out.append(Refusal("a declared name is declared once", PART, (label,)))
        seen.add(label)
        for field, word in OTHERS:
            if label in getattr(names, field):
                out.append(Refusal(f"the world model names no {word}", PART, (label,)))
        labelled.append((label, where, entry))
    return labelled


def _among(label: str, values: object, kinds: set[str], place: str) -> list[tuple[str, ...]]:
    """The names of `values` outside `kinds`, each beside `label`, or by its place where it is no name."""
    if type(values) is not tuple:
        return [(label,)]
    return [
        (label, v) if is_name(v) else (f"{place}[{k}]",)
        for k, v in enumerate(values)  # type: ignore[arg-type]
        if not (is_name(v) and v in kinds)
    ]


def _is(value: object, among: tuple[str, ...]) -> bool:
    """Whether `value` is exact text among `among`, compared by ``str`` alone."""
    return type(value) is str and value in among


def _leaves(value: object) -> list:
    """The values in `value` that are not exact tuples, the tuples opened without recursion."""
    todo, leaves = [value], []
    while todo:
        if type(v := todo.pop()) is tuple:
            todo.extend(v)
        else:
            leaves.append(v)
    return leaves


def _kind(label: str, where: str, k: Kind, kinds: set[str], out: list[Refusal]) -> None:
    a = k.authority
    if type(a) is not tuple or len(a) != 1 or not is_name(a[0]):
        out.append(Refusal("a kind names exactly one authority", PART, (label,)))
    if not _is(k.does, DOES):
        out.append(Refusal("a kind does read, write or observation", PART, (label,)))
    if _is(k.does, ("write",)) and not _is(k.refused, STATUSES):
        status = "a write declares a refused-confirm status of deferred, staged or compensated"
        out.append(Refusal(status, PART, (label,)))
    elif not _is(k.does, ("write",)) and k.refused is not None:
        out.append(Refusal("only a write declares a refused-confirm status", PART, (label,)))
    if k.derived_from is not None:
        if type(k.derived_from) is not tuple or not k.derived_from:
            out.append(Refusal("a derived kind names its inputs", PART, (label,)))
        else:
            for named in _among(label, k.derived_from, kinds, f"{where}.derived_from"):
                out.append(Refusal("a derived kind derives from declared kinds", PART, named))
        if not _is(k.does, ("observation",)):
            out.append(Refusal("a derived kind is observed, never written", PART, (label,)))
    leaves = _leaves(k.start)
    if any(type(v) in (int, float) and not finite(v) for v in leaves):
        out.append(Refusal("a starting value is finite", PART, (label,)))
    if any(type(v) not in SCALARS for v in leaves):
        out.append(Refusal("a starting value is frozen", PART, (label,)))
    if k.shape is not None and not callable(k.shape):
        out.append(Refusal("a shape is a test of a value", PART, (label,)))


def _update(label: str, where: str, u: Update, kinds: set[str], derived: tuple, out: list) -> None:
    for side, values in (("reads", u.reads), ("writes", u.writes)):
        for named in _among(label, values, kinds, f"{where}.{side}"):
            out.append(Refusal("an update reads and writes declared kinds", PART, named))
    writes = u.writes if type(u.writes) is tuple else ()
    for kind in [w for w in writes if _is(w, derived)]:
        out.append(Refusal("a derived kind is never written", PART, (label, kind)))
    if u.apply is not None and not callable(u.apply):
        out.append(Refusal("an update applies by a call", PART, (label,)))


def refusals(world: object, names: DeclaredNames) -> tuple[Refusal, ...]:
    """Every refusal of a game's `world`, read against the `names` the game's parts declare, in the order read; none
    for no world model. Never raises on a fault of the world model's."""
    if world is None:
        return ()
    if type(world) in (tuple, list):
        return (Refusal("a game holds exactly one world model", "game", ("world",)),)
    if type(world) is not World:
        return (Refusal("a world model is declared as a World", "game", ("world",)),)
    out: list[Refusal] = []
    if not is_name(world.name):
        out.append(Refusal("a declared name is exact text", PART, ("name",)))
    if not comparable(world.version):
        out.append(Refusal("the world model carries a comparable version", PART, ("version",)))
    seen: set[str] = set()
    found = _named(_entries(world.kinds, "kinds", Kind, "a kind of fact", out), seen, names, out)
    kinds = {k.name for _, _, k in found if is_name(k.name)}
    derived = tuple(k.name for _, _, k in found if is_name(k.name) and k.derived_from is not None)
    events = _entries(world.event_kinds, "event_kinds", EventKind, "an event kind", out)
    events = _named(events, seen, names, out)
    for label, where, kind in found:
        _kind(label, where, kind, kinds, out)
    for label, where, event in events:
        for named in _among(label, event.payload, kinds, f"{where}.payload"):
            out.append(Refusal("a payload names declared kinds", PART, named))
    updates = _entries(world.moves, "moves", Update, "an update", out)
    for place in ("forecast", "observation"):
        if type(one := getattr(world, place)) is Update:
            updates.append((place, one))
        elif one is not None:
            out.append(Refusal("an update is declared as an Update", PART, (place,)))
    for label, where, update in _named(updates, seen, names, out):  # only a move writes (C-P1.8)
        _update(label, where, update, kinds, derived if where.startswith("moves") else (), out)
    return tuple(out)


def with_names(world: object, names: DeclaredNames) -> DeclaredNames:
    """`names` with the kinds and event kinds `world` declares; unchanged for no world model or a malformed one."""
    if type(world) is not World:
        return names
    declared = {}
    pairs = (("kinds", world.kinds, Kind), ("world_event_kinds", world.event_kinds, EventKind))
    for field, values, form in pairs:
        entries = values if type(values) is tuple else ()
        declared[field] = frozenset(e.name for e in entries if type(e) is form and is_name(e.name))
    return replace(names, **declared)
