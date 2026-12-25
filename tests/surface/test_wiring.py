"""SN-18, R-5, R-6, OD1 and OP-2: every generic operation of the layer is in the catalogue and the dispatcher.

The generic operations are the core's (set and read), snapshot and return, versioned pairings and migrate,
and the work on sets (bulk trial and land, flags, sign-off by batch, promotion trial and land, the
deliverable, staleness). Each module states its own operations (`SPECS`) and the layer call each one is
(`CALLS`); `layer.wiring` joins them, and the catalogue offers exactly the declarations plus that list for
every pairing. An operation stated without a call, or a call no operation states, is refused when the list
is joined, so an operation cannot silently disappear. Each state-changing generic operation is either an
admission (OD1), which the operator's grant covers (OP-2), or a landing through the base's step; each has a
refusal path: an unbound call, an undeclared argument and a missing required argument are the surface's
errors.
"""

from __future__ import annotations

import dataclasses

import pytest
from byoo_surface.layer import bulk, catalogue, flags, identity, promote, staleness, wiring
from byoo_surface.layer import operations as ops
from byoo_surface.layer import snapshot as snap
from byoo_surface.layer.admission import Admitted
from byoo_surface.layer.refusals import BAD_ARGUMENTS, NOT_INSTALLED, UNBOUND, SurfaceError
from sets_kit import lifted
from sets_kit import started as sets_started
from surface_kit import ANA, BOT, kind_installed, started

KINDS = ("crates", "scat", "ant")

GENERIC = {
    "surface.entries",
    "surface.attributes",
    "surface.describe",
    "surface.start",
    "surface.state",
    "surface.findings",
    "surface.outstanding",
    "surface.trajectory",
    "surface.pairing-version",
    "surface.whoami",
    "surface.snapshot",
    "surface.snapshots",
    "surface.snapshot-read",
    "surface.return",
    "surface.migrate-look",
    "surface.migrate",
    "surface.bulk-trial",
    "surface.bulk-land",
    "surface.flags",
    "surface.signoff",
    "surface.promote-trial",
    "surface.promote",
    "surface.deliverable",
    "surface.stale",
    "surface.export",
    "surface.product",
}
"""Every generic operation, spelled out here so that a change of the set is seen."""


def _derived(pairing) -> list[str]:
    return [
        *(f"act.{catalogue.operation_name(a.name)}" for a in pairing.process.actions),
        *(f"read.{catalogue.operation_name(r)}" for r in pairing.readers),
    ]


@pytest.mark.parametrize("kind", KINDS)
def test_R5_the_offered_set_is_the_declarations_plus_every_generic_operation(kind):
    pairing = kind_installed(kind).pairing
    names = [s.name for s in catalogue.catalogue(pairing)]
    assert len(names) == len(set(names))
    assert set(names) == set(_derived(pairing)) | GENERIC
    assert names[: len(_derived(pairing))] == _derived(pairing)


def test_R5_the_generic_list_is_joined_from_each_module_s_own():
    parts = (snap.SPECS, wiring.migrate.SPECS, bulk.SPECS, flags.SPECS, promote.SPECS)
    parts += (wiring.product.SPECS, staleness.SPECS, catalogue.GENERIC_SPECS)
    assert wiring.SPECS == tuple(s for part in parts for s in part)
    assert wiring.specs() == wiring.SPECS  # read at call time, the same list while nothing is added
    assert {s.name for s in wiring.SPECS} == GENERIC


def test_R5_every_generic_operation_has_a_call_and_every_call_an_operation():
    assert {s.source[1] for s in wiring.SPECS} == set(wiring.CALLS)
    assert all(s.source[0] == "generic" for s in wiring.SPECS)
    assert wiring.problems(wiring.SPECS, wiring.CALLS) == ()


def test_R5_an_operation_stated_without_a_call_is_refused_when_joined():
    extra = dataclasses.replace(
        snap.SPECS[0], name="surface.unwired", source=("generic", "unwired")
    )
    found = wiring.problems((*wiring.SPECS, extra), wiring.CALLS)
    assert found and "unwired" in found[0]
    calls = dict(wiring.CALLS)
    calls["orphan"] = lambda s, a: None
    assert any("orphan" in p for p in wiring.problems(wiring.SPECS, calls))
    with pytest.raises(ValueError, match="unwired"):
        wiring.joined((*wiring.SPECS, extra), wiring.CALLS)


def test_OD1_every_state_changing_generic_operation_is_an_admission_or_a_landing_through_the_step():
    granted = identity.ANY_BOUND | identity.PERSON_BOUND
    for spec in wiring.SPECS:
        name = spec.source[1]
        admitted, stepped = name in wiring.ADMISSIONS, name in wiring.THROUGH_STEP
        if not spec.changes_state:
            assert not admitted and not stepped, name
            continue
        assert admitted != stepped, name  # exactly one
        if admitted:
            assert wiring.ADMISSIONS[name] in granted, (
                name
            )  # the operator's default grant covers it


