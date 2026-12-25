"""R-11 (mission R-6): observer-relative readings survive.

In koi, an actant shared by the architectural and the ethnographic perspectives (declared in the files of
both) is one record, with an equal label and description in both (DC-8, ADR-0003 of ant-rdf). Its role
readings differ by perspective, in the network and the practice a characterization reads it within, and both
are present after reading and after the scripted trajectory of `test_cases`. A seeded drift of a shared
actant's label in one perspective is a Tier-1 finding, as in ant-rdf (ADR-0003, commit d71b34e), on reading
the files and through the step. In hotel-keys, the readings `docs/ant/cases.md` records hold: one actant read
from two practices within one network, as an intermediary from one and a mediator from the other, and two
programs of action that oppose each other.

The shared actants and their readings are found by their structure (which files declare them, which
characterizations reach them), and a drift is made by appending a marker to the label as found. Nothing of
koi's own text is restated here; counts and structure only.
"""

from __future__ import annotations

from collections import defaultdict

import pytest
from ant_entry import cases, pairing, process
from ant_entry.operations import batch, candidate
from rdflib import Graph, Literal, URIRef
from rdflib.namespace import RDF
from test_cases import EVE, SAY, SCRIBE_1, T0, hashes, ingest, run_trajectory

from byoo.step import DomainRefusalKind, Landing, Trial

KOI = "koi"
SIDES = ("architectural", "ethnographic")
ANT = "https://w3id.org/ant#"
MARKER = " [drifted]"
LABEL = cases.domain.FIELD_PREDICATES["label"]
DESCRIPTION = cases.domain.FIELD_PREDICATES["description"]


def _declared_in(scoped, side) -> set[str]:
    return {
        str(s)
        for f in scoped
        if f.scope.get("perspective") == side
        for s in f.graph.subjects(RDF.type, URIRef(ANT + "Actant"))
    }


def shared_actants(scoped) -> list[str]:
    a, b = (_declared_in(scoped, side) for side in SIDES)
    return sorted(a & b)


def readings(records, actant: str) -> dict[str, set[tuple]]:
    """perspective -> the (network, practice, role) of each characterization of `actant` in it."""
    out: dict[str, set[tuple]] = defaultdict(set)
    for r in records.values():
        f = r["fields"]
        if r["type"] != "Characterization" or {"@id": actant} not in f.get("characterizes", []):
            continue
        reading = tuple(
            tuple(v["@id"] for v in f.get(k, []))
            for k in ("withinNetwork", "perPractice", "assignsRole")
        )
        for p in r["scope"].get("perspective", []):
            out[p].add(reading)
    return dict(out)


def read_in_both(records, actants) -> list[str]:
    return [a for a in actants if set(SIDES) <= set(readings(records, a))]


@pytest.fixture(scope="module")
def koi():
    scoped = cases.scoped_graphs(KOI)
    return scoped, cases.read(scoped), shared_actants(scoped)


# ---- koi: one item in two perspectives ------------------------------------------------------------------


def test_koi_has_actants_shared_by_the_two_perspectives(koi):
    _, _, shared = koi
    assert len(shared) == 4


def test_a_shared_actant_is_one_record_in_both_perspectives(koi):
    scoped, records, shared = koi
    for a in shared:
        rec = records[a]
        assert rec["type"] == "Actant"
        assert set(SIDES) <= set(rec["scope"]["perspective"])
        assert len(rec["fields"]["label"]) == 1 and len(rec["fields"]["description"]) == 1
        for side in SIDES:
            mine = [f.graph for f in scoped if f.scope.get("perspective") == side]
            labels = {str(o) for g in mine for o in g.objects(URIRef(a), LABEL)}
            descriptions = {str(o) for g in mine for o in g.objects(URIRef(a), DESCRIPTION)}
            assert labels == set(rec["fields"]["label"])  # equal in both: one value each side
            assert descriptions == set(rec["fields"]["description"])
    assert len({a for a in shared}) == len([n for n in records if n in shared])


def test_the_shared_actant_has_no_identity_finding(koi):
    _, records, shared = koi
    found = cases.step_findings(cases.graph_of(records))
    assert not [f for f in found if f.id == "ANT-ACTANT-IDENTITY" or f.record in shared]


def _differ_by_perspective(records, actant):
    r = readings(records, actant)
    (a,), (b,) = r[SIDES[0]], r[SIDES[1]]  # one reading each side
    network_a, practice_a, _ = a
    network_b, practice_b, _ = b
    return network_a != network_b and practice_a != practice_b


def test_the_role_readings_of_a_shared_actant_differ_by_perspective_in_network_and_practice(koi):
    _, records, shared = koi
    both = read_in_both(records, shared)
    assert len(both) == 3
    for a in both:
        assert _differ_by_perspective(records, a)


@pytest.fixture(scope="module")
def after_trajectory():
    port = cases.case_port(KOI)
    run_trajectory(KOI, port)
    return port


def test_both_readings_are_present_after_the_trajectory(koi, after_trajectory):
    _, records, shared = koi
    after = after_trajectory.records
    assert len(after_trajectory.trajectory()) == 1  # the trajectory landed its batch
    for a in read_in_both(records, shared):
        assert readings(after, a) == readings(records, a)
        assert _differ_by_perspective(after, a)
        assert after[a] == records[a]


