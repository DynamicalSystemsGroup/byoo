"""R-10: the worked cases run through the step.

Each worked case (hotel-keys and koi) is read from the snapshot into the trial port (`ant_entry.cases`) and
the pairing judges it: the soft findings are reported, no hard finding is introduced, and the numbers are the
oracle's (ant-rdf's own checks, `ant_reference`, re-run here on the same data). Then a scripted trajectory
runs on each case, on the in-memory port and on the records-store port, with the state and the trajectory
(with X_P) hashed before and after every refusal:

1. a dry run (a trial) of an ingest batch by the scribe applies nothing;
2. its landing by the scribe, the machine role, is refused (`PLAN_WITHOUT_PERSON`);
3. its landing by the ethnographer without the confirmation is refused (`DECLARATION_UNMET`);
4. its landing by the ethnographer with the confirmation succeeds, and the confirmation is in X_P, an
   attestation naming the domain's version (OD5);
5. a batch with one candidate that breaks a Tier-1 rule is refused whole (`NOT_IN_STATE_SPACE`): at its dry
   run, since an ingest lands only on a trial, and so its landing cannot happen either; a record-writing
   action with no trial default is refused the same way at its landing;
6. a Tier-2 finding the case really has (an unanchored translation) is waived by the ethnographer with a
   justification: absent from the report, present in the ledger; the scribe's waiver is refused;
7. a waiver of a Tier-1 finding (the one the refused batch carried) is refused (`NOT_WAIVABLE`).

The candidates are synthetic: invented labels in the case's namespace, attached to a network the case already
has, found by its structure. Nothing of a case's own text is restated here.
"""

from __future__ import annotations

import dataclasses
import hashlib
import json
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

import ant_entry
import ant_reference as ref
import pytest
from ant_entry import cases, operations, pairing, process
from ant_entry import domain as entry
from ant_entry.operations import batch, candidate, iri
from rdflib import Graph
from rdflib.compare import isomorphic
from rdflib.namespace import SH

from byoo.process import Refusal, RefusalKind
from byoo.records import Declaration, RecordStore
from byoo.step import (
    STEP_KINDS,
    DomainRefusalKind,
    Landing,
    RecordsTrialPort,
    Request,
    Trial,
    introduced,
)
from byoo.tiers import InMemoryLedger, Waiver

pytestmark = pytest.mark.filterwarnings("ignore:Dataset.*deprecated:DeprecationWarning")

SNAPSHOT = Path(ant_entry.__file__).resolve().parent / "cases"
SHAPE_FILES = tuple(
    SNAPSHOT / "ontology" / "shapes" / f"ant-shapes-{t}.ttl" for t in ("core", "warnings")
)
T0 = datetime(2026, 12, 21, 16, 0, tzinfo=UTC)
AT = T0.isoformat()
SAY = "yes, commit these"
EVE, SCRIBE_1 = "Eve", "scribe-1"
JUSTIFIED = "the anchoring passage is still being located in the notes"

EXPECTED = {
    # case: (records, {(rule, tier): count}) -- U1's oracle numbers
    "hotel-keys": (
        30,
        {("ANT-PROGRAM-CARRIED", "tier-2"): 2, ("ANT-TRANSLATION-ANCHORED", "tier-2"): 1},
    ),
    "koi": (54, {("ANT-TRANSLATION-ANCHORED", "tier-2"): 2}),
}


def digest(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, default=repr).encode()).hexdigest()


def hashes(port) -> tuple[str, str]:
    """The state's hash and the trajectory's (with X_P)."""
    state = digest([port.stage, port.records])
    trajectory = digest(
        [
            [dataclasses.asdict(e) for e in port.trajectory()],
            [dataclasses.asdict(p) for p in port.process_records()],
        ]
    )
    return state, trajectory


# ---- reading each case -----------------------------------------------------------------------------


@pytest.fixture(params=sorted(entry.CASES))
def case(request):
    return request.param


