"""Is every name a declaration holds exactly a `str`? The kind of a declared name, judged before any name is compared.

A declared name is a text. A pairing's author may hand `check()` a number, a list, none, an enumeration member, a
subclass of `str` or a value of their own kind where a name goes, and `check()` is documented to raise nothing, so each
such name is a reason of its own: one printable bounded line that names the declaration and the place and says the
value is not exactly a `str`. The kind is read by `type` alone, so no method of the value runs (not its `__hash__`,
`__eq__` or `__repr__`, whatever it is), and it is read before any name is hashed, compared, sorted or joined.

`Names` is the reader: it collects the reasons of one family of declarations, in the order the declarations are
read, and `process_kinds` reads the process ontology with it. A check that finds a reason here reports these and
judges nothing else of its family, for its other reasons compare names and cannot be asked of one that is not a
name (as check 3 waits for checks 1 and 2). A closed set of texts (a kind of role, a direction, an effect) is read
as a name that is a text or a member of its enumeration. A collection is read when it is a tuple or a list (a set
or a frozenset where a set is meant), a mapping when it is a mapping; any other value there is a reason too.

The entries of a collection of declarations are read the same way: an entry that is not a declaration of the kind
the collection holds (an int, a text, none, a value of another kind) is a reason of its own, `entry <k> of <the
collection>: <the value shown>, which is not <a kind of declaration>`, and the declarations whose entries are wrong
are read no further. The kind is read by `issubclass` of the entry's `type` (a subclass of a declaration is a
declaration, as the checks already read a waiver rule), so no method of the entry runs. A part of a pairing that is
no declaration (a process ontology that is none) is a reason too.

A flag a declaration holds (whether an action supports plan mode, whether an attribute is silent, whether a type is
shareable) is exactly a `bool`, and a label or a text it holds (the name and the version an ontology states, the reason
of a rule, the answer of an attribute) is exactly a `str`, or none where it may be none: the text `false` is truthy,
so it would mean the opposite of what it says, and a number shown as a label is a wrong output. Each value of another
kind is a reason in the shape of a name's (`<place>: <the value shown>, which is not exactly a bool`), read by `type`
alone, so no method of it runs, and the declarations whose kinds are wrong are judged no further.

Elements held: the kind of a declared name as the reasons it belongs to (RR-1 to RR-10, RR-13 to RR-25, RR-74, RR-76,
RR-80, RR-81 and RR-84), over the declarations of PC-3 to PC-8, PC-12 to PC-16, PC-20, PC-22, PC-23, PC-32 and PC-33.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Collection, Mapping
from enum import Enum

from byoo.kinds_of import kind_among
from byoo.process.ontology import (
    Action,
    AdmissibilityEntry,
    Attachment,
    Attribute,
    Attribution,
    Citation,
    Direction,
    Effect,
    Enforcement,
    Exemption,
    PermissionRule,
    PredicateKind,
    ProcessOntology,
    Role,
    RoleKind,
    StatusChange,
    StatusScheme,
    Transition,
)
from byoo.shown import shown_name, shown_repr, sorted_names

_PLAIN = (type(None), bool, int, float, bytes, tuple, list, dict, set, frozenset)
"""The kinds whose comparison with a text runs no method of the author's: a value of one of them that is no member of a
closed set is the reason its check already gives, with the declaration and the place."""
SEQUENCE = (tuple, list)
SETS = (set, frozenset)
EITHER = SEQUENCE + SETS
NAME = "a name that is exactly a str"
TEXT = "a text that is exactly a str"
FLAG = "a flag that is exactly a bool"
_COLLECTIONS = {
    SEQUENCE: "tuple or a list",
    SETS: "set or a frozenset",
    EITHER: "tuple, list, set or frozenset",
}


_WORDS = re.compile(r"(?<=[a-z])(?=[A-Z])")


_PLAIN_WORDS = {
    "EdgeDecl": "edge type",
    "FieldDecl": "field",
    "GuardDecl": "guard",
    "TierDecl": "tier",
    "TypeDecl": "type",
}
"""The kinds whose class name ends in `Decl`: a reader says the kind, not the way the class is spelled."""


def kind_of(kind: type) -> str:
    """A kind of declaration as a reason says it, from its class name: `StatusScheme` is ``a status scheme``."""
    name = shown_name(kind.__name__)
    words = _PLAIN_WORDS.get(name) or _WORDS.sub(" ", name).lower()
    return f"{'an' if words[0] in 'aeiou' else 'a'} {words}"


class Names:
    """The reasons found so far in one family of declarations; `make(rr, found, where, required)` builds one."""

    def __init__(self, where: str, make: Callable[[str, str, str, str], object]):
        self.where = where
        self.make = make
        self.out: list = []

    def _at(self, *parts: str) -> str:
        """The place of a reason: the stem of the check, then the parts, each word said once (a part the stem
        already ends with, such as the ontology the check judges, is not said again)."""
        stem = self.where.rstrip(", ")
        rest = [p for p in parts if p]
        if rest and rest[0] == stem.rsplit(", ", 1)[-1]:
            rest = rest[1:]
        return ", ".join([*([stem] if stem else []), *rest])

    def _add(
        self, rr: str, decl: str, what: str, value: object, problem: str, required: str
    ) -> None:
        found = f"{what}: {shown_repr(value)}, {problem}"
        self.out.append(self.make(rr, found, self._at(decl, what), required))

    def name(self, rr: str, decl: str, what: str, value: object, none_ok: bool = False) -> bool:
        """Whether `value` is a name (exactly a `str`, or none where `none_ok`); else a reason is added."""
        if type(value) is str or (none_ok and value is None):
            return True
        required = NAME + (", or none" if none_ok else "")
        self._add(rr, decl, what, value, "which is not exactly a str", required)
        return False

    def text(self, rr: str, decl: str, what: str, value: object, none_ok: bool = False) -> bool:
        """Whether `value` is a label or a text (exactly a `str`, or none where `none_ok`); else a reason is added."""
        if type(value) is str or (none_ok and value is None):
            return True
        required = TEXT + (", or none" if none_ok else "")
        self._add(rr, decl, what, value, "which is not exactly a str", required)
        return False

    def flag(self, rr: str, decl: str, what: str, value: object, unsaid: bool = False) -> bool:
        """Whether `value` is a flag (exactly a `bool`); else a reason is added. Where `unsaid`, none is a flag that
        is not said, which the declaration's own check refuses in its words."""
        if type(value) is bool or (unsaid and value is None):
            return True
        self._add(rr, decl, what, value, "which is not exactly a bool", FLAG)
        return False

    def single(self, rr: str, what: str, value: object, kind: type, decl: str = "") -> bool:
        """Whether `value` is a declaration of `kind` (a part of a pairing); else a reason is added."""
        if issubclass(type(value), kind):
            return True
        phrase = kind_of(kind)
        found = f"{what}: {shown_repr(value)}, which is not {phrase}"
        self.out.append(self.make(rr, found, self._at(decl, what), phrase))
        return False

    def entries(
        self,
        rr: str,
        decl: str,
        what: str,
        values: object,
        kind: type,
        kinds: tuple = SEQUENCE,
        text: bool = False,
    ) -> list[tuple[int, object]]:
        """The (place, entry) pairs of a collection of declarations of `kind` whose entries are one, each other
        entry (a text where `text` allows one) being a reason at its place; the place counts every entry."""
        phrase = kind_of(kind)
        required = phrase + (f", or {NAME}" if text else "")
        out = []
        for k, v in enumerate(self.items(rr, decl, what, values, kinds)):
            if issubclass(type(v), kind) or (text and type(v) is str):
                out.append((k, v))
            else:
                label = (
                    f"entry {k} of {what}"
                    if kind_among(type(values), SEQUENCE)
                    else f"member of {what}"
                )
                self._add(rr, decl, label, v, f"which is not {phrase}", required)
        return out

    def closed(
        self, rr: str, decl: str, what: str, value: object, kind: type[Enum], plain: bool = False
    ) -> bool:
        """Whether `value` is a text or a member of `kind` (the closed set it is judged against later); where
        `plain`, a value of a plain kind that is no member is left to the reason its check gives for it."""
        if type(value) is str or type(value) is kind or (plain and kind_among(type(value), _PLAIN)):
            return True
        problem = f"which is not exactly a str (nor a member of {kind.__name__})"
        self._add(rr, decl, what, value, problem, f"a text, as the {kind.__name__} set names it")
        return False

    def items(self, rr: str, decl: str, what: str, values: object, kinds: tuple = SEQUENCE) -> list:
        """The entries of a collection of the given kinds (a set's in sorted order), or none and a reason."""
        t = type(values)
        if kind_among(t, kinds):
            return sorted_names(values) if kind_among(t, SETS) else list(values)  # type: ignore[arg-type]
        self._add(
            rr,
            decl,
            what,
            values,
            f"which is not a {_COLLECTIONS[kinds]}",
            "a collection of declarations",
        )
        return []

    def each(
        self,
        rr: str,
        decl: str,
        what: str,
        values: object,
        kinds: tuple = SEQUENCE,
        none_ok: bool = False,
    ) -> list:
        """The entries of a collection of names, each judged as a name."""
        got = self.items(rr, decl, what, values, kinds)
        for k, v in enumerate(got):
            label = (
                f"entry {k} of {what}"
                if kind_among(type(values), SEQUENCE)
                else f"member of {what}"
            )
            self.name(rr, decl, label, v, none_ok)
        return got

    def mapping(self, rr: str, decl: str, what: str, values: object) -> list[tuple[object, object]]:
        """The (key, value) pairs of a mapping, or none and a reason."""
        if issubclass(type(values), Mapping):
            return list(values.items())  # type: ignore[attr-defined]
        self._add(rr, decl, what, values, "which is not a mapping", "a mapping")
        return []

    def pair(
        self,
        rr: str,
        decl: str,
        what: str,
        values: object,
        labels: tuple[str, str],
        last_none_ok: bool = False,
    ) -> None:
        """A pair of names: a tuple or a list of two, each judged as a name (the last may be none where
        `last_none_ok`); one of another length, or none at all, is a reason."""
        got = self.items(rr, decl, what, values)
        if not got and not kind_among(type(values), SEQUENCE):
            return  # `items` has said what it is
        if len(got) != 2:
            self._add(rr, decl, what, values, "which is not a pair", "a pair of names")
            return
        for k, (label, v) in enumerate(zip(labels, got, strict=True)):
            self.name(rr, decl, f"{what}, {label}", v, last_none_ok and k == 1)


