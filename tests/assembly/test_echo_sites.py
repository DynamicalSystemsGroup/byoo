"""Every text of the assembly package that echoes a name or a value is shown through `byoo.shown`: whatever name a
declaration holds, the reason is at most the documented bound (`TEXT_BOUND` characters in each of its three parts),
is one printable line (no newline, escape, bidirectional control or lone surrogate is written raw), and holds the
name as the formatter shows it (`shown_name`: escaped, its first 1000 characters and its length when longer).

One case for each echo site of the package: the pair check (RR-48 to RR-55, RR-69 to RR-71, RR-73, RR-75, RR-82,
RR-83 and RR-89, each part of the name map and each place a name stands), the domain check (RR-29 to RR-47, RR-79),
the tier half (RR-26 to RR-28, RR-72, RR-85), the name check (RR-74), the attribute half (RR-81) and the printed
outcome. Each case builds the accepted instance with one hostile name at one place and asserts the reason of that
site; every other reason the case raises is held to the same form. Each site runs two names: the combined text of
the shared catalogue (a newline, an escape, a NUL, direction controls, a C1 control, a line separator, a lone
surrogate and an astral character, then 10^6 characters) and an astral character alone (printable, so shown
unchanged). Each site also shows that the name went through `byoo.shown` (the spy on its escape): a site that writes
the name by code of its own fails there. Every hostile text runs alone once, at the formatter
(`tests/shown/test_shown_echo_differential.py`).
"""

from __future__ import annotations

from dataclasses import replace
from types import MappingProxyType, SimpleNamespace

import pytest
from support.hostile import (
    HOSTILE_TEXTS,
    TAG,
    bypassed,
    combined,
    formatter_spy,
    shown_through_formatter,
)
from test_attributes_check import answered
from test_attributes_check import proc as attributed
from test_check2 import base as domain2
from test_check3 import TIERS, domain, ladder, pair, process, threshold
from test_written_types import base_process

from byoo.assembly import Outcome
from byoo.assembly.attributes import check_attributes
from byoo.assembly.domain import (
    Completeness,
    Constraint,
    EdgeDecl,
    FieldDecl,
    RecordedException,
    TypeDecl,
    check_domain,
)
from byoo.assembly.names import check_names
from byoo.assembly.pair import WHERE as PAIR_WHERE
from byoo.assembly.pair import Ask, GuardDecl, NameMap, _reason_of, check_pair
from byoo.assembly.tiers import TierDecl, TierDeclaration, check_tiers
from byoo.process import (
    Action,
    Attachment,
    Attribute,
    Attribution,
    Citation,
    Direction,
    Effect,
    Exemption,
    PredicateKind,
    Role,
    RoleKind,
    StatusScheme,
    Transition,
)
from byoo.shown import NAME_SHOWN, TEXT_BOUND, shown_name
from byoo.tiers import WaiverRule

NAMES = {"combined": combined(), "astral": HOSTILE_TEXTS["astral"]}
"""The names each site runs (see the docstring)."""


def pr(**kw):
    return replace(pair(), **kw)


def run3(proc=None, dom=None, tiers=TIERS, pr_=None):
    return check_pair(
        proc if proc is not None else base_process(),
        dom if dom is not None else domain(),
        tiers,
        pr_ if pr_ is not None else pair(),
    )


def names3(**kw):
    return pr(names=NameMap(**kw))


def with_constraint(d, id_, **kw):
    return replace(
        d, constraints=tuple(replace(c, **kw) if c.id == id_ else c for c in d.constraints)
    )


def with_action(o, which, **kw):
    return replace(o, actions=tuple(replace(a, **kw) if a.name == which else a for a in o.actions))


def tier(name, blocks=False, waivable=False, advisory=True):
    return TierDecl(name, blocks, waivable, advisory)


# ---- the pair check: each case is (the reason, a function of the hostile name giving the reasons)

PAIR_CASES = {}


def site(label, rr, check_):
    PAIR_CASES[label] = (rr, check_)


