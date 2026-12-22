"""WP6b-1 R-6: the when-and-why attributes of a process ontology and their refusal (PC-33; AX-22, RR-80, RR-81).

A process ontology states, for each of four required keys, an answer with one or more citations of the
declarations that make it true, or a declared silence with its reason. A citation has a kind of a closed set of
ten and the names that pick its declaration out; a tier or a waiver rule resolves against the tiers the process
entry carries (PC-28, R-N23), every other kind against the process ontology. The base never reads an answer's
words and never uses an attribute to admit or refuse an action.

One test per case of BI-83 (RR-80) and BI-84 (RR-81), each the accepted instance with one change, asserting
that the reason named is the only one raised; then one positive and one negative citation of every kind; then
the three process entries (SCAT's, ANT's and the test pairing of `tests/pairings`) accepted.
"""

from __future__ import annotations

from dataclasses import replace

import pytest
from test_check3 import TIERS, domain, pair, process

from byoo.assembly import Pairing, check
from byoo.assembly.attributes import check_attributes
from byoo.assembly.reason import Rejection
from byoo.process import (
    REQUIRED_KEYS,
    Attachment,
    Attribute,
    Attribution,
    Citation,
    CitationKind,
    Effect,
    PermissionRule,
    ProcessOntology,
)
from byoo.process.ontology import AdmissibilityEntry

WHO, CARRY, DEPTH, SIGNED = REQUIRED_KEYS


def cite(kind: str, *names: str) -> Citation:
    return Citation(kind, names)


def base_process() -> ProcessOntology:
    """test_check3's process ontology with written types, an attachment, a permission rule and an
    admissibility entry, so that every kind of citation has a declaration to name."""
    o = process()
    actions = tuple(
        replace(a, writes=("T1",)) if a.effect in (Effect.RECORD, Effect.STATUS) else a
        for a in o.actions
    )
    actions = tuple(
        replace(a, attachments=(Attachment("n1"),)) if a.name == "a1" else a for a in actions
    )
    return replace(
        o,
        actions=actions,
        permissions=(PermissionRule("R1", "a1"),),
        admissibility=(AdmissibilityEntry("a1", stage="A"),),
    )


def answered(**over: Attribute) -> tuple[Attribute, ...]:
    """The four required keys, each citing role R1, with any key replaced by `over`."""
    plain = {k: Attribute(k, "R1 does it.", (cite("role", "R1"),)) for k in REQUIRED_KEYS}
    plain.update({a.key: a for a in over.values()})
    return tuple(plain.values())


def proc(*attributes: Attribute) -> ProcessOntology:
    return replace(base_process(), attributes=attributes or answered())


def reasons(o: ProcessOntology, tiers=TIERS) -> tuple[Rejection, ...]:
    return check_attributes(o, tiers)


def only(rr: str, o: ProcessOntology, tiers=TIERS) -> tuple[Rejection, ...]:
    got = reasons(o, tiers)
    assert {r.id for r in got} == {rr}, [str(r) for r in got]
    for r in got:
        text = str(r)
        assert text.startswith(f"{rr}: found ") and "; at check 1, process ontology, " in text
        assert text.index("found ") < text.index("; at ") < text.index("; required ")
    return got


# ---- the accepted instance, and the schema


def test_the_four_required_keys_are_one_per_question_of_amendment_1_in_its_order():
    assert REQUIRED_KEYS == ("who-acts", "what-is-carried", "how-deep", "what-is-signed")


def test_the_closed_set_of_citation_kinds_has_the_ten_of_pc_33():
    assert {k.value for k in CitationKind} == {
        "role",
        "action",
        "attachment",
        "stage",
        "transition",
        "status change",
        "permission rule",
        "admissibility entry",
        "tier",
        "waiver rule",
    }


def test_the_accepted_instance_raises_nothing():
    assert reasons(proc()) == ()


def test_the_composing_entry_runs_the_attribute_check_in_check_1():
    p = Pairing(replace(base_process(), attributes=()), domain(), TIERS, pair())
    report = check(p)
    assert {r.id for r in report.check1} == {"RR-80"}
    assert report.check3_ran is False
    assert check(replace(p, process=proc())).accepted


def test_further_keys_are_allowed_in_the_same_form():
    extra = Attribute("when to choose it", "When R1 is present.", (cite("role", "R1"),))
    assert reasons(proc(*answered(), extra)) == ()


# ---- RR-80 (BI-83): a required key neither answered nor declared silent


def test_rr80_bi83_a_required_key_stated_nowhere():
    got = only("RR-80", proc(*(a for a in answered() if a.key != DEPTH)))
    assert len(got) == 1 and DEPTH in got[0].found and DEPTH in got[0].where