@pytest.mark.parametrize("spec", wiring.SPECS, ids=lambda s: s.name)
def test_R9_every_generic_operation_has_its_refusal_paths(spec):
    s, instance = started("crates")
    unbound = ops.call(s, None, instance, spec.name, {})
    assert isinstance(unbound, SurfaceError) and unbound.kind == UNBOUND
    extra = ops.call(s, ANA, instance, spec.name, {"__unknown__": 1})
    assert isinstance(extra, SurfaceError) and extra.kind == BAD_ARGUMENTS
    if any(p.required for p in spec.parameters):
        missing = ops.call(s, ANA, instance, spec.name, {})
        assert isinstance(missing, SurfaceError) and missing.kind == BAD_ARGUMENTS


def test_R6_describe_lists_every_generic_operation():
    s, _ = started("crates")
    assert GENERIC <= {o.name for o in ops.describe(s, "crates").operations}


# ---- each new operation is reached through the dispatcher ------------------------------------------


def test_R5_snapshot_return_and_migrate_are_reached_through_the_dispatcher():
    s, instance = started("crates")
    taken = ops.call(s, ANA, instance, "surface.snapshot", {"name": "one", "justification": "j"})
    assert isinstance(taken, Admitted) and taken.act == "snapshot"
    listed = ops.call(s, ANA, instance, "surface.snapshots", {})
    assert [k.name for k in listed] == ["one"]
    read = ops.call(s, ANA, instance, "surface.snapshot-read", {"name": "one"})
    assert read.name == "one"
    back = ops.call(s, ANA, instance, "surface.return", {"name": "one", "justification": "j"})
    assert isinstance(back, Admitted) and back.act == "return"
    look = ops.call(s, ANA, instance, "surface.migrate-look", {"revision": "nowhere"})
    assert isinstance(look, SurfaceError) and look.kind == NOT_INSTALLED
    moved = ops.call(
        s, ANA, instance, "surface.migrate", {"revision": "nowhere", "justification": "j"}
    )
    assert isinstance(moved, SurfaceError) and moved.kind == NOT_INSTALLED


def test_R5_the_work_on_sets_is_reached_through_the_dispatcher():
    s, instance = sets_started()
    crate = {"type": "crate", "status": "open", "weight": 3, "colour": "red"}
    tried = ops.call(
        s,
        BOT,
        instance,
        "surface.bulk-trial",
        {"candidates": [{"action": "stow", "params": {"record": "c7", "crate": crate}}]},
    )
    assert isinstance(tried, bulk.SetTrial) and tried.lands, tried
    landed = ops.call(s, BOT, instance, "surface.bulk-land", {"handles": list(tried.handles)})
    assert isinstance(landed, bulk.SetLanded), landed
    listed = ops.call(s, BOT, instance, "surface.flags", {})
    assert isinstance(listed, flags.FlagsRead) and [f.name for f in listed.flags] == ["q1", "q2"]
    signed = ops.call(
        s,
        ANA,
        instance,
        "surface.signoff",
        {"action": "endorse", "attachments": {"sign": "Ana signs"}, "batch": ["q1"]},
    )
    assert isinstance(signed, flags.Signed) and signed.batch == ("q1",)
    trial = ops.call(
        s, BOT, instance, "surface.promote-trial", {"action": "lift", "records": ["s1"]}
    )
    assert isinstance(trial, promote.PromotionTrial) and trial.handle, trial
    promoted = ops.call(
        s,
        ANA,
        instance,
        "surface.promote",
        {"handle": trial.handle, "attachments": {"stamp": "Ana lifts s1"}},
    )
    assert isinstance(promoted, ops.Landed), promoted
    shown = ops.call(s, BOT, instance, "surface.deliverable", {})
    assert lifted("s1") in {p.name for p in shown.records}
    stale = ops.call(s, BOT, instance, "surface.stale", {})
    assert isinstance(stale, staleness.StaleRead)


@pytest.mark.parametrize(
    "arguments",
    [{"candidates": "stow"}, {"candidates": [{"params": {}}]}, {"candidates": [3]}],
    ids=["not-a-list", "no-action", "not-an-object"],
)
def test_R9_a_malformed_set_is_the_surface_s_error(arguments):
    s, instance = sets_started()
    got = ops.call(s, BOT, instance, "surface.bulk-trial", arguments)
    assert isinstance(got, SurfaceError) and got.kind == BAD_ARGUMENTS, got


def test_R5_no_required_attachment_is_rendered_as_required_on_a_generic_operation():
    for spec in wiring.SPECS:
        for p in spec.parameters:
            assert p.kind != catalogue.ATTACHMENT, (spec.name, p.name)
