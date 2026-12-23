"""Check 3 of assembly: is a process ontology compatible with a domain ontology? (AX-15 to AX-20, with the amendments RR-71, RR-73, RR-82 and RR-83)

The check runs only on a process ontology and a domain ontology that checks 1 and 2 have accepted (the
composing entry decides that); it judges the pair. It reads the two ontologies, the tiers (`TierDeclaration`)
and a `PairDeclaration` for what a pairing declares beside them: the fields listed as process state (PC-2),
the operations the domain side supplies (PC-13), the guards and readers and what they ask of the domain
(PC-11, PC-17 to PC-19), the coupling constraints (CC-2), the derived values with the actions that write
them (CC-6) and the name map (PC-35). It judges form and not policy, and every reason found is reported, not
the first.

The name map (PC-35). The names the process side uses for things of the domain side (the record types an
action may write and the status-bearing types; the checks a guard or reader names; the process side's tiers)
are read through the pairing's `NameMap`, one partial mapping per kind: a name with an entry is read only as
its target, a name with none as itself, and no map is the identity. RR-48, RR-51, RR-54, RR-55 and RR-82
read through it; a name that does not resolve and has no entry is refused with the found part
`unresolved name X (no mapping)`. RR-83 refuses an entry whose target is no name of its kind on the domain
side, and two process tiers that reach one domain tier. The X_P fields (PC-2) and the couplings (CC-2) are
written in the names of the side they are checked against and are not read through the map.

The reasons RR-56 to RR-68 are those of `byoo.coupling.validate` (R-5 of WP5c): this check builds the facts a
declaration is read against and calls it, and adds no rule of its own for them. RR-71 is its own: the
evaluator reads at most one law of a kind on a domain constraint and one status type for them all.

Limits of what the structures hold. An action does not name a record type, nor a status change, so RR-70
asks only that some status change (or some transition) is declared for an action that changes a status (or a
stage). A record-changing action is one with the effect `record`; the actions that change a status or a
stage are the engine's, and AX-20 covers them. The domain checks a guard may name are the constraints and
the completeness rules the domain declares; a completeness rule is a domain constraint of the soft sense for
a law that acts on it.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field

from byoo.assembly.domain import DomainDeclaration
from byoo.assembly.kinds import pair_kinds
from byoo.assembly.reason import Rejection, reason
from byoo.assembly.tiers import TierDeclaration
from byoo.coupling import (
    KINDS,
    Coupling,
    Facts,
    OwnConstraint,
    StatusSet,
    verify_couplings,
)
from byoo.coupling import TierSet as CouplingTiers
from byoo.process import Effect, ProcessOntology
from byoo.shown import joined, shown_list, shown_name, shown_names
from byoo.shown import quoted as _q

WHERE = "check 3, pair, "
QUESTIONS = ("findings-of-check", "findings-of-scope", "count-by-status", "finding-at-severity")


@dataclass(frozen=True)
class Ask:
    """One question a guard or reader puts to the domain side (PC-18, PC-19)."""

    question: str | None
    check: str | None = None
    status: str | None = None
    status_type: str | None = None


@dataclass(frozen=True)
class GuardDecl:
    """A guard (PC-17) or a reader (PC-11) and what it asks of the domain side."""

    name: str
    kind: str = "guard"
    asks: tuple[Ask, ...] = ()
    writes: bool = False


@dataclass(frozen=True)
class NameMap:
    """PC-35: the pairing's name map, in three partial parts, each from a process name to a domain name:
    `record_types` (written and status-bearing types), `checks` (the checks guards and readers name) and
    `tiers` (the process side's tier names to the tier names the domain's rules carry). Empty is the identity."""

    record_types: Mapping[str, str] = field(default_factory=dict)
    checks: Mapping[str, str] = field(default_factory=dict)
    tiers: Mapping[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class PairDeclaration:
    """What check 3 reads beside the two ontologies and the tiers."""

    state_fields: tuple[tuple[str, str], ...] = ()
    operations: frozenset[str] = frozenset()
    guards: tuple[GuardDecl, ...] = ()
    couplings: tuple[Coupling, ...] = ()
    derived: frozenset[str] = frozenset()
    written_by: Mapping[str, tuple[str, ...]] = field(default_factory=dict)
    names: NameMap = field(default_factory=NameMap)


def _named(tier: object) -> bool:
    """Whether a tier a rule carries names one: not none, and not blank where it is a text. `str.strip` is the
    text's own, so that a subclass of `str` runs no method of its own."""
    return tier is not None and (bool(str.strip(tier)) if issubclass(type(tier), str) else True)


