"""WP6b-1 A11 (N-5, DC-4): check 2 judges a reference with one or more target types (RR-33).

A reference's `target` is one type name (the text, as every existing declaration writes it) or a sequence of type
names, in the order declared. Check 2 judges each member as it judges a single name: an undeclared member is
refused by RR-33 with the same found part, place and requirement as an undeclared single name, naming that member;
every undeclared member is reported, in order. A sequence that names no type, a member that is not a string and a
type named twice are refused by RR-33 too, each naming the reference (and the member). The adapter from a loaded
domain hands the target on as the loader holds it. The name map (PC-35) reads process-side names only and is not
applied to a domain reference's targets: they are domain names as written.
"""

from __future__ import annotations

import time
from dataclasses import replace

import pytest
from rdflib import Graph, Namespace
from support import budgets
from support.hostile import impostor

from byoo.assembly.domain import (
    DomainDeclaration,
    FieldDecl,
    TypeDecl,
    check_domain,
    declaration_from,
)
from byoo.assembly.reason import Rejection
from byoo.domain import load_domain

WHERE = "check 2, domain ontology, "


def decl(target) -> DomainDeclaration:
    ref = FieldDecl("r", "reference", target=target, role="to", cardinality="any")
    return DomainDeclaration(
        types=(
            TypeDecl("T1", "by key", fields=(FieldDecl("f1", "text"), ref)),
            TypeDecl("T2", "by key"),
            TypeDecl("T3", "by key"),
        )
    )


def unknown(name) -> Rejection:
    """The rejection of an undeclared single name, as check 2 has always worded it."""
    return Rejection(
        "RR-33",
        f"reference `r` naming type `{name}`",
        WHERE + "type T1, reference r",
        "declared types only",
    )


def test_two_declared_target_types_are_accepted():
    assert check_domain(decl(("T2", "T3"))) == ()
    assert check_domain(decl(["T3", "T2", "T1"])) == ()


def test_a_single_declared_name_is_accepted_and_an_undeclared_one_refused_as_before():
    assert check_domain(decl("T2")) == ()
    assert check_domain(decl("T9")) == (unknown("T9"),)


def test_an_undeclared_member_is_refused_as_an_undeclared_single_name_naming_it():
    assert check_domain(decl(("T2", "T9"))) == (unknown("T9"),)
    assert check_domain(decl(("T9", "T2"))) == (unknown("T9"),)


def test_every_undeclared_member_is_reported_in_order():
    assert check_domain(decl(("T8", "T2", "T9", "T3", "T7"))) == (
        unknown("T8"),
        unknown("T9"),
        unknown("T7"),
    )


def test_a_reference_naming_no_type_is_refused():
    (r,) = check_domain(decl(()))
    assert r.id == "RR-33" and r.where == WHERE + "type T1, reference r"
    assert "`r`" in r.found and "no type" in r.found


def test_a_type_named_twice_is_refused_naming_it():
    (r,) = check_domain(decl(("T2", "T3", "T2")))
    assert r.id == "RR-33" and r.where == WHERE + "type T1, reference r"
    assert "`T2`" in r.found and "more than once" in r.found


def test_a_member_that_is_not_a_string_is_refused_naming_it():
    (r,) = check_domain(decl(("T2", 3)))
    assert r.id == "RR-33" and r.where == WHERE + "type T1, reference r"
    assert "`3`" in r.found and "not a type name" in r.found


def test_other_reasons_of_the_reference_are_unchanged_by_a_list():
    bad = decl(("T2", "T3"))
    t1 = bad.types[0]
    ref = replace(t1.fields[1], cardinality=None)
    bad = replace(bad, types=(replace(t1, fields=(t1.fields[0], ref)), *bad.types[1:]))
    assert [r.id for r in check_domain(bad)] == ["RR-35"]


