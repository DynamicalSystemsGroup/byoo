"""The matrix of the declaration-entry-kinds test: where a pairing holds a collection of declarations, the entry
that is no declaration, and the entry points of assembly that read it.

The module is imported by the test and by the child process that runs a group of cases (`python -c`, killed on a
time limit), so that a case that hangs or grows is a failure of the test and never a hang of the run. It builds on
the pairing and the helpers of `declared_kinds_support`.
"""

from __future__ import annotations

import dataclasses
import importlib
import json
import pkgutil
import sys
import typing
from collections.abc import Collection
from dataclasses import dataclass
from typing import Any

import declared_kinds_support as dks
import support.hostile

from byoo.assembly import Pairing, assemble, check
from byoo.assembly.attributes import check_attributes
from byoo.assembly.domain import (
    Completeness,
    Constraint,
    DomainDeclaration,
    EdgeDecl,
    FieldDecl,
    TypeDecl,
    check_domain,
)
from byoo.assembly.names import check_names
from byoo.assembly.pair import Ask, GuardDecl, NameMap, PairDeclaration, check_pair, facts_of
from byoo.assembly.reason import AssemblyError
from byoo.assembly.tiers import TierDecl, TierDeclaration, check_tiers
from byoo.coupling import Coupling, Rung, verify_couplings
from byoo.process import (
    Action,
    AdmissibilityEntry,
    Attachment,
    Attribute,
    Citation,
    Exemption,
    PermissionRule,
    ProcessOntology,
    Role,
    StatusChange,
    StatusScheme,
    Transition,
    check_process,
)
from byoo.process import assemble as process_assemble
from byoo.tiers import WaiverRule

CALLS = dks.CALLS


@dataclass(frozen=True)
class Row:
    """A collection of declarations of `full()`: `path` is the place, `cls` the declaration the entries are, `owner`
    and `field` the dataclass and the field that hold it (found again by introspection), `decl` the words the
    reason names the holder by, `what` the collection's name in the reason, `phrase` the kind of the entry as the
    reason says it, `points` the entry points that read it."""

    path: str
    cls: type
    owner: type
    field: str
    decl: str
    what: str
    phrase: str
    group: str
    points: tuple[str, ...]
    str_ok: bool = False  # a text is an entry too (a waiver rule given as its tier's name alone)


_PROCESS = (
    "check",
    "check_process",
    "check_names",
    "check_attributes",
    "check_tiers",
    "assemble",
    "process_assemble",
)
_TIERS = ("check", "check_tiers", "check_tiers_process", "check_attributes", "assemble")
_DOMAIN = ("check", "check_domain", "assemble")
_PAIR = ("check", "check_pair", "assemble")
_COUPLING = (*_PAIR, "verify_couplings")


def _r(path, cls, owner, field, decl, what, phrase, points, str_ok=False):
    return Row(path, cls, owner, field, decl, what, phrase, path.split(".")[0], points, str_ok)


