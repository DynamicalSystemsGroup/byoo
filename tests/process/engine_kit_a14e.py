"""The kit of the A14e tests (the engines handed a value that is no ontology, and call values of no str kind): a
small accepted process ontology, the values of the wrong kind (each a hostile one: a value that records every method
of it that runs, a text subclass whose own methods raise), and the verdict a test gives an outcome.

Not a test file: `test_engines_non_ontology.py`, `test_engines_call_values.py` and `test_engines_accepted_kinds.py`
import it. The impostor files of this folder take `routed` from it, the check that a site calls the shared check of
its kind.
"""

from __future__ import annotations

import enum
from collections.abc import Mapping

from byoo.assembly import Pairing
from byoo.assembly.domain import DomainDeclaration
from byoo.assembly.pair import PairDeclaration
from byoo.assembly.tiers import TierDecl, TierDeclaration
from byoo.process import (
    Action,
    AdmissibilityEntry,
    Attachment,
    Attribution,
    Direction,
    Effect,
    InMemoryPort,
    PermissionRule,
    PredicateKind,
    ProcessOntology,
    Refusal,
    Role,
    RoleKind,
    StatusChange,
    StatusScheme,
    Transition,
)

CALLS: list[str] = []
BOUND = 4000


class Probe:
    """A value of no kind a name has, that records every method of it that runs (the test says none did)."""

    def _ran(name):
        def method(self, *a, **k):
            CALLS.append(name)
            return {"__bool__": True, "__len__": 1, "__hash__": 1}.get(name, name)

        return method

    __repr__ = _ran("__repr__")
    __str__ = _ran("__str__")
    __format__ = _ran("__format__")
    __hash__ = _ran("__hash__")
    __eq__ = _ran("__eq__")
    __ne__ = _ran("__ne__")
    __bool__ = _ran("__bool__")
    __len__ = _ran("__len__")
    __iter__ = _ran("__iter__")
    __getitem__ = _ran("__getitem__")
    __contains__ = _ran("__contains__")
    __getattr__ = _ran("__getattr__")
    del _ran


class Bare:
    """A value that records every method of it that runs and holds none of the protocols a collection is read by (no
    `__iter__`, `__getitem__`, `keys`, `items`, `get` or any attribute at all): where a collection is expected it is of the wrong kind."""

    def _ran(name):
        def method(self, *a, **k):
            CALLS.append(name)
            return {"__bool__": True, "__len__": 1, "__hash__": 1}.get(name, name)

        return method

    __repr__ = _ran("__repr__")
    __str__ = _ran("__str__")
    __format__ = _ran("__format__")
    __hash__ = _ran("__hash__")
    __eq__ = _ran("__eq__")
    __bool__ = _ran("__bool__")
    __len__ = _ran("__len__")
    del _ran


class Raising:
    """A value of no str kind whose equality, hash and text raise: handed as a stage, a role or an action."""

    def __eq__(self, other):
        CALLS.append("__eq__")
        raise RuntimeError("the equality of a value ran")

    __ne__ = __eq__

    def __hash__(self):
        CALLS.append("__hash__")
        raise RuntimeError("the hash of a value ran")

    def __repr__(self):
        CALLS.append("__repr__")
        raise RuntimeError("the repr of a value ran")

    __str__ = __repr__


class LoudText(str):
    """A subclass of `str` whose own methods raise: a name of a str kind, read as its plain characters."""

    def __eq__(self, other):
        CALLS.append("__eq__")
        raise RuntimeError("the equality of a name ran")

    __ne__ = __eq__

    def __hash__(self):
        CALLS.append("__hash__")
        raise RuntimeError("the hash of a name ran")

    def __repr__(self):
        CALLS.append("__repr__")
        raise RuntimeError("the repr of a name ran")

    __str__ = __repr__


class Text(str):
    """A subclass of `str` that adds nothing."""


class Named(enum.StrEnum):
    A = "A"
    B = "B"
    R = "R"
    M = "M"
    act = "act"
    T = "T"
    U = "U"
    Z = "Z"
    n = "n"
    z = "z"
    p = "p"
    peek = "peek"
    sign = "sign"
    blank = ""


class Shelf(Mapping):
    """A mapping that is not a `dict`."""

    def __init__(self, items):
        self._items = dict(items)

    def __getitem__(self, key):
        return self._items[key]

    def __iter__(self):
        return iter(self._items)

    def __len__(self):
        return len(self._items)


