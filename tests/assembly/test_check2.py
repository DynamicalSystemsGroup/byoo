"""WP5c R-17: check 2 of assembly, the domain ontology (AX-8 to AX-14, RR-29 to RR-47).

One test per reason, named by it and by the broken instance (`BI-n` of docs/contracts/assembly-checks.md)
that raises it. Each broken instance is a well-formed base declaration with one change, so the test
asserts that the reason named is the only one raised.
"""

from dataclasses import replace
from pathlib import Path

from rdflib import Namespace

from byoo.assembly.domain import (
    Completeness,
    Constraint,
    DomainDeclaration,
    EdgeDecl,
    FieldDecl,
    TypeDecl,
    check_domain,
    declaration_from,
)
from byoo.assembly.reason import Rejection
from byoo.domain import load_domain

ROOT = Path(__file__).resolve().parents[2]
SHELF = ROOT / "tests/domain/data/shelf.ttl"
SCAT_TTL = ROOT / "packages/scat-tools/ontology/scat.ttl"


def base() -> DomainDeclaration:
    """A well-formed declaration in neutral names: two types, a value set, an edge, a scope, rules."""
    t1 = TypeDecl(
        key="T1",
        identity="by key",
        fields=(
            FieldDecl("f1", "text"),
            FieldDecl("f2", "value-set", value_set="vs1"),
            FieldDecl("r1", "reference", target="T2", role="owner", cardinality="exactly-one"),
            FieldDecl("r2", "reference", target="T2", role="peer", cardinality="any"),
        ),
        scopes=("D1",),
    )
    t2 = TypeDecl(key="T2", identity="by key", fields=(FieldDecl("f1", "text"),))
    return DomainDeclaration(
        types=(t1, t2),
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
                tier="t1",
                sense="hard",
                types=("T1",),
                fields=(("T1", "f1"),),
                reach=("D1", "m1"),
            ),
            Constraint("c2", "edge-ends", tier="t2", sense="soft", edge_types=("e1",)),
        ),
        completeness=(Completeness("k1", "completeness-coverage", types=("T1", "T2"), tier="t2"),),
        templates={"T1": "template text"},
        guidance={"T2": "guidance text"},
    )


def ids(reasons: tuple[Rejection, ...]) -> set[str]:
    return {r.id for r in reasons}


def only(decl: DomainDeclaration, rr: str) -> tuple[Rejection, ...]:
    reasons = check_domain(decl)
    assert ids(reasons) == {rr}, [str(r) for r in reasons]
    return reasons


def with_type(decl: DomainDeclaration, key: str, **changes) -> DomainDeclaration:
    types = tuple(replace(t, **changes) if t.key == key else t for t in decl.types)
    return replace(decl, types=types)


def test_base_is_accepted():
    assert check_domain(base()) == ()


def test_message_form_names_found_where_required():
    r = only(with_type(base(), "T1", identity=None), "RR-30")[0]
    text = str(r)
    assert text.startswith("RR-30: found ")
    assert "check 2, domain ontology" in r.where and "T1" in r.where
    assert "; required " in text


def test_rr29_bi30_repeated_type_key():
    """Elements: AX-8."""
    decl = replace(base(), types=base().types + (TypeDecl(key="T1", identity="by key"),))
    reasons = only(decl, "RR-29")
    assert len(reasons) == 1 and "T1" in reasons[0].where


def test_rr30_bi31_type_with_no_identity():
    """Elements: AX-8."""
    only(with_type(base(), "T2", identity=None), "RR-30")
    only(with_type(base(), "T2", identity="  "), "RR-30")