ROWS: tuple[Row, ...] = (
    _r(
        "process.roles",
        Role,
        ProcessOntology,
        "roles",
        "process ontology",
        "roles",
        "a role",
        _PROCESS,
    ),
    _r(
        "process.transitions",
        Transition,
        ProcessOntology,
        "transitions",
        "process ontology",
        "transitions",
        "a transition",
        _PROCESS,
    ),
    _r(
        "process.status_schemes",
        StatusScheme,
        ProcessOntology,
        "status_schemes",
        "process ontology",
        "status schemes",
        "a status scheme",
        _PROCESS,
    ),
    _r(
        "process.status_changes",
        StatusChange,
        ProcessOntology,
        "status_changes",
        "process ontology",
        "status changes",
        "a status change",
        _PROCESS,
    ),
    _r(
        "process.actions",
        Action,
        ProcessOntology,
        "actions",
        "process ontology",
        "actions",
        "an action",
        _PROCESS,
    ),
    _r(
        "process.admissibility",
        AdmissibilityEntry,
        ProcessOntology,
        "admissibility",
        "process ontology",
        "admissibility",
        "an admissibility entry",
        _PROCESS,
    ),
    _r(
        "process.exemptions",
        Exemption,
        ProcessOntology,
        "exemptions",
        "process ontology",
        "exemptions",
        "an exemption",
        _PROCESS,
    ),
    _r(
        "process.permissions",
        PermissionRule,
        ProcessOntology,
        "permissions",
        "process ontology",
        "permissions",
        "a permission rule",
        _PROCESS,
    ),
    _r(
        "process.attributes",
        Attribute,
        ProcessOntology,
        "attributes",
        "process ontology",
        "attributes",
        "an attribute",
        _PROCESS,
    ),
    _r(
        "process.actions[0].attachments",
        Attachment,
        Action,
        "attachments",
        "action a1",
        "attachments",
        "an attachment",
        _PROCESS,
    ),
    _r(
        "process.attributes[0].cites",
        Citation,
        Attribute,
        "cites",
        "attribute who-acts",
        "citations",
        "a citation",
        _PROCESS,
    ),
    _r(
        "tiers.tiers",
        TierDecl,
        TierDeclaration,
        "tiers",
        "tier set",
        "tiers",
        "a tier",
        _TIERS,
    ),
    _r(
        "tiers.waiver_rules",
        WaiverRule,
        TierDeclaration,
        "waiver_rules",
        "tier set",
        "waiver rules",
        "a waiver rule",
        _TIERS,
        True,
    ),
    _r(
        "domain.types",
        TypeDecl,
        DomainDeclaration,
        "types",
        "domain ontology",
        "types",
        "a type",
        _DOMAIN,
    ),
    _r(
        "domain.types[0].fields",
        FieldDecl,
        TypeDecl,
        "fields",
        "type T1",
        "fields",
        "a field",
        _DOMAIN,
    ),
    _r(
        "domain.edges",
        EdgeDecl,
        DomainDeclaration,
        "edges",
        "domain ontology",
        "edges",
        "an edge type",
        _DOMAIN,
    ),
    _r(
        "domain.constraints",
        Constraint,
        DomainDeclaration,
        "constraints",
        "domain ontology",
        "constraints",
        "a constraint",
        _DOMAIN,
    ),
    _r(
        "domain.completeness",
        Completeness,
        DomainDeclaration,
        "completeness",
        "domain ontology",
        "completeness",
        "a completeness",
        _DOMAIN,
    ),
    _r(
        "pair.guards",
        GuardDecl,
        PairDeclaration,
        "guards",
        "pair",
        "guards",
        "a guard",
        _PAIR,
    ),
    _r("pair.guards[0].asks", Ask, GuardDecl, "asks", "guard g1", "asks", "an ask", _PAIR),
    _r(
        "pair.couplings",
        Coupling,
        PairDeclaration,
        "couplings",
        "couplings",
        "couplings",
        "a coupling",
        _COUPLING,
    ),
    _r(
        "pair.couplings[1].ladder",
        Rung,
        Coupling,
        "ladder",
        "coupling k2",
        "ladder",
        "a rung",
        _COUPLING,
    ),
)


@dataclass(frozen=True)
class Single:
    """A place of `full()` that holds ONE declaration (the pairing's own parts): `cls` is its kind."""

    path: str
    cls: type
    decl: str
    what: str
    phrase: str
    group: str
    points: tuple[str, ...]
    absent: tuple[
        str, ...
    ] = ()  # entry points that take none for a part not given: no reason is asked of none


SINGLES: tuple[Single, ...] = (
    Single(
        "process",
        ProcessOntology,
        "process ontology",
        "process ontology",
        "a process ontology",
        "process",
        _PROCESS,
        ("check_tiers",),
    ),
    Single(
        "tiers",
        TierDeclaration,
        "tier set",
        "tier set",
        "a tier declaration",
        "tiers",
        _TIERS,
        ("check_attributes",),
    ),
    Single(
        "domain",
        DomainDeclaration,
        "domain ontology",
        "domain ontology",
        "a domain declaration",
        "domain",
        _DOMAIN,
    ),
    Single("pair", PairDeclaration, "pair", "pair", "a pair declaration", "pair", _PAIR),
    Single("pair.names", NameMap, "pair", "name map", "a name map", "pair", _PAIR),
)


# the kinds of value that are no declaration: a name, a number, none, a collection, a class, an instance
NOT_COLLECTIONS = {  # "a str", "bytes", "a dict" and "a set" are ids the catalogue leaves to each file
    "none": support.hostile.IMPOSTORS["none"]("ab"),
    "an int": support.hostile.IMPOSTORS["an int"]("ab"),
    "a str": "ab",
    "bytes": b"ab",
    "a dict": {"a": 1},
    "a set": {"a"},
    "a float": support.hostile.IMPOSTORS["a float"]("ab"),
}


def _other(cls: type):
    """An instance of a declaration class that is not `cls`."""
    return Rung("s0", None) if cls is not Rung else Exemption("a1", "s2", "kept")