for part, known in (("record_types", "T1"), ("checks", "c1"), ("tiers", "t2")):
    site(f"RR-83 {part} source", "RR-83", lambda n, p=part: run3(pr_=names3(**{p: {n: "zz9"}})))
    site(f"RR-83 {part} target", "RR-83", lambda n, p=part: run3(pr_=names3(**{p: {"x": n}})))
    site(
        f"RR-89 {part} source",
        "RR-89",
        lambda n, p=part, k=known: run3(pr_=names3(**{p: {n: k, k: "zz9"}})),
    )
    site(
        f"RR-89 {part} target",
        "RR-89",
        lambda n, p=part, k=known: run3(pr_=names3(**{p: {"x": n, n: "zz9"}})),
    )
    site(
        f"RR-89 {part} onward",
        "RR-89",
        lambda n, p=part, k=known: run3(pr_=names3(**{p: {"x": k, k: n}})),
    )
site(
    "RR-83 two process tiers reach one (the sources)",
    "RR-83",
    lambda n: run3(
        tiers=TierDeclaration((tier(n), tier("t2"), tier("t3")), ()),
        pr_=names3(tiers={n: "u", "t2": "u"}),
    ),
)
site(
    "RR-83 two process tiers reach one (the target)",
    "RR-83",
    lambda n: run3(pr_=names3(tiers={"t1": n, "t2": n})),
)
site(
    "RR-48 unresolved",
    "RR-48",
    lambda n: run3(
        proc=replace(base_process(), status_schemes=(StatusScheme((n,), ("s0",), "s0"),))
    ),
)
site(
    "RR-48 through the map",
    "RR-48",
    lambda n: run3(
        proc=replace(base_process(), status_schemes=(StatusScheme((n,), ("s0",), "s0"),)),
        pr_=names3(record_types={n: "zz9"}),
    ),
)
site(
    "RR-82 unresolved",
    "RR-82",
    lambda n: run3(proc=with_action(base_process(), "a1", writes=(n,))),
)
site(
    "RR-82 through the map",
    "RR-82",
    lambda n: run3(
        proc=with_action(base_process(), "a1", writes=(n,)), pr_=names3(record_types={n: "zz9"})
    ),
)
site("RR-49 type", "RR-49", lambda n: run3(pr_=pr(state_fields=((n, "f2"),))))
site("RR-49 field", "RR-49", lambda n: run3(pr_=pr(state_fields=(("T1", n),))))
site(
    "RR-50 action",
    "RR-50",
    lambda n: run3(
        proc=replace(base_process(), actions=(Action(n, Effect.RECORD, writes=("T1",)),))
    ),
)
site(
    "RR-75 name",
    "RR-75",
    lambda n: run3(pr_=pr(guards=(GuardDecl(n), GuardDecl(n)))),
)
site(
    "RR-75 kind",
    "RR-75",
    lambda n: run3(pr_=pr(guards=(GuardDecl("g1", kind=n), GuardDecl("g1", kind=n)))),
)
site("RR-52 writes name", "RR-52", lambda n: run3(pr_=pr(guards=(GuardDecl(n, writes=True),))))
site(
    "RR-52 writes kind",
    "RR-52",
    lambda n: run3(pr_=pr(guards=(GuardDecl("g1", kind=n, writes=True),))),
)
site(
    "RR-52 question",
    "RR-52",
    lambda n: run3(pr_=pr(guards=(GuardDecl("g1", asks=(Ask(n),)),))),
)
site(
    "RR-52 question under a hostile guard name",
    "RR-52",
    lambda n: run3(pr_=pr(guards=(GuardDecl(n, asks=(Ask("no-such"),)),))),
)
site(
    "RR-51 no check named",
    "RR-51",
    lambda n: run3(pr_=pr(guards=(GuardDecl(n, asks=(Ask("findings-of-check"),)),))),
)
site(
    "RR-51 unresolved check",
    "RR-51",
    lambda n: run3(pr_=pr(guards=(GuardDecl("g1", asks=(Ask("findings-of-check", check=n),)),))),
)
site(
    "RR-51 check through the map",
    "RR-51",
    lambda n: run3(
        pr_=pr(
            guards=(GuardDecl("g1", asks=(Ask("findings-of-check", check=n),)),),
            names=NameMap(checks={n: "zz9"}),
        )
    ),
)
site(
    "RR-53 status",
    "RR-53",
    lambda n: run3(
        pr_=pr(
            guards=(GuardDecl("g1", asks=(Ask("count-by-status", status=n, status_type="T1"),)),)
        )
    ),
)
site(
    "RR-53 the set it is not a member of",
    "RR-53",
    lambda n: run3(
        proc=replace(base_process(), status_schemes=(StatusScheme(("T1",), ("s0", n), "s0"),)),
        pr_=pr(
            guards=(GuardDecl("g1", asks=(Ask("count-by-status", status="zz", status_type="T1"),)),)
        ),
    ),
)
site(
    "RR-73 transition guard",
    "RR-73",
    lambda n: run3(
        proc=replace(
            base_process(),
            transitions=(
                Transition(
                    "t0", "U", "A", PredicateKind.PERSON, "R1", Direction.START, "go", guard=n
                ),
            ),
        )
    ),
)
site(
    "RR-73 transition id",
    "RR-73",
    lambda n: run3(
        proc=replace(
            base_process(),
            transitions=(
                Transition(
                    n, "U", "A", PredicateKind.PERSON, "R1", Direction.START, "go", guard="zz"
                ),
            ),
        )
    ),
)
site(
    "RR-54 tier",
    "RR-54",
    lambda n: run3(dom=with_constraint(domain(), "c3", tier=n)),
)
site(
    "RR-54 rule id",
    "RR-54",
    lambda n: run3(dom=with_constraint(domain(), "c3", id=n, tier="zz")),
)
site(
    "RR-54 the tiers listed",
    "RR-54",
    lambda n: run3(
        dom=with_constraint(domain(), "c3", tier="zz"),
        tiers=TierDeclaration((tier("t1"), tier("t2"), tier(n)), ()),
    ),
)
site(
    "RR-55 rule id",
    "RR-55",
    lambda n: run3(dom=with_constraint(domain(), "c2", id=n, tier="t2")),
)
site(
    "RR-55 tier",
    "RR-55",
    lambda n: run3(
        dom=with_constraint(domain(), "c2", tier=n),
        tiers=TierDeclaration((tier("t1", True, False, False), tier(n), tier("t3")), ()),
    ),
)
site(
    "RR-55 the process tier it is read as",
    "RR-55",
    lambda n: run3(
        dom=with_constraint(domain(), "c2", tier="u"),
        tiers=TierDeclaration((tier(n), tier("t2"), tier("t3")), ()),
        pr_=names3(tiers={n: "u"}),
    ),
)
site(
    "RR-71 second law (its id)",
    "RR-71",
    lambda n: run3(pr_=pr(couplings=(threshold("k1", "c1", "s1"), threshold(n, "c1", "s1")))),
)
site(
    "RR-71 second law (the first's id)",
    "RR-71",
    lambda n: run3(pr_=pr(couplings=(threshold(n, "c1", "s1"), threshold("k2", "c1", "s1")))),
)
site(
    "RR-71 second law (the constraint)",
    "RR-71",
    lambda n: run3(
        dom=with_constraint(domain(), "c1", id=n),
        pr_=pr(guards=(), couplings=(threshold("k1", n, "s1"), threshold("k2", n, "s1"))),
    ),
)
site(
    "RR-69 exemption",
    "RR-69",
    lambda n: run3(
        proc=replace(with_action(base_process(), "a2", name=n), exemptions=(Exemption(n, "s2"),))
    ),
)
site(
    "RR-70 status",
    "RR-70",
    lambda n: run3(proc=replace(with_action(base_process(), "a2", name=n), status_changes=())),
)
site(
    "RR-70 stage",
    "RR-70",
    lambda n: run3(proc=replace(with_action(base_process(), "a6", name=n), transitions=())),
)