ONTOLOGY = ProcessOntology(
    roles=(Role("R", RoleKind.PERSON), Role("M", RoleKind.MACHINE)),
    unrecorded="U",
    stages=("A", "B"),
    transitions=(
        Transition("t0", "U", "A", PredicateKind.PERSON, "R", Direction.START, "go"),
        Transition("t1", "A", "B", PredicateKind.PERSON, "R", Direction.FORWARD, "ok"),
        Transition("t2", "B", "A", PredicateKind.DETECT, "M", Direction.BACKWARD, "rd"),
    ),
    status_schemes=(StatusScheme(("T",), ("s0", "s1"), "s0"),),
    status_changes=(StatusChange("c1", "s0", "s1", "R"),),
    actions=(
        Action(
            "act",
            Effect.RECORD,
            writes=("T",),
            attachments=(Attachment("n", Attribution.REQUIRED),),
            supports_trial=True,
        ),
        Action("peek", Effect.READ),
        Action("sign", Effect.RECORD, attribution=Attribution.REQUIRED, writes=("T",)),
    ),
    admissibility=(AdmissibilityEntry("act", stage="A"),),
    always_admissible=frozenset({"peek"}),
    permissions=(
        PermissionRule("M", "act", allow=False, reason="a machine does not act"),
        PermissionRule("R", "act", allow=False, stage="B", reason="not at B"),
        PermissionRule("R", "sign", allow=True, stage="A"),
    ),
)


def port() -> InMemoryPort:
    return InMemoryPort("A", {}, "R")


def pairing(process=ONTOLOGY) -> Pairing:
    tiers = TierDeclaration(tiers=(TierDecl("hard", True, False, False),))
    return Pairing(process, DomainDeclaration(), tiers, PairDeclaration())


def outcome(call):
    """(what the call returned, what it raised): the methods of a value that ran are in CALLS."""
    CALLS.clear()
    try:
        return call(), None
    except Exception as e:  # noqa: BLE001
        return None, e


def routed(monkeypatch, module, name, call, value) -> bool:
    """Whether `call(value)` hands `value` itself to `name`, the shared check of its kind, as `module` (the site's
    own module) holds it: a site that judged the value by a check of its own would not."""
    seen = []
    real = getattr(module, name)

    def spy(*args, **kwargs):
        seen.extend(a is value for a in (*args, *kwargs.values()))
        return real(*args, **kwargs)

    monkeypatch.setattr(module, name, spy)
    outcome(lambda: call(value))
    return any(seen)


def accepted(call):
    """What the call returned: an assertion (so that a red test is red on its assertion) that it raised nothing."""
    got, exc = outcome(call)
    assert exc is None, brief(got, exc)
    return got


def one_line(text) -> bool:
    return isinstance(text, str) and len(text) <= BOUND and text.isprintable()


def brief(got, exc) -> str:
    """The outcome in words that run no method of a value in it (never its repr)."""
    if exc is not None:
        return f"raised {type(exc).__name__}: {str(exc)[:100]}"
    if isinstance(got, Refusal):
        return f"refused {got.kind.value}/{got.cause}: {got.found[:100]}"
    return f"returned a {type(got).__name__}"


def verdict(got, exc, quiet=True) -> str | None:
    """Why the outcome is not a bounded reason, or None when it is one: a refusal, or a `ValueError` (a `NotReadable`
    is one, and is also the `AttributeError` or `TypeError` the parent raised), each of one bounded printable line.
    `quiet`: no method of the value ran (a value read as a duck is called, as the parent called it: not asked there)."""
    if quiet and CALLS:
        return f"a method of the value ran: {CALLS[:3]}"
    if exc is not None:
        if not isinstance(exc, ValueError):
            return f"{type(exc).__name__}: {str(exc)[:100]}"
        return (
            None
            if one_line(str(exc))
            else f"a ValueError that is not one bounded line: {str(exc)[:100]!r}"
        )
    if isinstance(got, Refusal):
        for part in (got.found, got.where, got.required):
            if not one_line(part):
                return f"a refusal text that is not one bounded line: {part[:100]!r}"
        return None
    return f"neither a refusal nor a ValueError: {brief(got, exc)}"


# the values of the wrong kind handed where an ontology (or a declaration) is expected
NOT_ONTOLOGIES = {
    "none": None,
    "an int": 5,
    "a float": 1.5,
    "a text": "ontology",
    "bytes": b"ontology",
    "an empty list": [],
    "a list holding an ontology": [ONTOLOGY],
    "a dict": {"roles": ()},
    "a set": {1},
    "a type": int,
    "the ontology class itself": ProcessOntology,
    "an object": object(),
    "a probe": Probe(),
    "a value whose equality raises": Raising(),
    "a text subclass whose methods raise": LoudText("x"),
    "a long list": [0] * 100_000,
    "a long text": "x" * 1_000_000,
    "a declaration of another kind": Action("act", Effect.READ),
    "a pairing": pairing(),
}

# the values of no str kind handed where a name (a stage, a role, an action, a status left) is expected
NOT_NAMES = {
    "none": None,
    "an int": 5,
    "a float": 1.5,
    "bytes": b"A",
    "a list": ["A"],
    "an empty list": [],
    "a dict": {"A": 1},
    "a set": {"A"},
    "a tuple": ("A",),
    "a type": str,
    "an object": object(),
    "a probe": Probe(),
    "a value whose equality raises": Raising(),
    "a long list": [0] * 100_000,
}