LOCAL = {  # the ids the catalogue (`support.hostile`) leaves to each file: their values here
    "bytes": lambda r: b"x",
    "a str": lambda r: "R1",
    "a dict": lambda r: {"name": "R1"},
    "a list": lambda r: ["R1"],
    "a tuple": lambda r: ("R1", "R1"),
    "a set": lambda r: {"R1"},
    "an instance of another declaration class": lambda r: _other(type(r)),
}
KINDS = (
    "none",
    "an int",
    "a float",
    "bytes",
    "a str",
    "a long str",
    "a lone-surrogate str",
    "a subclass of str whose methods raise",
    "a dict",
    "a list",
    "a tuple",
    "a set",
    "a type",
    "the class of the kind",
    "an unrelated instance",
    "an instance whose methods all raise",
    "an instance of another declaration class",
)
"""The kinds of value that are no declaration: a name, a number, none, a collection, a class, an instance."""
KEPT = "an instance whose methods all raise"
"""The one kind each entry and each part a reader of `Names` judges takes; every kind of `KINDS` runs once at the
reader itself (`declared_flags_support.run_readers`). A collection a check of its own reads (`own`) takes them all."""
KEPT_CONTAINER = "a dict"
"""The one value each collection a reader of `Names` judges takes in place of itself (as `KEPT`)."""
SETS = {"set": set, "frozenset": frozenset}


def hostile(right: object) -> dict[str, Any]:
    """The values that are no declaration of the kind `right` is (one as the place holds it), each built fresh, so
    that a record of the methods that ran is its own."""
    return {
        k: (LOCAL.get(k) or support.hostile.IMPOSTORS[k])(right if k in _OF_RIGHT else "R1")
        for k in KINDS
    }


_OF_RIGHT = ("the class of the kind", "an instance of another declaration class")


def own(row: Row) -> bool:
    """Whether a check of its own reads the collection, not a reader of `Names`: the couplings' are
    `coupling_kinds`' (src/byoo/coupling/validate.py:24)."""
    return row.path.startswith("pair.couplings")


STR_KINDS = ("a str", "a long str", "a lone-surrogate str")
"""A text is a name and not a declaration, except where a rule may be given as its tier's name alone."""


def subclass_of(entry: object) -> object:
    """An instance of a subclass of the declaration `entry` is, holding what it holds."""
    t = type(entry)
    sub = type(f"Sub{t.__name__}", (t,), {})
    return sub(**{f.name: getattr(entry, f.name) for f in dataclasses.fields(t)})


# ---- what the entry points return, as data


def _out(reasons) -> list[list[str]]:
    return [[r.id, r.found, r.where, r.required] for r in reasons]


def _assembled(p: Pairing):
    try:
        assemble(p)
    except AssemblyError as err:
        return err.rejections
    return ()


def _process_assembled(p: Pairing):
    try:
        process_assemble(p.process, p.readers)
    except AssemblyError as err:
        return err.rejections
    return ()


def _checked(p: Pairing):
    outcome = check(p)
    str(outcome)
    return outcome.reasons


def _facts(p: Pairing):
    return facts_of(p.process, p.domain, p.tiers, p.pair)


POINTS = {
    "check": _checked,
    "assemble": _assembled,
    "process_assemble": _process_assembled,
    "check_process": lambda p: check_process(p.process, p.readers),
    "check_names": lambda p: check_names(p.process),
    "check_attributes": lambda p: check_attributes(p.process, p.tiers),
    "check_tiers": lambda p: check_tiers(p.tiers, p.process),
    "check_tiers_process": lambda p: check_tiers(p.tiers),
    "check_domain": lambda p: check_domain(p.domain),
    "check_pair": lambda p: check_pair(p.process, p.domain, p.tiers, p.pair),
    "verify_couplings": lambda p: verify_couplings(p.pair.couplings, _facts(p)),
}


def observe(p: Pairing, points: tuple[str, ...], value: object = dks.UNSEEN) -> dict[str, dict]:
    """What each entry point did with `p`: what it raised, its reasons, the methods of a value that ran, and the
    readers of `Names` `value` was handed to."""
    out = {}
    for name in points:
        del CALLS[:]
        raised, reasons = None, []
        with dks.reading(value) as seen:
            try:
                reasons = _out(POINTS[name](p))
            except Exception as err:  # noqa: BLE001 (the test says what was raised)
                raised = f"{type(err).__name__}: {str(err)[:200]}"
        out[name] = {
            "raised": raised,
            "reasons": reasons,
            "calls": list(CALLS),
            "routed": sorted(seen),
        }
    return out


def with_entry(row: Row, value: object) -> Pairing:
    """`full()` with the first entry of the collection of `row` replaced by `value`."""
    return dks.put(dks.full(), [*dks.steps(row.path), ("idx", 0)], value)