def test_the_worked_cases_are_hotel_keys_and_koi():
    assert set(entry.CASES) == set(EXPECTED) == {"hotel-keys", "koi"}


def test_each_case_is_read_whole_and_without_loss(case):
    records = cases.read_case(case)
    assert len(records) == EXPECTED[case][0]
    assert set(records) == {r.id for r in entry.records(entry.case_graph(case))}
    assert isomorphic(cases.graph_of(records), entry.case_graph(case))


def test_each_record_has_its_process_type_name_fields_and_scope(case):
    for name, rec in cases.read_case(case).items():
        assert set(rec) == {"type", "fields", "scope"}
        key = cases.LOCAL[rec["type"]]
        assert set(rec["fields"]) <= {f.key for f in entry.DOMAIN.record_type(key).fields}
        assert set(rec["scope"]) <= set(entry.SCOPES.get(key, ("case", "perspective")))
        if key != "practice":
            assert rec["scope"]["case"] == case, name


def test_the_judged_findings_are_the_oracles_numbers(case):
    port = cases.case_port(case)
    found = cases.step_findings(cases.graph_of(port.records))
    assert Counter((f.id, f.tier) for f in found) == EXPECTED[case][1]
    assert not [f for f in found if f.hard]
    # ant-rdf's own checks on the same data: the same counts by tier
    ant = Counter(
        entry.SEVERITY_TIERS[r.severity] for r in ref.verify(entry.case_graph(case), SHAPE_FILES)
    )
    assert ant == Counter(f.tier for f in found)
    assert ant.get(entry.SEVERITY_TIERS[SH.Violation], 0) == 0


def test_a_reading_through_the_step_reports_the_soft_findings_and_introduces_no_hard_one(case):
    """The case judged by the pairing's judge, and a reading action (`verify`) landed on it: its record of
    the trajectory carries the soft findings; nothing in the state moves, and no hard finding is introduced."""
    port = cases.case_port(case)
    judgement = cases.judge()(port.copy(), port.copy())
    assert introduced(judgement) == ()
    step = pairing.step(port, clock=lambda: T0)
    state, _ = hashes(port)
    landed = step.land(Request("verify", SCRIBE_1, process.SCRIBE))
    assert isinstance(landed, Landing), landed
    assert Counter((f.id, f.tier) for f in landed.findings) == EXPECTED[case][1]
    assert not [f for f in landed.findings if f.hard]
    assert landed.touched == frozenset() and hashes(port)[0] == state
    assert [e.action for e in port.trajectory()] == ["verify"]


# ---- the scripted trajectory ---------------------------------------------------------------------------


def _network(records) -> str:
    return min(n for n, r in records.items() if r["type"] == "Network")


def _perspective(records) -> str:
    """A perspective that authored a translation (koi has two authored ones and a stub)."""
    authored = sorted(
        v["@id"] for r in records.values() for v in r["fields"].get("authoredUnder", [])
    )
    return authored[0].rsplit("/", 1)[-1]


def good_candidates(case: str, records) -> dict[str, dict]:
    net, persp = _network(records), _perspective(records)
    return {
        f"https://w3id.org/ant/cases/{case}/actant/candidate-{i}": candidate(
            "Actant",
            {
                "label": f"candidate actant {i}",
                "description": "a synthetic candidate of the scripted trajectory",
                "participatesIn": iri(net),
            },
            {"case": case, "perspective": [persp]},
        )
        for i in (1, 2)
    }


def bad_candidate(case: str) -> dict[str, dict]:
    """A network with no label: ANT-NETWORK, Tier 1."""
    return {
        f"https://w3id.org/ant/cases/{case}/network/candidate-unlabelled": candidate(
            "Network", {"description": "a network a candidate forgot to name"}, {"case": case}
        )
    }


def ingest(who: str, role: str, params, **attachments) -> Request:
    return Request("ingest", who, role, attachments, params, guidance_version=entry.VERSION)


@dataclasses.dataclass
class Beat:
    result: object
    before: tuple[str, str]
    after: tuple[str, str]


