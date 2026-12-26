"""The pairing `heavy-glossary`: SCAT's heavy process on the glossary knowledge complex, listed by the registry,
assembled, and operated from a seed to an exported product.

The matrix refused the default construction of this pairing with 70 reasons (`docs/registry/matrix.md`, "heavy
on glossary"): every record type the heavy process names (RR-48, RR-82), the glossary's tier `problem` (RR-54)
and the done check the top status names (RR-73), all at check 3. The listed pairing resolves them: a name map
whose record-type part sends each type the offered actions write to a type the glossary declares and whose tier
part reads the heavy process's tiers as the glossary's, and the done check supplied.

The human checkpoint holds on the glossary as on `agentic-glossary`: a canonical definition (a face) is explicit,
and signed off, only by a person's act. In the heavy process that act is the coder's status change to the top
status, carrying a person's signature (an attestation). Below it a face that is explicit or carries a sign-off is
refused as outside the state space (DC-16); at it `GLO-SIGNOFF` holds as the glossary states it; a face at the top
status is not revised (the heavy process's lock). The pairing is found through the registry's catalogue (its
descriptor and the declaration it names), and the surface installs the bundle beside that declaration. The
expected values come from the two entries' own declarations and the glossary's worked data, never from the
pairing under test; the refusal kinds are the base's names for them, written here.
"""

from __future__ import annotations

import json
from importlib.metadata import entry_points

import pytest
from byoo_registry import catalogue
from byoo_surface.export.build import Exporter
from byoo_surface.layer import discover, operations, product
from byoo_surface.layer.identity import Binding, Bindings, Claim
from byoo_surface.layer.memory import MemoryStore
from byoo_surface.layer.registry import Registry
from byoo_surface.layer.session import Surface
from glossary_entry import domain as glossary
from glossary_entry import worked
from rdflib import Literal
from scat_tools.pairing import TIERS as HEAVY_TIERS
from scat_tools.process import instance as heavy
from scat_tools.process.status import STATUS_SCHEME

from byoo.assembly import assemble, check
from byoo.step import COUPLING_CONSTRAINT, InMemoryTrialPort, Landing, Request

OUTSIDE = "not-in-state-space"
"""The base's kind of a refusal on the domain side's behalf (DC-16)."""
LOCKED = "not-admissible"
"""The base's kind of a refusal by an admissibility entry (PC-14)."""
FACE = "canonical-definition"
SIGN_OFF_RULE = "GLO-SIGNOFF"
SIGNED = {"provenance": "explicit", "signedOffBy": "a person", "signedOffAt": "2026-12-24"}
TOP = heavy.TOP
INITIAL = STATUS_SCHEME.initial
CODER = "coder"
SIGNATURE = {heavy.SIGNATURE.name: "I sign this definition off"}
GLOSSARY_TYPES = {t.key for t in glossary.declaration().types}
ISSUER = "https://issuer.example.test"
INSTANCE = "heavy-glossary-1"
SEED = "lanterns"
NEW_LOCATOR = "chapter 4, p. 52"


def _listed():
    cat = catalogue.read()
    found = cat.pairing_of(cat.find("process", "heavy"), cat.find("domain", "glossary"))
    assert found is not None, "no pairing is listed for heavy on glossary"
    return found


def _bundle():
    """The bundle beside the declaration the descriptor names, as `agentic-glossary`'s sits beside its own."""
    module = _listed().declaration.partition(":")[0]
    (entry,) = Registry.load([f"{module}:BUNDLE"]).entries()
    assert entry.accepted, (entry.outcome, entry.problems)
    return entry.installed


