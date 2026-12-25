"""A declaration refused keeps EVERY refusal; only the text of the error is bounded (WP6b-A14f-3, the data cut).

A rule that names N things the domain does not declare gives N refusals in `DeclarationError.refusals` (N = 60, 2500,
5000, under each of `types`, `fields` and `edge_types`), and 5,000 rules with one bad type each give 5,000. The text of
the error is the reasons one to a line, at most the bound of a text, and the reasons that do not fit are named by their
count in a last line. A declaration of a few refusals has the text it always had.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest
from rdflib import Namespace

from byoo.domain import DeclarationError, Refusal, load_domain, load_registry
from byoo.shown import TEXT_BOUND

DOM = load_domain(
    Path(__file__).resolve().parent / "data" / "shelf.ttl", Namespace("https://example.org/shelf#")
)
TIERS = ("advisory", "strict")
RULE = {
    "kind": "field-presence",
    "tier": "strict",
    "sense": "hard",
    "types": ["book"],
    "fields": ["title"],
}


def refused(rules):
    with pytest.raises(DeclarationError) as caught:
        load_registry({"rules": rules}, DOM, TIERS)
    return caught.value


def counted(error, total):
    """The text lists some refusals one to a line and the last line counts the rest: together, all of them."""
    lines = str(error).split("\n")
    last = re.fullmatch(r".*?(\d+) more.*", lines[-1])
    assert last, lines[-1]
    assert (len(lines) - 1) + int(last.group(1)) == total


@pytest.mark.parametrize("key", ["types", "fields", "edge_types"])
@pytest.mark.parametrize("n", [60, 2500, 5000])
def test_every_refusal_is_kept_and_the_text_of_the_error_is_bounded(key, n):
    names = [f"nowhere-{i}" for i in range(n)]
    error = refused({"R-1": {**RULE, key: names}})
    assert len(error.refusals) == n
    assert all(isinstance(r, Refusal) for r in error.refusals)
    assert len(str(error)) <= TEXT_BOUND and len(error.args[0]) <= TEXT_BOUND
    assert len(repr(error)) <= TEXT_BOUND
    counted(error, n)


def test_five_thousand_rules_with_one_bad_type_each_are_five_thousand_refusals():
    rules = {f"R-{i}": {**RULE, "types": [f"nowhere-{i}"]} for i in range(5000)}
    error = refused(rules)
    assert len(error.refusals) == 5000
    assert len(str(error)) <= TEXT_BOUND and len(error.args[0]) <= TEXT_BOUND
    counted(error, 5000)


def test_the_refusals_are_in_the_order_declared_and_the_text_begins_with_the_first():
    error = refused({f"R-{i}": {**RULE, "types": [f"nowhere-{i}"]} for i in range(200)})
    assert [r.place for r in error.refusals][:3] == [f"rule R-{i}, key `types`" for i in range(3)]
    assert str(error).split("\n")[0] == str(error.refusals[0])


def test_a_declaration_of_a_few_refusals_has_the_text_it_always_had():
    error = refused({"R-1": {**RULE, "types": ["a-nowhere", "b-nowhere"]}})
    assert len(error.refusals) == 2
    assert str(error) == "\n".join(str(r) for r in error.refusals)
    assert error.args[0] == "; ".join(str(r) for r in error.refusals)


def test_an_error_made_by_hand_of_many_refusals_is_bounded_too():
    refusals = [Refusal(f"rule R-{i}", "no good", "good") for i in range(5000)]
    error = DeclarationError(iter(refusals))
    assert len(error.refusals) == 5000
    assert len(str(error)) <= TEXT_BOUND and len(error.args[0]) <= TEXT_BOUND
    counted(error, 5000)
    assert str(DeclarationError([])) == "declaration refused"
