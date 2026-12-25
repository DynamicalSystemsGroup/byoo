"""The kind of every declared name of the tiers, the domain ontology and the pair: exactly a `str`, or a reason.

The reader and its rules are those of `byoo.process.kinds`; this module reads the declarations of assembly with it
(`tier_kinds`, `domain_kinds`, `pair_kinds`). Each check of assembly calls its reader first and, when it finds a
reason, reports those and judges nothing else of its declarations. The reader reads the entries of every collection of
declarations too (an entry that is no declaration is a reason at its place, `Names.entries`), and the parts of a
pairing (an ontology that is none, a name map that is an int).

Elements held: the kind of a declared name as the reasons it belongs to (RR-27 to RR-53, RR-67, RR-72, RR-75, RR-79,
RR-83 and RR-85), over the declarations of DC-1 to DC-11, PC-28, PC-29, PC-35 and CC-2.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from byoo.assembly.reason import Rejection, reason
from byoo.coupling.validate import coupling_kinds
from byoo.process.kinds import EITHER, SETS, Names
from byoo.shown import shown_name
from byoo.tiers import WaiverRule

if TYPE_CHECKING:
    from byoo.assembly.domain import DomainDeclaration
    from byoo.assembly.pair import PairDeclaration
    from byoo.assembly.tiers import TierDeclaration

CHECK1 = "check 1, process ontology, "
CHECK2 = "check 2, domain ontology, "
CHECK3 = "check 3, pair, "


def _names(where: str) -> Names:
    return Names(where, reason)


def tier_kinds(decl: TierDeclaration, where: str = CHECK1) -> tuple[Rejection, ...]:
    """The names of the tiers and the waiver rules that are not exactly a `str`."""
    from byoo.assembly.tiers import TierDecl, TierDeclaration

    w = _names(where)
    if not w.single("RR-72", "tier set", decl, TierDeclaration):
        return tuple(w.out)
    for _, t in w.entries("RR-72", "tier set", "tiers", decl.tiers, TierDecl, EITHER):
        d = f"tier {shown_name(t.name)}"
        w.name("RR-72", d, "name", t.name)
        for what, held in (
            ("blocks", t.blocks),
            ("waivable", t.waivable),
            ("advisory", t.advisory),
        ):
            w.flag("RR-28", d, what, held, True)
    for j, rule in w.entries(
        "RR-27", "tier set", "waiver rules", decl.waiver_rules, WaiverRule, text=True
    ):
        d = f"waiver rule {j}"
        if isinstance(rule, WaiverRule):
            w.name("RR-27", d, "tier", rule.tier)
            for what, value in (
                ("action", rule.action),
                ("justification", rule.justification),
                ("expiry", rule.expiry),
                ("parameter naming the rule", rule.constraint),
                ("parameter naming the record", rule.record),
            ):
                w.name("RR-85", d, what, value, True)
        else:
            w.name("RR-27", d, "tier", rule)
    return tuple(w.out)


def domain_kinds(decl: DomainDeclaration, where: str = CHECK2) -> tuple[Rejection, ...]:
    """The names of the domain declaration that are not exactly a `str`."""
    from byoo.assembly.domain import (
        Completeness,
        Constraint,
        DomainDeclaration,
        EdgeDecl,
        FieldDecl,
        TypeDecl,
    )

    w = _names(where)
    dom = "domain ontology"
    if not w.single("RR-29", dom, decl, DomainDeclaration):
        return tuple(w.out)
    w.text("RR-29", dom, "name", decl.name, True)
    w.text("RR-29", dom, "version", decl.version, True)
    types = [t for _, t in w.entries("RR-29", dom, "types", decl.types, TypeDecl)]
    for t in types:
        d = f"type {shown_name(t.key)}"
        w.name("RR-29", d, "key", t.key)
        w.text("RR-30", d, "identity statement", t.identity, True)
        w.flag("RR-40", d, "shareable", t.shareable)
        w.flag("RR-47", d, "status bearing", t.status_bearing)
        for j, f in w.entries("RR-31", d, "fields", t.fields, FieldDecl):
            w.name("RR-31", d, f"field {j}, key", f.key)
            w.name("RR-31", d, f"field {j}, value kind", f.kind, True)
            w.name("RR-31", d, f"field {j}, value set", f.value_set, True)
            w.name("RR-34", d, f"field {j}, role", f.role, True)
            w.name("RR-35", d, f"field {j}, cardinality", f.cardinality, True)
        w.each("RR-39", d, "scopes", t.scopes)
        w.each("RR-40", d, "identity fields", t.identity_fields)
    for _, e in w.entries("RR-36", dom, "edges", decl.edges, EdgeDecl):
        d = f"edge type {shown_name(e.key)}"
        w.name("RR-36", d, "key", e.key)
        for j, end in enumerate(w.items("RR-36", d, "ends", e.ends)):
            w.pair("RR-36", d, f"end {j}", end, ("first type", "second type"))
        w.name("RR-38", d, "opposite", e.opposes, True)
    for _, c in w.entries("RR-41", dom, "constraints", decl.constraints, Constraint):
        d = f"constraint {shown_name(c.id)}"
        w.name("RR-79", d, "id", c.id)
        w.name("RR-41", d, "kind", c.kind, True)
        w.name("RR-42", d, "tier", c.tier, True)
        w.name("RR-43", d, "sense", c.sense, True)
        w.each("RR-44", d, "types", c.types)
        for j, pair in enumerate(w.items("RR-44", d, "fields", c.fields)):
            w.pair("RR-44", d, f"field {j}", pair, ("type", "field"))
        w.each("RR-44", d, "edge types", c.edge_types)
        if c.reach is not None:
            w.pair("RR-39", d, "reach", c.reach, ("dimension", "member"), last_none_ok=True)
        w.text("RR-41", d, "reason", c.reason, True)
    for _, k in w.entries("RR-45", dom, "completeness", decl.completeness, Completeness):
        d = f"completeness rule {shown_name(k.id)}"
        w.name("RR-79", d, "id", k.id)
        w.name("RR-46", d, "family", k.family, True)
        w.each("RR-45", d, "types", k.types)
        w.name("RR-42", d, "tier", k.tier, True)
    for rr, label, held in (
        ("RR-31", "value set", decl.value_sets),
        ("RR-39", "dimension", decl.dimensions),
    ):
        for key, members in w.mapping(rr, dom, f"{label}s", held):
            if w.name(rr, dom, f"key of {label}s", key):
                w.each(rr, dom, f"{label} {shown_name(key)}", members)
    for what, held in (("template", decl.templates), ("guidance text", decl.guidance)):
        for key, text in w.mapping("RR-32", dom, f"{what}s", held):
            if w.name("RR-32", dom, f"key of {what}s", key):
                w.text("RR-32", dom, f"{what} {shown_name(key)}", text)
    for key, why in w.mapping("RR-41", dom, "exceptions", decl.exceptions):
        if w.name("RR-41", dom, "key of exceptions", key):
            w.text("RR-41", dom, f"exception {shown_name(key)}, reason", why)
    # DC-13: what a domain ontology leaves empty is read as a collection, so that it can be refused by what it holds
    for t in types:
        d = f"type {shown_name(t.key)}"
        w.each("RR-47", d, "status values", t.status_values, EITHER)
        w.name("RR-47", d, "initial status", t.initial_status, True)
    for what, held in (
        ("stages", decl.stages),
        ("signatures", decl.signatures),
        ("roles", decl.roles),
        ("deciders", decl.deciders),
    ):
        w.each("RR-47", dom, what, held, EITHER)
    w.items("RR-47", dom, "permissions", decl.permissions, EITHER)
    return tuple(w.out)


def pair_kinds(pair: PairDeclaration, where: str = CHECK3) -> tuple[Rejection, ...]:
    """The names of the pair declaration (its guards, couplings and name map included) that are not exactly a `str`."""
    from byoo.assembly.pair import Ask, GuardDecl, NameMap, PairDeclaration

    w = _names(where)
    p = "pair"
    out = w.out
    if not w.single("RR-49", p, pair, PairDeclaration):
        return tuple(out)
    if not w.single("RR-83", "name map", pair.names, NameMap, p):
        return tuple(out)
    for j, pr in enumerate(w.items("RR-49", p, "state fields", pair.state_fields)):
        w.pair("RR-49", p, f"process state {j}", pr, ("type", "field"))
    w.each("RR-50", p, "operations", pair.operations, SETS)
    for _, g in w.entries("RR-75", p, "guards", pair.guards, GuardDecl):
        d = f"guard {shown_name(g.name)}"
        w.name("RR-75", d, "name", g.name)
        w.name("RR-75", d, "kind", g.kind)
        w.flag("RR-52", d, "writes", g.writes)
        for j, ask in w.entries("RR-52", d, "asks", g.asks, Ask):
            w.name("RR-52", d, f"ask {j}, question", ask.question, True)
            w.name("RR-51", d, f"ask {j}, check", ask.check, True)
            w.name("RR-53", d, f"ask {j}, status", ask.status, True)
            w.name("RR-53", d, f"ask {j}, status type", ask.status_type, True)
    w.each("RR-67", p, "derived", pair.derived, SETS)
    for key, writers in w.mapping("RR-67", p, "written by", pair.written_by):
        if w.name("RR-67", p, "key of written by", key):
            w.each("RR-67", p, f"writers of {shown_name(key)}", writers)
    for part, held in (
        ("record type part", pair.names.record_types),
        ("check part", pair.names.checks),
        ("tier part", pair.names.tiers),
    ):
        w.mapping(
            "RR-83", "name map", part, held
        )  # the entries are judged one by one by check 3 (RR-83)
    for r in coupling_kinds(pair.couplings):
        out.append(reason(r.id, r.found, where + r.where, r.required))
    return tuple(out)
