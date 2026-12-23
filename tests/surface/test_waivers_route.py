"""R-8 for waivers: the surface reads the waivers landed as the step reads them, through the tool's waiver route,
from the trajectory (each waive landing's parameters name the finding) and the process records (its
justification). A justification's words never decide which finding a waiver excuses: a landing whose
parameters name finding A and whose words name finding B waives A only, in the findings read, in what is
outstanding and in a migration's report of waivers that would no longer apply.
"""

from __future__ import annotations

import json

import pytest
from byoo_surface.layer import operations as ops
from entries_kit import waiver_params
from surface_kit import ANA, BO, crate, started

ACTION = {"crates": ("excuse", "words"), "ant": ("waive", "justification")}


def _soft(session) -> list:
    return [r.finding for r in ops.findings(session).findings if r.finding.sense == "soft"]


def _two_soft(kind: str):
    """An instance with two soft findings of one rule on two records."""
    s, instance = started(kind)
    if kind == "crates":
        done = ops.act(
            s.session(BO, instance), "pack", "land",
            params={"name": "c3", "crate": crate(colour=None)},
        )  # fmt: skip
        assert isinstance(done, ops.Landed), done
    soft = _soft(s.session(ANA, instance))
    pairs = [(a, b) for a in soft for b in soft if a.id == b.id and a.record != b.record]
    assert pairs, f"{kind}'s seed has no two soft findings of one rule"
    return s, instance, pairs[0]


@pytest.mark.parametrize("kind", ["crates", "ant"])
def test_R8_a_waiver_excuses_the_finding_its_parameters_name_never_the_one_its_words_name(kind):
    s, instance, (named, worded) = _two_soft(kind)
    action, attachment = ACTION[kind]
    words = json.dumps({"rule": worded.id, "record": worded.record, "words": "this one instead"})
    got = ops.act(
        s.session(ANA, instance), action, "land",
        attachments={attachment: words}, params=waiver_params(named.id, named.record),
    )  # fmt: skip
    assert isinstance(got, ops.Landed), got
    session = s.session(ANA, instance)
    reported = {(r.finding.id, r.finding.record): r for r in ops.findings(session).findings}
    assert reported[(named.id, named.record)].waived
    assert reported[(named.id, named.record)].waiver is not None
    assert not reported[(worded.id, worded.record)].waived
    left = {(r.finding.id, r.finding.record) for r in ops.outstanding(session).findings}
    assert (worded.id, worded.record) in left and (named.id, named.record) not in left


def test_R8_a_waiver_with_plain_words_is_read_from_the_trajectory():
    s, instance, (named, other) = _two_soft("crates")
    got = ops.act(
        s.session(ANA, instance), "excuse", "land",
        attachments={"words": "paint ordered"}, params=waiver_params(named.id, named.record),
    )  # fmt: skip
    assert isinstance(got, ops.Landed), got
    reported = {
        (r.finding.id, r.finding.record): r.waived
        for r in ops.findings(s.session(ANA, instance)).findings
    }
    assert reported[(named.id, named.record)] and not reported[(other.id, other.record)]


def test_R8_a_landing_of_the_waive_action_that_names_no_finding_waives_nothing():
    s, instance, (one, other) = _two_soft("crates")
    words = json.dumps({"rule": one.id, "record": one.record, "words": "named in words only"})
    got = ops.act(
        s.session(ANA, instance), "excuse", "land",
        attachments={"words": words}, params={"rule": "no-such-rule", "record": "nowhere"},
    )  # fmt: skip
    reported = {
        (r.finding.id, r.finding.record): r.waived
        for r in ops.findings(s.session(ANA, instance)).findings
    }
    assert not reported[(one.id, one.record)] and not reported[(other.id, other.record)], got


# ---- no waiver part beside the route ------------------------------------------------------------------


def test_R8_a_bundle_with_a_waiver_part_is_refused_naming_the_part_and_the_route():
    import dataclasses

    from byoo_surface.layer.bundle import installed_of
    from byoo_surface.layer.refusals import NOT_INSTALLED, SurfaceError
    from entries_kit import crates_bundle

    class OldPart:  # the shape a waiver part had: it read waivers from the process records alone
        def ledger(self, records):
            return ()

        def finding(self, finding):
            return finding

    got = installed_of(dataclasses.replace(crates_bundle(), waivers=OldPart()))
    assert isinstance(got, SurfaceError) and got.kind == NOT_INSTALLED, got
    assert "`waivers`" in got.found and "route" in got.required and "\n" not in got.found


def test_R8_the_installed_pairing_has_no_waiver_part_and_the_layer_reads_none():
    import dataclasses

    from byoo_surface.layer.registry import Installed
    from surface_kit import PACKAGE

    assert "waivers" not in {f.name for f in dataclasses.fields(Installed)}
    layer = PACKAGE / "src" / "byoo_surface" / "layer"
    for source in layer.glob("*.py"):
        assert ".waivers" not in source.read_text(), source.name