# ---- the domain check

DOMAIN_CASES = {}


def dsite(label, rr, make):
    DOMAIN_CASES[label] = (rr, lambda n, m=make: check_domain(m(n, domain2())))


def with_type(d, key, **kw):
    return replace(d, types=tuple(replace(t, **kw) if t.key == key else t for t in d.types))


def add_field(d, field_, type_="T2"):
    t = next(t for t in d.types if t.key == type_)
    return with_type(d, type_, fields=(*t.fields, field_))


def ref(key, target, role="rr", cardinality="any"):
    return FieldDecl(key, "reference", target=target, role=role, cardinality=cardinality)


dsite(
    "RR-29",
    "RR-29",
    lambda n, d: replace(d, types=(*d.types, TypeDecl(n, "by key"), TypeDecl(n, "by key"))),
)
dsite("RR-30", "RR-30", lambda n, d: replace(d, types=(*d.types, TypeDecl(n, None))))
dsite("RR-31 kind", "RR-31", lambda n, d: add_field(d, FieldDecl("f9", n)))
dsite("RR-31 field key", "RR-31", lambda n, d: add_field(d, FieldDecl(n, "bogus")))
dsite(
    "RR-31 type key",
    "RR-31",
    lambda n, d: replace(d, types=(*d.types, TypeDecl(n, "by key", (FieldDecl("f", "bogus"),)))),
)
dsite(
    "RR-31 value set", "RR-31", lambda n, d: add_field(d, FieldDecl("f9", "value-set", value_set=n))
)
dsite(
    "RR-31 value-set field key",
    "RR-31",
    lambda n, d: add_field(d, FieldDecl(n, "value-set", value_set="none")),
)
dsite("RR-32 template", "RR-32", lambda n, d: replace(d, templates={n: "x"}))
dsite("RR-32 guidance", "RR-32", lambda n, d: replace(d, guidance={n: "x"}))
dsite("RR-33 target", "RR-33", lambda n, d: add_field(d, ref("r9", n)))
dsite("RR-33 target twice", "RR-33", lambda n, d: add_field(d, ref("r9", (n, n))))
dsite("RR-33 key", "RR-33", lambda n, d: add_field(d, ref(n, ())))
dsite("RR-33 not a name", "RR-33", lambda n, d: add_field(d, ref(n, 7)))
dsite("RR-33 member not a text", "RR-33", lambda n, d: add_field(d, ref(n, (7,))))
dsite(
    "RR-33 type key in where",
    "RR-33",
    lambda n, d: replace(d, types=(*d.types, TypeDecl(n, "by key", (ref("r9", "zz"),)))),
)
dsite("RR-35", "RR-35", lambda n, d: add_field(d, ref("r9", "T1", cardinality=n)))
dsite("RR-35 key", "RR-35", lambda n, d: add_field(d, ref(n, "T1", cardinality="zz")))
dsite("RR-34 unnamed", "RR-34", lambda n, d: add_field(d, ref(n, "T1", role=None)))
dsite(
    "RR-34 twice",
    "RR-34",
    lambda n, d: add_field(add_field(d, ref("r8", "T1", role=n)), ref("r9", "T1", role=n)),
)
dsite(
    "RR-34 type key",
    "RR-34",
    lambda n, d: replace(d, types=(*d.types, TypeDecl(n, "by key", (ref("r9", "T1", role=None),)))),
)
dsite("RR-37", "RR-37", lambda n, d: replace(d, edges=(*d.edges, EdgeDecl(n, ()))))
dsite(
    "RR-36 first end",
    "RR-36",
    lambda n, d: replace(d, edges=(*d.edges, EdgeDecl("e9", ((n, "T1"),)))),
)
dsite(
    "RR-36 second end",
    "RR-36",
    lambda n, d: replace(d, edges=(*d.edges, EdgeDecl("e9", (("T1", n),)))),
)
dsite(
    "RR-36 edge key",
    "RR-36",
    lambda n, d: replace(d, edges=(*d.edges, EdgeDecl(n, (("T1", "zz"),)))),
)
dsite(
    "RR-38 opposes",
    "RR-38",
    lambda n, d: replace(d, edges=(*d.edges, EdgeDecl("e9", (("T1", "T2"),), opposes=n))),
)
dsite(
    "RR-38 key",
    "RR-38",
    lambda n, d: replace(d, edges=(*d.edges, EdgeDecl(n, (("T1", "T2"),), opposes="zz"))),
)
dsite("RR-39 type scope", "RR-39", lambda n, d: with_type(d, "T2", scopes=(n,)))
dsite(
    "RR-39 type key",
    "RR-39",
    lambda n, d: replace(d, types=(*d.types, TypeDecl(n, "by key", scopes=("zz",)))),
)
dsite("RR-39 reach dimension", "RR-39", lambda n, d: with_constraint(d, "c1", reach=(n, "m1")))
dsite("RR-39 reach member", "RR-39", lambda n, d: with_constraint(d, "c1", reach=("D1", n)))
dsite(
    "RR-39 reach rule id", "RR-39", lambda n, d: with_constraint(d, "c1", id=n, reach=("zz", "m1"))
)
dsite(
    "RR-40 identity field",
    "RR-40",
    lambda n, d: with_type(d, "T2", shareable=True, identity_fields=(n,)),
)
dsite(
    "RR-40 type key",
    "RR-40",
    lambda n, d: replace(
        d, types=(*d.types, TypeDecl(n, "by key", shareable=True, identity_fields=("zz",)))
    ),
)
dsite("RR-41 kind of exception", "RR-41", lambda n, d: replace(d, exceptions={n: "why"}))
dsite(
    "RR-41 constraint kind",
    "RR-41",
    lambda n, d: replace(d, constraints=(*d.constraints, Constraint("c9", n, "t1", "soft"))),
)
dsite(
    "RR-41 constraint kind recorded",
    "RR-41",
    lambda n, d: replace(
        d, constraints=(*d.constraints, Constraint("c9", n, "t1", "soft")), exceptions={n: "why"}
    ),
)
dsite(
    "RR-41 constraint id, no reason of its own",
    "RR-41",
    lambda n, d: replace(
        d,
        constraints=(*d.constraints, Constraint(n, "written-form", "t1", "soft")),
        exceptions={"written-form": "why"},
    ),
)
dsite(
    "RR-41 constraint id, kind outside",
    "RR-41",
    lambda n, d: replace(d, constraints=(*d.constraints, Constraint(n, "zz", "t1", "soft"))),
)
dsite(
    "RR-42 constraint",
    "RR-42",
    lambda n, d: replace(
        d,
        constraints=(
            *d.constraints,
            Constraint(n, "field-presence", None, "soft", ("T1",), (("T1", "f1"),)),
        ),
    ),
)
dsite(
    "RR-42 completeness",
    "RR-42",
    lambda n, d: replace(
        d, completeness=(*d.completeness, Completeness(n, "completeness-coverage", ("T1",), None))
    ),
)
dsite("RR-43 sense", "RR-43", lambda n, d: with_constraint(d, "c2", sense=n))
dsite("RR-43 id", "RR-43", lambda n, d: with_constraint(d, "c2", id=n, sense="zz"))
dsite("RR-44 type", "RR-44", lambda n, d: with_constraint(d, "c1", types=(n,)))
dsite("RR-44 field type", "RR-44", lambda n, d: with_constraint(d, "c1", fields=((n, "f1"),)))
dsite("RR-44 field", "RR-44", lambda n, d: with_constraint(d, "c1", fields=(("T1", n),)))
dsite("RR-44 edge type", "RR-44", lambda n, d: with_constraint(d, "c2", edge_types=(n,)))
dsite("RR-44 id", "RR-44", lambda n, d: with_constraint(d, "c2", id=n, edge_types=("zz",)))
dsite(
    "RR-45 type",
    "RR-45",
    lambda n, d: replace(
        d, completeness=(Completeness("k1", "completeness-coverage", (n,), "t2"),)
    ),
)
dsite(
    "RR-45 id",
    "RR-45",
    lambda n, d: replace(
        d, completeness=(Completeness(n, "completeness-coverage", ("zz",), "t2"),)
    ),
)
dsite(
    "RR-46 family",
    "RR-46",
    lambda n, d: replace(d, completeness=(Completeness("k1", n, ("T1",), "t2"),)),
)
dsite(
    "RR-46 id",
    "RR-46",
    lambda n, d: replace(d, completeness=(Completeness(n, "zz", ("T1",), "t2"),)),
)
dsite(
    "RR-79 constraint",
    "RR-79",
    lambda n, d: replace(
        d,
        constraints=(
            Constraint(n, "field-presence", "t1", "soft", ("T1",), (("T1", "f1"),)),
            Constraint(n, "field-presence", "t1", "soft", ("T1",), (("T1", "f1"),)),
        ),
    ),
)
dsite(
    "RR-79 completeness",
    "RR-79",
    lambda n, d: replace(
        d,
        constraints=(Constraint(n, "field-presence", "t1", "soft", ("T1",), (("T1", "f1"),)),),
        completeness=(Completeness(n, "completeness-coverage", ("T1",), "t2"),),
    ),
)
dsite("RR-47 status values", "RR-47", lambda n, d: with_type(d, "T2", status_values=(n,)))
dsite("RR-47 initial status", "RR-47", lambda n, d: with_type(d, "T2", initial_status=n))
dsite(
    "RR-47 status-bearing",
    "RR-47",
    lambda n, d: replace(d, types=(*d.types, TypeDecl(n, "by key", status_bearing=True))),
)
dsite("RR-47 stage", "RR-47", lambda n, d: replace(d, stages=(n,)))
dsite("RR-47 signature", "RR-47", lambda n, d: replace(d, signatures=(n,)))
dsite("RR-47 role", "RR-47", lambda n, d: replace(d, roles=(n,)))
dsite("RR-47 permission", "RR-47", lambda n, d: replace(d, permissions=(n,)))
dsite("RR-47 decider", "RR-47", lambda n, d: replace(d, deciders=(n,)))


