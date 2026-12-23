"""Check 2 of assembly: is a domain ontology, taken alone, well formed? (AX-8 to AX-14, RR-29 to RR-47)

The check reads a `DomainDeclaration`, a frozen in-memory value that can hold every declaration of
DC-1 to DC-13, including malformed ones and the process declarations DC-13 forbids, so that each can be
refused with its reason. It judges form and not policy: any types, fields, scopes, constraints and rules
are accepted if well formed. Every reason found is reported, not the first. A constraint of a kind outside
DC-10 is accepted only for a kind of the declared exceptions (`DECLARED_EXCEPTIONS`), and only when the declaration records the kind as an
exception with its reason (`exceptions`); an exception for any other kind is refused (RR-41). A tier named by a constraint
is only required to be present here; whether the process declares it is check 3 (RR-54).

`declaration_from` reads a loaded `Domain` (the loader of `byoo.domain`) into a declaration. The loader
keeps no identity statement, role name or cardinality, so the adapter states them: a type is identified
by its key, a reference's role is its field key, and a reference is exactly one when its field is
required and any otherwise. A reference's target is handed on as the loader holds it.

A reference's `target` is one type name, or a sequence of type names in the order declared (DC-4: "one or more
declared types"). RR-33 judges each member as it judges one name, and refuses a sequence that names no type, a
member that is not a string and a type named twice; a target that is neither a name nor an ordered list (none, a
number, bytes, a set or a mapping) is refused as not a type name.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field

from byoo.assembly.kinds import domain_kinds
from byoo.assembly.reason import Rejection, reason
from byoo.domain.loader import REFERENCE, TEXT, VALUE_SET, Domain
from byoo.domain.registry import KINDS
from byoo.shown import joined, shown_list, shown_name, sorted_names
from byoo.shown import quoted as _q

WHERE = "check 2, domain ontology, "
VALUE_KINDS = (TEXT, VALUE_SET, REFERENCE)  # DC-2
CARDINALITIES = ("exactly-one", "at-least-one", "any")  # DC-5
SENSES = ("hard", "soft")  # DC-9
FAMILIES = tuple(k for k in KINDS if k.startswith("completeness-"))  # DC-11
CONSTRAINT_KINDS = tuple(k for k in KINDS if k not in FAMILIES)  # DC-10
# The kinds that may be recorded as exceptions to DC-10: a closed set that a pairing cannot extend (the declared
# exceptions, built in WP5c-U10, a standing mechanism). A rule of a pairing that no kind of DC-10 states (the
# written form of a record, the configuration, the rest) is declared to assembly with its kind and its reason and
# judged like any other, and each exception is listed in the outcome. WP5e-F1 mapped 0 of the 11 rules of the test
# pairing that use it (`docs/rule-form/declared-exceptions-mapping.md`). A kind is added to DC-10 when a
# second pairing declares a rule the same kind would cover.
DECLARED_EXCEPTIONS = ("written-form", "configuration", "exception")


@dataclass(frozen=True)
class FieldDecl:
    """A field (DC-2). A reference field (DC-4, DC-5) also has a target, a role and a cardinality."""

    key: str
    kind: str | None = TEXT
    value_set: str | None = None  # the name of a declared value set
    target: str | Sequence[str] | None = None  # one type name, or the names in the order declared
    role: str | None = None
    cardinality: str | None = None

    @property
    def targets(self) -> tuple:
        """The members of the target, in order: one for a single name, none for no target."""
        if type(self.target) is str:
            return (self.target,)
        if isinstance(self.target, (tuple, list)):
            return tuple(self.target)
        return ()  # no target, or one that is neither a name nor an ordered list (RR-33 refuses it)


@dataclass(frozen=True)
class TypeDecl:
    """A record type (DC-1). The status members are what DC-13 forbids and exist to be refused."""

    key: str
    identity: str | None = None  # how one record is identified
    fields: tuple[FieldDecl, ...] = ()
    scopes: tuple[str, ...] = ()  # the scope dimensions the type uses (DC-7)
    shareable: bool = False  # DC-8
    identity_fields: tuple[str, ...] = ()
    status_values: tuple[str, ...] = ()
    initial_status: str | None = None
    status_bearing: bool = False


@dataclass(frozen=True)
class EdgeDecl:
    """An edge type (DC-6)."""

    key: str
    ends: tuple[tuple[str, str], ...] = ()
    opposes: str | None = None


@dataclass(frozen=True)
class Constraint:
    """A constraint (DC-9, DC-10). `fields` are (type, field) pairs; `reach` is (dimension, member)."""

    id: str
    kind: str | None
    tier: str | None = None
    sense: str | None = None
    types: tuple[str, ...] = ()
    fields: tuple[tuple[str, str], ...] = ()
    edge_types: tuple[str, ...] = ()
    reach: tuple[str, str | None] | None = None
    # the rule's own reason for being an exception: required (not blank) when the kind is one of `DECLARED_EXCEPTIONS`
    reason: str | None = None


@dataclass(frozen=True)
class Completeness:
    """A completeness rule (DC-11)."""

    id: str
    family: str | None
    types: tuple[str, ...] = ()
    tier: str | None = None


@dataclass(frozen=True)
class DomainDeclaration:
    """Everything a domain ontology declares, and whatever it must not (DC-13)."""

    types: tuple[TypeDecl, ...] = ()
    value_sets: Mapping[str, tuple[str, ...]] = field(default_factory=dict)
    dimensions: Mapping[str, tuple[str, ...]] = field(default_factory=dict)  # dimension -> members
    edges: tuple[EdgeDecl, ...] = ()
    constraints: tuple[Constraint, ...] = ()
    completeness: tuple[Completeness, ...] = ()
    templates: Mapping[str, str] = field(default_factory=dict)  # type key -> opaque text
    guidance: Mapping[str, str] = field(default_factory=dict)
    # kind -> reason: the kinds a declaration records as exceptions to DC-10 (open point 1 of the domain
    # contract; the registry of `byoo.domain` records them the same way), each with the reason it is one
    exceptions: Mapping[str, str] = field(default_factory=dict)
    # DC-14: the domain ontology's optional name and version, labels the base never compares
    name: str | None = None
    version: str | None = None
    # DC-13: none of these may be declared by a domain ontology.
    stages: tuple[str, ...] = ()
    signatures: tuple[str, ...] = ()
    roles: tuple[str, ...] = ()
    permissions: tuple = ()
    deciders: tuple[str, ...] = ()


def _blank(v: str | None) -> bool:
    return v is None or not v.strip()


def _target(target: object) -> str:
    """A target that is no name, in backticks: a set's names in sorted order (its own order depends on the hash
    seed), anything else as `quoted` shows it."""
    t = type(target)
    if t is set or t is frozenset:
        body = shown_list(sorted_names(target), "{}") if target else ""
        text = (
            body if t is set and target else (f"frozenset({body})" if t is frozenset else "set()")
        )
        return f"`{text}`"
    return _q(target)


def check_domain(decl: DomainDeclaration) -> tuple[Rejection, ...]:
    """Every reason `decl` is refused, in the order of the requirements; empty when it is accepted."""
    wrong = domain_kinds(decl)
    if wrong:  # a name, flag or text of the wrong kind is the reason: no other is asked of it
        return wrong
    out: list[Rejection] = []

    def reject(rr: str, found: str, where: str, required: str) -> None:
        out.append(reason(rr, found, WHERE + where, required))

    declared = {t.key for t in decl.types}
    edge_keys = {e.key for e in decl.edges}

    # AX-8: types, fields and value sets (RR-29 to RR-32)
    seen: set[str] = set()
    for t in decl.types:
        if t.key in seen:
            reject(
                "RR-29",
                f"a second type with the key {_q(t.key)}",
                f"type {shown_name(t.key)}",
                "type keys unique",
            )
        seen.add(t.key)
        if _blank(t.identity):
            reject(
                "RR-30",
                f"type {_q(t.key)} with no statement of how a record is identified",
                f"type {shown_name(t.key)}",
                "an identity statement",
            )
        for f in t.fields:
            where = f"type {shown_name(t.key)}, field {shown_name(f.key)}"
            if f.kind not in VALUE_KINDS:
                reject(
                    "RR-31",
                    f"field {_q(f.key)} of value kind {_q(f.kind)}",
                    where,
                    f"a value kind among {', '.join(VALUE_KINDS)}",
                )
            elif f.kind == VALUE_SET and not decl.value_sets.get(f.value_set or ""):
                reject(
                    "RR-31",
                    f"field {_q(f.key)} naming value set {_q(f.value_set)}, which is undeclared or empty",
                    where,
                    "a declared non-empty value set",
                )
    for what, texts in (("template", decl.templates), ("guidance text", decl.guidance)):
        for key in texts:
            if key not in declared:
                reject(
                    "RR-32",
                    f"a {what} for type {_q(key)}",
                    f"type {shown_name(key)}",
                    "a declared type",
                )

    # AX-9: references (RR-33 to RR-35)
    for t in decl.types:
        refs = [f for f in t.fields if f.kind == REFERENCE]
        for f in refs:
            where = f"type {shown_name(t.key)}, reference {shown_name(f.key)}"
            if type(f.target) is str:
                members: tuple = (f.target,)  # one name, judged as it always was
            elif isinstance(f.target, (tuple, list)):
                members = f.targets
                if not members:
                    reject(
                        "RR-33",
                        f"reference {_q(f.key)} naming no type",
                        where,
                        "declared types only, at least one",
                    )
            else:  # none, a number, bytes, or an unordered collection: no name and no ordered list
                members = ()
                reject(
                    "RR-33",
                    f"reference {_q(f.key)} naming {_target(f.target)}, which is not a type name",
                    where,
                    "declared types only, named by their keys",
                )
            named: set[str] = set()
            for m in members:
                if type(m) is not str:
                    reject(
                        "RR-33",
                        f"reference {_q(f.key)} naming {_q(m)}, which is not a type name",
                        where,
                        "declared types only, named by their keys",
                    )
                    continue
                if m in named:
                    reject(
                        "RR-33",
                        f"reference {_q(f.key)} naming type {_q(m)} more than once",
                        where,
                        "declared types only, each named once",
                    )
                elif m not in declared:
                    reject(
                        "RR-33",
                        f"reference {_q(f.key)} naming type {_q(m)}",
                        where,
                        "declared types only",
                    )
                named.add(m)
            if f.cardinality not in CARDINALITIES:
                reject(
                    "RR-35",
                    f"reference {_q(f.key)} with cardinality {_q(f.cardinality)}",
                    where,
                    f"one of the cardinalities {', '.join(CARDINALITIES)}",
                )
        unnamed = [f.key for f in refs if _blank(f.role)]
        if unnamed:
            reject(
                "RR-34",
                f"references with no role name: {joined(unnamed)}",
                f"type {shown_name(t.key)}",
                "one distinct role name per reference",
            )
        roles = [f.role for f in refs if not _blank(f.role)]
        for role in sorted({r for r in roles if roles.count(r) > 1}):
            reject(
                "RR-34",
                f"{roles.count(role)} references with the role name {_q(role)}",
                f"type {shown_name(t.key)}",
                "one distinct role name per reference",
            )

    # AX-10: edge types (RR-36 to RR-38)
    for e in decl.edges:
        where = f"edge type {shown_name(e.key)}"
        if not e.ends:
            reject(
                "RR-37", f"edge type {_q(e.key)} with no end pair", where, "at least one end pair"
            )
        for a, b in e.ends:
            for end in (a, b):
                if end not in declared:
                    reject(
                        "RR-36",
                        f"end pair ({shown_name(a)}, {shown_name(b)}) naming type {_q(end)}",
                        where,
                        "declared types at both ends",
                    )
        if e.opposes is not None and e.opposes not in edge_keys:
            reject(
                "RR-38",
                f"edge type {_q(e.key)} opposing {_q(e.opposes)}",
                where,
                "a declared edge type",
            )

    # AX-11: scopes (RR-39, RR-40)
    dims = decl.dimensions

    def reach_ok(dim: str, member: str | None) -> bool:
        return dim in dims and (member is None or member in dims[dim])

    for t in decl.types:
        for d in t.scopes:
            if d not in dims:
                reject(
                    "RR-39",
                    f"type {_q(t.key)} using scope dimension {_q(d)}",
                    f"type {shown_name(t.key)}",
                    "declared dimensions and members; with none declared, one implicit scope",
                )
    for c in decl.constraints:
        if c.reach is not None and not reach_ok(*c.reach):
            dim, member = c.reach
            reject(
                "RR-39",
                f"reach {_q(dim)}/{_q(member)}",
                f"constraint {shown_name(c.id)}",
                "declared dimensions and members; with none declared, one implicit scope",
            )
    for t in decl.types:
        if not t.shareable:
            continue
        own = {f.key for f in t.fields}
        missing = [k for k in t.identity_fields if k not in own]
        if not t.identity_fields:
            missing = ["(no identity fields named)"]
        if missing or not dims:
            reject(
                "RR-40",
                f"shareable type {_q(t.key)} with identity fields {shown_list(t.identity_fields)}"
                + (f", not fields of the type: {shown_list(missing)}" if missing else "")
                + ("" if dims else ", and no scope dimension declared"),
                f"type {shown_name(t.key)}",
                "identity fields that the type has, and a declared dimension",
            )

    # AX-12: constraints (RR-41 to RR-44)
    for kind, why in decl.exceptions.items():
        if kind not in DECLARED_EXCEPTIONS:
            reject(
                "RR-41",
                f"an exception recorded for kind {_q(kind)}",
                f"exception {shown_name(kind)}",
                f"exceptions only for the kinds of the declared exceptions ({', '.join(DECLARED_EXCEPTIONS)})",
            )
        elif _blank(why):
            reject(
                "RR-41",
                f"an exception recorded for kind {_q(kind)} with no reason",
                f"exception {shown_name(kind)}",
                "a reason in words",
            )
    fields_of: dict[str, set[str]] = {}
    for t in decl.types:
        fields_of.setdefault(t.key, set()).update(f.key for f in t.fields)
    for c in decl.constraints:
        where = f"constraint {shown_name(c.id)}"
        accepted_exception = c.kind in DECLARED_EXCEPTIONS and not _blank(
            decl.exceptions.get(c.kind)
        )
        if c.kind not in CONSTRAINT_KINDS and not accepted_exception:
            recorded = c.kind in decl.exceptions
            reject(
                "RR-41",
                f"constraint of kind {_q(c.kind)}"
                + (", recorded as an exception that is not accepted" if recorded else ""),
                where,
                f"a kind of DC-10: {', '.join(CONSTRAINT_KINDS)}, or a kind of the declared exceptions "
                f"({', '.join(DECLARED_EXCEPTIONS)}) recorded as an exception with its reason",
            )
        elif c.kind not in CONSTRAINT_KINDS and _blank(c.reason):
            reject(
                "RR-41",
                f"constraint {_q(c.id)} of the exception kind {_q(c.kind)} with no reason of its own",
                where,
                "a reason in words for the rule, besides the reason of the kind",
            )
        if _blank(c.tier):
            reject("RR-42", f"constraint {_q(c.id)} with no tier", where, "a tier")
        if c.sense not in SENSES:
            reject(
                "RR-43", f"constraint {_q(c.id)} with sense {_q(c.sense)}", where, "hard or soft"
            )
        for tk in c.types:
            if tk not in declared:
                reject("RR-44", f"type {_q(tk)}", where, "declared names only")
        for tk, fk in c.fields:
            if fk not in fields_of.get(tk, set()):
                reject("RR-44", f"field {_q(fk)} of type {_q(tk)}", where, "declared names only")
        for ek in c.edge_types:
            if ek not in edge_keys:
                reject("RR-44", f"edge type {_q(ek)}", where, "declared names only")

    # AX-13: completeness rules (RR-42, RR-45, RR-46)
    for k in decl.completeness:
        where = f"completeness rule {shown_name(k.id)}"
        if _blank(k.tier):
            reject("RR-42", f"completeness rule {_q(k.id)} with no tier", where, "a tier")
        for tk in k.types:
            if tk not in declared:
                reject("RR-45", f"type {_q(tk)}", where, "declared types only")
        if k.family not in FAMILIES:
            reject(
                "RR-46",
                f"completeness rule of family {_q(k.family)}",
                where,
                "one of the three families: reference resolution, connectivity, coverage",
            )

    # AX-12: each rule has its own id (RR-79), so that a refusal or a finding names one rule (DC-16)
    declared_rules: set[str] = set()
    for what, rule_id in (
        *(("constraint", c.id) for c in decl.constraints),
        *(("completeness rule", k.id) for k in decl.completeness),
    ):
        if rule_id in declared_rules:
            reject(
                "RR-79",
                f"{what} {_q(rule_id)}, an id already used by another rule",
                f"{what} {shown_name(rule_id)}",
                "rule ids unique, so that a refusal or a finding names one rule",
            )
        declared_rules.add(rule_id)

    # AX-14: no process in the domain (RR-47)
    none_of = "none of these in the domain ontology"
    for t in decl.types:
        if t.status_values:
            reject(
                "RR-47",
                f"a status set {shown_list(t.status_values)}",
                f"type {shown_name(t.key)}",
                none_of,
            )
        if t.initial_status is not None:
            reject(
                "RR-47",
                f"an initial status {_q(t.initial_status)}",
                f"type {shown_name(t.key)}",
                none_of,
            )
        if t.status_bearing:
            reject(
                "RR-47",
                f"type {_q(t.key)} declared status-bearing",
                f"type {shown_name(t.key)}",
                none_of,
            )
    for what, items in (
        ("stage", decl.stages),
        ("signature", decl.signatures),
        ("role", decl.roles),
        ("permission", decl.permissions),
        ("decider", decl.deciders),
    ):
        for item in items:
            reject("RR-47", f"a {what} {_q(item)}", f"{what} {shown_name(item)}", none_of)
    return tuple(out)


@dataclass(frozen=True)
class RecordedException:
    """A kind a declaration records as an exception, its reason, and the constraints of that kind, each with
    the reason of its own (`rule_reasons`: pairs of constraint id and reason, in the order declared)."""

    kind: str
    reason: str
    used_by: tuple[str, ...]
    rule_reasons: tuple[tuple[str, str], ...] = ()


def recorded_exceptions(decl: DomainDeclaration) -> tuple[RecordedException, ...]:
    """Each exception the declaration records, with the constraints that use it and the reason of each."""
    return tuple(
        RecordedException(
            k,
            why,
            tuple(c.id for c in decl.constraints if c.kind == k),
            tuple((c.id, c.reason or "") for c in decl.constraints if c.kind == k),
        )
        for k, why in decl.exceptions.items()
    )


def declaration_from(domain: Domain) -> DomainDeclaration:
    """Read a loaded `Domain` into a declaration (see the module note for what the adapter states)."""
    types = []
    value_sets: dict[str, tuple[str, ...]] = {}
    for rt in domain.record_types.values():
        required = {f.key for f in rt.required}
        fields = []
        for f in rt.fields:
            if f.value_set is not None:
                value_sets[f"{rt.key}.{f.key}"] = f.value_set
            fields.append(
                FieldDecl(
                    key=f.key,
                    kind=f.kind,
                    value_set=f"{rt.key}.{f.key}" if f.value_set is not None else None,
                    target=f.target_type,
                    role=f.key if f.target_type is not None else None,
                    cardinality=("exactly-one" if f.key in required else "any")
                    if f.target_type is not None
                    else None,
                )
            )
        types.append(TypeDecl(key=rt.key, identity="by key", fields=tuple(fields)))
    edges = tuple(
        EdgeDecl(key=e.slug, ends=tuple(e.ends), opposes=e.opposes)
        for e in domain.edge_types.values()
    )
    return DomainDeclaration(types=tuple(types), value_sets=value_sets, edges=edges)
