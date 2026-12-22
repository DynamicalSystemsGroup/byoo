"""WP6b-1 A6c, N-b (ACE, `WP6b-1-decisions.md` 22 Dec 08:00) and RR-89 (ACE, 22 Dec 13:43): assembly refuses a name
map that is not idempotent, one where a name is both the target of an entry and the source of a different entry,
so that reading a name through the map twice would differ from reading it once. The step compares mapped images
(`tests/step/test_name_map_images.py`), which is only well defined for an idempotent map.

Every shape is tried in each of the three parts: a chain (a to b, b to c), a longer chain, a cycle of two and of
three, an entry onto itself (fine), an entry onto a name that maps to itself (fine), and several names onto one
target (fine). One reason is raised for each entry whose target is itself the source of an entry that sends it
elsewhere, found as the entry, at the name map's part and the source name.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from test_written_types import _domain_tier, ids, only3, run3

from byoo.assembly.pair import NameMap

# each part: its field, three domain names of its kind (declared by the instance), and a fixture for the instance
PARTS = {
    "record_types": ("record type", ("T1", "T2", "T3")),
    "checks": ("check", ("c1", "c2", "c3")),
}


def names(part: str, mapping: dict[str, str]) -> NameMap:
    return NameMap(**{part: mapping})


CONTRACT = Path(__file__).resolve().parents[2] / "docs/contracts/assembly-checks.md"
REQUIRED = "an idempotent name map: no target of an entry is the source of an entry that sends it elsewhere"


def rr89(got):
    return [r for r in got if r.id == "RR-89"]


@pytest.mark.parametrize("part", PARTS)
class TestEveryShapeInTheNamedParts:
    def test_a_chain_of_two_entries_is_refused_once_at_its_first_entry(self, part):
        a, b, _c = PARTS[part][1]
        got = only3("RR-89", names=names(part, {"x": a, a: b}))
        assert len(got) == 1
        assert f"`x` -> `{a}`" in got[0].found and f"`{a}` -> `{b}`" in got[0].found
        assert PARTS[part][0] in got[0].where and "x" in got[0].where

    def test_a_chain_of_three_entries_is_refused_at_its_first_two(self, part):
        a, b, c = PARTS[part][1]
        got = only3("RR-89", names=names(part, {"x": a, a: b, b: c}))
        assert len(got) == 2

    def test_a_cycle_of_two_is_refused_at_both_entries(self, part):
        a, b, _c = PARTS[part][1]
        got = only3("RR-89", names=names(part, {a: b, b: a}))
        assert len(got) == 2

    def test_a_cycle_of_three_is_refused_at_each_entry(self, part):
        a, b, c = PARTS[part][1]
        got = only3("RR-89", names=names(part, {a: b, b: c, c: a}))
        assert len(got) == 3

    def test_an_entry_onto_itself_is_idempotent(self, part):
        a, b, c = PARTS[part][1]
        assert run3(names=names(part, {a: a})) == ()
        assert run3(names=names(part, {a: a, b: b, c: c})) == ()

    def test_an_entry_onto_a_name_that_maps_to_itself_is_idempotent(self, part):
        a, _b, _c = PARTS[part][1]
        assert run3(names=names(part, {"x": a, a: a})) == ()

    def test_several_names_onto_one_target_are_idempotent(self, part):
        a, _b, _c = PARTS[part][1]
        assert run3(names=names(part, {"x": a, "y": a, "z": a})) == ()

    def test_an_entry_onto_a_name_that_is_no_source_is_idempotent(self, part):
        a, b, _c = PARTS[part][1]
        assert run3(names=names(part, {"x": a, "y": b})) == ()

    def test_an_entry_onto_a_name_that_maps_elsewhere_is_refused_though_the_pair_would_resolve(
        self, part
    ):
        """The names resolve (both targets exist), and only the idempotence is wanting."""
        a, b, _c = PARTS[part][1]
        got = run3(names=names(part, {"x": a, a: b}))
        assert ids(got) == {"RR-89"}

    def test_the_reason_is_its_own_and_the_form_is_the_message_form(self, part):
        a, b, _c = PARTS[part][1]
        (r,) = rr89(run3(names=names(part, {"x": a, a: b})))
        assert str(r).startswith("RR-89: found ") and "; at check 3, pair, " in str(r)
        assert str(r).index("; at ") < str(r).index("; required ")
        assert r.found and r.where and r.required


def test_a_chain_in_the_tier_part_is_refused():
    got = only3("RR-89", names=NameMap(tiers={"t3": "u1", "u1": "t2"}), dom=_domain_tier("u1"))
    assert len(got) == 1 and "tier" in got[0].where and "t3" in got[0].where


def test_a_cycle_of_three_tiers_is_refused_at_each_entry_and_is_one_to_one():
    got = run3(names=NameMap(tiers={"t1": "t2", "t2": "t3", "t3": "t1"}))
    assert len(rr89(got)) == 3 and not [r for r in got if r.id == "RR-83"]


def test_an_entry_onto_itself_in_the_tier_part_is_idempotent():
    assert run3(names=NameMap(tiers={"t1": "t1", "t2": "t2"})) == ()


def test_a_tier_entry_onto_a_name_that_maps_to_itself_is_idempotent():
    assert run3(dom=_domain_tier("u1"), names=NameMap(tiers={"t3": "u1", "u1": "u1"})) == ()


def test_each_part_is_judged_alone_a_name_in_two_parts_is_no_chain():
    """`c1` is a check and `T1` a type: the parts are separate maps, so a name in two of them chains nothing."""
    assert run3(names=NameMap(record_types={"c1": "T1"}, checks={"T1": "c1"})) == ()


def test_the_three_parts_are_each_refused():
    got = rr89(
        run3(
            dom=_domain_tier("u1"),
            names=NameMap(
                record_types={"x": "T1", "T1": "T2"},
                checks={"y": "c1", "c1": "c2"},
                tiers={"t3": "u1", "u1": "t2"},
            ),
        )
    )
    assert len(got) == 3
    for part in ("record type part", "check part", "tier part"):
        assert sum(part in r.where for r in got) == 1


def test_the_accepted_instance_and_the_identity_raise_no_rr_89():
    assert run3() == () and run3(names=NameMap()) == ()


def test_the_entries_of_the_two_real_pairings_are_idempotent():
    from ant_entry.pairing import PAIRING as ANT
    from scat_tools.pairing import PAIRING as SCAT

    from byoo.assembly import check

    for p in (ANT, SCAT):
        assert "RR-89" not in {r.id for r in check(p).reasons}
        for part in (p.pair.names.record_types, p.pair.names.checks, p.pair.names.tiers):
            assert all(part.get(t, t) == t for t in part.values())  # applying the map twice = once


def test_the_required_text_is_the_words_of_the_contract_row():
    """RR-89's required column (the last cell of its row) and the reason's `required` are the same words."""
    (row,) = [x for x in CONTRACT.read_text().splitlines() if x.startswith("| RR-89 |")]
    assert row.rstrip().rstrip("|").split(" | ")[-1].strip() == REQUIRED
    for part in PARTS:
        a, b, _c = PARTS[part][1]
        (r,) = rr89(run3(names=names(part, {"x": a, a: b})))
        assert r.required == REQUIRED