def _unresolved(name: str) -> str:
    return f"unresolved name {shown_name(name)} (no mapping)"


def _readable(source: object, target: object) -> bool:
    """Whether an entry of the name map can be judged: both its ends are names, exactly a `str`, so that no method
    of an end's own runs when the check compares it, looks it up or puts it in a set. An entry with an end that is
    not is refused (RR-83) and read no further."""
    return type(source) is str and type(target) is str


def _usable(mapping: Mapping) -> dict:
    """The entries of one part of the name map that can be judged (`_readable`)."""
    return {s: t for s, t in mapping.items() if _readable(s, t)}


def _reason_of(r) -> Rejection:
    """A reason of byoo.coupling as an assembly reason (the one place that reads its id field)."""
    return reason(r.id, r.found, WHERE + r.where, r.required)


def facts_of(
    process: ProcessOntology,
    domain: DomainDeclaration,
    tiers: TierDeclaration,
    pair: PairDeclaration = PairDeclaration(),
) -> Facts:
    """What a coupling declaration is read against, built from the two ontologies, the tiers and the pair:
    the status sets by type, the tiers (strictest first), the domain constraints with their own tier and
    sense, and the derived values with the actions that write them."""
    own = {c.id: OwnConstraint(c.tier or "", c.sense or "soft") for c in domain.constraints} | {
        k.id: OwnConstraint(k.tier or "", "soft") for k in domain.completeness
    }
    return Facts(
        statuses={
            t: StatusSet(tuple(s.values)) for s in process.status_schemes for t in s.record_types
        },
        tiers=CouplingTiers(tuple(dict.fromkeys(t.name for t in tiers.tiers))),
        constraints=own,
        derived=pair.derived,
        written_by=pair.written_by,
    )


