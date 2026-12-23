"""R-5, the layer's half: the operations offered are derived from the pairing's declarations, not written.

For SCAT, ANT and a synthetic third pairing, the catalogue offers exactly one operation per declared action and
per declared reader, plus the generic operations, and nothing else. A copy of a pairing with an action renamed,
added or removed offers the set changed accordingly, with no change to the surface's package. The schema
describes and never gates (no parameter carries a set of allowed values), and every operation offered is one
the dispatcher runs.
"""

from __future__ import annotations

import dataclasses
import re

import pytest
from byoo_surface.layer import catalogue
from byoo_surface.layer import operations as ops
from byoo_surface.layer.refusals import BAD_ARGUMENTS, NO_OPERATION, SurfaceError
from surface_kit import ANA, bindings_for, kind_installed, package_digest, started, surface

from byoo.process import Action, Attribution, Effect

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
"""The generic operations, spelled out here so that a change of the set is seen."""


def _slug(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9_-]+", "_", name).strip("_")


def derived(pairing) -> list[str]:
    """The operations the declarations give, computed here independently of the catalogue."""
    return [
        *(f"act.{_slug(a.name)}" for a in pairing.process.actions),
        *(f"read.{_slug(r)}" for r in pairing.readers),
    ]


@pytest.fixture(scope="module")
def three():
    return {k: kind_installed(k) for k in KINDS}


@pytest.mark.parametrize("kind", KINDS)
def test_R5_the_offered_set_equals_the_declarations_plus_the_generic_operations(kind, three):
    pairing = three[kind].pairing
    names = [s.name for s in catalogue.catalogue(pairing)]
    assert len(names) == len(set(names))
    assert set(names) == set(derived(pairing)) | GENERIC
    assert names[: len(derived(pairing))] == derived(pairing)  # declaration order, untouched


@pytest.mark.parametrize("kind", KINDS)
def test_R5_each_operation_names_its_source_and_its_declared_attachments(kind, three):
    pairing = three[kind].pairing
    specs = {s.source: s for s in catalogue.catalogue(pairing)}
    for a in pairing.process.actions:
        spec = specs[("action", a.name)]
        attached = {p.name: p for p in spec.parameters if p.kind == "attachment"}
        assert set(attached) == {at.name for at in a.attachments}
        for at in a.attachments:
            assert attached[at.name].required is (at.requirement is Attribution.REQUIRED)
        assert spec.changes_state
    for r in pairing.readers:
        assert not specs[("reader", r)].changes_state


@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize("change", ["rename", "add", "remove"])
def test_R5_a_copy_with_an_action_changed_offers_the_set_changed_accordingly(kind, change, three):
    before = package_digest()
    pairing = three[kind].pairing
    actions = pairing.process.actions
    first = actions[1]
    if change == "rename":
        new = (*actions[:1], dataclasses.replace(first, name="quux_relabelled"), *actions[2:])
    elif change == "add":
        new = (*actions, Action("quux_added", Effect.READ))
    else:
        new = (*actions[:1], *actions[2:])
    copy = dataclasses.replace(pairing, process=dataclasses.replace(pairing.process, actions=new))
    got = {s.name for s in catalogue.catalogue(copy)}
    old = {s.name for s in catalogue.catalogue(pairing)}
    if change == "rename":
        assert got == (old - {f"act.{first.name}"}) | {"act.quux_relabelled"}
    elif change == "add":
        assert got == old | {"act.quux_added"}
    else:
        assert got == old - {f"act.{first.name}"}
    assert package_digest() == before  # no line of the surface changed


def test_R5_the_schema_describes_and_never_gates():
    fields = {f.name for f in dataclasses.fields(catalogue.Parameter)}
    assert fields == {"name", "kind", "required", "description"}  # no set of allowed values


@pytest.mark.parametrize("kind", KINDS)
def test_R5_the_catalogue_reads_the_declarations_only(kind, three):
    a = catalogue.catalogue(three[kind].pairing)
    assert a == catalogue.catalogue(three[kind].pairing)
    s, _ = started(kind)
    assert ops.describe(s, kind).operations == a  # the same list, whatever the state


@pytest.mark.parametrize("kind", KINDS)
def test_R5_every_operation_offered_is_one_the_dispatcher_runs(kind):
    s, instance = started(kind)
    for spec in catalogue.catalogue(s.registry.lookup(kind).installed.pairing):
        got = ops.call(s, ANA, instance, spec.name, {"__unknown__": 1})
        assert isinstance(got, SurfaceError) and got.kind == BAD_ARGUMENTS, spec.name
    unknown = ops.call(s, ANA, instance, "act.not_declared_here", {})
    assert unknown.kind == NO_OPERATION


def test_R5_the_synthetic_pairing_shares_no_word_with_scat_ant_or_the_agentic_list():
    import importlib.util

    from surface_kit import CRATES_PAIRING, ROOT

    spec = importlib.util.spec_from_file_location("cv", ROOT / "scripts" / "check_vocabulary.py")
    cv = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cv)
    terms, _ = cv.build_terms()
    p = CRATES_PAIRING.process
    names = [r.name for r in p.roles] + list(p.stages) + list(p.status_schemes[0].values)
    names += [a.name for a in p.actions] + [t.name for t in CRATES_PAIRING.tiers.tiers]
    names += [at.name for a in p.actions for at in a.attachments] + list(CRATES_PAIRING.readers)
    words = {w for n in names for w in re.split(r"[_\-\s]+", n.lower())} | {
        n.lower() for n in names
    }
    assert not words & set(terms), words & set(terms)


def test_R5_one_surface_serves_several_pairings_with_their_own_sets(three):
    s = surface(*three.values(), bindings=bindings_for("crates", "x"))
    sets = {k: {o.name for o in ops.describe(s, k).operations} for k in KINDS}
    assert sets["crates"] != sets["scat"] != sets["ant"]
    assert all(GENERIC <= v for v in sets.values())