def test_the_pairing_is_listed_for_the_two_entries_and_assembles_with_the_done_check_and_one_coupling():
    found = _listed()
    pairing = catalogue.declared(found.declaration)
    outcome = check(pairing)
    assert outcome.accepted, str(outcome)
    assert pairing.process.version == heavy.VERSION
    assert pairing.domain.version == glossary.VERSION
    names = pairing.pair.names
    for scheme in pairing.process.status_schemes:
        for t in scheme.record_types:
            assert names.record_types.get(t, t) in GLOSSARY_TYPES, t
    for action in pairing.process.actions:
        for t in action.writes:
            assert names.record_types.get(t, t) in GLOSSARY_TYPES, (action.name, t)
    read = {names.tiers.get(t.name, t.name) for t in HEAVY_TIERS.tiers}
    assert read == set(glossary.TIERS)
    assert heavy.DONE_CHECK in {g.name for g in pairing.pair.guards if g.kind == "guard"}
    (coupling,) = pairing.pair.couplings
    assert (coupling.kind, coupling.constraint, coupling.threshold) == (
        "threshold",
        SIGN_OFF_RULE,
        TOP,
    )
    assert names.record_types[coupling.status_type] == FACE


@pytest.mark.parametrize("where", ["entry", "scat", "ant"])
def test_heavy_s_own_declaration_and_its_trial_set_are_unchanged_beside_the_pairing(where):
    """The pairing's trial marking is its own: once the pairing is loaded (through the catalogue), heavy's trial
    set is still the rewrites its lifecycle declares, in its entry and on every other domain it pairs with."""
    cat = catalogue.read()
    process = cat.find("process", "heavy")
    catalogue.declared(_listed().declaration)  # the pairing loaded, as the registry loads it
    if where == "entry":
        declared = catalogue.declared(process.declaration)
    else:
        declared = catalogue.tried(cat, process, cat.find("domain", where))[0].process
    assert {a.name for a in declared.actions if a.supports_trial} == set(heavy.REWRITES)
    assert declared.actions == heavy.ontology().actions


def test_the_pairing_installs_by_the_name_the_registry_lists():
    name = _listed().installs
    assert name in {p.name for p in entry_points(group=discover.GROUP)}, "no entry point"
    (entry,) = Registry.load([name]).entries()
    assert (entry.name, entry.accepted) == (name, True), (entry.outcome, entry.problems)


def _binding(claim: Claim, role: str) -> Binding:
    return Binding(
        INSTANCE, claim.issuer, claim.subject, actor=claim.subject.capitalize(), role=role
    )


def test_an_instance_starts_from_the_seed_trials_and_lands_one_action_and_exports(tmp_path):
    installed = _bundle()
    coder, assistant = Claim(ISSUER, "coder"), Claim(ISSUER, "assistant")
    bindings = Bindings([_binding(coder, CODER), _binding(assistant, heavy.ASSISTANT)])
    s = Surface(Registry([installed]), MemoryStore(), bindings)
    exporter = Exporter(s, coder, tmp_path)
    exporter.attach(s)
    started = operations.start(s.session(coder, INSTANCE), _listed().installs, "a glossary", SEED)
    assert type(started).__name__ == "Admitted", started
    session = s.session(assistant, INSTANCE)
    records = operations.state(session).records
    assert set(records) == {r.id for r in glossary.records(worked.graph())}
    definition = next(n for n, r in sorted(records.items()) if r["type"] == "definition")
    params = {"record": definition, "fields": {"locator": NEW_LOCATOR}}
    tried = operations.act(session, "record_statement", operations.TRIAL, None, {}, params)
    assert type(tried).__name__ == "Tried", tried
    landed = operations.act(session, "record_statement", operations.LAND, tried.handle, {}, params)
    assert isinstance(landed, operations.Landed), landed
    state = operations.state(session)
    assert landed.version == state.version
    assert state.records[definition]["locator"] == NEW_LOCATOR
    product.export(session)
    folder = exporter.current(INSTANCE)
    assert folder is not None
    assert json.loads((folder / "manifest.json").read_text())["version"] == state.version
    assert NEW_LOCATOR in (folder / "product.ttl").read_text(encoding="utf-8")


