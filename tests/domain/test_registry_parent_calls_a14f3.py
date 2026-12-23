"""`run` and `load_registry` do what the parent did on the inputs the parent accepted (WP6b-A14f-3).

`run` reads `rule.kind` only where no check is supplied for the rule's id: a rule with a supplied check needs no kind
(a duck without one, or a kind that raises, is simply called). `load_registry` calls the domain's `record_type`
(1 + 1 + n_fields) times for each type it names, in that order: once to see the type is declared, once to choose the
type, once for each field.
"""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from rdflib import Namespace

from byoo.domain import Record, Registry, load_domain, load_registry, run

DOM = load_domain(
    Path(__file__).resolve().parent / "data" / "shelf.ttl", Namespace("https://example.org/shelf#")
)
TIERS = ("advisory", "strict")
RECORDS = [Record("b1", "book", {"title": "t"})]


def check(rule, domain, records):
    return [("b1", "mine")]


def rule_of(types, fields):
    return {
        "rules": {
            "R-1": {
                "kind": "field-presence",
                "tier": "strict",
                "sense": "hard",
                "types": types,
                "fields": fields,
            }
        }
    }


def test_duck_rule_without_kind_with_supplied_check_is_called():
    duck = SimpleNamespace(id="R-1", tier="strict", sense="hard")
    found = run(Registry({"R-1": duck}, {}), DOM, RECORDS, checks={"R-1": check})
    assert [(f.rule, f.record, f.message) for f in found] == [("R-1", "b1", "mine")]


def test_kind_that_raises_is_never_read_when_a_check_is_supplied():
    class Kindless(SimpleNamespace):
        @property
        def kind(self):
            raise RuntimeError("kind read")

    rule = Kindless(id="R-1", tier="strict", sense="hard")
    found = run(Registry({"R-1": rule}, {}), DOM, RECORDS, checks={"R-1": check})
    assert [f.message for f in found] == ["mine"]


def test_kind_is_not_read_at_all_when_a_check_is_supplied():
    reads = []

    class Tick:
        id = "R-1"
        tier = "strict"
        sense = "hard"

        @property
        def kind(self):
            reads.append("kind")
            return "field-presence"

    run(Registry({"R-1": Tick()}, {}), DOM, RECORDS, checks={"R-1": check})
    assert reads == []


def counting_domain():
    calls = []

    def record_type(name):
        calls.append(name)
        return DOM.record_type(name)

    return SimpleNamespace(record_type=record_type, edge_type=DOM.edge_type), calls


def test_record_type_is_called_one_one_and_once_per_field_for_each_type():
    for fields, expected in ((0, 2), (1, 3), (3, 5)):
        domain, calls = counting_domain()
        names = ["title", "genre", "shelf"][:fields]
        load_registry(rule_of(["book"], names), domain, TIERS)
        assert calls == ["book"] * expected, (fields, calls)


def test_record_type_calls_keep_the_order_of_the_types():
    domain, calls = counting_domain()
    load_registry(rule_of(["book", "shelf"], ["title"]), domain, TIERS)
    # a field `title` that `shelf` lacks is refused, not raised: the calls are the parent's
    assert calls == ["book", "shelf", "book", "book", "shelf", "shelf"]


def test_a_domain_that_answers_exactly_the_calls_of_the_parent_loads():
    book = DOM.record_type("book")
    domain = mock.Mock(record_type=mock.Mock(side_effect=[book, book]), edge_type=DOM.edge_type)
    load_registry(rule_of(["book"], []), domain, TIERS)
    assert domain.record_type.call_count == 2