def with_value(path: str, value: object) -> Pairing:
    return dks.put(dks.full(), dks.steps(path), value)


def row_kinds(row: Row, whole: bool = False) -> list[str]:
    """The kinds an entry of `row` takes: not `whole`, the one that runs at the place (`KEPT`), or every kind where
    a check of its own reads it."""
    every = whole or own(row)
    return [k for k in KINDS if (every or k == KEPT) and not (row.str_ok and k in STR_KINDS)]


def container_kinds(row: Row, whole: bool = False) -> list[str]:
    """The values `row`'s collection is replaced by (a set of tiers is a collection of tiers: its members are
    judged), as `row_kinds` chooses them."""
    every = whole or own(row)
    return [
        k
        for k in NOT_COLLECTIONS
        if (every or k == KEPT_CONTAINER) and not (row.path == "tiers.tiers" and k == "a set")
    ]


def single_kinds(one: Single, whole: bool = False) -> list[str]:
    """The kinds a part takes: not `whole`, `KEPT`, and none where an entry point takes none for a part not given
    (an accepted value is never pruned)."""
    return [k for k in KINDS if whole or k == KEPT or (k == "none" and one.absent)]


def run_group(group: str, whole: bool = False) -> dict[str, dict]:
    out: dict[str, dict] = {}

    def follow(value: object) -> object:
        """The value whose readers are followed (`dks.reading`): none in the whole matrix."""
        return dks.UNSEEN if whole else value

    for row in ROWS:
        if row.group != group:
            continue
        entry = dks.get(dks.full(), [*dks.steps(row.path), ("idx", 0)])
        values = hostile(entry)
        for kind in row_kinds(row, whole):
            value = values[kind]
            out[f"{row.path}|{kind}"] = observe(with_entry(row, value), row.points, follow(value))
        for kind in container_kinds(row, whole):
            value = NOT_COLLECTIONS[kind]
            out[f"{row.path}|container|{kind}"] = observe(
                with_value(row.path, value), row.points, follow(value)
            )
        if not isinstance(entry, str):
            out[f"{row.path}|subclass"] = observe(with_entry(row, subclass_of(entry)), row.points)
    for one in SINGLES:
        if one.group != group:
            continue
        values = hostile(dks.get(dks.full(), dks.steps(one.path)))
        for kind in single_kinds(one, whole):
            value = values[kind]
            out[f"{one.path}|{kind}"] = observe(
                with_value(one.path, value), one.points, follow(value)
            )
    return out


GROUPS = ("process", "tiers", "domain", "pair")


# ---- the dataclasses of the base, found by introspection


def _elements(hint: object, inside: bool = False) -> set[type]:
    """The dataclasses a field's annotation holds as the entries of a collection or the values of a mapping (a
    dataclass that is the whole annotation, or one half of `X | None`, is one declaration and not an entry)."""
    out: set[type] = set()
    if inside and isinstance(hint, type) and dataclasses.is_dataclass(hint):
        return {hint}
    origin = typing.get_origin(hint)
    holds = inside or (isinstance(origin, type) and issubclass(origin, Collection))
    for arg in typing.get_args(hint):
        out |= _elements(arg, holds)
    return out


def introspect() -> set[tuple[str, str, str]]:
    """Every (owner, field, entry class) of the dataclasses of `byoo.{process,tiers,domain,assembly,coupling}`
    whose field is a collection or a mapping of dataclasses, as qualified names; a class whose annotations cannot
    be resolved is one entry of ``("<unresolved>", name, "")``, so that it is never silently left out."""
    found: set[tuple[str, str, str]] = set()
    for pkg in ("process", "tiers", "domain", "assembly", "coupling"):
        top = importlib.import_module(f"byoo.{pkg}")
        for info in pkgutil.walk_packages(top.__path__, f"byoo.{pkg}."):
            mod = importlib.import_module(info.name)
            for cls in vars(mod).values():
                if not (isinstance(cls, type) and dataclasses.is_dataclass(cls)):
                    continue
                if cls.__module__ != mod.__name__:
                    continue
                try:
                    hints = typing.get_type_hints(cls)
                except Exception:  # noqa: BLE001 (reported, not skipped)
                    found.add(("<unresolved>", named(cls), ""))
                    continue
                for f in dataclasses.fields(cls):
                    for el in _elements(hints[f.name]):
                        found.add((named(cls), f.name, named(el)))
    return found


def named(cls: type) -> str:
    return f"{cls.__module__}.{cls.__qualname__}"


if __name__ == "__main__":
    print(json.dumps(run_group(sys.argv[1])))