def test_the_seed_is_the_worked_data_and_judged_has_only_its_planted_findings():
    installed = _bundle()
    copy = installed.seeds[SEED]()
    assert set(copy.records) == {r.id for r in glossary.records(worked.graph())}
    found = {(f.id, f.record, f.tier) for f in installed.judge(copy, copy).after}
    assert found == set(worked.planted())


def _step():
    installed = _bundle()
    port = InMemoryTrialPort(*_seeded(installed))
    step = assemble(installed.pairing).step(
        port,
        installed.operations,
        guards=installed.guards,
        enforce_deciders=installed.enforce_deciders,
        judge=installed.judge,
    )
    face = next(
        n for n, r in sorted(port.records.items()) if r["type"] == FACE and r["status"] == INITIAL
    )
    return step, port, face


def _seeded(installed):
    copy = installed.seeds[SEED]()
    return copy.stage, copy.records


def _signing(face: str, signature=SIGNATURE, role: str = CODER, **by) -> Request:
    return Request("set_status", "coder-1", role, signature, {"record": face, "to": TOP, **by})


def _kind(got) -> str | None:
    kind = getattr(got, "kind", None)
    return None if kind is None else str(kind.value)


BELOW = STATUS_SCHEME.values[: STATUS_SCHEME.values.index(TOP)]
"""Every status of heavy's own scheme below the top one (the order runs upward)."""


@pytest.mark.parametrize("status", BELOW)
@pytest.mark.parametrize(
    "fields", [{k: v} for k, v in SIGNED.items()] + [SIGNED], ids=[*SIGNED, "all-three"]
)
def test_the_assistant_writing_a_sign_off_on_a_face_below_the_top_status_is_refused(fields, status):
    step, port, face = _step()
    if status != INITIAL:
        moved = Request("set_status", "coder-1", CODER, SIGNATURE, {"record": face, "to": status})
        assert isinstance(step.land(moved), Landing)
    assert port.records[face]["status"] == status
    before = dict(port.records[face])
    params = {"record": face, "fields": fields}
    got = step.land(Request("record_statement", "assistant-1", heavy.ASSISTANT, {}, params))
    assert _kind(got) == OUTSIDE, got
    assert port.records[face] == before


def test_the_assistant_adding_a_signed_face_is_refused_and_the_finding_names_the_coupling():
    step, port, face = _step()
    record = {k: v for k, v in port.records[face].items() if k not in ("type", "status")}
    params = {"record": face + "-again", "type": FACE, "fields": {**record, **SIGNED}}
    got = step.land(Request("stub", "assistant-1", heavy.ASSISTANT, {}, params))
    assert _kind(got) == OUTSIDE, got
    found = {(f.kind, f.status, f.record) for f in got.findings if f.coupling}
    assert found == {(COUPLING_CONSTRAINT, INITIAL, face + "-again")}
    assert face + "-again" not in port.records


def test_the_coder_s_signed_move_to_the_top_status_lands_the_status_and_the_sign_off_in_one_step():
    step, port, face = _step()
    got = step.land(_signing(face, by="coder", at="2026-12-24"))
    assert isinstance(got, Landing), got
    held = port.records[face]
    assert (held["status"], held["provenance"]) == (TOP, "explicit")
    assert (held.get("signedOffBy"), held.get("signedOffAt")) == ("coder", "2026-12-24")
    assert got.entry.decider == "enforced"
    (signed,) = got.process_records
    assert (signed.name, signed.attests, signed.actor) == (heavy.SIGNATURE.name, True, "coder-1")


def test_a_move_to_the_top_status_without_the_sign_off_is_refused_by_the_glossary_s_rule():
    step, port, face = _step()
    got = step.land(_signing(face))
    assert _kind(got) == OUTSIDE, got
    assert {(f.kind, f.status) for f in got.findings} == {(COUPLING_CONSTRAINT, TOP)}
    assert port.records[face]["status"] == INITIAL


