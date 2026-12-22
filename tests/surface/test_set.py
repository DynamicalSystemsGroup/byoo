"""R-7 (F-1): set. Entries are found through the registry lookup; each entry's when-and-why attributes are read
back as the entry states them; assembly accepts, or refuses with every reason passed through unchanged; an
accepted pairing starts an instance, admitted through MX-8, whose pairing and pairing version are read back.

Shown on SCAT, ANT and the synthetic pairing, and on one broken copy per assembly check.
"""

from __future__ import annotations

import dataclasses
import json

import pytest
from byoo_surface.layer import operations as ops
from byoo_surface.layer.admission import Admitted
from byoo_surface.layer.refusals import (
    INSTANCE_EXISTS,
    NO_INSTANCE,
    NOT_GRANTED,
    NOT_IN_STATE_SPACE,
    NOT_INSTALLED,
    Refused,
    SurfaceError,
    encode,
    rejection_fields,
)
from byoo_surface.layer.registry import Registry
from surface_kit import (
    ANA,
    BO,
    BOT,
    CRATES_PAIRING,
    SEED,
    bindings_for,
    crate_findings,
    crates_installed,
    kind_installed,
    surface,
)

from byoo.assembly import check
from byoo.assembly.domain import TypeDecl
from byoo.assembly.pair import PairDeclaration
from byoo.process import Action, Effect
from byoo.step import Finding, StateSpaceRefusal, TrialCopy, WholeJudge
from byoo.step.judge import refuse_outside

KINDS = ("crates", "scat", "ant")


@pytest.fixture(scope="module")
def three():
    return {k: kind_installed(k) for k in KINDS}


# ---- the registry lookup ---------------------------------------------------------------------------


def test_R7_entries_are_found_through_the_registry_lookup(three):
    s = surface(*three.values(), bindings=bindings_for("crates", "x"))
    listed = ops.entries(s)
    assert [e.name for e in listed] == list(KINDS)
    assert all(e.accepted and e.reasons == () and e.problems == () for e in listed)
    for k, inst in three.items():
        assert s.registry.lookup(k).installed is inst
        assert dict(next(e for e in listed if e.name == k).versions) == dict(inst.versions)
    missing = ops.attributes(s, "nothing-installed")
    assert isinstance(missing, SurfaceError) and missing.kind == NOT_INSTALLED


def test_R7_the_registry_is_filled_from_operator_references():
    reg = Registry.load(["surface_kit:CRATES"])
    (entry,) = reg.entries()
    assert entry.name == "crates" and entry.accepted
    with pytest.raises(ValueError):
        Registry.load(["no reference"])


def test_R7_when_and_why_attributes_are_read_back_as_the_entry_states_them(three):
    from ant_entry.attributes import ATTRIBUTES

    s = surface(*three.values())
    got = ops.attributes(s, "ant")
    assert got.attributes is ATTRIBUTES  # the entry's own object: no wording added
    assert encode(got)["value"]["attributes"] == json.loads(json.dumps(ATTRIBUTES, default=list))
    assert ops.attributes(s, "scat").attributes is None  # SCAT states none
    assert ops.attributes(s, "crates").attributes is three["crates"].attributes
    assert ops.describe(s, "ant").attributes is ATTRIBUTES


# ---- assembly passed through unchanged -------------------------------------------------------------


def _broken():
    from ant_entry import pairing as ant

    crates = crates_installed()
    # check 1: an action declared twice
    p1 = dataclasses.replace(
        CRATES_PAIRING.process,
        actions=(*CRATES_PAIRING.process.actions, Action("pack", Effect.READ)),
    )
    # check 2: a type with no statement of how a record is identified
    d2 = dataclasses.replace(CRATES_PAIRING.domain, types=(TypeDecl("crate"),))
    one = dataclasses.replace(crates, pairing=dataclasses.replace(CRATES_PAIRING, process=p1))
    two = dataclasses.replace(crates, pairing=dataclasses.replace(CRATES_PAIRING, domain=d2))
    # check 3: ANT with no operation declared for its writing actions
    three = dataclasses.replace(
        kind_installed("ant"),
        pairing=dataclasses.replace(ant.PAIRING, pair=PairDeclaration(operations=frozenset())),
    )
    return {"check 1": one, "check 2": two, "check 3": three}


@pytest.mark.parametrize("which", ["check 1", "check 2", "check 3"])
def test_R7_assembly_refuses_with_every_reason_passed_through_unchanged(which):
    broken = _broken()[which]
    expected = check(broken.pairing)
    assert not expected.accepted
    s = surface(broken, bindings=bindings_for("crates", "b-1"))
    (listed,) = ops.entries(s)
    assert not listed.accepted
    assert listed.reasons == expected.reasons  # the base's Rejection objects, every one, in order
    assert listed.note == expected.note
    assert encode(listed)["value"]["reasons"] == [rejection_fields(r) for r in expected.reasons]
    got = ops.start(s.session(ANA, "b-1"), broken.name, "first", None)
    assert isinstance(got, SurfaceError) and got.kind == NOT_INSTALLED
    assert got.detail["assembly"] == expected
    assert isinstance(ops.state(s.session(ANA, "b-1")), SurfaceError)


def test_R7_a_pairing_the_surface_cannot_offer_is_listed_with_the_surface_s_reasons():
    p = dataclasses.replace(
        CRATES_PAIRING.process,
        actions=(*CRATES_PAIRING.process.actions, Action("@start", Effect.READ)),
    )
    no_reader = crates_installed(readers={})
    marked = crates_installed(name="marked", pairing=dataclasses.replace(CRATES_PAIRING, process=p))
    s = surface(no_reader, marked)
    by = {e.name: e for e in ops.entries(s)}
    assert not by["crates"].accepted and "tally" in by["crates"].problems[0].found
    assert not by["marked"].accepted
    assert any("@start" in p.found for p in by["marked"].problems)
    assert all(p.kind == NOT_INSTALLED for e in by.values() for p in e.problems)


