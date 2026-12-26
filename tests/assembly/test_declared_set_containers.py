"""A set given where a collection that does not allow sets is, is refused by its kind and is not read as one.

Some collections of a declaration are tuples or lists (the roles, the transitions, the tiers' rules, a field's
scopes): their order is the declaration. A set or a frozenset given there is a mistake an author can make (a loader
that builds a set), and it is refused as what it is, `which is not a tuple or a list`, one reason at the place of the
collection. It is not read as a collection: its members are not judged one by one, whatever they are. The few
collections a set may be (the actions that are always admissible, the operations, the derived values, the readers,
the values of a status set, the tiers) take a frozenset as they always did.
"""

from __future__ import annotations

import declaration_entries_support as des
import declared_kinds_support as dks
import pytest

from byoo.assembly import check

TUPLE_ONLY = [row for row in des.ROWS if row.path != "tiers.tiers"]
KEPT = "set"  # the one each collection a reader of `Names` judges takes; both run at the reader (`items`)
CASES = [
    pytest.param(row, make, id=f"{row.path}-{name}")
    for row in TUPLE_ONLY
    for name, make in des.SETS.items()
    if name == KEPT or des.own(row)
]


def reasons_of(pairing):
    del dks.CALLS[:]
    try:
        return check(pairing).reasons, None
    except Exception as err:  # noqa: BLE001 (the test says what was raised)
        return (), f"{type(err).__name__}: {str(err)[:100]}"


@pytest.mark.parametrize(("row", "make"), CASES)
def test_a_set_where_a_tuple_or_a_list_is_wanted_is_one_reason_of_its_kind(row, make):
    members = make({5, "x"})  # members that are no declaration: they are not judged
    reasons, raised = reasons_of(dks.put(dks.full(), dks.steps(row.path), members))
    assert raised is None, raised
    assert dks.CALLS == []
    assert len(reasons) == 1, [str(r) for r in reasons]
    (r,) = reasons
    assert r.found.startswith(f"{row.what}: ") and r.found.endswith(
        "which is not a tuple or a list"
    )
    assert "entry" not in r.found.split(":")[0], r.found


@pytest.mark.parametrize("row", [r for r in TUPLE_ONLY if not des.own(r)], ids=lambda r: r.path)
def test_each_collection_hands_the_set_to_the_reader_of_its_kind(row):
    """The reader of `Names` that judges a collection (`items`) is what refused the set; a collection that judged
    it by a check of its own is a failure here."""
    members = des.SETS[KEPT]({5, "x"})
    seen = dks.observed(dks.put(dks.full(), dks.steps(row.path), members), members)
    assert "items" in seen["routed"], seen["routed"]