def test_rr80_bi83_a_key_answered_in_words_with_no_citation():
    got = only("RR-80", proc(*answered(d=Attribute(DEPTH, "Deep enough.", ()))))
    assert DEPTH in got[0].where


def test_rr80_bi83_a_key_declared_silent_with_no_reason():
    for blank in ("", "   "):
        only("RR-80", proc(*answered(d=Attribute(DEPTH, silent=True, reason=blank))))


def test_rr80_a_key_declared_silent_with_its_reason_is_accepted():
    silent = Attribute(DEPTH, silent=True, reason="the process says nothing on review")
    assert reasons(proc(*answered(d=silent))) == ()


def test_rr80_every_missing_key_is_its_own_reason():
    got = only("RR-80", replace(base_process(), attributes=()))
    assert len(got) == 4
    assert [k for k in REQUIRED_KEYS if any(k in r.where for r in got)] == list(REQUIRED_KEYS)


# ---- RR-81 (BI-84): a citation that names nothing, or of a kind outside the set


def test_rr81_bi84_a_role_that_is_not_declared():
    got = only("RR-81", proc(*answered(w=Attribute(WHO, "R9 acts.", (cite("role", "R9"),)))))
    assert "R9" in got[0].found and WHO in got[0].where


def test_rr81_bi84_a_tier_the_process_entry_does_not_carry():
    only("RR-81", proc(*answered(d=Attribute(DEPTH, "t9 blocks.", (cite("tier", "t9"),)))))


def test_rr81_bi84_a_kind_outside_the_closed_set():
    got = only("RR-81", proc(*answered(d=Attribute(DEPTH, "Red.", (cite("colour", "red"),)))))
    assert "colour" in got[0].found


def test_rr81_a_waiver_rule_the_process_entry_carries_is_accepted():
    ok = Attribute(DEPTH, "t2 may be waived.", (cite("waiver rule", "t2"),))
    assert reasons(proc(*answered(d=ok))) == ()


def test_rr81_tiers_and_waiver_rules_resolve_against_the_tiers_carried_not_the_ontology():
    """R-N23: the same citation resolves or not according to the tiers the entry carries."""
    o = proc(*answered(d=Attribute(DEPTH, "t2.", (cite("tier", "t2"), cite("waiver rule", "t2")))))
    assert reasons(o) == ()
    narrower = replace(
        TIERS, tiers=tuple(t for t in TIERS.tiers if t.name != "t2"), waiver_rules=()
    )
    got = only("RR-81", o, narrower)
    assert len(got) == 2


def test_rr81_one_bad_citation_among_good_ones_is_refused_alone():
    mixed = Attribute(WHO, "R1 and R9.", (cite("role", "R1"), cite("role", "R9")))
    got = only("RR-81", proc(*answered(w=mixed)))
    assert len(got) == 1


def test_rr81_a_citation_on_a_further_key_is_checked_too():
    extra = Attribute("when to choose it", "Ask R9.", (cite("role", "R9"),))
    only("RR-81", proc(*answered(), extra))


# ---- every kind of citation: one that resolves, one that does not

GOOD_AND_BAD = {
    "role": (("R1",), ("R9",)),
    "action": (("a1",), ("a9",)),
    "attachment": (("a1", "n1"), ("a1", "n9")),
    "stage": (("A",), ("Z",)),
    "transition": (("t1",), ("t9",)),
    "status change": (("c1",), ("c9",)),
    "permission rule": (("R1", "a1"), ("M1", "a1")),
    "admissibility entry": (("a1",), ("a3",)),
    "tier": (("t1",), ("t9",)),
    "waiver rule": (("t2",), ("t1",)),
}


@pytest.mark.parametrize("kind", sorted(GOOD_AND_BAD))
def test_each_kind_of_citation_resolves_against_its_declarations(kind):
    good, bad = GOOD_AND_BAD[kind]
    assert reasons(proc(*answered(w=Attribute(WHO, "x", (Citation(kind, good),))))) == ()
    only("RR-81", proc(*answered(w=Attribute(WHO, "x", (Citation(kind, bad),)))))


@pytest.mark.parametrize("kind", sorted(GOOD_AND_BAD))
def test_a_citation_with_the_wrong_number_of_names_names_nothing(kind):
    good, _ = GOOD_AND_BAD[kind]
    for names in ((), (*good, "extra")):
        only("RR-81", proc(*answered(w=Attribute(WHO, "x", (Citation(kind, names),)))))


def test_an_attachment_citation_needs_the_action_to_declare_it():
    """The attachment n1 is a1's; citing it on a3, which declares none, names nothing."""
    only("RR-81", proc(*answered(w=Attribute(WHO, "x", (cite("attachment", "a3", "n1"),)))))