# ---- the tier half, the name check and the attribute half

OTHER_CASES = {
    "RR-72": ("RR-72", lambda n: check_tiers(TierDeclaration((tier(n), tier(n)), ()))),
    "RR-26": ("RR-26", lambda n: check_tiers(TierDeclaration((tier(n, waivable=True),), ()))),
    "RR-27 undeclared": ("RR-27", lambda n: check_tiers(TierDeclaration((tier("t1"),), (n,)))),
    "RR-27 not waivable": (
        "RR-27",
        lambda n: check_tiers(TierDeclaration((tier(n),), (n,))),
    ),
    "RR-28 unsaid, name": (
        "RR-28",
        lambda n: check_tiers(TierDeclaration((TierDecl(n, None, True, False),), (n,))),
    ),
    "RR-85 a second rule": (
        "RR-85",
        lambda n: check_tiers(TierDeclaration((tier(n, waivable=True),), (n, n))),
    ),
    "RR-85 a rule by its tier alone": (
        "RR-85",
        lambda n: check_tiers(TierDeclaration((tier(n, waivable=True),), (n,)), process()),
    ),
    "RR-85 an action not declared": (
        "RR-85",
        lambda n: check_tiers(
            TierDeclaration(
                (tier("t2", waivable=True),), (WaiverRule("t2", n, "j", None, "r", "c"),)
            ),
            process(),
        ),
    ),
    "RR-85 a rule for a hostile tier": (
        "RR-85",
        lambda n: check_tiers(
            TierDeclaration(
                (tier(n, waivable=True),), (WaiverRule(n, "a7", None, None, "r", "c"),)
            ),
            process(),
        ),
    ),
    "RR-85 a justification not declared": (
        "RR-85",
        lambda n: check_tiers(
            TierDeclaration(
                (tier("t2", waivable=True),), (WaiverRule("t2", "a7", n, None, "r", "c"),)
            ),
            process(),
        ),
    ),
    "RR-85 an expiry not declared": (
        "RR-85",
        lambda n: check_tiers(
            TierDeclaration(
                (tier("t2", waivable=True),), (WaiverRule("t2", "a7", "j", n, "r", "c"),)
            ),
            process(),
        ),
    ),
    "RR-85 a justification not required": (
        "RR-85",
        lambda n: check_tiers(
            TierDeclaration(
                (tier("t2", waivable=True),), (WaiverRule("t2", n, n, None, "r", "c"),)
            ),
            replace(
                process(),
                actions=(
                    Action(
                        n, Effect.PROCESS_RECORD, attachments=(Attachment(n, Attribution.OPTIONAL),)
                    ),
                ),
            ),
        ),
    ),
    "RR-85 a justification that does not land": (
        "RR-85",
        lambda n: check_tiers(
            TierDeclaration(
                (tier("t2", waivable=True),), (WaiverRule("t2", n, n, None, "r", "c"),)
            ),
            replace(
                process(),
                actions=(
                    Action(
                        n, Effect.PROCESS_RECORD, attachments=(Attachment(n, Attribution.REQUIRED),)
                    ),
                ),
            ),
        ),
    ),
    "RR-74 role": (
        "RR-74",
        lambda n: check_names(
            replace(process(), roles=(Role(n, RoleKind.PERSON), Role(n, RoleKind.MACHINE)))
        ),
    ),
    "RR-74 stage": ("RR-74", lambda n: check_names(replace(process(), stages=(n, n)))),
    "RR-74 action": (
        "RR-74",
        lambda n: check_names(
            replace(process(), actions=(Action(n, Effect.READ), Action(n, Effect.READ)))
        ),
    ),
    "RR-81 kind": (
        "RR-81",
        lambda n: check_attributes(
            attributed(*answered(), Attribute("x", "y", (Citation(n, ("R1",)),))), TIERS
        ),
    ),
    "RR-81 names": (
        "RR-81",
        lambda n: check_attributes(
            attributed(*answered(), Attribute("x", "y", (Citation("role", (n,)),))), TIERS
        ),
    ),
    "RR-81 attachment names": (
        "RR-81",
        lambda n: check_attributes(
            attributed(*answered(), Attribute("x", "y", (Citation("attachment", ("a1", n)),))),
            TIERS,
        ),
    ),
    "RR-81 wrong number of names": (
        "RR-81",
        lambda n: check_attributes(
            attributed(*answered(), Attribute("x", "y", (Citation("role", (n, n)),))), TIERS
        ),
    ),
    "RR-81 key": (
        "RR-81",
        lambda n: check_attributes(
            attributed(*answered(), Attribute(n, "y", (Citation("role", ("zz",)),))), TIERS
        ),
    ),
    "RR-81 tier": (
        "RR-81",
        lambda n: check_attributes(
            attributed(*answered(), Attribute("x", "y", (Citation("tier", (n,)),))), TIERS
        ),
    ),
}