def run_trajectory(case: str, port) -> dict[str, Beat]:
    """The scripted trajectory on `port` (holding the case); each beat with its result and the hashes."""
    tool = pairing.tool()
    step = pairing.step(port, clock=lambda: T0)
    ledger = InMemoryLedger()
    desk = tool.waiver_desk(ledger)
    out: dict[str, Beat] = {}

    def beat(name, act):
        before = hashes(port)
        out[name] = Beat(act(), before, hashes(port))
        return out[name].result

    good = batch("notes-synthetic-1", good_candidates(case, port.records))
    dry = beat("dry run", lambda: step.trial(ingest(SCRIBE_1, process.SCRIBE, good)))
    beat(
        "landing by the scribe",
        lambda: step.land(ingest(SCRIBE_1, process.SCRIBE, good, confirmation=SAY), dry),
    )
    beat(
        "landing by the ethnographer without the confirmation",
        lambda: step.land(ingest(EVE, process.ETHNOGRAPHER, good), dry),
    )
    beat(
        "landing by the ethnographer with the confirmation",
        lambda: step.land(ingest(EVE, process.ETHNOGRAPHER, good, confirmation=SAY), dry),
    )
    mixed_candidates = {
        **{
            n.replace("candidate-", "second-"): c
            for n, c in good_candidates(case, port.records).items()
        },
        **bad_candidate(case),
    }
    mixed = batch("notes-synthetic-2", mixed_candidates)
    beat(
        "dry run of a batch with a tier-1 break",
        lambda: step.trial(ingest(SCRIBE_1, process.SCRIBE, mixed)),
    )
    beat(
        "landing of the batch with a tier-1 break",
        lambda: step.land(ingest(EVE, process.ETHNOGRAPHER, mixed, confirmation=SAY)),
    )
    beat(
        "the batch without its tier-1 break, tried",
        lambda: step.trial(
            ingest(
                SCRIBE_1,
                process.SCRIBE,
                batch(
                    "notes-synthetic-2",
                    {n: c for n, c in mixed_candidates.items() if "unlabelled" not in n},
                ),
            )
        ),
    )
    (bad_name, bad) = next(iter(bad_candidate(case).items()))
    beat(
        "creating a record with a tier-1 break",
        lambda: step.land(
            Request(
                "create_record", SCRIBE_1, process.SCRIBE, params={"name": bad_name, "record": bad}
            )
        ),
    )
    soft = cases.step_findings(cases.graph_of(port.records))
    (unanchored, *_) = [f for f in soft if f.id == "ANT-TRANSLATION-ANCHORED"]
    out["findings before the waiver"] = Beat(soft, hashes(port), hashes(port))
    beat(
        "waiver by the scribe",
        lambda: desk.waive(process.SCRIBE, cases.waivable(unanchored), JUSTIFIED, SCRIBE_1, AT),
    )
    beat(
        "waiver by the ethnographer",
        lambda: desk.waive(process.ETHNOGRAPHER, cases.waivable(unanchored), JUSTIFIED, EVE, AT),
    )
    out["report after the waiver"] = Beat(
        (unanchored, cases.report(soft, ledger, at=AT), ledger.records()),
        hashes(port),
        hashes(port),
    )
    tier_1 = out["dry run of a batch with a tier-1 break"].result.findings[0]
    held = ledger.records()
    beat(
        "waiver of a tier-1 finding",
        lambda: desk.waive(process.ETHNOGRAPHER, cases.waivable(tier_1), JUSTIFIED, EVE, AT),
    )
    out["ledger after the tier-1 waiver"] = Beat(
        (held, ledger.records()), hashes(port), hashes(port)
    )
    return out


def _records_port(tmp, case):
    store = RecordStore(tmp / "records", Declaration(kinds=STEP_KINDS))
    return cases.case_port(case, RecordsTrialPort, store=store)


