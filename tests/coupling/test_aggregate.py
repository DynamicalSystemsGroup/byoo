"""R-11 (CC-6, CC-9 read-only derived value; OD3a): the derived aggregate over asserting records.

The value is the least advanced status of the records that assert an item, read through the order of the
status set and never by a name; none when no record asserts the item.
"""

import inspect
from dataclasses import replace

import pytest

from byoo.coupling import Coupling, StatusSet, aggregate, derive_status, verify_couplings

from .shelf import FACTS, STATUSES, TYPE

ORDER = StatusSet(STATUSES)  # seed < sprout < bud < bloom: shares nothing with SCAT's names
TOP = STATUSES[-1]


def test_cc6_least_advanced_of_the_asserting_records():
    assert derive_status(ORDER, ["bloom", "sprout", "bud"]) == "sprout"
    assert derive_status(ORDER, ["bud", "bud"]) == "bud"
    assert derive_status(ORDER, ["bloom", "seed"]) == "seed"


def test_cc6_the_order_decides_not_the_spelling_or_the_input_order():
    # alphabetical and input order both disagree with the status order here
    assert derive_status(ORDER, ["sprout", "seed", "bud"]) == "seed"
    assert derive_status(StatusSet(("z", "m", "a")), ["a", "m"]) == "m"
    assert derive_status(StatusSet(("z", "m", "a")), iter(["a", "z"])) == "z"


def test_cc6_the_top_status_exactly_when_every_asserting_record_has_it():
    assert derive_status(ORDER, [TOP]) == TOP
    assert derive_status(ORDER, [TOP, TOP, TOP]) == TOP
    for other in STATUSES[:-1]:
        assert derive_status(ORDER, [TOP, TOP, other]) != TOP
        assert derive_status(ORDER, [other, TOP]) == other


def test_cc6_none_for_an_item_no_record_asserts():
    assert derive_status(ORDER, []) is None
    assert derive_status(ORDER, iter(())) is None
    assert derive_status(ORDER, []) != STATUSES[0]  # not the least element


def test_cc6_a_status_outside_the_set_is_refused_not_guessed():
    with pytest.raises(ValueError, match="fruit"):
        derive_status(ORDER, ["bloom", "fruit"])


def test_cc6_the_inputs_are_not_changed_and_the_value_is_recomputed_each_call():
    asserted = ["bloom", "seed"]
    assert derive_status(ORDER, asserted) == "seed"
    assert asserted == ["bloom", "seed"]
    asserted[1] = "bloom"
    assert derive_status(ORDER, asserted) == "bloom"  # computed on each check, nothing stored


def test_cc6_read_only_the_module_offers_no_write():
    public = [
        n
        for n, v in vars(aggregate).items()
        if not n.startswith("_") and inspect.isfunction(v) and v.__module__ == aggregate.__name__
    ]
    assert public == ["derive_status"]  # one pure read; no setter, no store
    assert not any(
        w in n for n in vars(aggregate) for w in ("set_", "write", "assign", "store", "put")
    )


def test_cc9_a_derived_value_that_an_action_writes_is_refused():
    d = Coupling(
        id="agg-d1",
        kind="aggregate",
        constraint="d1",
        status_type=TYPE,
        tier="flag",
        reason="d1 is the least advanced of the asserting plants",
    )
    assert verify_couplings((d,), FACTS) == ()
    written = replace(FACTS, written_by={"d1": ("water",)})
    assert [r.id for r in verify_couplings((d,), written)] == ["RR-67"]
