"""What the tiers calls took before they judged what they are handed, and take still (WP6b-A14f, round 2): a
collaborator held as an instance attribute (a ledger, permissions, admissibility or route that is a namespace of
functions) or one that answers attributes by itself (a proxy, a mock) is read by what it has; a finding or a waiver
rule is any object that has the parts that are read of it; the maps of a route are anything `dict` reads (a mapping, a
list of pairs, a generator of pairs, a class with `keys`); the parameters and the attachments of a landing are
anything with `get`, and the attachments of an entry anything with a length. Each answer is the answer the plain
value gives.
"""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from byoo.process import PermissionRule, Permissions, ProcessOntology, Refusal, RefusalKind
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
    not_waivable,
)

AT = "2026-01-02T00:00:00+00:00"
T0 = "2026-01-01T00:00:00+00:00"
A = Tier("a", False, True, False)  # waivable
B = Tier("b", True, False, False)  # not waivable
TIERS = TierSet([A, B])
RULE = WaiverRule("a", "a7", "j", None, "rule", "record")


def namespace_ledger():
    held = []
    return held, SimpleNamespace(
        append=lambda w: held.append(w) or w.id,
        query=lambda constraint=None, subject=None: tuple(
            w
            for w in held
            if (constraint is None or w.constraint == constraint)
            and (subject is None or w.subject == subject)
        ),
    )


def test_a_desk_is_made_of_collaborators_held_as_instance_attributes():
    held, ledger = namespace_ledger()
    desk = WaiverDesk(
        ledger,
        TIERS,
        SimpleNamespace(check=lambda role, action: None),
        route=SimpleNamespace(match=lambda *a: ()),
        admissibility=SimpleNamespace(check=lambda action: None),
    )
    got = desk.waive("reviewer", Finding("c", "s", "a"), "j", "p", AT)
    assert isinstance(got, Waiver)
    assert held == [got]


class Declared:
    """A collaborator whose class declares the methods and also answers other attributes by itself."""

    def __init__(self, held):
        self.held = held

    def append(self, waiver):
        self.held.append(waiver)
        return waiver.id

    def query(self, constraint=None, subject=None):
        return tuple(self.held)

    def check(self, *a):
        return None

    def match(self, *a):
        return ()

    def __getattr__(self, name):
        raise AttributeError(name)


def test_a_desk_is_made_of_collaborators_whose_class_declares_the_methods():
    held = []
    one = Declared(held)
    desk = WaiverDesk(one, TIERS, one, route=one, admissibility=one)
    assert isinstance(desk.waive("reviewer", Finding("c", "s", "a"), "j", "p", AT), Waiver)
    assert len(held) == 1


def test_a_collaborator_that_would_answer_a_method_only_by_its_own_getattr_is_judged_by_its_type_alone():
    ticks = []

    class Answers:
        def __getattr__(self, name):
            ticks.append(name)
            return lambda *a, **k: ()

    with pytest.raises(ValueError, match="no `append`"):
        WaiverDesk(Answers(), TIERS, Permissions(ONTO))
    with pytest.raises(ValueError, match="no `query`"):
        apply_waivers([Finding("c", "s", "a")], Answers(), TIERS, at=AT)
    assert ticks == []


def test_a_ledger_held_as_instance_attributes_reports_the_waivers():
    held, ledger = namespace_ledger()
    ledger.append(Waiver("c", "s", "j", "p", T0))
    got = apply_waivers([Finding("c", "s", "a")], ledger, TIERS, at=AT)
    assert [r.waived for r in got] == [True]
    assert [
        r.waived for r in apply_waivers([Finding("c", "s", "a")], Declared(held), TIERS, at=AT)
    ] == [True]


class Shaped:
    """A finding that is a class of its own: the three parts are properties."""

    @property
    def constraint(self):
        return "c"

    @property
    def subject(self):
        return "s"

    @property
    def tier(self):
        return "a"


@pytest.mark.parametrize(
    "make",
    [lambda: SimpleNamespace(constraint="c", subject="s", tier="a"), Shaped],
    ids=["namespace", "a class of its own"],
)
def test_a_finding_that_is_no_finding_of_ours_but_has_its_three_parts_is_waived_and_reported(make):
    held = []
    ledger = InMemoryLedger([Waiver("c", "s", "j", "p", T0)])
    one = make()
    got = apply_waivers([one], ledger, TIERS, at=AT)
    assert [(r.finding is one, r.waived) for r in got] == [(True, True)]
    desk = WaiverDesk(InMemoryLedger(held), TIERS, Permissions(ONTO))
    waived = desk.waive("reviewer", make(), "j", "p", AT)
    assert isinstance(waived, Waiver) and (waived.constraint, waived.subject) == ("c", "s")