# ---- the printed outcome


def outcome_lines(n: str) -> list[str]:
    ex = RecordedException(n, n, (n,), ((n, n),))
    return str(Outcome((), (), None, (ex,))).split("\n")


# ---- the assertions

# more of the long name than a name shows: its first NAME_SHOWN characters as written, the hostile head of the
# combined name (each character `str.isprintable` rejects written as `ascii` writes it) and then its run of "n"
_WRITTEN_HEAD = "".join(c if c.isprintable() else ascii(c)[1:-1] for c in combined("long"))
LONG_RUN = "n" * (NAME_SHOWN - len(_WRITTEN_HEAD) + 1)
PAIR_CASES = MappingProxyType(
    PAIR_CASES
)  # filled once, by the registrations above: a later one raises
DOMAIN_CASES = MappingProxyType(
    DOMAIN_CASES
)  # filled once, by the registrations above: a later one raises
ALL = {**{k: v for k, v in PAIR_CASES.items()}, **DOMAIN_CASES, **OTHER_CASES}
HOSTILE = pytest.mark.parametrize("hostile", list(NAMES), ids=list(NAMES))


def hold_the_form(reasons) -> None:
    for r in reasons:
        for part in (r.found, r.where, r.required):
            assert len(part) <= TEXT_BOUND, (r.id, len(part))
        text = str(r)
        assert text.isprintable(), (r.id, ascii(text[:300]))


