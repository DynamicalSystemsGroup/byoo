"""What a rule made by hand took before the registry judged it, and takes still (WP6b-A14f, round 2): the types, the
fields and the edge types of a `Rule` are any collection of names that is no text (a set, a frozenset, a mapping's
keys, a generator, a tuple, a list), not only a tuple or a list. A run of the rule gives what the tuple gives.
"""

from __future__ import annotations

from collections import OrderedDict
from pathlib import Path
from types import MappingProxyType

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


# ---- what `run` and `Registry` took: any value with `get` for the checks, a falsy one for none, any mapping


RULE = Rule("R-1", "field-presence", "strict", "hard", ("book",), ("title",), ())
BASE = found(RULE)


@pytest.mark.parametrize(
    "empty",
    [[], (), "", 0, 0.0, False, set(), frozenset(), b""],
    ids=["list", "tuple", "text", "zero", "float", "false", "set", "frozenset", "bytes"],
)
def test_checks_that_are_falsy_are_no_checks(empty):
    assert [
        (f.rule, f.record) for f in run(Registry({"R-1": RULE}, {}), DOM, RECORDS, empty)
    ] == BASE


class Falsy:
    """A function object whose truth is false: it was read as no function given, so the base's checker answers."""

    def __bool__(self):
        return False

    def __call__(self, rule, domain, records):
        return [("b1", "never asked")]


@pytest.mark.parametrize(
    "given",
    [None, 0, "", [], (), False, Falsy()],
    ids=["none", "zero", "text", "list", "tuple", "false", "falsy callable"],
)
def test_a_falsy_check_of_a_rule_is_the_base_checker_of_its_kind(given):
    got = run(Registry({"R-1": RULE}, {}), DOM, RECORDS, {"R-1": given})
    assert [(f.rule, f.record) for f in got] == BASE


class Getter:
    """What a pairing's checks are when they are no `dict`: a class with `get` and nothing else."""

    def __init__(self, held):
        self.held = held

    def get(self, key, default=None):
        return self.held.get(key, default)

    def __len__(self):
        return len(self.held)


def test_the_checks_are_anything_with_get():
    got = run(
        Registry({"R-1": RULE}, {}), DOM, RECORDS, Getter({"R-1": lambda r, d, recs: [("b1", "m")]})
    )
    assert [(f.record, f.message) for f in got] == [("b1", "m")]


class Held:
    """A mapping of our own that is no `Mapping`: a class with `values`, `items` and the lookups."""

    def __init__(self, held):
        self.held = held

    def values(self):
        return self.held.values()

    def items(self):
        return self.held.items()

    def get(self, key, default=None):
        return self.held.get(key, default)


@pytest.mark.parametrize(
    "make", [MappingProxyType, Held, OrderedDict], ids=["proxy", "a class of our own", "ordered"]
)
def test_the_rules_and_the_exceptions_of_a_registry_are_any_mapping(make):
    registry = Registry(make({"R-1": RULE}), make({"x": "a reason"}))
    assert registry.tier_table() == {"R-1": "strict"}
    assert [(f.rule, f.record) for f in run(registry, DOM, RECORDS)] == BASE


def test_one_check_that_is_no_function_among_functions_is_one_bounded_refusal_and_nothing_of_it_runs():
    ticks = []

    class Probe:
        def __getattr__(self, name):  # no: a plain value of no kind a check is
            ticks.append(name)

        def __repr__(self):
            ticks.append("__repr__")
            return "probe"

        def __bool__(self):
            ticks.append("__bool__")
            return True

    other = Rule("R-2", "field-presence", "strict", "hard", ("book",), ("title",), ())
    checks = {"R-1": lambda r, d, recs: [], "R-2": Probe()}
    with pytest.raises(ValueError) as caught:
        run(Registry({"R-1": RULE, "R-2": other}, {}), DOM, RECORDS, checks)
    assert "R-2" in str(caught.value) and len(str(caught.value)) <= 4000
    assert ticks == []