# ---- koi: a drift is a Tier-1 finding ----------------------------------------------------------------


def drifted(scoped, actant: str, side: str):
    """A copy of the files with the actant's label in `side`'s files given the marker."""
    out = []
    for f in scoped:
        g = Graph()
        for t in f.graph:
            g.add(t)
        if f.scope.get("perspective") == side:
            for label in list(g.objects(URIRef(actant), LABEL)):
                g.remove((URIRef(actant), LABEL, label))
                g.add((URIRef(actant), LABEL, Literal(str(label) + MARKER)))
        out.append(cases.Scoped(f.path, f.scope, g))
    return tuple(out)


@pytest.mark.parametrize("side", SIDES)
def test_a_drifted_label_in_one_perspective_is_a_tier_1_finding(koi, side):
    scoped, records, shared = koi
    base = cases.step_findings(cases.graph_of(records))
    for a in shared:
        got = cases.read(drifted(scoped, a, side))
        assert len(got[a]["fields"]["label"]) == 2  # the two declarations no longer agree
        new = set(cases.step_findings(cases.graph_of(got))) - set(base)
        assert [(f.id, f.record, f.tier, f.sense) for f in new] == [
            ("ANT-ACTANT-IDENTITY", a, "tier-1", "hard")
        ]


def test_a_drift_through_the_step_is_refused_and_an_agreeing_declaration_is_not(koi):
    _scoped, records, shared = koi
    a = shared[0]
    port = cases.case_port(KOI)
    step = pairing.step(port, clock=lambda: T0)
    label = records[a]["fields"]["label"][0]
    description = records[a]["fields"]["description"][0]
    again = {"case": KOI, "perspective": [SIDES[0]]}
    drift = batch(
        "notes-drift",
        {a: candidate("Actant", {"label": label + MARKER, "description": description}, again)},
    )
    before = hashes(port)
    refused = step.trial(ingest(SCRIBE_1, process.SCRIBE, drift))
    assert refused.kind is DomainRefusalKind.NOT_IN_STATE_SPACE, refused
    assert [(f.id, f.record, f.tier) for f in refused.findings] == [
        ("ANT-ACTANT-IDENTITY", a, "tier-1")
    ]
    assert hashes(port) == before
    # the same actant declared again byte-identically, by the stub perspective: one item, three perspectives
    stub = {"case": KOI, "perspective": ["_default"]}
    agree = batch(
        "notes-agree", {a: candidate("Actant", {"label": label, "description": description}, stub)}
    )
    trial = step.trial(ingest(SCRIBE_1, process.SCRIBE, agree))
    assert isinstance(trial, Trial), trial
    landed = step.land(ingest(EVE, process.ETHNOGRAPHER, agree, confirmation=SAY), trial)
    assert isinstance(landed, Landing), landed
    assert port.records[a]["scope"]["perspective"] == sorted(["_default", *SIDES])
    assert port.records[a]["fields"]["label"] == [label]


# ---- hotel-keys: the readings docs/ant/cases.md records -------------------------------------------------


@pytest.fixture(scope="module")
def hotel():
    return cases.read_case("hotel-keys")


def _most_read(records) -> str:
    counts = defaultdict(int)
    for r in records.values():
        if r["type"] == "Characterization":
            for v in r["fields"]["characterizes"]:
                counts[v["@id"]] += 1
    return max(counts, key=lambda k: (counts[k], k))


def by_practice(records, actant) -> dict[str, set[str]]:
    out: dict[str, set[str]] = defaultdict(set)
    for (network,), (practice,), (role,) in readings(records, actant).get("_default", ()):
        out[practice.rsplit("/", 1)[-1]].add(role.rsplit("#", 1)[-1])
    return dict(out)


HOTEL_READINGS = {
    "room-occupancy": {"Intermediary"},
    "hotel-administration": {"Mediator", "ObligatoryPassagePoint"},
}


def test_hotel_keys_reads_one_actant_differently_from_two_practices(hotel):
    fob = _most_read(hotel)
    assert fob.endswith("/actant/fob")
    assert by_practice(hotel, fob) == HOTEL_READINGS
    networks = {n for (n,), _, _ in readings(hotel, fob)["_default"]}
    assert len(networks) == 1  # one network: the difference is the practice's


def test_hotel_keys_has_two_programs_of_action_that_oppose_each_other(hotel):
    programs = {n: r for n, r in hotel.items() if r["type"] == "ProgramOfAction"}
    assert len(programs) == 2
    for n, r in programs.items():
        (other,) = r["fields"]["opposes"]
        assert other["@id"] in programs and other["@id"] != n


def test_hotel_keys_readings_hold_after_the_trajectory(hotel):
    port = cases.case_port("hotel-keys")
    run_trajectory("hotel-keys", port)
    fob = _most_read(hotel)
    assert by_practice(port.records, fob) == HOTEL_READINGS
    assert {n for n, r in port.records.items() if r["type"] == "ProgramOfAction"} == {
        n for n, r in hotel.items() if r["type"] == "ProgramOfAction"
    }