@pytest.mark.parametrize("label", list(ALL))
@HOSTILE
def test_the_reason_at_a_site_is_bounded_one_line_and_shows_the_name(label, hostile):
    rr, make = ALL[label]
    name = NAMES[hostile]
    reasons = make(name)
    hold_the_form(reasons)
    sited = [r for r in reasons if r.id == rr]
    assert sited, f"{rr} not raised: {sorted({r.id for r in reasons})}"
    shown = shown_name(name)
    assert any(shown in r.found or shown in r.where or shown in r.required for r in sited), (
        label,
        [ascii(str(r)[:200]) for r in sited],
    )
    # a name appears only as a name is shown (its first 1000 characters and its length), in every part
    for r in sited:
        assert all(LONG_RUN not in part for part in (r.found, r.where, r.required)), (label, r.id)


def coupling_reason(name):
    """A reason of `byoo.coupling` whose three texts hold `name`, as the pair check is handed it."""
    return SimpleNamespace(id="RR-56", found=f"a {name}", where=f"coupling {name}", required=name)


def _sited(rr, make):
    """The sited reasons' parts (the spy marks a reason's id too: the formatter shows it)."""

    def places(n):
        sited = [r for r in make(n) if str.replace(r.id, TAG, "") == rr]
        assert sited, rr
        return [(p, n) for r in sited for p in (r.found, r.where, r.required)]

    return places


