"""The matrix of the declared-name-kinds test: a pairing that declares every kind of declaration, the positions of
it that hold a name, and the values that are not exactly a `str`, put at each position in turn.

The module is imported by the test and by the child process that runs a group of cases (`python -c`, killed on a
time limit), so that a case that hangs or grows is a failure of the test and never a hang of the run.
"""

from __future__ import annotations

import contextlib
import enum
import json
import re
from collections.abc import Mapping
from dataclasses import dataclass, replace

from support import hostile

from byoo.assembly import Pairing, check
from byoo.assembly.domain import (
    Completeness,
    Constraint,
    DomainDeclaration,
    EdgeDecl,
    FieldDecl,
    TypeDecl,
)
from byoo.assembly.pair import Ask, GuardDecl, NameMap, PairDeclaration
from byoo.assembly.tiers import TierDecl, TierDeclaration
from byoo.coupling import Coupling, Rung
from byoo.process import (
    REQUIRED_KEYS,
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
from byoo.process.kinds import Names
from byoo.shown import TEXT_BOUND
from byoo.tiers import WaiverRule


def full() -> Pairing:
    """An accepted pairing with every declaration of the three ontologies, the tiers and the pair in it."""
    process = ProcessOntology(
        roles=(Role("R1", RoleKind.PERSON), Role("M1", RoleKind.MACHINE)),
        unrecorded="U",
        stages=("A", "B"),
        transitions=(
            Transition("t0", "U", "A", PredicateKind.PERSON, "R1", Direction.START, "go"),
            Transition(
                "t1", "A", "B", PredicateKind.PERSON, "R1", Direction.FORWARD, "on", guard="g1"
            ),
            Transition("t2", "B", "A", PredicateKind.DETECT, "M1", Direction.BACKWARD, "rdr1"),
        ),
        status_schemes=(
            StatusScheme(("T1",), ("s0", "s1", "s2"), "s0", declared_least="s0"),
            StatusScheme(("T3",), ("p0", "p1"), "p0", status_field="state"),
        ),
        status_changes=(StatusChange("c1", "s0", "s1", "R1", guard="g1"),),
        actions=(
            Action("a1", Effect.RECORD, writes=("T1",), attachments=(Attachment("n1"),)),
            Action("a2", Effect.STATUS, writes=("T1",)),
            Action("a3", Effect.READ),
            Action("a6", Effect.STAGE),
            Action(
                "a7",
                Effect.PROCESS_RECORD,
                attachments=(Attachment("j", Attribution.REQUIRED, lands=True),),
            ),
        ),
        admissibility=(AdmissibilityEntry("a1", "A", "s0", True, "ok"),),
        exemptions=(Exemption("a1", "s2", "kept"),),
        always_admissible=frozenset({"a3"}),
        permissions=(
            PermissionRule("R1", "a1", True, "r", "s0", "A", Enforcement.BASE, "s0", "fix"),
        ),
        attributes=(
            *(Attribute(k, "R1 does it.", (Citation("role", ("R1",)),)) for k in REQUIRED_KEYS),
            Attribute(
                "all",
                "everything",
                (
                    Citation("action", ("a1",)),
                    Citation("attachment", ("a1", "n1")),
                    Citation("stage", ("A",)),
                    Citation("transition", ("t0",)),
                    Citation("status change", ("c1",)),
                    Citation("permission rule", ("R1", "a1")),
                    Citation("admissibility entry", ("a1",)),
                    Citation("tier", ("t1",)),
                    Citation("waiver rule", ("t2",)),
                ),
            ),
        ),
        name="P",
        version="1",
    )

    def plain(key: str) -> TypeDecl:
        return TypeDecl(key, identity="by key", fields=(FieldDecl("f1", "text"),))

    t1 = TypeDecl(
        "T1",
        identity="by key",
        fields=(
            FieldDecl("f1", "text"),
            FieldDecl("f2", "value-set", value_set="vs1"),
            FieldDecl("r1", "reference", target="T2", role="owner", cardinality="exactly-one"),
            FieldDecl("r2", "reference", target=("T2", "T3"), role="peer", cardinality="any"),
        ),
        scopes=("D1",),
        shareable=True,
        identity_fields=("f1",),
    )
    domain = DomainDeclaration(
        types=(t1, plain("T2"), plain("T3")),
        value_sets={"vs1": ("a", "b")},
        dimensions={"D1": ("m1", "m2")},
        edges=(
            EdgeDecl("e1", ends=(("T1", "T2"),), opposes="e2"),
            EdgeDecl("e2", ends=(("T2", "T1"),)),
        ),
        constraints=(
            Constraint(
                "c1",
                "field-presence",
                tier="t2",
                sense="soft",
                types=("T1",),
                fields=(("T1", "f1"),),
                reach=("D1", "m1"),
            ),
            Constraint(
                "c2",
                "field-presence",
                tier="t1",
                sense="hard",
                types=("T1",),
                fields=(("T1", "f2"),),
            ),
            Constraint("c3", "edge-ends", tier="t3", sense="soft", edge_types=("e1",)),
            Constraint("c4", "written-form", tier="t3", sense="soft", reason="its own reason"),
        ),
        completeness=(Completeness("k1", "completeness-coverage", types=("T1", "T2"), tier="t2"),),
        templates={"T1": "a template"},
        guidance={"T2": "a guidance text"},
        exceptions={"written-form": "why"},
        name="D",
        version="2",
    )
    tiers = TierDeclaration(
        tiers=(
            TierDecl("t1", True, False, False),
            TierDecl("t2", False, True, False),
            TierDecl("t3", False, False, True),
        ),
        waiver_rules=(WaiverRule("t2", "a7", "j", None, "rule", "record"),),
    )
    pair = PairDeclaration(
        state_fields=(("T1", "f2"),),
        operations=frozenset({"a1"}),
        guards=(
            GuardDecl(
                "g1", asks=(Ask("findings-of-check", check="c1", status="s2", status_type="T1"),)
            ),
            GuardDecl(
                "rdr1", kind="reader", asks=(Ask("count-by-status", status="s1", status_type="T1"),)
            ),
        ),
        couplings=(
            Coupling("k1", "threshold", "c1", "T1", reason="r", threshold="s1"),
            Coupling(
                "k2", "ladder", "c3", "T1", reason="r", ladder=(Rung("s0", "t3"), Rung("s1", None))
            ),
            Coupling("k3", "aggregate", "d1", "T1", reason="r", tier="t3"),
        ),
        derived=frozenset({"d1", "d2"}),
        written_by={"d2": ("a1",)},
        names=NameMap(record_types={"X1": "T2"}, checks={"x1": "c2"}, tiers={"xt": "t1"}),
    )
    return Pairing(process, domain, tiers, pair, readers=("rdr1",))


# ---- a path into a pairing: `process.transitions[1].decider`, `domain.value_sets{vs1}[0]`, ...


_TOKEN = re.compile(r"\.?(\w+)|\[(\d+)\]|\{([^}]*)\}|<([^>]*)>|\|([^|]*)\|")


def steps(path: str) -> list[tuple[str, object]]:
    """The steps of a path: an attribute, an index `[n]`, the value of a mapping at a key `{k}`, a key of a
    mapping `<k>` (replaced), a member of a set `|m|` (replaced)."""
    out: list[tuple[str, object]] = []
    for m in _TOKEN.finditer(path):
        attr, idx, val, key, elem = m.groups()
        if attr:
            out.append(("attr", attr))
        elif idx:
            out.append(("idx", int(idx)))
        elif val is not None:
            out.append(("val", val))
        elif key is not None:
            out.append(("key", key))
        else:
            out.append(("elem", elem))
    return out


def get(obj, parts):
    for kind, arg in parts:
        if kind == "attr":
            obj = getattr(obj, arg)
        elif kind in ("idx", "val"):
            obj = obj[arg]
        else:
            return arg
    return obj


def put(obj, parts, value):
    """`obj` with the place `parts` names holding `value` (the objects along the way are rebuilt)."""
    if not parts:
        return value
    (kind, arg), rest = parts[0], parts[1:]
    if kind == "attr":
        return replace(obj, **{arg: put(getattr(obj, arg), rest, value)})
    if kind == "idx":
        seq = list(obj)
        seq[arg] = put(seq[arg], rest, value)
        return type(obj)(seq)
    if kind == "val":
        return {**obj, arg: put(obj[arg], rest, value)}
    if kind == "key":
        return {(value if k == arg else k): v for k, v in obj.items()}
    return type(obj)((set(obj) - {arg}) | {value})


# ---- the values that are not exactly a str: the catalogue's (`support.hostile`), and the ids it leaves to this file


CALLS = hostile.CALLS
Probe = hostile.Probe


class Colour(enum.Enum):
    RED = "red"


# kind -> (builds the value from the text the place held, whether the value can be hashed); the ids the catalogue
# leaves to each file ("bytes", "a list", "a tuple", "a dict", "a set", "an enum member", "a probe") are built here
KINDS = {
    "an int": (hostile.IMPOSTORS["an int"], True),
    "a float": (hostile.IMPOSTORS["a float"], True),
    "bytes": (lambda s: b"x", True),
    "none": (hostile.IMPOSTORS["none"], True),
    "a list": (lambda s: [s], False),
    "a tuple": (lambda s: (s, s), True),
    "a dict": (lambda s: {s: 1}, False),
    "a set": (lambda s: {s}, False),
    "an enum member": (lambda s: Colour.RED, True),
    "a subclass of str": (hostile.IMPOSTORS["a subclass of str"], True),
    "a member of a str enum": (hostile.IMPOSTORS["a member of a str enum"], True),
    "a probe": (lambda s: Probe(), True),
    "a subclass of str whose equality and repr raise": (
        hostile.IMPOSTORS["a subclass of str whose equality and repr raise"],
        True,
    ),
    "a subclass of str whose hash raises": (
        hostile.IMPOSTORS["a subclass of str whose hash raises"],
        False,
    ),
    "a long list": (hostile.IMPOSTORS["a long list"], False),
    "a deep list": (hostile.IMPOSTORS["a deep list"], False),
    "long bytes": (hostile.IMPOSTORS["long bytes"], True),
}
KEPT = "a subclass of str"
"""The one kind each place a reader of `Names` judges takes; every kind of `KINDS` runs once at the reader itself
(`declared_flags_support.run_readers`). A place judged by a check of its own (`reader` is empty) takes them all."""


@dataclass(frozen=True)
class Pos:
    """A place of `full()` that holds a name. `decl` and `what` are the words a reason names it by; `none_ok`
    says that none is the declaration's own answer there (so none is not a wrong kind); `hashed` says that the
    place is a member of a set or a key of a mapping (so a value that cannot be hashed cannot be put there);
    `wording` replaces `not exactly a str` where the place's reason has always been another sentence."""

    path: str
    decl: str
    what: str
    none_ok: bool = False
    hashed: bool = False
    wording: str = "not exactly a str"
    skip_kinds: tuple[str, ...] = ()
    group: str = ""


def _p(path, decl, what, flags="", wording="not exactly a str", skip=()):
    return Pos(
        path,
        decl,
        what,
        "o" in flags,
        "h" in flags,
        wording,
        tuple(skip),
        path.split(".")[0],
    )


POSITIONS: tuple[Pos, ...] = (
    # the process ontology
    _p("process.roles[0].name", "role", "name"),
    _p("process.unrecorded", "process ontology", "unrecorded stage", "o"),
    _p("process.stages[0]", "process ontology", "entry 0 of stages"),
    _p("process.transitions[1].id", "transition", "id"),
    _p("process.transitions[1].from_", "transition", "from stage"),
    _p("process.transitions[1].to", "transition", "to stage"),
    _p("process.transitions[1].decider", "transition", "decider"),
    _p("process.transitions[2].predicate", "transition", "predicate"),
    _p("process.transitions[1].guard", "transition", "guard", "o"),
    _p("process.status_schemes[0].record_types[0]", "status set", "entry 0 of record types"),
    _p("process.status_schemes[0].values[0]", "status set", "entry 0 of values"),
    _p("process.status_schemes[0].initial", "status set", "initial status"),
    _p("process.status_schemes[0].declared_least", "status set", "least element", "o"),
    _p("process.status_schemes[1].status_field", "status set", "status field", "", "not a text"),
    _p("process.status_changes[0].id", "status change", "id"),
    _p("process.status_changes[0].from_", "status change", "from status"),
    _p("process.status_changes[0].to", "status change", "to status"),
    _p("process.status_changes[0].decider", "status change", "decider"),
    _p("process.status_changes[0].guard", "status change", "guard", "o"),
    _p("process.actions[0].name", "action", "name"),
    _p("process.actions[0].writes[0]", "action", "entry 0 of writes"),
    _p("process.actions[0].attachments[0].name", "action", "attachment 0, name"),
    _p("process.admissibility[0].action", "admissibility entry", "action"),
    _p("process.admissibility[0].stage", "admissibility entry", "stage", "o"),
    _p("process.admissibility[0].status", "admissibility entry", "status", "o"),
    _p("process.exemptions[0].action", "exemption", "action"),
    _p("process.exemptions[0].status", "exemption", "status"),
    _p("process.always_admissible|a3|", "process ontology", "member of always admissible", "h"),
    _p("process.permissions[0].role", "permission rule", "role"),
    _p("process.permissions[0].action", "permission rule", "action"),
    _p("process.permissions[0].stage", "permission rule", "stage", "o"),
    _p("process.permissions[0].status", "permission rule", "status", "o"),
    _p("process.permissions[0].from_status", "permission rule", "status left", "o"),
    _p("process.attributes[0].key", "attribute", "key"),
    _p("process.attributes[0].cites[0].kind", "attribute", "citation 0, kind"),
    _p("process.attributes[0].cites[0].names[0]", "attribute", "entry 0 of names of citation 0"),
    _p("process.attributes[4].cites[1].names[1]", "attribute", "entry 1 of names of citation 1"),
    _p("process.attributes[0].reason", "attribute", "reason"),
    # the closed sets: a text of the set, or a member of its enumeration
    _p("process.roles[0].kind", "role", "kind", "", ""),
    _p("process.transitions[1].trigger", "transition", "predicate kind", "", ""),
    _p("process.transitions[1].direction", "transition", "direction", "", ""),
    _p("process.actions[0].effect", "action", "effect"),
    _p("process.actions[0].attribution", "action", "attribution", "", ""),
    _p("process.actions[0].attachments[0].requirement", "action", "requirement", "", ""),
    _p("process.permissions[0].enforcement", "permission rule", "enforcement", "", ""),
    # the tiers
    _p("tiers.tiers[0].name", "tier", "name"),
    _p("tiers.waiver_rules[0].tier", "waiver rule", "tier"),
    _p("tiers.waiver_rules[0].action", "waiver rule", "action", "o"),
    _p("tiers.waiver_rules[0].justification", "waiver rule", "justification", "o"),
    _p("tiers.waiver_rules[0].expiry", "waiver rule", "expiry", "o"),
    _p("tiers.waiver_rules[0].constraint", "waiver rule", "parameter naming the rule", "o"),
    _p("tiers.waiver_rules[0].record", "waiver rule", "parameter naming the record", "o"),
    # the domain ontology
    _p("domain.types[0].key", "type", "key"),
    _p("domain.types[0].identity", "type", "identity statement", "o"),
    _p("domain.types[0].fields[0].key", "type", "field 0, key"),
    _p("domain.types[0].fields[0].kind", "type", "field 0, value kind", "o"),
    _p("domain.types[0].fields[1].value_set", "type", "field 1, value set", "o"),
    _p("domain.types[0].fields[2].role", "type", "field 2, role", "o"),
    _p("domain.types[0].fields[2].cardinality", "type", "field 2, cardinality", "o"),
    _p(
        "domain.types[0].fields[2].target",
        "type",
        "reference",
        "",
        "not a type name",
        ("a list", "a tuple"),
    ),
    _p("domain.types[0].fields[3].target[0]", "type", "reference", "", "not a type name"),
    _p("domain.types[0].scopes[0]", "type", "entry 0 of scopes"),
    _p("domain.types[0].identity_fields[0]", "type", "entry 0 of identity fields"),
    _p("domain.edges[0].key", "edge type", "key"),
    _p("domain.edges[0].ends[0][0]", "edge type", "end 0, first type"),
    _p("domain.edges[0].ends[0][1]", "edge type", "end 0, second type"),
    _p("domain.edges[0].opposes", "edge type", "opposite", "o"),
    _p("domain.constraints[0].id", "constraint", "id"),
    _p("domain.constraints[0].kind", "constraint", "kind", "o"),
    _p("domain.constraints[0].tier", "constraint", "tier", "o"),
    _p("domain.constraints[0].sense", "constraint", "sense", "o"),
    _p("domain.constraints[0].types[0]", "constraint", "entry 0 of types"),
    _p("domain.constraints[0].fields[0][0]", "constraint", "field 0, type"),
    _p("domain.constraints[0].fields[0][1]", "constraint", "field 0, field"),
    _p("domain.constraints[2].edge_types[0]", "constraint", "entry 0 of edge types"),
    _p("domain.constraints[0].reach[0]", "constraint", "reach, dimension"),
    _p("domain.constraints[0].reach[1]", "constraint", "reach, member", "o"),
    _p("domain.constraints[3].reason", "constraint", "reason", "o"),
    _p("domain.completeness[0].id", "completeness rule", "id"),
    _p("domain.completeness[0].family", "completeness rule", "family", "o"),
    _p("domain.completeness[0].types[0]", "completeness rule", "entry 0 of types"),
    _p("domain.completeness[0].tier", "completeness rule", "tier", "o"),
    _p("domain.value_sets<vs1>", "domain ontology", "key of value sets", "h"),
    _p("domain.value_sets{vs1}[0]", "domain ontology", "entry 0 of value set vs1"),
    _p("domain.dimensions<D1>", "domain ontology", "key of dimensions", "h"),
    _p("domain.dimensions{D1}[0]", "domain ontology", "entry 0 of dimension D1"),
    _p("domain.templates<T1>", "domain ontology", "key of templates", "h"),
    _p("domain.guidance<T2>", "domain ontology", "key of guidance texts", "h"),
    _p("domain.exceptions<written-form>", "domain ontology", "key of exceptions", "h"),
    _p("domain.exceptions{written-form}", "domain ontology", "exception written-form, reason"),
    # the pair
    _p("pair.state_fields[0][0]", "pair", "process state 0, type"),
    _p("pair.state_fields[0][1]", "pair", "process state 0, field"),
    _p("pair.operations|a1|", "pair", "member of operations", "h"),
    _p("pair.guards[0].name", "guard", "name"),
    _p("pair.guards[0].kind", "guard", "kind"),
    _p("pair.guards[0].asks[0].question", "guard", "ask 0, question", "o"),
    _p("pair.guards[0].asks[0].check", "guard", "ask 0, check", "o"),
    _p("pair.guards[0].asks[0].status", "guard", "ask 0, status", "o"),
    _p("pair.guards[0].asks[0].status_type", "guard", "ask 0, status type", "o"),
    _p("pair.couplings[0].id", "coupling", "id"),
    _p("pair.couplings[0].kind", "coupling", "kind"),
    _p("pair.couplings[0].constraint", "coupling", "constraint"),
    _p("pair.couplings[0].status_type", "coupling", "status type"),
    _p("pair.couplings[0].reason", "coupling", "reason", "o"),
    _p("pair.couplings[0].direction", "coupling", "direction"),
    _p("pair.couplings[0].threshold", "coupling", "threshold", "o"),
    _p("pair.couplings[1].ladder[0].status", "coupling", "rung 0, status"),
    _p("pair.couplings[1].ladder[0].tier", "coupling", "rung 0, tier", "o"),
    _p("pair.couplings[2].tier", "coupling", "tier", "o"),
    _p("pair.derived|d1|", "pair", "member of derived", "h"),
    _p("pair.written_by<d2>", "pair", "key of written by", "h"),
    _p("pair.written_by{d2}[0]", "pair", "entry 0 of writers of d2"),
    _p("pair.names.record_types<X1>", "name map", "record type part", "h"),
    _p("pair.names.record_types{X1}", "name map", "record type part", ""),
    _p("pair.names.checks<x1>", "name map", "check part", "h"),
    _p("pair.names.checks{x1}", "name map", "check part", ""),
    _p("pair.names.tiers<xt>", "name map", "tier part", "h"),
    _p("pair.names.tiers{xt}", "name map", "tier part", ""),
    _p("readers[0]", "pairing", "entry 0 of readers"),
)


@dataclass(frozen=True)
class Coll:
    """A place of `full()` that holds a collection (of declarations or of names), or a mapping."""

    path: str
    decl: str
    what: str
    group: str = ""
    none_ok: bool = False


def _c(path, decl, what, none_ok=False):
    return Coll(
        path,
        decl,
        what,
        "process" if path.startswith("readers") else path.split(".")[0],
        none_ok,
    )


COLLECTIONS: tuple[Coll, ...] = (
    *(
        _c(f"process.{f}", "process ontology", f.replace("_", " "))
        for f in (
            "roles",
            "stages",
            "transitions",
            "status_schemes",
            "status_changes",
            "actions",
            "admissibility",
            "exemptions",
            "always_admissible",
            "permissions",
            "attributes",
        )
    ),
    _c("process.actions[0].writes", "action", "writes"),
    _c("process.actions[0].attachments", "action", "attachments"),
    _c("process.status_schemes[0].record_types", "status set", "record types"),
    _c("process.status_schemes[0].values", "status set", "values"),
    _c("process.attributes[0].cites", "attribute", "citations"),
    _c("process.attributes[0].cites[0].names", "attribute", "names"),
    _c("tiers.tiers", "tier set", "tiers"),
    _c("tiers.waiver_rules", "tier set", "waiver rules"),
    *(
        _c(f"domain.{f}", "domain ontology", f.replace("_", " "))
        for f in (
            "types",
            "value_sets",
            "dimensions",
            "edges",
            "constraints",
            "completeness",
            "templates",
            "guidance",
            "exceptions",
        )
    ),
    _c("domain.types[0].fields", "type", "fields"),
    _c("domain.types[0].scopes", "type", "scopes"),
    _c("domain.types[0].identity_fields", "type", "identity fields"),
    _c("domain.edges[0].ends", "edge type", "ends"),
    _c("domain.edges[0].ends[0]", "edge type", "end"),
    _c("domain.constraints[0].types", "constraint", "types"),
    _c("domain.constraints[0].fields", "constraint", "fields"),
    _c("domain.constraints[0].fields[0]", "constraint", "field"),
    _c("domain.constraints[2].edge_types", "constraint", "edge types"),
    _c("domain.constraints[0].reach", "constraint", "reach", True),
    _c("domain.completeness[0].types", "completeness rule", "types"),
    _c("domain.value_sets{vs1}", "domain ontology", "value set"),
    _c("domain.dimensions{D1}", "domain ontology", "dimension"),
    *(
        _c(f"pair.{f}", "pair", f.replace("_", " "))
        for f in ("state_fields", "operations", "guards", "couplings", "derived", "written_by")
    ),
    _c("pair.state_fields[0]", "pair", "process state"),
    _c("pair.guards[0].asks", "guard", "asks"),
    _c("pair.couplings[1].ladder", "coupling", "ladder"),
    _c("pair.written_by{d2}", "pair", "writers"),
    _c("pair.names.record_types", "name map", "record type part"),
    _c("pair.names.checks", "name map", "check part"),
    _c("pair.names.tiers", "name map", "tier part"),
    _c("readers", "pairing", "readers"),
)

NOT_COLLECTIONS = {  # "a text" and "a probe" are ids the catalogue leaves to each file (a probe is built per case)
    "an int": hostile.IMPOSTORS["an int"]("ab"),
    "none": hostile.IMPOSTORS["none"]("ab"),
    "a text": "ab",
    "a probe": None,
}
KEPT_COLLECTION = "a probe"
"""The one value each collection a reader of `Names` judges takes (as `KEPT`)."""

OWN = (
    "pair.couplings",  # coupling_kinds, src/byoo/coupling/validate.py:24
    "pair.names.record_types<",  # the name map's entries are check 3's: src/byoo/assembly/pair.py:185
    "pair.names.record_types{",
    "pair.names.checks<",
    "pair.names.checks{",
    "pair.names.tiers<",
    "pair.names.tiers{",
    "domain.types[0].fields[2].target",  # check 2 judges it: src/byoo/assembly/domain.py:225
    "domain.types[0].fields[3].target",
    "process.status_schemes[1].status_field",  # src/byoo/process/assembly.py:200
)
"""The places whose kind a check of their own judges, not a reader of `Names`: each takes every kind."""
CLOSED_PLAIN = (  # `Names.closed(..., plain=True)`, src/byoo/process/kinds.py:264, 272, 273, 294, 300, 324
    "process.roles[0].kind",
    "process.transitions[1].trigger",
    "process.transitions[1].direction",
    "process.actions[0].attribution",
    "process.actions[0].attachments[0].requirement",
    "process.permissions[0].enforcement",
)
"""The closed sets whose reader passes a value of a plain kind on to the check of its own (`_is` in
src/byoo/process/assembly.py), which refuses it: those kinds keep every case there."""
PLAIN = tuple(
    k
    for k, (make, _) in KINDS.items()
    if type(make("x")) in (type(None), bool, int, float, bytes, tuple, list, dict, set, frozenset)
)
TEXTS = (
    "process.attributes[0].reason",
    "domain.types[0].identity",
    "domain.constraints[3].reason",
    "domain.exceptions{written-form}",
)


def reader(place: Pos | Coll) -> str:
    """The reader of `Names` (`src/byoo/process/kinds.py`) the kind of `place` is judged by: a name, a text, a
    member of a closed set, a collection, a mapping; empty for a place of `OWN`."""
    if place.path.startswith(OWN):
        return ""
    held = get(full(), [s for s in steps(place.path) if s[0] not in ("key", "elem")])
    if isinstance(place, Coll):
        return "mapping" if isinstance(held, Mapping) else "items"
    if isinstance(held, enum.Enum):
        return "closed"
    return "text" if place.path in TEXTS else "name"


_OF_ENTRIES = ("entries", "each", "pair")
"""The readers that judge each entry of the collection they are handed."""
_READERS = ("name", "text", "flag", "closed", "single", "items", "mapping", *_OF_ENTRIES)
_PLAIN = (tuple, list, set, frozenset)
UNSEEN = object()  # no value is followed (`reading`)


@contextlib.contextmanager
def reading(value: object = UNSEEN):
    """The readers of `Names` `value` is handed to while the block runs, as itself or as an entry of a plain
    collection handed to a reader that judges the entries. No method of a value runs."""
    seen: set[str] = set()
    if value is UNSEEN:
        yield seen
        return
    held = {n: getattr(Names, n) for n in _READERS}

    def spy(n, f):
        def read(self, *args, **kwargs):
            for v in (*args, *kwargs.values()):
                plain = n in _OF_ENTRIES and any(type(v) is t for t in _PLAIN)
                if v is value or (plain and any(e is value for e in v)):
                    seen.add(n)
            return f(self, *args, **kwargs)

        return read

    for n, f in held.items():
        setattr(Names, n, spy(n, f))
    try:
        yield seen
    finally:
        for n, f in held.items():
            setattr(Names, n, f)


def group_of(pos) -> str:
    return "process" if pos.path.startswith("readers") else pos.group


def collection_cases(whole: bool = False) -> list[tuple[Coll, str]]:
    every = {c.path for c in COLLECTIONS if whole or not reader(c)}
    return [
        (c, k)
        for c in COLLECTIONS
        for k in NOT_COLLECTIONS
        if not (c.none_ok and k == "none") and (c.path in every or k == KEPT_COLLECTION)
    ]


def run_collection(coll: Coll, kind: str, followed: bool = True) -> dict:
    """What `check` did with `coll` holding a value that is no collection."""
    value = Probe() if kind == "a probe" else NOT_COLLECTIONS[kind]
    pairing = put(full(), steps(coll.path), value)
    return observed(pairing, value if followed else UNSEEN)


def mutate(pairing: Pairing, pos: Pos, kind: str):
    """`pairing` with the place `pos` names holding a value of `kind`, and the text the place held."""
    parts = steps(pos.path)
    text = parts[-1][1] if parts[-1][0] in ("key", "elem") else get(pairing, parts)
    make, _ = KINDS[kind]
    value = make(text if isinstance(text, str) else "x")
    return put(pairing, parts, value), value


def cases(whole: bool = True) -> list[tuple[Pos, str]]:
    """Each place with each kind it can hold; not `whole`, the kinds that run at the place (`KEPT`)."""
    out = []
    for pos in POSITIONS:
        every = whole or not reader(pos)
        for kind, (_, hashable) in KINDS.items():
            if pos.hashed and not hashable:
                continue
            if pos.none_ok and kind == "none":
                continue
            if kind in pos.skip_kinds:
                continue
            if every or kind == KEPT or (pos.path in CLOSED_PLAIN and kind in PLAIN):
                out.append((pos, kind))
    return out


def run_case(pos: Pos, kind: str, followed: bool = True) -> dict:
    """What `check` did with `pos` holding a value of `kind`: what it raised, the reasons, the methods of the
    value that ran, whether the report as text could be made, and (`followed`) the readers of `Names` the value
    was handed to."""
    pairing, value = mutate(full(), pos, kind)
    return observed(pairing, value if followed else UNSEEN)


def observed(pairing: Pairing, value: object = UNSEEN) -> dict:
    del CALLS[:]
    raised = None
    reasons: list[list[str]] = []
    with reading(value) as seen:
        try:
            outcome = check(pairing)
            reasons = [[r.id, r.found, r.where, r.required] for r in outcome.reasons]
            str(outcome)
        except Exception as err:  # noqa: BLE001 (the test says what was raised)
            raised = f"{type(err).__name__}: {str(err)[:200]}"
    return {
        "raised": raised,
        "reasons": reasons,
        "calls": list(CALLS),
        "routed": sorted(seen),
    }


def run_group(group: str, whole: bool = False) -> dict[str, dict]:
    out = {
        f"{pos.path}|{kind}": run_case(pos, kind, not whole)
        for pos, kind in cases(whole)
        if group_of(pos) == group
    }
    for coll, kind in collection_cases(whole):
        if group_of(coll) == group:
            out[f"{coll.path}|{kind}"] = run_collection(coll, kind, not whole)
    return out


GROUPS = ("process", "tiers", "domain", "pair")
BOUND = TEXT_BOUND

if __name__ == "__main__":
    import sys

    print(json.dumps(run_group(sys.argv[1])))