def test_rr31_bi32_field_with_foreign_kind_or_undeclared_value_set():
    """Elements: AX-8."""
    t1 = base().types[0]
    kind = replace(
        base(),
        types=(replace(t1, fields=t1.fields + (FieldDecl("f9", "number"),)),) + base().types[1:],
    )
    only(kind, "RR-31")
    undeclared = FieldDecl("f9", "value-set", value_set="vs9")
    only(with_type(base(), "T1", fields=t1.fields + (undeclared,)), "RR-31")
    empty = replace(base(), value_sets={"vs1": ("a", "b"), "vs0": ()})
    t = replace(empty.types[0], fields=t1.fields + (FieldDecl("f9", "value-set", value_set="vs0"),))
    only(replace(empty, types=(t,) + empty.types[1:]), "RR-31")


def test_rr32_bi33_template_for_undeclared_type():
    """Elements: AX-8."""
    only(replace(base(), templates={"T7": "t"}), "RR-32")
    only(replace(base(), guidance={"T7": "g"}), "RR-32")


def test_rr33_bi34_dangling_type_reference():
    """Elements: AX-9."""
    t1 = base().types[0]
    ref = FieldDecl("r3", "reference", target="T9", role="far", cardinality="any")
    reasons = only(with_type(base(), "T1", fields=t1.fields + (ref,)), "RR-33")
    assert "T9" in reasons[0].found


def test_rr34_bi35_references_without_distinct_roles():
    """Elements: AX-9."""
    refs = (
        FieldDecl("r1", "reference", target="T2", role="target", cardinality="any"),
        FieldDecl("r2", "reference", target="T2", role="target", cardinality="any"),
        FieldDecl("r3", "reference", target="T2", role=None, cardinality="any"),
    )
    only(with_type(base(), "T1", fields=base().types[0].fields[:2] + refs), "RR-34")


def test_rr35_bi36_reference_without_cardinality():
    """Elements: AX-9."""
    refs = (
        FieldDecl("r1", "reference", target="T2", role="a", cardinality=None),
        FieldDecl("r2", "reference", target="T2", role="b", cardinality="several-but-not-all"),
    )
    reasons = only(with_type(base(), "T1", fields=base().types[0].fields[:2] + refs), "RR-35")
    assert len(reasons) == 2


def test_rr36_bi37_edge_end_outside_the_types():
    """Elements: AX-10."""
    edges = (EdgeDecl("e1", ends=(("T1", "T9"),)),)
    only(replace(base(), edges=edges, constraints=()), "RR-36")


def test_rr37_bi38_edge_type_without_ends():
    """Elements: AX-10."""
    edges = (EdgeDecl("e1", ends=(("T1", "T2"),)), EdgeDecl("e2", ends=()))
    only(replace(base(), edges=edges), "RR-37")


def test_rr38_bi39_opposite_edge_undeclared():
    """Elements: AX-10."""
    edges = (EdgeDecl("e1", ends=(("T1", "T2"),), opposes="e8"),)
    only(replace(base(), edges=edges), "RR-38")


def test_rr39_bi40_scope_used_and_not_declared():
    """Elements: AX-11."""
    no_dims = replace(base(), dimensions={})
    t1 = replace(no_dims.types[0], scopes=())
    c1 = replace(no_dims.constraints[0], reach=("D1", "m9"))
    only(
        replace(no_dims, types=(t1, no_dims.types[1]), constraints=(c1, no_dims.constraints[1])),
        "RR-39",
    )
    only(with_type(base(), "T2", scopes=("D2",)), "RR-39")
    c = replace(base().constraints[0], reach=("D1", "m9"))
    only(replace(base(), constraints=(c, base().constraints[1])), "RR-39")


def test_rr40_bi41_shared_identity_with_a_missing_field():
    """Elements: AX-11."""
    only(with_type(base(), "T1", shareable=True, identity_fields=("f1", "f9")), "RR-40")
    no_dims = replace(base(), dimensions={})
    t1 = replace(no_dims.types[0], scopes=(), shareable=True, identity_fields=("f1",))
    c1 = replace(no_dims.constraints[0], reach=None)
    only(
        replace(no_dims, types=(t1, no_dims.types[1]), constraints=(c1, no_dims.constraints[1])),
        "RR-40",
    )