def _coupled(n):
    fake = coupling_reason(n)
    r = _reason_of(fake)
    return [(r.found, fake.found), (r.where, PAIR_WHERE + fake.where), (r.required, fake.required)]


ROUTES = {
    **{label: _sited(rr, make) for label, (rr, make) in ALL.items()},
    "the printed outcome": lambda n: [(line, n) for line in outcome_lines(n)],
    "a reason of the coupling check": _coupled,
}
"""Each site, as the places it shows a caller's text in (the sited reason's three parts, the printed lines, each
part of a coupling reason) with the text each must show."""


@pytest.mark.parametrize("label", list(ROUTES))
def test_the_name_at_a_site_is_shown_through_the_formatter(label, monkeypatch):
    """Each place (each part, each line) holds the name only as `byoo.shown` returned it (the spy marks it), and one
    place at least shows it: a site that wrote the name by code of its own, or put it raw into a text the formatter
    then showed whole, fails here, whatever else it showed through the formatter (the full set of hostile texts
    runs only at the formatter)."""
    formatter_spy(monkeypatch)
    places = ROUTES[label](NAMES["combined"])
    assert [ascii(p[:300]) for p, text in places if bypassed(p, text)] == [], label
    assert any(shown_through_formatter(p, text) for p, text in places), label