TTL = """
@prefix lib: <https://example.org/shelf#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
lib:Field a owl:Class .
lib:Book a owl:Class ; rdfs:label "Book" ; lib:key "book" ;
    lib:requiredField lib:f-place ; lib:optionalField lib:f-shelf .
lib:Shelf a owl:Class ; rdfs:label "Shelf" ; lib:key "shelf" .
lib:Cart a owl:Class ; rdfs:label "Cart" ; lib:key "cart" .
lib:f-place a lib:Field ; lib:key "place" ; lib:targetType ( "shelf" "cart" ) .
lib:f-shelf a lib:Field ; lib:key "shelf" ; lib:targetType "shelf" .
"""


def test_the_adapter_hands_on_the_targets_as_the_loader_holds_them():
    d = declaration_from(
        load_domain(
            Graph().parse(data=TTL, format="turtle"), Namespace("https://example.org/shelf#")
        )
    )
    fields = {f.key: f for t in d.types if t.key == "book" for f in t.fields}
    assert fields["place"] == FieldDecl(
        "place", "reference", target=("shelf", "cart"), role="place", cardinality="exactly-one"
    )
    assert fields["shelf"] == FieldDecl(
        "shelf", "reference", target="shelf", role="shelf", cardinality="any"
    )
    assert check_domain(d) == ()
    assert fields["place"].targets == ("shelf", "cart")
    assert fields["shelf"].targets == ("shelf",)


def test_reading_the_declaration_twice_gives_the_same_targets():
    g = Graph().parse(data=TTL, format="turtle")
    ns = Namespace("https://example.org/shelf#")
    assert declaration_from(load_domain(g, ns)) == declaration_from(load_domain(g, ns))


# Round 3: a target that is neither a name nor an ordered list is refused, never crashes check 2 and never
# passes it silently; the duplicate check is linear.


def judged(d) -> tuple:
    """Check 2's reasons, exactly one expected; a crash or a silent pass fails the assertion, never errors."""
    try:
        out = check_domain(d)
    except Exception as e:  # noqa: BLE001 (the crash is what is being tested against)
        out = (f"check 2 crashed: {e!r}",)
    assert len(out) == 1, out
    assert isinstance(out[0], Rejection), out
    return out


@pytest.mark.parametrize(
    "target",
    [5, 5.0, {"T1", "T2"}, frozenset({"T2"}), {"a": 1}, b"T2", impostor("none")],
    ids=["int", "float", "set", "frozenset", "dict", "bytes", "none"],
)
def test_a_target_that_is_no_name_and_no_ordered_list_is_refused(target):
    (r,) = judged(decl(target))
    assert r.id == "RR-33" and r.where == WHERE + "type T1, reference r"
    assert "`r`" in r.found and "not a type name" in r.found


def test_a_target_that_is_a_subclass_of_str_naming_a_declared_type_is_refused():
    """The target's own checks read its kind exactly (check 2, `check_domain`, for the target and for each member;
    no reader of names judges it, so every kind above runs here): a subclass of `str` that names a declared type is
    no name, alone or as a member, and read by `isinstance` it would pass."""
    for target in (
        impostor("a subclass of str", "T2"),
        ("T3", impostor("a subclass of str", "T2")),
    ):
        (r,) = judged(decl(target))
        assert r.id == "RR-33" and r.where == WHERE + "type T1, reference r"
        assert "`r`" in r.found and "not a type name" in r.found


def test_a_nested_list_member_is_refused_as_not_a_type_name():
    (r,) = judged(decl(("T2", ["T3"])))
    assert r.id == "RR-33" and "not a type name" in r.found and "`['T3']`" in r.found


def test_a_bytes_member_is_refused_as_not_a_type_name():
    (r,) = judged(decl(("T2", b"T3")))
    assert r.id == "RR-33" and "not a type name" in r.found


def test_a_long_target_list_is_judged_in_linear_time():
    names = tuple(f"T{i}" for i in range(100_000))
    types = (
        TypeDecl(
            "T1",
            "by key",
            fields=(FieldDecl("r", "reference", target=names, role="to", cardinality="any"),),
        ),
    ) + tuple(TypeDecl(n, "by key") for n in names if n != "T1")
    start = time.perf_counter()
    out = check_domain(DomainDeclaration(types=types))
    took = time.perf_counter() - start
    assert out == ()
    assert took < budgets.seconds(10), f"{took:.1f} s for 100000 members"
