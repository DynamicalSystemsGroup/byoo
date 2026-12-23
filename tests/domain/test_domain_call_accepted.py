"""What the rule registry accepted before it judged the kind of what it is handed still is accepted: a mapping that is
no `dict` for the declarations, their rules, a rule or the exceptions; a list, a tuple, a set or a mapping for the
tiers; a list or one name for the types, fields and edge types of a rule; a subclass of `Registry`, `Rule` and `Record`;
a generator of records; a `str` subclass for the text of the declarations; a mapping of supplied checks that is no
`dict`. A declaration that is wrong is still a `DeclarationError` naming it.
"""

from __future__ import annotations

from collections import OrderedDict
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType

import pytest
from rdflib import Namespace

from byoo.domain import (
    DeclarationError,
    Record,
    Registry,
    Rule,
    load_domain,
    load_registry,
    parse_declarations,
    run,
)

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


class Text(str):
    pass


@dataclass(frozen=True)
class MyRecord(Record):
    pass


@dataclass(frozen=True)
class MyRule(Rule):
    pass


class MyRegistry(Registry):
    pass


def loaded(declarations, tiers=TIERS):
    return load_registry(declarations, DOM, tiers)


@pytest.mark.parametrize(
    "make",
    [dict, OrderedDict, MappingProxyType],
    ids=["dict", "ordered dict", "mapping proxy"],
)
def test_declarations_rules_and_exceptions_are_any_mapping(make):
    reg = loaded(make({"rules": make({"R-1": make(RULE)}), "exceptions": make({"x": "a reason"})}))
    assert list(reg.rules) == ["R-1"]
    assert reg.exceptions["x"] == "a reason"


@pytest.mark.parametrize(
    "tiers",
    [list(TIERS), set(TIERS), frozenset(TIERS), dict.fromkeys(TIERS), None],
    ids=["list", "set", "frozenset", "dict", "none"],
)
def test_the_tiers_are_any_collection_of_names_or_none(tiers):
    assert list(loaded({"rules": {"R-1": RULE}}, tiers).rules) == ["R-1"]


@pytest.mark.parametrize("types", [["book"], ("book",), "book"], ids=["list", "tuple", "one name"])
def test_the_types_of_a_rule_are_a_list_a_tuple_or_one_name(types):
    assert loaded({"rules": {"R-1": {**RULE, "types": types}}}).rules["R-1"].types == ("book",)


def test_a_wrong_declaration_is_still_a_declaration_error_naming_it():
    with pytest.raises(DeclarationError, match="nowhere"):
        loaded({"rules": {"R-1": {**RULE, "types": ["nowhere"]}}})
    with pytest.raises(DeclarationError, match="strict"):
        loaded({"rules": {"R-1": RULE}}, ("advisory",))


def test_the_text_of_the_declarations_may_be_a_str_subclass():
    text = (
        "[R-1]\nkind = field-presence\ntier = strict\nsense = hard\ntypes = book\nfields = title\n"
    )
    assert parse_declarations(Text(text)) == parse_declarations(text)
    assert list(loaded(parse_declarations(Text(text))).rules) == ["R-1"]


@pytest.mark.parametrize(
    "make", [list, tuple, iter, lambda r: (x for x in r)], ids=["list", "tuple", "iter", "gen"]
)
def test_the_records_are_any_iterable_of_records_and_subclasses(make):
    reg = MyRegistry(loaded({"rules": {"R-1": RULE}}).rules, {})
    records = [Record("b1", "book", {"title": "t"}), MyRecord("b2", "book", MappingProxyType({}))]
    got = run(reg, DOM, make(records))
    assert [(f.rule, f.record) for f in got] == [("R-1", "b2")]


def test_supplied_checks_may_be_any_mapping_and_tier_of_may_answer_a_str_subclass():
    reg = loaded({"rules": {"R-1": RULE}})
    records = [Record("b1", "book", {})]
    got = run(
        reg,
        DOM,
        records,
        MappingProxyType({"R-1": lambda rule, domain, recs: [("b1", "mine")]}),
        lambda rule, rec: Text("advisory"),
    )
    assert [(f.record, f.message, f.tier) for f in got] == [("b1", "mine", "advisory")]
    assert run(reg, DOM, records, tier_of=lambda rule, rec: None) == ()


def test_a_rule_made_by_hand_is_run_as_one_loaded():
    hand = MyRule("R-1", "field-presence", "strict", "hard", ("book",), ["title"], [])
    got = run(Registry({"R-1": hand}, {}), DOM, [Record("b1", "book", {})])
    assert [f.record for f in got] == ["b1"]
