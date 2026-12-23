"""What the tiers calls accepted before they judged the kind of what they are handed still is accepted: a subclass of a
declaration class, a list or a generator for a tuple, a mapping that is not a `dict`, a ledger or a finding that is no
class of ours but has what is read of it, a `str` subclass and a member of a str enumeration (read as its plain
characters) all give what the plain value gives. A tier that is not declared is still a `KeyError`.
"""

from __future__ import annotations

import enum
from collections import OrderedDict
from dataclasses import dataclass
from types import MappingProxyType, SimpleNamespace

import pytest

from byoo.process import PermissionRule, Permissions, ProcessOntology
from byoo.tiers import (
    Finding,
    InMemoryLedger,
    Tier,
    TierSet,
    Waiver,
    WaiverDesk,
    WaiverRoute,
    WaiverRule,
    apply_waivers,
    waiver_finding,
)

AT = "2026-01-02T00:00:00+00:00"
T0 = "2026-01-01T00:00:00+00:00"
A = Tier("a", True, False, False)
B = Tier("b", False, True, False)
ONTO = ProcessOntology(permissions=(PermissionRule(role="reviewer", action="waive", allow=True),))


class Text(str):
    pass


class Tint(str, enum.Enum):
    B = "b"


class MyTiers(TierSet):
    pass


class MyWaiver(Waiver):
    pass


@dataclass(frozen=True)
class MyFinding(Finding):
    pass


class DuckLedger:
    """A ledger that is no `InMemoryLedger`: it has the four capabilities of the interface."""

    def __init__(self):
        self.held = []

    def append(self, waiver):
        self.held.append(waiver)
        return waiver.id

    def query(self, constraint=None, subject=None):
        return tuple(
            w
            for w in self.held
            if (constraint is None or w.constraint == constraint)
            and (subject is None or w.subject == subject)
        )

    def records(self):
        return tuple(self.held)

    def __iter__(self):
        return iter(self.held)


@pytest.mark.parametrize("name", ["b", Text("b"), Tint.B], ids=["str", "str subclass", "str enum"])
def test_a_tier_is_found_by_a_name_of_a_str_kind(name):
    s = MyTiers([A, B])
    assert s.tier(name) is B
    assert (s.rank(name), s.more_severe("a", name), s.more_severe(name, "a")) == (1, True, False)


@pytest.mark.parametrize(
    "make", [tuple, list, iter, lambda t: (x for x in t)], ids=["tuple", "list", "iter", "gen"]
)
def test_a_tier_set_takes_any_iterable_of_tiers(make):
    assert MyTiers(make([A, B])).rank("b") == 1


def test_a_tier_that_is_not_declared_is_still_a_key_error_with_the_name():
    with pytest.raises(KeyError, match="nowhere"):
        TierSet((A,)).tier("nowhere")
    with pytest.raises(KeyError):
        TierSet((A,)).more_severe("a", Text("nowhere"))


def waiver(cls=Waiver, **kw):
    return cls("c", "s", "j", "p", T0, **kw)


@pytest.mark.parametrize("make", [list, tuple, iter], ids=["list", "tuple", "iter"])
def test_a_ledger_is_made_of_any_iterable_of_waivers_and_subclasses(make):
    ledger = InMemoryLedger(make([waiver(), waiver(MyWaiver, expires="2026-06-01T00:00:00+00:00")]))
    assert len(ledger.records()) == 2
    assert len(ledger.query(Text("c"), Text("s"))) == 2
    assert ledger.append(MyWaiver("x", "y", "j", "p", T0))


@pytest.mark.parametrize(
    "make",
    [
        lambda: [Finding("c", "s", "b")],
        lambda: (Finding("c", "s", "b"),),
        lambda: (f for f in [Finding("c", "s", "b")]),
        lambda: [MyFinding(Text("c"), Text("s"), Text("b"))],
    ],
    ids=["list", "tuple", "generator", "subclass and str subclasses"],
)
@pytest.mark.parametrize("ledger", [InMemoryLedger, DuckLedger], ids=["in memory", "duck"])
def test_waivers_are_applied_to_any_iterable_of_findings_through_any_ledger(make, ledger):
    held = ledger()
    held.append(waiver())
    got = apply_waivers(make(), held, MyTiers([A, B]), at=AT)
    assert [r.waived for r in got] == [True]


def test_a_finding_the_judge_reports_is_any_object_with_an_id_a_record_and_a_tier():
    one = SimpleNamespace(id="c", record="s", tier="b")
    assert waiver_finding(one) == Finding("c", "s", "b")


@pytest.mark.parametrize("ledger", [InMemoryLedger, DuckLedger], ids=["in memory", "duck"])
def test_a_desk_takes_a_subclassed_tier_set_any_ledger_and_a_name_of_a_str_kind(ledger):
    held = ledger()
    desk = WaiverDesk(held, MyTiers([A, B]), Permissions(ONTO), Text("waive"))
    got = desk.waive(Text("reviewer"), MyFinding(Text("c"), Text("s"), Text("b")), "j", "p", AT)
    assert isinstance(got, Waiver)
    assert len(held.records()) == 1


RULES = [WaiverRule("b", "a7", "j", None, "rule", "record")]


@pytest.mark.parametrize(
    "make", [list, tuple, iter, lambda r: (x for x in r)], ids=["list", "tuple", "iter", "gen"]
)
@pytest.mark.parametrize(
    "rule_tiers",
    [{"rule": "b"}, MappingProxyType({"rule": "b"}), OrderedDict(rule="b")],
    ids=["dict", "proxy", "ordered"],
)
@pytest.mark.parametrize(
    "tier_map", [None, {}, MappingProxyType({"b": "b"})], ids=["none", "empty", "proxy"]
)
def test_a_route_is_made_of_any_iterable_of_rules_and_any_mappings(make, rule_tiers, tier_map):
    route = WaiverRoute(MyTiers([A, B]), make(RULES), rule_tiers, tier_map)
    assert len(route.rules_for("a7")) == 1
    got = route.check(
        "a7",
        MappingProxyType({"rule": "rule", "record": "r"}),
        MappingProxyType({"j": "a reason"}),
        "p",
        (f for f in [SimpleNamespace(id="rule", record="r", tier="b")]),
        AT,
    )
    assert got is None
    marked = route.marked(
        [SimpleNamespace(id="rule", record="r", tier="b")], InMemoryLedger(), at=AT
    )
    assert [m.waived for m in marked] == [False]


def test_a_route_reads_the_waivers_from_any_sequence_of_trajectory_entries_and_records():
    route = WaiverRoute(TierSet((A, B)), RULES, {"rule": "b"})
    entry = SimpleNamespace(
        action="a7", parameters={"rule": "rule", "record": "r"}, attachments=(1,), actor="p", at=AT
    )
    record = SimpleNamespace(action="a7", name="j", content="a reason")
    for entries, records in (
        ([entry], [record]),
        ((entry,), (record,)),
        (iter([entry]), iter([record])),
    ):
        got = route.ledger(entries, records)
        assert [w.constraint for w in got.records()] == ["rule"]