def process_kinds(
    o: ProcessOntology,
    readers: Collection[str],
    where: str,
    make: Callable[[str, str, str, str], object],
) -> tuple:
    """Every name of the process ontology and of the readers a pairing supplies that is not exactly a `str`, and
    every entry of its collections that is not a declaration."""
    w = Names(where, make)
    onto = "process ontology"
    if not w.single("RR-74", onto, o, ProcessOntology):
        return tuple(w.out)
    w.text("RR-74", onto, "name", o.name, True)
    w.text("RR-74", onto, "version", o.version, True)
    for _, r in w.entries("RR-74", onto, "roles", o.roles, Role):
        d = f"role {shown_name(r.name)}"
        w.name("RR-74", d, "name", r.name)
        w.closed("RR-9", d, "kind", r.kind, RoleKind, plain=True)
    w.name("RR-1", onto, "unrecorded stage", o.unrecorded, True)
    w.each("RR-1", onto, "stages", o.stages)
    for _, t in w.entries("RR-2", onto, "transitions", o.transitions, Transition):
        d = f"transition {shown_name(t.id)}"
        w.name("RR-2", d, "id", t.id)
        w.name("RR-1", d, "from stage", t.from_)
        w.name("RR-1", d, "to stage", t.to)
        w.closed("RR-5", d, "predicate kind", t.trigger, PredicateKind, plain=True)
        w.closed("RR-5", d, "direction", t.direction, Direction, plain=True)
        w.name("RR-6", d, "decider", t.decider)
        w.name("RR-10", d, "predicate", t.predicate)
        w.name("RR-73", d, "guard", t.guard, True)
    for i, s in w.entries("RR-16", onto, "status schemes", o.status_schemes, StatusScheme):
        d = f"status set {i}"
        w.each("RR-16", d, "record types", s.record_types)
        w.each("RR-14", d, "values", s.values, EITHER)
        w.name("RR-15", d, "initial status", s.initial)
        w.name("RR-13", d, "least element", s.declared_least, True)
    for _, c in w.entries("RR-2", onto, "status changes", o.status_changes, StatusChange):
        d = f"status change {shown_name(c.id)}"
        w.name("RR-2", d, "id", c.id)
        w.name("RR-17", d, "from status", c.from_)
        w.name("RR-17", d, "to status", c.to)
        w.name("RR-6", d, "decider", c.decider)
        w.name("RR-73", d, "guard", c.guard, True)
    for _, a in w.entries("RR-74", onto, "actions", o.actions, Action):
        d = f"action {shown_name(a.name)}"
        w.name("RR-74", d, "name", a.name)
        w.closed("RR-84", d, "effect", a.effect, Effect)
        w.closed("RR-25", d, "attribution", a.attribution, Attribution, plain=True)
        w.flag("RR-23", d, "supports trial", a.supports_trial)
        w.flag("RR-23", d, "trial default", a.trial_default)
        w.each("RR-84", d, "writes", a.writes)
        for j, n in w.entries("RR-76", d, "attachments", a.attachments, Attachment):
            w.name("RR-76", d, f"attachment {j}, name", n.name)
            w.closed("RR-25", d, f"attachment {j}, requirement", n.requirement, Attribution, True)
            w.flag("RR-76", d, f"attachment {j}, lands", n.lands)
            w.flag("RR-76", d, f"attachment {j}, person only", n.person_only)
            w.flag("RR-77", d, f"attachment {j}, attests", n.attests)
    for i, e in w.entries("RR-18", onto, "admissibility", o.admissibility, AdmissibilityEntry):
        d = f"admissibility entry {i}"
        w.name("RR-18", d, "action", e.action)
        w.name("RR-20", d, "stage", e.stage, True)
        w.name("RR-19", d, "status", e.status, True)
        w.flag("RR-18", d, "admit", e.admit)
        w.text("RR-18", d, "reason", e.reason)
    for i, x in w.entries("RR-21", onto, "exemptions", o.exemptions, Exemption):
        d = f"exemption {i}"
        w.name("RR-21", d, "action", x.action)
        w.name("RR-21", d, "status", x.status)
        w.text("RR-21", d, "reason", x.reason)
    w.each("RR-22", onto, "always admissible", o.always_admissible, SETS)
    for i, p in w.entries("RR-24", onto, "permissions", o.permissions, PermissionRule):
        d = f"permission rule {i}"
        w.name("RR-24", d, "role", p.role)
        w.name("RR-24", d, "action", p.action)
        w.name("RR-24", d, "stage", p.stage, True)
        w.name("RR-24", d, "status", p.status, True)
        w.name("RR-24", d, "status left", p.from_status, True)
        w.closed("RR-25", d, "enforcement", p.enforcement, Enforcement, plain=True)
        w.flag("RR-24", d, "allow", p.allow)
        w.text("RR-24", d, "reason", p.reason)
        w.text("RR-24", d, "remedy", p.remedy)
    for _, a in w.entries("RR-80", onto, "attributes", o.attributes, Attribute):
        d = f"attribute {shown_name(a.key)}"
        w.name("RR-80", d, "key", a.key)
        w.text("RR-80", d, "answer", a.answer)
        w.flag("RR-80", d, "silent", a.silent)
        w.text("RR-80", d, "reason", a.reason)
        for j, c in w.entries("RR-81", d, "citations", a.cites, Citation):
            w.name("RR-81", d, f"citation {j}, kind", c.kind)
            w.each("RR-81", d, f"names of citation {j}", c.names)
    w.each("RR-10", "pairing", "readers", readers, EITHER)
    return tuple(w.out)