@HOSTILE
def test_the_printed_outcome_is_bounded_and_one_line_per_exception(hostile):
    name = NAMES[hostile]
    lines = outcome_lines(name)
    assert all(l.isprintable() for l in lines), [ascii(l[:200]) for l in lines]
    assert all(len(l) <= TEXT_BOUND for l in lines), [len(l) for l in lines]
    assert any(shown_name(name) in l for l in lines)


def test_the_exceptions_a_declaration_records_are_one_bounded_line_each_however_many_rules_use_them():
    """The names in a line are shown one by one, and the line as a whole is held to the bound."""
    ids = tuple(f"{'c' * 1000}{i}" for i in range(3000))
    ex = RecordedException("written-form", "why", ids, tuple((i, "because") for i in ids))
    lines = str(Outcome((), (), None, (ex,))).split("\n")
    assert (
        len(lines) == 3000 + 2
    )  # the kind, one per rule, and the line that says whether check 3 ran
    assert all(len(line) <= TEXT_BOUND for line in lines), max(map(len, lines))
    assert lines[0].startswith("exception recorded: written-form (why); used by " + "c" * 1000)


@HOSTILE
def test_a_reason_of_the_coupling_check_is_held_to_the_same_form(hostile):
    """The pair check turns a reason of `byoo.coupling` into its own: whatever that text holds, the reason is
    bounded and one printable line."""
    name = NAMES[hostile]
    reason = _reason_of(coupling_reason(name))
    hold_the_form([reason])


# ---- every part holds to the bound when several 10^6-character names stand in it together

DISTINCT = [chr(ord("a") + i) * 10**6 for i in range(8)]  # eight names that share no prefix


def several_rr89():
    a, b, c = DISTINCT[:3]
    return run3(pr_=names3(record_types={a: b, b: c}))


def several_rr71():
    a, b, k1, t1, t2 = DISTINCT[:5]
    d = with_constraint(domain(), "c1", id=k1)
    laws = (threshold(a, k1, "s1", type_=t1), ladder(b, k1, [("s0", None)], type_=t2))
    return run3(dom=d, pr_=pr(guards=(), couplings=laws))


def several_rr40():
    names = tuple(DISTINCT[:5])
    return check_domain(with_type(domain2(), "T2", shareable=True, identity_fields=names))


def several_rr81():
    key, kind, x, y, z = DISTINCT[:5]
    cite = Citation(kind, (x, y, z))
    return check_attributes(attributed(*answered(), Attribute(key, "y", (cite,))), TIERS)


@pytest.mark.parametrize(
    ("rr", "make"),
    [
        ("RR-89", several_rr89),
        ("RR-71", several_rr71),
        ("RR-40", several_rr40),
        ("RR-81", several_rr81),
    ],
)
def test_a_part_with_several_long_names_is_cut_to_the_bound(rr, make):
    """Each name is shown as a name (1000 characters and its length), five names are over 4000 characters together,
    and every part of every reason is held to the bound all the same."""
    got = [r for r in make() if r.id == rr]
    assert got, rr
    longest = max(len(part) for r in got for part in (r.found, r.where, r.required))
    assert longest <= TEXT_BOUND and longest > 3000, (rr, longest)  # the cut was needed, and made
    assert all(str(r).isprintable() for r in got)


# ---- a set as the target of a reference: its names, in sorted order

SET_TARGETS = [
    ({"T2", "T1"}, "`{'T1', 'T2'}`"),
    (frozenset({"b", "a", "c"}), "`frozenset({'a', 'b', 'c'})`"),
    (set(), "`set()`"),
    ({"x\ny"}, "`{'x\\ny'}`"),
]


@pytest.mark.parametrize(("target", "shown"), SET_TARGETS)
def test_a_set_as_the_target_of_a_reference_shows_its_names_in_sorted_order(target, shown):
    """RR-33: the text of an unordered target no longer depends on the hash seed (the old text was the set's own
    ``repr``, whose order does)."""
    got = [r for r in check_domain(add_field(domain2(), ref("r9", target))) if r.id == "RR-33"]
    assert [r.found for r in got] == [f"reference `r9` naming {shown}, which is not a type name"]