@pytest.fixture(scope="module")
def runs(tmp_path_factory):
    held = {}

    def get(case, kind):
        if (case, kind) not in held:
            port = (
                cases.case_port(case)
                if kind == "memory"
                else _records_port(tmp_path_factory.mktemp(f"{case}-records"), case)
            )
            held[case, kind] = (run_trajectory(case, port), port)
        return held[case, kind]

    return get


@pytest.fixture(params=("memory", "records-store"))
def run(request, runs, case):
    beats, port = runs(case, request.param)
    return case, beats, port


def _unchanged(b: Beat):
    assert b.before == b.after, "the state or the trajectory moved"


def test_1_a_dry_run_of_an_ingest_batch_applies_nothing(run):
    case, beats, _ = run
    b = beats["dry run"]
    assert isinstance(b.result, Trial), b.result
    assert b.result.touched == frozenset(good_candidates(case, cases.read_case(case)))
    assert b.result.pending_attachments == (process.CONFIRMATION,)
    assert not [f for f in b.result.findings if f.hard]
    _unchanged(b)


def test_2_landing_by_the_machine_role_is_refused(run):
    _, beats, _ = run
    b = beats["landing by the scribe"]
    assert isinstance(b.result, Refusal) and b.result.kind is RefusalKind.PLAN_WITHOUT_PERSON
    _unchanged(b)


def test_3_landing_by_the_person_without_the_confirmation_is_refused(run):
    _, beats, _ = run
    b = beats["landing by the ethnographer without the confirmation"]
    assert isinstance(b.result, Refusal) and b.result.kind is RefusalKind.DECLARATION_UNMET
    assert process.CONFIRMATION in str(b.result)
    _unchanged(b)


def test_4_landing_with_the_confirmation_succeeds_and_the_confirmation_is_in_x_p(run):
    case, beats, port = run
    b = beats["landing by the ethnographer with the confirmation"]
    assert isinstance(b.result, Landing), b.result
    assert b.before[0] != b.after[0] and b.before[1] != b.after[1]
    names = set(good_candidates(case, cases.read_case(case)))
    assert b.result.touched == frozenset(names) and names <= set(port.records)
    (signed,) = [p for p in b.result.process_records if p.name == process.CONFIRMATION]
    assert (signed.content, signed.actor, signed.role) == (SAY, EVE, process.ETHNOGRAPHER)
    assert signed.attests and signed.over.startswith("ingest ")
    assert signed.guidance_version == entry.VERSION
    assert signed in port.process_records()
    assert [e.action for e in port.trajectory()] == ["ingest"]
    assert port.trajectory()[0].attachments == (process.CONFIRMATION,)
    assert not [f for f in b.result.findings if f.hard]
    assert Counter((f.id, f.tier) for f in b.result.findings) == EXPECTED[case][1]


def test_5_a_batch_with_one_tier_1_break_is_refused_whole(run):
    case, beats, port = run
    b = beats["dry run of a batch with a tier-1 break"]
    assert isinstance(b.result, Refusal) and b.result.kind is DomainRefusalKind.NOT_IN_STATE_SPACE
    (bad_name,) = bad_candidate(case)
    assert [(f.id, f.record, f.tier) for f in b.result.findings] == [
        ("ANT-NETWORK", bad_name, "tier-1")
    ]
    _unchanged(b)
    landing = beats["landing of the batch with a tier-1 break"]
    assert isinstance(landing.result, Refusal)
    assert landing.result.kind is RefusalKind.PLAN_WITHOUT_PERSON  # an ingest lands only on a trial
    _unchanged(landing)
    without = beats["the batch without its tier-1 break, tried"]
    assert isinstance(without.result, Trial), (
        without.result
    )  # the refusal was for the one candidate
    _unchanged(without)
    assert not [n for n in port.records if "second-" in n or "unlabelled" in n]


def test_5_a_record_writing_action_with_a_tier_1_break_is_refused_at_its_landing(run):
    _case, beats, port = run
    b = beats["creating a record with a tier-1 break"]
    assert isinstance(b.result, Refusal) and b.result.kind is DomainRefusalKind.NOT_IN_STATE_SPACE
    assert {f.id for f in b.result.findings} == {"ANT-NETWORK"}
    _unchanged(b)
    assert len(port.trajectory()) == 1


