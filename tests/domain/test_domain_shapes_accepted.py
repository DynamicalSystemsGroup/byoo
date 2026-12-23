"""What a rule made by hand took before the registry judged it, and takes still (WP6b-A14f, round 2): the types, the
fields and the edge types of a `Rule` are any collection of names that is no text (a set, a frozenset, a mapping's
keys, a generator, a tuple, a list), not only a tuple or a list. A run of the rule gives what the tuple gives.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from rdflib import Namespace

from byoo.domain import Record, Registry, Rule, load_domain, run

DOM = load_domain(
    Path(__file__).resolve().parent / "data" / "shelf.ttl", Namespace("https://example.org/shelf#")
)
RECORDS = [Record("b1", "book", {"title": "t"}), Record("b2", "book", {})]


def found(rule):
    return [(f.rule, f.record) for f in run(Registry({"R-1": rule}, {}), DOM, RECORDS)]


PLAIN = found(Rule("R-1", "field-presence", "strict", "hard", ("book",), ("title",), ()))


@pytest.mark.parametrize(
    "make",
    [
        frozenset,
        set,
        lambda names: dict.fromkeys(names).keys(),
        lambda names: dict.fromkeys(names),
    ],
    ids=["frozenset", "set", "keys", "dict"],
)
def test_the_types_and_fields_of_a_rule_are_any_collection_of_names(make):
    rule = Rule(
        "R-1", "field-presence", "strict", "hard", make(("book",)), make(("title",)), make(())
    )
    assert found(rule) == PLAIN == [("R-1", "b2")]


def test_the_types_and_fields_of_a_rule_may_be_generators_and_are_read_once():
    rule = Rule(
        "R-1",
        "field-presence",
        "strict",
        "hard",
        (n for n in ("book",)),
        iter(("title",)),
        (n for n in ()),
    )
    assert (tuple(rule.types), tuple(rule.fields), tuple(rule.edge_types)) == (
        ("book",),
        ("title",),
        (),
    )
