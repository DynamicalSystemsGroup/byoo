"""The kind of what `Facts` holds (CC-9): `Facts` is a public dataclass of which all is handed in, so a value of
it that is not what its field says is a reason at its place and never a raise.

The kind of each value is read by `type` alone (a subclass of a declaration is one, a name is exactly a `str`), so
no method of a value that is not what its place holds runs, and no reason is built from the values' own
comparisons. The values of a field are judged only after the field is known to be a collection or a mapping of the
declared kind, so a text (which is iterable) is never read as its characters. Nothing here imports the process or
domain factors.
"""

from __future__ import annotations

from collections.abc import Mapping

from byoo.coupling.declaration import Facts, OwnConstraint, Reason, StatusSet, TierSet
from byoo.kinds_of import kind_among
from byoo.shown import shown_name, shown_repr

_NAME = "a name that is exactly a str"
_SEQUENCE = (tuple, list)
_EITHER = (tuple, list, set, frozenset)


def facts_kinds(facts: object) -> tuple[Reason, ...]:
    """A reason for each value of `facts` that is not what its field says, naming the field and the place."""
    out: list[Reason] = []

    def add(rr: str, where: str, what: str, value: object, problem: str, required: str) -> None:
        found = f"{what}: {shown_repr(value)}, {problem}"
        out.append(Reason(rr, found, where, required))

    def name(rr: str, where: str, what: str, value: object) -> None:
        if type(value) is not str:
            add(rr, where, what, value, "which is not exactly a str", _NAME)

    def names(rr: str, where: str, what: str, value: object, kinds: tuple, kind: str) -> None:
        if not kind_among(type(value), kinds):
            add(rr, where, what, value, f"which is not a {kind}", f"a {kind} of names")
            return
        members(rr, where, what, value)

    def members(rr: str, where: str, what: str, value: object) -> None:
        if kind_among(type(value), (set, frozenset)):
            # every member is judged, however many (a set is read whole: the capped sort of `byoo.shown` is for a
            # text, and would leave the members past its cap unjudged); the reasons come in an order of their own
            # text, which does not depend on the hash seed
            for v in sorted((v for v in value if type(v) is not str), key=shown_repr):  # type: ignore[attr-defined]
                name(rr, where, f"member of {what}", v)
            return
        for k, v in enumerate(list(value)):  # type: ignore[call-overload]
            name(rr, where, f"entry {k} of {what}", v)

    def entries(rr: str, where: str, what: str, value: object, phrase: str) -> list:
        """The (label, value) pairs of a mapping; a key that is no name is a reason."""
        if not issubclass(type(value), Mapping):
            add(rr, where, what, value, "which is not a mapping", f"a mapping of {phrase}")
            return []
        got = []
        for k, (key, v) in enumerate(list(value.items())):
            if type(key) is str:
                got.append((f"{shown_name(key)} of {what}", v))
            else:
                name(rr, where, f"key of entry {k} of {what}", key)
                got.append((f"entry {k} of {what}", v))
        return got

    def single(rr: str, where: str, what: str, value: object, kind: type, phrase: str) -> bool:
        if issubclass(type(value), kind):
            return True
        add(rr, where, what, value, f"which is not {phrase}", phrase)
        return False

    if not single("RR-56", "facts", "facts", facts, Facts, "a set of facts"):
        return tuple(out)
    where = "facts, statuses"
    for label, s in entries("RR-58", where, "statuses", facts.statuses, "status sets"):
        if single("RR-58", where, label, s, StatusSet, "a status set"):
            names("RR-58", where, f"names of {label}", s.names, _SEQUENCE, "tuple or a list")
    where = "facts, tiers"
    if single("RR-60", where, "tiers", facts.tiers, TierSet, "a tier set"):
        names("RR-60", where, "names of tiers", facts.tiers.names, _SEQUENCE, "tuple or a list")
    where = "facts, constraints"
    for label, c in entries("RR-57", where, "constraints", facts.constraints, "own constraints"):
        if single("RR-57", where, label, c, OwnConstraint, "an own constraint"):
            name("RR-57", where, f"tier of {label}", c.tier)
            name("RR-57", where, f"sense of {label}", c.sense)
    where = "facts, derived"
    if not kind_among(type(facts.derived), _EITHER):
        add(
            "RR-57",
            where,
            "derived",
            facts.derived,
            "which is not a collection",
            "a collection of names (a tuple, a list, a set or a frozenset)",
        )
    else:
        members("RR-57", where, "derived", facts.derived)
    where = "facts, written by"
    for label, w in entries("RR-67", where, "written by", facts.written_by, "writers"):
        names("RR-67", where, f"writers of {label}", w, _SEQUENCE, "tuple or a list")
    return tuple(out)