def test_rr41_bi42_constraint_of_unknown_kind():
    """Elements: AX-12."""
    c = replace(base().constraints[0], kind="sum-equals")
    only(replace(base(), constraints=(c,)), "RR-41")


def test_rr42_bi43_constraint_or_rule_with_no_tier():
    """Elements: AX-12."""
    c = replace(base().constraints[0], tier=None)
    only(replace(base(), constraints=(c,)), "RR-42")
    k = replace(base().completeness[0], tier=None)
    only(replace(base(), completeness=(k,)), "RR-42")


def test_rr43_bi44_constraint_with_no_sense():
    """Elements: AX-12."""
    c = replace(base().constraints[0], kind="value-in-set", fields=(("T1", "f2"),), sense=None)
    only(replace(base(), constraints=(c,)), "RR-43")
    c = replace(base().constraints[0], sense="medium")
    only(replace(base(), constraints=(c,)), "RR-43")


def test_rr44_bi45_constraint_on_an_undeclared_name():
    """Elements: AX-12."""
    c = replace(base().constraints[0], fields=(("T1", "f9"),))
    only(replace(base(), constraints=(c,)), "RR-44")
    c = replace(base().constraints[0], types=("T9",))
    only(replace(base(), constraints=(c,)), "RR-44")
    c = replace(base().constraints[1], edge_types=("e9",))
    only(replace(base(), constraints=(base().constraints[0], c)), "RR-44")


def test_rr45_bi46_completeness_rule_on_an_undeclared_type():
    """Elements: AX-13."""
    k = Completeness("k1", "completeness-coverage", types=("T9", "T1"), tier="t2")
    only(replace(base(), completeness=(k,)), "RR-45")


def test_rr46_bi47_completeness_family_outside_the_three():
    """Elements: AX-13."""
    k = Completeness("k1", "balance", types=("T1",), tier="t2")
    only(replace(base(), completeness=(k,)), "RR-46")


def test_rr47_bi48_domain_declares_a_status():
    """Elements: AX-14."""
    decl = with_type(
        base(), "T1", status_values=("s0", "s1", "s2"), initial_status="s0", status_bearing=True
    )
    reasons = only(decl, "RR-47")
    assert len(reasons) == 3  # the status set, the initial status, the status-bearing type


def test_rr47_bi49_domain_declares_a_role():
    """Elements: AX-14."""
    only(replace(base(), roles=("R1",), permissions=(("R1", "edit", "T1"),)), "RR-47")


def test_rr47_stage_signature_decider():
    """Elements: AX-14."""
    for change in ({"stages": ("A",)}, {"signatures": ("sig",)}, {"deciders": ("R1",)}):
        only(replace(base(), **change), "RR-47")


def test_a_field_named_like_a_status_is_ordinary():
    t1 = base().types[0]
    status = FieldDecl("status", "value-set", value_set="statuses")
    decl = replace(
        with_type(base(), "T1", fields=t1.fields + (status,)),
        value_sets={"vs1": ("a", "b"), "statuses": ("s0", "s1", "s2")},
    )
    assert check_domain(decl) == ()


def test_every_reason_is_reported_not_the_first():
    t1 = base().types[0]
    decl = with_type(base(), "T1", identity=None, fields=t1.fields + (FieldDecl("f9", "number"),))
    decl = replace(decl, templates={"T7": "t"}, roles=("R1",))
    assert ids(check_domain(decl)) == {"RR-30", "RR-31", "RR-32", "RR-47"}


def test_shelf_fixture_is_accepted():
    domain = load_domain(SHELF, Namespace("https://example.org/shelf#"))
    assert check_domain(declaration_from(domain)) == ()


def test_scat_tbox_read_through_the_loader_is_accepted():
    domain = load_domain(SCAT_TTL, Namespace("https://w3id.org/scat#"))
    reasons = check_domain(declaration_from(domain))
    assert reasons == (), [str(r) for r in reasons]
