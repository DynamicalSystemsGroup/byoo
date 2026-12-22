"""WP6b-1 unit A6b: the surface's test pairings meet assembly's checks (RR-80, RR-84, RR-85).

The crates (`entries_kit`) and the sets (`sets_kit`) are synthetic pairings the surface's tests install. Since
WP6b-1 assembly asks every process ontology for its when-and-why attributes (RR-80), every action that changes
a record or a status for the types it may write (RR-84), and every waivable tier for a waiver rule that names
its action, attachments and parameters (RR-85). Each kit is accepted whole, its waive action lands through the
step as a waiver (PC-29), and a waiver of a finding at a tier that is not waivable is refused by the step.
"""

from __future__ import annotations

import pytest
import sets_kit
from entries_kit import CRATES_PAIRING, ant_bundle, crates_bundle, scat_bundle

from byoo.assembly import assemble, check
from byoo.process import Effect, Refusal, RefusalKind
from byoo.step import Landing, Request, TrialCopy
from byoo.tiers import WaiverRule

PAIRINGS = {
    "crates": CRATES_PAIRING,
    "sets": sets_kit.PAIRING,
    "ant": ant_bundle().pairing,
    "scat": scat_bundle().pairing,
}


@pytest.mark.parametrize("name", sorted(PAIRINGS))
def test_each_installed_pairing_is_accepted_by_assembly(name):
    out = check(PAIRINGS[name])
    assert out.accepted and out.check3_ran, [str(r) for r in out.reasons]


@pytest.mark.parametrize("name", ["crates", "sets"])
def test_each_kit_states_the_four_attributes(name):
    keys = {a.key for a in PAIRINGS[name].process.attributes}
    assert {"who-acts", "what-is-carried", "how-deep", "what-is-signed"} <= keys


@pytest.mark.parametrize("name", ["crates", "sets"])
def test_each_kit_s_writing_actions_list_their_written_types(name):
    for a in PAIRINGS[name].process.actions:
        if a.effect in (Effect.RECORD, Effect.STATUS):
            assert a.writes, a.name


@pytest.mark.parametrize("name", ["crates", "sets"])
def test_each_kit_s_waivable_tier_has_a_full_waiver_rule(name):
    p = PAIRINGS[name]
    rules = p.tiers.waiver_rules
    assert rules and all(isinstance(r, WaiverRule) for r in rules), rules
    waivable = {t.name for t in p.tiers.tiers if t.waivable}
    assert {r.tier for r in rules} == waivable


def test_the_crates_excuse_lands_through_the_step_and_a_stop_tier_finding_is_refused():
    bundle = crates_bundle()
    tool = assemble(bundle.pairing)
    from byoo.step import InMemoryTrialPort

    seed = bundle.seeds["two"]()
    port = InMemoryTrialPort(stage=seed.stage, records=dict(seed.records))
    port_weightless = bundle.seeds["weightless"]()
    step = tool.step(port, bundle.operations, judge=bundle.judge, guards=bundle.guards)
    assert step.waivers is not None
    words = {"words": "the paint is coming"}
    got = step.land(
        Request("excuse", "Ana", "keeper", words, {"rule": "crate-colour", "record": "c2"})
    )
    assert isinstance(got, Landing), got
    port2 = InMemoryTrialPort(stage=port_weightless.stage, records=dict(port_weightless.records))
    step2 = tool.step(port2, bundle.operations, judge=bundle.judge, guards=bundle.guards)
    refused = step2.land(
        Request("excuse", "Ana", "keeper", words, {"rule": "crate-weight", "record": "c9"})
    )
    assert isinstance(refused, Refusal) and refused.kind is RefusalKind.NOT_WAIVABLE, refused
    assert isinstance(seed, TrialCopy)