def check_pair(
    process: ProcessOntology,
    domain: DomainDeclaration,
    tiers: TierDeclaration,
    pair: PairDeclaration = PairDeclaration(),
) -> tuple[Rejection, ...]:
    """Every reason the pair is refused, in the order of the requirements; empty when it is accepted."""
    wrong = pair_kinds(pair)
    if wrong:  # a name, flag or text of the wrong kind is the reason: no other is asked of it
        return wrong
    out: list[Rejection] = []

    def reject(rr: str, found: str, where: str, required: str) -> None:
        out.append(reason(rr, found, WHERE + where, required))

    domain_types = {t.key: {f.key for f in t.fields} for t in domain.types}
    actions = {a.name: a for a in process.actions}
    sets = {t: s.values for s in process.status_schemes for t in s.record_types}
    supplied = {g.name for g in pair.guards}
    checks = {c.id for c in domain.constraints} | {k.id for k in domain.completeness}
    tier_by_name = {t.name: t for t in tiers.tiers}
    given = pair.names
    names = NameMap(*(_usable(m) for m in (given.record_types, given.checks, given.tiers)))
    rule_tiers = {c.tier for c in domain.constraints} | {k.tier for k in domain.completeness}
    rule_tiers = {t for t in rule_tiers if _named(t)}

    def found_type(t: str, what: str) -> str:
        """The found part for a process type name that does not resolve through the map."""
        if t in names.record_types:
            target = names.record_types[t]
            return f"{what} {_q(t)}, read through the name map as {_q(target)}, which the domain ontology does not declare"
        return _unresolved(t)

    # AX-15: the name map's entries have targets (RR-83)
    parts = (
        ("record type", given.record_types, set(domain_types), "a record type the domain declares"),
        ("check", given.checks, checks, "a check the domain offers"),
        ("tier", given.tiers, rule_tiers, "a tier one of the domain's rules carries"),
    )
    for part, mapping, targets, kind in parts:
        for source, target in mapping.items():
            if not _readable(source, target):
                reject(
                    "RR-83",
                    f"the entry {_q(source)} -> {_q(target)}, which is not a pair of names "
                    "(an end of it is not exactly a str)",
                    f"name map, {part} part, {shown_name(source)}",
                    "every target a name of its kind on the domain side; one process tier per domain tier",
                )
            elif target not in targets:
                reject(
                    "RR-83",
                    f"the entry {_q(source)} -> {_q(target)}, whose target is not {kind}",
                    f"name map, {part} part, {shown_name(source)}",
                    "every target a name of its kind on the domain side; one process tier per domain tier",
                )
    # AX-15: the name map is idempotent (RR-89): no target is itself the source of an entry that sends it elsewhere
    for part, mapping in (
        ("record type", names.record_types),
        ("check", names.checks),
        ("tier", names.tiers),
    ):
        for source, target in mapping.items():
            onward = mapping.get(target, target)
            if onward != target:
                reject(
                    "RR-89",
                    f"the entry {_q(source)} -> {_q(target)} and the entry {_q(target)} -> {_q(onward)}: "
                    f"{_q(target)} is both a target and a source, so reading it through the map twice "
                    "differs from reading it once",
                    f"name map, {part} part, {shown_name(source)}",
                    "an idempotent name map: no target of an entry is the source of an entry that sends it elsewhere",
                )
    reached: dict[str, list[str]] = {}
    for t in tiers.tiers:
        reached.setdefault(names.tiers.get(t.name, t.name), []).append(t.name)
    for target, sources in reached.items():
        if len(sources) > 1 and any(s in names.tiers for s in sources):
            reject(
                "RR-83",
                f"the process tiers {shown_names(sources, ', ')} all read as the domain tier {_q(target)}",
                f"name map, tier part, {shown_name(target)}",
                "every target a name of its kind on the domain side; one process tier per domain tier",
            )

    # AX-15: process names exist in the domain (RR-48, RR-49, RR-82)
    for s in process.status_schemes:
        for t in s.record_types:
            if names.record_types.get(t, t) not in domain_types:
                reject(
                    "RR-48",
                    found_type(t, "status-bearing type"),
                    f"process declaration of type {shown_name(t)}",
                    "every status-bearing type a declared domain type, as written or through the name map",
                )
    for a in process.actions:
        for t in a.writes:
            if names.record_types.get(t, t) not in domain_types:
                reject(
                    "RR-82",
                    found_type(t, "written type"),
                    f"action {shown_name(a.name)}, written type {shown_name(t)}",
                    "every written type a declared domain type, as written or through the name map",
                )
    for t, f in pair.state_fields:
        if f not in domain_types.get(t, set()):
            reject(
                "RR-49",
                f"field {_q(f)} of type {_q(t)} listed as process state, not a field of the type",
                f"process-state listing of {shown_name(t)}.{shown_name(f)}",
                "a field the domain type has",
            )

    # AX-16: actions have operations (RR-50)
    for a in process.actions:
        if a.effect == Effect.RECORD and a.name not in pair.operations:
            reject(
                "RR-50",
                f"action {_q(a.name)} that changes a record and has no operation on the domain side",
                f"action {shown_name(a.name)}",
                "one domain operation per such action",
            )

    # AX-17: guards and readers ask what the domain offers (RR-51 to RR-53)
    named: set[str] = set()
    allowed_by_type: dict[
        str | None, tuple[tuple, frozenset]
    ] = {}  # the statuses of a type, or of all: read once

    allowed_text: dict[str | None, str] = {}  # the statuses of a type, as a reason says them

    def allowed_statuses(status_type: str | None) -> tuple[tuple, frozenset]:
        if status_type not in allowed_by_type:
            values = (
                sets.get(status_type, ())
                if status_type is not None
                else tuple(v for values in sets.values() for v in values)
            )
            allowed_by_type[status_type] = (values, frozenset(values))
        return allowed_by_type[status_type]

    for g in pair.guards:
        if g.name in named:
            reject(
                "RR-75",
                f"a second {shown_name(g.kind)} supplied under the name {_q(g.name)}",
                f"{shown_name(g.kind)} {shown_name(g.name)}",
                "guard and reader names unique",
            )
        named.add(g.name)
        where = f"{shown_name(g.kind)} {shown_name(g.name)}"
        if g.writes:
            reject(
                "RR-52",
                f"{shown_name(g.kind)} {_q(g.name)} that writes",
                where,
                "only the permitted questions, read only",
            )
        for ask in g.asks:
            if ask.question not in QUESTIONS:
                reject(
                    "RR-52",
                    f"{shown_name(g.kind)} {_q(g.name)} asking {_q(ask.question)}",
                    where,
                    f"only the permitted questions ({', '.join(QUESTIONS)}), read only",
                )
            if ask.question == "findings-of-check" and ask.check is None:
                reject(
                    "RR-51",
                    f"{shown_name(g.kind)} {_q(g.name)} asking for the findings of a check and naming none",
                    where,
                    "a domain check the domain ontology offers",
                )
            elif ask.check is not None and names.checks.get(ask.check, ask.check) not in checks:
                found = (
                    f"{shown_name(g.kind)} {_q(g.name)} naming the check {_q(ask.check)}, read through the name map "
                    f"as {_q(names.checks[ask.check])}"
                    if ask.check in names.checks
                    else _unresolved(ask.check)
                )
                reject(
                    "RR-51",
                    found,
                    where,
                    "a domain check the domain ontology offers, as named or through the name map",
                )
            if ask.status is not None:
                allowed, members = allowed_statuses(ask.status_type)
                if ask.status not in members:
                    # said once for the type, not once for each finding
                    if ask.status_type not in allowed_text:
                        allowed_text[ask.status_type] = shown_list(allowed)
                    reject(
                        "RR-53",
                        f"{shown_name(g.kind)} {_q(g.name)} asking under status {_q(ask.status)}",
                        where,
                        f"a member of the set {allowed_text[ask.status_type]}",
                    )

    for what, items in (
        ("transition", process.transitions),
        ("status change", process.status_changes),
    ):
        for item in items:
            if item.guard is not None and item.guard not in supplied:
                reject(
                    "RR-73",
                    f"guard {_q(item.guard)} named by {what} {_q(item.id)}, which the pairing does not supply",
                    f"{what} {shown_name(item.id)}",
                    "a guard the pairing supplies",
                )

    # AX-18: tiers agree across the two sides (RR-54, RR-55), the domain tier read back through the map
    declared_tiers = None  # the tiers the process side declares, as a reason says them, read once

    judged = [(c.id, c.tier, c.sense, "constraint") for c in domain.constraints]
    judged += [(k.id, k.tier, None, "completeness rule") for k in domain.completeness]
    for id_, tier, sense, what in judged:
        if not _named(tier):
            continue  # no tier is RR-42 of check 2
        sources = reached.get(tier, [])
        declared = tier_by_name.get(sources[0]) if sources else None
        if declared is None:
            if declared_tiers is None:
                declared_tiers = joined(tier_by_name)
            reject(
                "RR-54",
                _unresolved(tier),
                f"{what} {shown_name(id_)}",
                f"a tier of the process side, as named or through the name map ({declared_tiers})",
            )
        elif sense == "hard" and not (declared.blocks and not declared.waivable):
            through = f" (the process tier {_q(declared.name)})" if declared.name != tier else ""
            reject(
                "RR-55",
                f"hard constraint {_q(id_)} with tier {_q(tier)}{through}, declared "
                + ("waivable" if declared.waivable else "not blocking"),
                f"constraint {shown_name(id_)}",
                "a tier declared blocking and not waivable",
            )

    # AX-19: coupling constraints (RR-56 to RR-68 through byoo.coupling, RR-71)
    facts = facts_of(process, domain, tiers, pair)
    out.extend(_reason_of(r) for r in verify_couplings(pair.couplings, facts))
    laws: dict[tuple[str, str], list[Coupling]] = {}
    for c in pair.couplings:
        if c.kind in KINDS:
            laws.setdefault((c.constraint, c.kind), []).append(c)
    for (constraint, kind), same in laws.items():
        for second in same[1:]:
            reject(
                "RR-71",
                f"a second {kind} law {_q(second.id)} on {_q(constraint)} (first {_q(same[0].id)})",
                f"coupling constraint {shown_name(second.id)}",
                "one law of each kind per domain constraint",
            )
    for constraint in {c for c, _ in laws}:
        a, b = (laws.get((constraint, k), [None])[0] for k in ("threshold", "ladder"))
        if a is not None and b is not None and a.status_type != b.status_type:
            reject(
                "RR-71",
                f"threshold {_q(a.id)} reading the status of {_q(a.status_type)} and ladder "
                f"{_q(b.id)} reading the status of {_q(b.status_type)} on {_q(constraint)}",
                f"coupling constraint {shown_name(b.id)}",
                "one status-bearing type read by every law on a domain constraint",
            )

    # AX-20: closure, the part decidable from the declarations (RR-69, RR-70)
    for x in process.exemptions:
        a = actions.get(x.action)
        if a is not None and a.effect in (Effect.STATUS, Effect.STAGE):
            reject(
                "RR-69",
                f"an exemption naming action {_q(x.action)}, declared to change a {a.effect.value}",
                f"exemption for {shown_name(x.action)}",
                "an action declared to change a record only",
            )
    for a in process.actions:
        if a.effect == Effect.STATUS and not process.status_changes:
            reject(
                "RR-70",
                f"action {_q(a.name)} declared to change a status and no declared status change",
                f"action {shown_name(a.name)}",
                "a declared change for every such action",
            )
        if a.effect == Effect.STAGE and not process.transitions:
            reject(
                "RR-70",
                f"action {_q(a.name)} declared to change a stage and no declared transition",
                f"action {shown_name(a.name)}",
                "a declared change for every such action",
            )
    return tuple(out)