def test_an_actor_attachment_citation_needs_an_action_that_carries_its_actor():
    """The actor is an attachment only of an action whose attribution is not `none` (PC-32): citing it on
    a3, whose attribution is `none`, names nothing; citing it on a1 made to require its actor is accepted."""
    only("RR-81", proc(*answered(w=Attribute(WHO, "x", (cite("attachment", "a3", "actor"),)))))
    o = proc(*answered(w=Attribute(WHO, "x", (cite("attachment", "a1", "actor"),))))
    o = replace(
        o,
        actions=tuple(
            replace(a, attribution=Attribution.REQUIRED) if a.name == "a1" else a for a in o.actions
        ),
    )
    assert reasons(o) == ()


def test_a_key_stated_twice_has_every_statement_checked():
    """The contract is silent on a key stated more than once. This records what the check does now:
    neither the first nor the last statement wins; every statement of the key is checked, so a bad one is
    refused wherever it stands, and two well-formed statements are both accepted."""
    good = Attribute(WHO, "R1 does it.", (cite("role", "R1"),))
    bare = Attribute(WHO, "R1 does it.")
    assert reasons(proc(*answered(), good)) == ()
    only("RR-80", proc(*answered(w=good), bare))
    only("RR-80", proc(bare, *answered(w=good)))


def test_the_base_never_reads_the_words_of_an_answer():
    """An answer's words may be anything; only the citations are checked."""
    for words in ("", "false", "R9 acts and t9 blocks"):
        a = Attribute(WHO, words, (cite("role", "R1"),))
        assert reasons(proc(*answered(w=a))) == ()


# ---- the three process entries are accepted


def _entry_reasons(pairing: Pairing) -> set[str]:
    return {r.id for r in check(pairing).reasons}


def test_scats_process_entry_states_every_key_and_is_accepted():
    from scat_tools.pairing import PAIRING

    keys = {a.key for a in PAIRING.process.attributes}
    assert set(REQUIRED_KEYS) <= keys
    assert check_attributes(PAIRING.process, PAIRING.tiers) == ()
    assert _entry_reasons(PAIRING) == set()


def test_scats_who_acts_cites_exactly_the_permissions_and_status_changes_that_decide():
    """SCAT's `who-acts` answer cites every role, every status change (with its decider) and exactly the
    permission rules that deny a role an action; and the assistant is denied exactly the status changes
    into and out of the top status, the one fact those rules bear on."""
    from scat_tools.pairing import PAIRING
    from scat_tools.process.instance import ASSISTANT, SET_STATUS, TOP

    o = PAIRING.process
    who = {a.key: a for a in o.attributes}[WHO]
    by_kind: dict[str, set] = {}
    for c in who.cites:
        by_kind.setdefault(c.kind, set()).add(tuple(c.names))
    denied = [p for p in o.permissions if not p.allow]
    assert by_kind["permission rule"] == {(p.role, p.action) for p in denied}
    assert by_kind["status change"] == {(c.id,) for c in o.status_changes}
    assert by_kind["role"] == {(r.name,) for r in o.roles}
    assistant = [p for p in denied if p.role == ASSISTANT]
    assert {(p.action, p.status, p.from_status) for p in assistant} == {
        (SET_STATUS, TOP, None),
        (SET_STATUS, None, TOP),
    }


def test_ants_process_entry_states_every_key_and_is_accepted():
    from ant_entry.pairing import PAIRING

    assert set(REQUIRED_KEYS) <= {a.key for a in PAIRING.process.attributes}
    assert check_attributes(PAIRING.process, PAIRING.tiers) == ()
    assert _entry_reasons(PAIRING) == set()


def test_the_test_pairings_process_entry_states_every_key_and_is_accepted():
    import importlib.util
    from pathlib import Path

    path = Path(__file__).resolve().parents[1] / "pairings" / "lab_pairing.py"
    spec = importlib.util.spec_from_file_location("lab_pairing_for_attributes", path)
    lab = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(lab)
    pairing = lab.pairing()
    assert set(REQUIRED_KEYS) <= {a.key for a in pairing.process.attributes}
    assert check_attributes(pairing.process, pairing.tiers) == ()
    assert _entry_reasons(pairing) == set()


def test_every_citation_of_the_entries_is_of_a_kind_of_the_set():
    from ant_entry.pairing import PAIRING as ANT
    from scat_tools.pairing import PAIRING as SCAT

    kinds = {k.value for k in CitationKind}
    for p in (SCAT, ANT):
        for a in p.process.attributes:
            assert a.silent or a.cites, a.key
            assert all(c.kind in kinds for c in a.cites), a.key