def test_6_a_real_tier_2_finding_is_waived_by_the_person_and_leaves_the_report(run):
    case, beats, _ = run
    soft = beats["findings before the waiver"].result
    assert Counter((f.id, f.tier) for f in soft) == EXPECTED[case][1]
    machine = beats["waiver by the scribe"]
    assert isinstance(machine.result, Refusal) and machine.result.kind is RefusalKind.NOT_PERMITTED
    _unchanged(machine)
    person = beats["waiver by the ethnographer"]
    assert isinstance(person.result, Waiver)
    assert (person.result.justification, person.result.by) == (JUSTIFIED, EVE)
    _unchanged(person)  # a waiver filters the report; the state and the trajectory stay
    unanchored, reported, ledger = beats["report after the waiver"].result
    assert unanchored.tier == "tier-2" and unanchored in soft
    assert unanchored not in reported
    assert set(reported) == set(soft) - {unanchored}
    assert [(w.constraint, w.subject) for w in ledger] == [(unanchored.id, unanchored.record)]


def test_7_a_waiver_of_a_tier_1_finding_is_refused(run):
    _, beats, _ = run
    b = beats["waiver of a tier-1 finding"]
    assert isinstance(b.result, Refusal) and b.result.kind is RefusalKind.NOT_WAIVABLE
    _unchanged(b)
    held, after = beats["ledger after the tier-1 waiver"].result
    assert held == after and len(after) == 1


def test_the_trajectory_lands_once_and_every_refusal_leaves_the_hashes(run):
    _, beats, port = run
    landed = [n for n, b in beats.items() if isinstance(b.result, Landing)]
    assert landed == ["landing by the ethnographer with the confirmation"]
    refused = [b for b in beats.values() if isinstance(b.result, Refusal)]
    assert len(refused) == 7
    for b in refused:
        _unchanged(b)
    assert len(port.trajectory()) == 1


# ---- the operations ----------------------------------------------------------------------------------


def test_the_other_writing_actions_land_through_their_operations():
    records = cases.read_case("hotel-keys")
    name = next(n for n, r in records.items() if r["type"] == "Actant")
    port = cases.case_port("hotel-keys")
    step = pairing.step(port, clock=lambda: T0)
    edits = [
        Request("upload", SCRIBE_1, process.SCRIBE, params={
            "name": "https://w3id.org/ant/cases/hotel-keys/inscription/upload-1",
            "record": candidate("Inscription", {"label": "an upload", "description": "d",
                                                "source": "sha256:00"}, {"case": "hotel-keys"}),
        }),
        Request("edit_record", SCRIBE_1, process.SCRIBE, params={
            "name": name, "fields": {"description": ["an edited description"]}}),
        Request("remove_record", EVE, process.ETHNOGRAPHER, params={
            "name": "https://w3id.org/ant/cases/hotel-keys/inscription/upload-1"}),
    ]  # fmt: skip
    for r in edits:
        got = step.land(r)
        assert isinstance(got, Landing), got  # the step refuses a type the action does not declare
    assert port.records[name]["fields"]["description"] == ["an edited description"]
    assert "https://w3id.org/ant/cases/hotel-keys/inscription/upload-1" not in port.records
    refused = step.land(Request("remove_record", SCRIBE_1, process.SCRIBE, params={"name": name}))
    assert isinstance(refused, Refusal) and refused.kind is RefusalKind.NOT_PERMITTED
    perspective = next(n for n, r in records.items() if r["type"] == "Perspective")
    undeclared = [
        Request("upload", SCRIBE_1, process.SCRIBE, params={
            "name": "https://w3id.org/ant/cases/hotel-keys/practice/upload-2",
            "record": candidate("Practice", {"label": "p", "description": "d"}),
        }),
        Request("edit_record", SCRIBE_1, process.SCRIBE, params={
            "name": perspective, "fields": {"description": ["edited"]}}),
    ]  # fmt: skip
    for r in undeclared:
        before = hashes(port)
        got = step.land(r)
        assert isinstance(got, Refusal) and got.kind is RefusalKind.DECLARATION_UNMET, got
        assert hashes(port) == before