ONTO = ProcessOntology(permissions=(PermissionRule(role="reviewer", action="waive", allow=True),))


def test_a_finding_of_a_tier_that_is_not_waivable_is_refused_whatever_class_it_is():
    one = SimpleNamespace(constraint="c", subject="s", tier="b")
    desk = WaiverDesk(InMemoryLedger(), TIERS, Permissions(ONTO))
    got = desk.waive("reviewer", one, "j", "p", AT)
    assert isinstance(got, Refusal) and got.kind is RefusalKind.NOT_WAIVABLE
    assert not_waivable(one, B).kind is RefusalKind.NOT_WAIVABLE


@pytest.mark.parametrize(
    "make",
    [
        lambda: [("rule", "a")],
        lambda: (("rule", "a"),),
        lambda: [["rule", "a"]],
        lambda: (p for p in [("rule", "a")]),
        lambda: iter([("rule", "a")]),
    ],
    ids=["list of pairs", "tuple of pairs", "list of lists", "generator", "iterator"],
)
def test_the_rule_tiers_of_a_route_are_anything_dict_reads(make):
    route = WaiverRoute(TIERS, [RULE], make())
    assert route.rule_tiers == {"rule": "a"}


class Keyed:
    """A mapping that is no `Mapping`: a class with `keys` and a subscript, as `dict(...)` reads one."""

    def __init__(self, held):
        self.held = held

    def keys(self):
        return list(self.held)

    def __getitem__(self, k):
        return self.held[k]


@pytest.mark.parametrize(
    "make",
    [lambda: [("a", "x")], lambda: (p for p in [("a", "x")]), lambda: Keyed({"a": "x"})],
    ids=["list of pairs", "generator", "a class with keys"],
)
def test_the_tier_map_of_a_route_is_anything_dict_reads(make):
    route = WaiverRoute(TIERS, [RULE], Keyed({"rule": "a"}), make())
    assert route.rule_tiers == {"rule": "a"}
    assert route.tier_of(RULE) == "x"
    assert route.domain_tiers.rank("x") == 0


def test_a_waiver_rule_is_anything_that_has_the_parts_of_one():
    duck = SimpleNamespace(
        tier="a", action="a7", justification="j", expiry=None, constraint="rule", record="record"
    )
    route = WaiverRoute(TIERS, [duck], {"rule": "a"})
    assert [r.action for r in route.rules_for("a7")] == ["a7"]
    assert route.tier_of(duck) == "a"
    got = route.check(
        "a7",
        {"rule": "rule", "record": "r"},
        {"j": "a reason"},
        "p",
        [SimpleNamespace(id="rule", record="r", tier="a")],
        AT,
    )
    assert got is None


class OnlyGet:
    """What a landing's parameters or attachments are in a pairing of our own: a class with `get` and nothing else."""

    def __init__(self, held):
        self.held = held

    def get(self, key, default=None):
        return self.held.get(key, default)


def test_the_parameters_and_attachments_of_a_landing_are_anything_with_get():
    route = WaiverRoute(TIERS, [RULE], {"rule": "a"})
    got = route.check(
        "a7",
        OnlyGet({"rule": "rule", "record": "r"}),
        OnlyGet({"j": "a reason"}),
        "p",
        [SimpleNamespace(id="rule", record="r", tier="a")],
        AT,
    )
    assert got is None


@pytest.mark.parametrize(
    "attachments",
    [range(1), frozenset({1}), {1: "x"}],
    ids=["range", "frozenset", "dict"],
)
def test_the_waivers_are_read_from_entries_whose_attachments_are_anything_with_a_length(
    attachments,
):
    route = WaiverRoute(TIERS, [RULE], {"rule": "a"})
    entry = SimpleNamespace(
        action="a7",
        parameters=OnlyGet({"rule": "rule", "record": "r"}),
        attachments=attachments,
        actor="p",
        at=AT,
    )
    record = SimpleNamespace(action="a7", name="j", content="a reason")
    assert [w.constraint for w in route.ledger([entry], [record]).records()] == ["rule"]
