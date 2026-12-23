"""A refusal of an undeclared tier lists the declared tiers sorted, whatever order the tier set was handed in
(a tuple, a list, a set: none is shown in its own order)."""

from __future__ import annotations

import pytest

from byoo.domain import DeclarationError, Domain, FieldDecl, RecordTypeDecl, load_registry

book = RecordTypeDecl("book", "book", None, None, (FieldDecl("title", None, None, None),), ())
DOMAIN = Domain({"book": book}, {})


def refusals(tiers, tier="q"):
    rule = {
        "kind": "field-presence",
        "tier": tier,
        "sense": "hard",
        "types": ["book"],
        "fields": ["title"],
    }
    with pytest.raises(DeclarationError) as e:
        load_registry({"rules": {"R": rule}}, DOMAIN, tiers)
    return e.value.refusals


@pytest.mark.parametrize(
    "tiers",
    [("z", "a"), ("m", "z", "a"), ["z", "m", "a"], ("b", "c", "a", "d")],
    ids=["two", "three", "list", "four"],
)
def test_the_declared_tiers_are_listed_sorted(tiers):
    (got,) = refusals(tiers)
    assert got.reason == "tier `q` is not declared"
    assert got.required == "one of the declared tiers: " + ", ".join(sorted(tiers))


def test_a_set_of_tiers_is_listed_sorted():
    (got,) = refusals({"z", "a", "m"})
    assert got.required == "one of the declared tiers: a, m, z"