def test_an_ingest_merges_a_candidate_into_the_record_it_names():
    held = {
        "type": "Actant",
        "fields": {"label": ["a"]},
        "scope": {"case": "c", "perspective": ["p"]},
    }
    more = candidate(
        "Actant", {"label": "a", "description": "d"}, {"case": "c", "perspective": ["q"]}
    )
    assert operations.merge(held, more) == {
        "type": "Actant",
        "fields": {"label": ["a"], "description": ["d"]},
        "scope": {"case": "c", "perspective": ["p", "q"]},
    }
    drifted = candidate("Actant", {"label": "b"})
    assert operations.merge(held, drifted)["fields"]["label"] == ["a", "b"]
    with pytest.raises(ValueError):
        operations.merge(held, candidate("Network", {}))


def test_judging_a_case_leaves_the_entrys_shapes_as_they_are(monkeypatch):
    """pySHACL adds axioms to the shapes graph it is handed; the pairing's judge hands it a copy, so that the
    entry's own shapes (read by other checks) stay as they were read. The entry's graph is replaced here by
    one freshly read, since an earlier caller may already have handed the entry's own graph to the engine."""
    fresh = Graph()
    for f in entry.SHAPE_FILES:
        fresh.parse(f)
    monkeypatch.setattr(entry, "SHAPES", fresh)
    held = len(fresh)
    cases.judge()(cases.case_port("koi").copy(), cases.case_port("hotel-keys").copy())
    assert len(fresh) == held


def test_creating_a_record_that_exists_is_an_error():
    port = cases.case_port("hotel-keys")
    name = next(iter(port.records))
    with pytest.raises(ValueError):
        operations.create_record(port.copy(), {"name": name, "record": candidate("Actant", {})})


def test_a_waiver_landed_through_the_step_writes_no_record_and_its_justification_lands():
    port = cases.case_port("koi")
    step = pairing.step(port, clock=lambda: T0)
    state, _ = hashes(port)
    # WP6b-A6b: a waiver lands through the step with parameters naming the finding it excuses (PC-29)
    soft = next(f for f in step.judge(port.copy(), port.copy()).after if f.tier == "tier-2")
    params = {process.RULE_PARAM: soft.id, process.RECORD_PARAM: soft.record}
    got = step.land(
        Request("waive", EVE, process.ETHNOGRAPHER, {process.JUSTIFICATION: JUSTIFIED}, params)
    )
    assert isinstance(got, Landing), got
    assert got.touched == frozenset() and hashes(port)[0] == state
    assert [(p.name, p.content) for p in port.process_records()] == [
        (process.JUSTIFICATION, JUSTIFIED)
    ]


@pytest.mark.parametrize("kind", ("memory", "records-store"))
def test_an_edit_with_an_empty_list_removes_the_field(kind, tmp_path):
    """`edit_record` given no values for a field removes the field: it is gone, not held as an empty list.
    The field is a characterization's invariance criterion, whose absence is a soft finding only."""
    port = (
        cases.case_port("hotel-keys") if kind == "memory" else _records_port(tmp_path, "hotel-keys")
    )
    name = next(
        n
        for n, r in port.records.items()
        if r["type"] == "Characterization" and "invarianceCriterion" in r["fields"]
    )
    step = pairing.step(port, clock=lambda: T0)
    got = step.land(
        Request(
            "edit_record",
            SCRIBE_1,
            process.SCRIBE,
            params={"name": name, "fields": {"invarianceCriterion": []}},
        )
    )
    assert isinstance(got, Landing), got
    assert "invarianceCriterion" not in port.records[name]["fields"]
    assert got.touched == frozenset({name})