# ---- start, admitted through MX-8 -------------------------------------------------------------------


@pytest.mark.parametrize("kind", KINDS)
def test_R7_an_accepted_pairing_starts_an_instance_whose_pairing_and_version_are_read_back(
    kind, three
):
    s = surface(three[kind], bindings=bindings_for(kind, "i-1"))
    session = s.session(ANA, "i-1")
    assert isinstance(ops.pairing_version(session), SurfaceError)  # not started yet
    got = ops.start(session, kind, "the first state", SEED[kind])
    assert isinstance(got, Admitted) and got.act == "start"
    pv = ops.pairing_version(session)
    assert pv.entry == kind
    assert pv.made_under == dict(three[kind].versions) == pv.current
    assert ops.state(session).records == three[kind].seeds[SEED[kind]]().records


def test_R7_the_start_is_recorded_in_the_trajectory_with_its_facts(three):
    s = surface(three["crates"], bindings=bindings_for("crates", "i-1"))
    session = s.session(ANA, "i-1")
    got = ops.start(session, "crates", "begin the yard", "two")
    t = ops.trajectory(session)
    (entry,) = t.entries
    assert entry == got.entry
    assert (entry.action, entry.actor, entry.role, entry.decider) == (
        "@start",
        "Ana",
        "keeper",
        None,
    )
    assert entry.attachments == ("justification", "admission")
    words, facts = t.process_records
    assert (words.name, words.content) == ("justification", "begin the yard")
    stated = json.loads(facts.content)
    assert stated["entry"] == "crates" and stated["seed"] == "two"
    assert stated["made under"] == dict(three["crates"].versions)
    assert stated["digest"] == ops.state(session).digest
    assert t.version == got.version == ops.state(session).version


def test_R7_a_seed_outside_X_is_refused_by_the_base_and_starts_nothing(three):
    s = surface(three["crates"], bindings=bindings_for("crates", "i-1"))
    session = s.session(ANA, "i-1")
    got = ops.start(session, "crates", "first", "weightless")
    seed = three["crates"].seeds["weightless"]()
    expected = refuse_outside("@start", WholeJudge(crate_findings)(TrialCopy("", {}), seed))
    assert isinstance(got, Refused) and isinstance(got.refusal, StateSpaceRefusal)
    assert got.refusal == expected
    assert ops.state(session).kind == NO_INSTANCE


def test_R7_a_hard_finding_the_empty_state_already_has_is_refused_by_the_surface():
    def needs_a_crate(copy):
        if not copy.records:
            yield Finding("completeness rule", "one-crate", "*", "stop", "hard", "no crate")

    inst = crates_installed(judge=WholeJudge(needs_a_crate))
    s = surface(inst, bindings=bindings_for("crates", "i-1"))
    got = ops.start(s.session(ANA, "i-1"), "crates", "first", None)
    assert isinstance(got, SurfaceError) and got.kind == NOT_IN_STATE_SPACE
    assert [f.id for f in got.detail] == ["one-crate"]
    assert got.kind.startswith("surface:")


def test_R7_start_is_granted_to_persons_by_default_and_the_operator_may_grant_otherwise(three):
    s = surface(three["crates"], bindings=bindings_for("crates", "i-1"))
    got = ops.start(s.session(BOT, "i-1"), "crates", "first", "two")
    assert isinstance(got, SurfaceError) and got.kind == NOT_GRANTED
    granted = surface(
        three["crates"], bindings=bindings_for("crates", "i-1", bot=frozenset({"start"}))
    )
    assert isinstance(ops.start(granted.session(BOT, "i-1"), "crates", "first", "two"), Admitted)
    refused = surface(
        three["crates"], bindings=bindings_for("crates", "i-1", ana=frozenset({"snapshot"}))
    )
    assert ops.start(refused.session(ANA, "i-1"), "crates", "first", "two").kind == NOT_GRANTED


def test_R7_an_instance_is_started_once(three):
    s = surface(three["crates"], bindings=bindings_for("crates", "i-1"))
    session = s.session(ANA, "i-1")
    ops.start(session, "crates", "first", "two")
    before = ops.state(session)
    again = ops.start(session, "crates", "again", None)
    assert isinstance(again, SurfaceError) and again.kind == INSTANCE_EXISTS
    assert ops.state(session) == before


def test_R7_two_racing_starts_leave_one_start_and_the_loser_writes_nothing(three):
    """The loser's write is held until the winner's start has landed (between its check and its write)."""
    s = surface(three["crates"], bindings=bindings_for("crates", "i-1"))
    original = s.store.open
    held = []

    def open_(name):
        view = original(name)
        real = view.replace

        def replace(copy, records, entry):
            if not held:  # the first write to arrive is the loser's: the winner starts first
                held.append(True)
                won.append(ops.start(s.session(BO, "i-1"), "crates", "the winner", "two"))
            return real(copy, records, entry)

        view.replace = replace
        return view

    won = []
    s.store.open = open_
    lost = ops.start(s.session(ANA, "i-1"), "crates", "the loser", None)
    s.store.open = original
    assert isinstance(won[0], Admitted)
    assert isinstance(lost, SurfaceError) and lost.kind == INSTANCE_EXISTS
    entries = ops.trajectory(s.session(ANA, "i-1")).entries
    assert [(e.action, e.actor) for e in entries] == [("@start", "Bo")]
    assert set(ops.state(s.session(ANA, "i-1")).records) == {"c1", "c2"}