def test_an_unsigned_move_to_the_top_status_is_refused():
    step, port, face = _step()
    got = step.land(_signing(face, {}, by="coder", at="2026-12-24"))
    assert not isinstance(got, Landing), got
    assert port.records[face]["status"] == INITIAL


def test_a_face_at_the_top_status_is_not_revised_and_leaving_it_withdraws_the_sign_off():
    step, port, face = _step()
    assert isinstance(step.land(_signing(face, by="coder", at="2026-12-24")), Landing)
    held = dict(port.records[face])
    params = {"record": face, "fields": {"signedOffBy": "someone else"}}
    got = step.land(Request("record_statement", "assistant-1", heavy.ASSISTANT, {}, params))
    assert _kind(got) == LOCKED, got
    assert port.records[face] == held
    left = Request("set_status", "coder-1", CODER, SIGNATURE, {"record": face, "to": INITIAL})
    assert isinstance(step.land(left), Landing)
    held = port.records[face]
    assert held["status"] == INITIAL and held["provenance"] != "explicit"
    assert "signedOffBy" not in held and "signedOffAt" not in held


# ---- a list on a single-valued field, and a provenance read by its members --------------------------------

SINGLE_VALUED = "SINGLE-VALUED"
"""The finding of a single-valued field holding a list, as `registry.md` names it."""
UNATTESTED = "SIGNOFF-ONLY-BY-ACCEPTANCE"
"""The sign-off coupling's finding below the threshold, as `registry.md` names it."""
BLOCKING = next(t.name for t in HEAVY_TIERS.tiers if t.blocks)
"""The heavy process's tier that blocks, which the name map reads as the glossary's `problem`."""


@pytest.mark.parametrize("key", list(SIGNED))
@pytest.mark.parametrize("action", ["record_statement", "stub"])
def test_the_assistant_writing_a_sign_off_field_as_a_one_element_list_on_a_draft_face_is_refused(
    key, action
):
    step, port, face = _step()
    before = dict(port.records)
    fields = {key: [SIGNED[key]]}
    if action == "stub":
        record = {k: v for k, v in port.records[face].items() if k not in ("type", "status", key)}
        params = {"record": face + "-again", "type": FACE, "fields": {**record, **fields}}
        named = face + "-again"
    else:
        params, named = {"record": face, "fields": fields}, face
    got = step.land(Request(action, "assistant-1", heavy.ASSISTANT, {}, params))
    assert _kind(got) == OUTSIDE, got
    found = {(f.id, f.record, f.place, f.tier) for f in got.findings}
    assert (SINGLE_VALUED, named, key, BLOCKING) in found, found
    assert (UNATTESTED, named, BLOCKING) in {(i, r, t) for i, r, _, t in found}, found
    assert port.records == before


def test_a_face_moved_below_the_top_status_gives_up_a_provenance_held_as_a_list():
    installed = _bundle()
    copy = installed.seeds[SEED]()
    face = next(n for n, r in sorted(copy.records.items()) if r["type"] == FACE)
    copy.records[face] = {
        **copy.records[face],
        **{k: [v] for k, v in SIGNED.items()},
        "status": TOP,
    }
    installed.operations["set_status"](copy, {"record": face, "to": INITIAL})
    held = copy.records[face]
    assert "explicit" not in (
        held["provenance"] if isinstance(held["provenance"], list) else [held["provenance"]]
    )
    assert "signedOffBy" not in held and "signedOffAt" not in held


def test_the_seed_reads_a_face_s_provenance_as_its_members(monkeypatch):
    graph = worked.graph()
    provenance = glossary.FIELD_PREDICATES["provenance"]
    (face,) = {s for s, o in graph.subject_objects(provenance) if str(o) == "explicit"}
    graph.add((face, provenance, Literal("inferred")))
    monkeypatch.setattr(worked, "graph", lambda: graph)
    assert _bundle().seeds[SEED]().records[str(face)]["status"] == TOP
