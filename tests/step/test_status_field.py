"""WP6b-1 unit A8, part 2 (the ACE's ruling at `work-packages/WP6b-1-decisions.md` 18:32): the name of the field that
holds a record's status is the process ontology's to declare (PC-3), not a word fixed in the base.

A status set (`StatusScheme`) names, beside its status-bearing types, the field of their records that holds the
status: `status_field`, default `status`. `ProcessOntology.status_fields()` gives it by type; the trial copy
reads a record's status through it (`TrialCopy.status_of`); the step hands every copy it makes, and so the judge,
the guards and the admissibility checks, a copy that reads it; the ports take it for reads outside a step.
A name that is not a text of 1 to 128 printable characters, or is a key the base reserves for a record (`type`,
`scopes`), or that a type's two status sets give differently, or that names no status-bearing type, is refused by
check 1 as RR-90, naming the type. With the default nothing changes.

The test pairing is this file's own: a sheet carries its status in `state`, a note in `phase`, in one pairing.
"""

from __future__ import annotations

import functools
import json
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest
from support import sizes

from byoo.process import (
    Action,
    AdmissibilityEntry,
    Effect,
    GuardRegistry,
    GuardVerdict,
    ProcessOntology,
    Refusal,
    Role,
    RoleKind,
    StatusChange,
    StatusScheme,
    check_process,
)
from byoo.process.ontology import STATUS_FIELD_LENGTH
from byoo.records import Declaration, RecordStore
from byoo.step import (
    STEP_KINDS,
    InMemoryTrialPort,
    Judgement,
    Landing,
    RecordsTrialPort,
    Request,
    ScopeDeclaration,
    Step,
    Trial,
    TrialCopy,
)

AT = datetime(2026, 12, 22, 12, 0, 0, tzinfo=UTC)
VALUES = {"sheet": ("draft", "done"), "note": ("open", "shut")}


def clock():
    return AT


def ontology(fields: dict[str, str | None]) -> ProcessOntology:
    """The test process ontology, its two status sets carrying the field names given (None: left to the default)."""
    schemes = tuple(
        StatusScheme(
            (t,),
            VALUES[t],
            VALUES[t][0],
            **({} if fields[t] is None else {"status_field": fields[t]}),
        )
        for t in ("sheet", "note")
    )
    return ProcessOntology(
        roles=(Role("keeper", RoleKind.PERSON),),
        status_schemes=schemes,
        status_changes=(
            StatusChange("finish", "draft", "done", "keeper", guard="ready"),
            StatusChange("close", "open", "shut", "keeper"),
        ),
        actions=(
            Action("look", Effect.READ),
            Action("put", Effect.RECORD, writes=("sheet", "note"), supports_trial=True),
            Action("advance", Effect.STATUS, writes=("sheet", "note"), supports_trial=True),
        ),
        admissibility=(
            AdmissibilityEntry("put"),
            AdmissibilityEntry("advance", status="draft"),
            AdmissibilityEntry("advance", status="open"),
        ),
        always_admissible=frozenset({"look"}),
    )


@functools.cache
def onto(label: str) -> ProcessOntology:
    """Built at call time, so that a missing API fails the test, not the collection."""
    fields = {
        "default": {"sheet": None, "note": None},
        "explicit": {"sheet": "status", "note": "status"},
        "renamed": {"sheet": "state", "note": "phase"},
    }
    return ontology(fields[label])


NAMES = {
    "default": {"sheet": "status", "note": "status"},
    "renamed": {"sheet": "state", "note": "phase"},
}


def records_of(names: dict[str, str]) -> dict[str, dict[str, Any]]:
    return {
        "s1": {"type": "sheet", names["sheet"]: "draft", "ready": True},
        "s2": {"type": "sheet", names["sheet"]: "done", "ready": True},
        "s3": {"type": "sheet", names["sheet"]: "draft", "ready": False},
        "n1": {"type": "note", names["note"]: "open"},
        "x1": {"type": "other", "status": "kept"},
    }


def guards_for(names: dict[str, str]) -> GuardRegistry:
    def ready(subject):
        record = subject.records[subject.record]
        held = record[names[record["type"]]]  # the pairing's own reading of its own field
        ok = record.get("ready") is True and held == "draft"
        return GuardVerdict(ok, "a sheet that is not ready", "a ready sheet")

    return GuardRegistry({"ready": ready})


def operations_for(names: dict[str, str]):
    def put(copy, params):
        for name, record in params["records"].items():
            copy.records[name] = json.loads(json.dumps(record))

    def advance(copy, params):
        record = copy.records[params["record"]]
        record[names[record["type"]]] = params["to"]

    return {"put": put, "advance": advance}


def store_at(directory: Path) -> RecordStore:
    return RecordStore(directory, Declaration(kinds=STEP_KINDS))


def port_of(kind: str, tmp_path: Path, records, ont: ProcessOntology, *, own: bool = False):
    held = json.loads(json.dumps(records))
    fields = ont.status_fields() if own else None
    if kind == "memory":
        return InMemoryTrialPort("", held, status_fields=fields)
    return RecordsTrialPort(store_at(tmp_path / "store"), "", held, status_fields=fields)


def advance(record, to):
    return Request("advance", "Kim", "keeper", {}, {"record": record, "to": to})


def outcome(got):
    if isinstance(got, Refusal):
        return ("refused", str(got.kind), got.cause)
    return ("landed" if isinstance(got, Landing) else "trial", tuple(sorted(got.touched)))


def run(label: str, kind: str, tmp_path: Path, *, own: bool = False):
    """One scenario: the outcomes of a fixed run of requests, what the judge saw, and the state at the end."""
    names, ont = NAMES[label], onto(label)
    port = port_of(kind, tmp_path, records_of(names), ont, own=own)
    seen: list[tuple[str, Any]] = []

    def judge(before: TrialCopy, after: TrialCopy) -> Judgement:
        seen.append(("before", before.status_of("s1")))
        seen.append(("after", after.status_of("s1")))
        return Judgement((), ())

    step = Step(
        ont,
        port,
        operations=operations_for(names),
        guards=guards_for(names),
        judge=judge,
        clock=clock,
    )
    out = [
        outcome(step.trial(advance("s1", "done"))),
        outcome(step.land(advance("s1", "done"))),
        outcome(step.land(advance("s1", "done"))),  # done is admitted no more
        outcome(step.land(advance("s3", "done"))),  # the guard refuses a sheet that is not ready
        outcome(step.land(advance("n1", "shut"))),
        outcome(step.land(advance("n1", "shut"))),
        outcome(
            step.land(advance("x1", "done"))
        ),  # a record of no status-bearing type: no status declared
    ]
    return out, seen, port


# ---- the declaration -------------------------------------------------------------------------------------


def test_the_default_is_status_and_the_ontology_gives_the_field_by_type():
    assert StatusScheme(("t",), ("a", "b"), "a").status_field == "status"
    assert onto("default").status_fields() == {"sheet": "status", "note": "status"}
    assert onto("explicit").status_fields() == onto("default").status_fields()
    assert onto("renamed").status_fields() == {"sheet": "state", "note": "phase"}
    assert ProcessOntology().status_fields() == {}
    assert check_process(onto("renamed")) == () and check_process(onto("default")) == ()


def test_a_trial_copy_reads_the_default_field_unless_told_otherwise():
    copy = TrialCopy("", {"a": {"type": "sheet", "status": "draft", "state": "done"}})
    assert copy.status_of("a") == "draft" and copy.status_of("missing") is None
    told = TrialCopy("", copy.records, status_fields={"sheet": "state"})
    assert told.status_of("a") == "done"
    other = TrialCopy(
        "", {"b": {"type": "note", "status": "open"}}, status_fields={"sheet": "state"}
    )
    assert other.status_of("b") == "open"  # a type with no declared field keeps the default


@pytest.mark.parametrize("kind", [["x"], {"a": 1}, None, 3, ("t",)])
def test_a_record_whose_type_cannot_name_a_field_reads_the_default(kind):
    copy = TrialCopy("", {"a": {"type": kind, "status": "s"}}, status_fields={"sheet": "state"})
    assert copy.status_of("a") == "s"
    assert (
        TrialCopy("", {"a": {"status": "s"}}, status_fields={"sheet": "state"}).status_of("a")
        == "s"
    )


# ---- a pairing with another field judges, guards and reads as the default -----------------------------------


@pytest.mark.parametrize("own", [False, True])
@pytest.mark.parametrize("kind", ["memory", "records"])
def test_a_renamed_status_field_gives_the_outcomes_of_the_default(kind, own, tmp_path):
    base_out, base_seen, _ = run("default", kind, tmp_path / "a", own=own)
    out, seen, port = run("renamed", kind, tmp_path / "b", own=own)
    assert out == base_out
    assert seen == base_seen
    assert out[0] == ("trial", ("s1",)) and out[1] == ("landed", ("s1",))
    assert out[2][:2] == ("refused", "not-admissible") and out[3][:2] == ("refused", "guard-failed")
    assert out[4] == ("landed", ("n1",)) and out[5][:2] == ("refused", "not-admissible")
    assert ("before", "draft") in seen and (
        "after",
        "done",
    ) in seen  # the judge's copies read `state`
    assert port.records["s1"]["state"] == "done" and "status" not in port.records["s1"]
    assert port.records["n1"]["phase"] == "shut"


@pytest.mark.parametrize("kind", ["memory", "records"])
def test_the_status_a_step_reads_is_each_types_own_field(kind, tmp_path):
    port = port_of(kind, tmp_path, records_of(NAMES["renamed"]), onto("renamed"))
    step = Step(
        onto("renamed"),
        port,
        operations=operations_for(NAMES["renamed"]),
        guards=guards_for(NAMES["renamed"]),
        clock=clock,
    )
    # admitted at `draft` and at `open` only: a sheet's `state` and a note's `phase` are what is asked
    assert isinstance(step.trial(advance("s1", "done")), Trial)
    assert isinstance(step.trial(advance("n1", "shut")), Trial)
    assert isinstance(step.trial(advance("s2", "draft")), Refusal)  # s2 is `done`
    # the one record of no status-bearing type reads the default field
    assert (
        port.copy().status_of("s1") is None
    )  # a port told nothing reads `status`, which a sheet lacks
    port.status_fields = onto("renamed").status_fields()
    assert port.copy().status_of("s1") == "draft" and port.copy().status_of("n1") == "open"
    assert port.copy().status_of("x1") == "kept"


@pytest.mark.parametrize("kind", ["memory", "records"])
def test_a_landed_state_reads_back_through_a_fresh_port(kind, tmp_path):
    _, _, port = run("renamed", kind, tmp_path)
    records = json.loads(json.dumps(port.records))
    fields = onto("renamed").status_fields()
    if kind == "memory":
        fresh = InMemoryTrialPort("", records, status_fields=fields)
    else:
        fresh = RecordsTrialPort(store_at(tmp_path / "store"), "", records, status_fields=fields)
    copy = fresh.copy()
    assert [copy.status_of(n) for n in ("s1", "s2", "s3", "n1")] == [
        "done",
        "done",
        "draft",
        "shut",
    ]
    assert copy.status_fields == fields
    plain = InMemoryTrialPort("", json.loads(json.dumps(records)))
    assert plain.copy().status_of("s1") is None  # a port told nothing reads `status`


def test_two_types_with_two_names_in_one_pairing_do_not_read_each_others(tmp_path):
    names = {"sheet": "note_field", "note": "sheet_field"}
    ont = ontology(names)
    records = {
        "s": {"type": "sheet", "note_field": "draft", "sheet_field": "open"},
        "n": {"type": "note", "note_field": "done", "sheet_field": "shut"},
    }
    copy = TrialCopy("", records, status_fields=ont.status_fields())
    assert (copy.status_of("s"), copy.status_of("n")) == ("draft", "shut")


def test_a_status_field_named_like_a_scope_dimension_is_two_different_things(tmp_path):
    ont = ontology({"sheet": "case", "note": None})
    declaration = ScopeDeclaration({"case": ("c1", "c2")}, {"sheet": ("case",)})
    port = InMemoryTrialPort("", {})
    sheet = {"type": "sheet", "case": "draft", "ready": True, "scopes": {"case": "c2"}}

    def put(copy, params):
        copy.records["s1"] = json.loads(json.dumps(sheet))

    def adv(copy, params):
        copy.records["s1"]["case"] = params["to"]

    step = Step(
        ont,
        port,
        operations={"put": put, "advance": adv},
        guards=guards_for({"sheet": "case", "note": "status"}),
        clock=clock,
        scopes=declaration,
    )
    assert isinstance(step.land(Request("put", "Kim", "keeper", {}, {})), Landing)
    assert isinstance(step.land(advance("s1", "done")), Landing)
    assert port.records["s1"]["case"] == "done" and port.records["s1"]["scopes"] == {"case": "c2"}
    assert set(step.records_in({"case": "c2"})) == {"s1"}
    assert (
        step.port.copy().status_fields == {}
    )  # the port was told nothing; the step reads through its own


def test_the_default_pairing_is_the_same_whether_the_field_is_named_or_left_out(tmp_path):
    a = run("default", "memory", tmp_path / "a")
    b_names = NAMES["default"]
    port = port_of("memory", tmp_path / "b", records_of(b_names), onto("explicit"))
    step = Step(
        onto("explicit"),
        port,
        operations=operations_for(b_names),
        guards=guards_for(b_names),
        clock=clock,
    )
    assert outcome(step.trial(advance("s1", "done"))) == a[0][0]
    assert a[2].records["s1"] == {"type": "sheet", "status": "done", "ready": True}


# ---- a malformed name is refused by check 1 as RR-90 ----------------------------------------------------


class Hostile(str):
    """A text whose every method raises: none may be called."""

    def _no(self, *a, **k):
        raise RuntimeError("a method of the value was called")

    __eq__ = __ne__ = __hash__ = __str__ = __repr__ = __len__ = __iter__ = __bool__ = _no
    __format__ = __getitem__ = __contains__ = strip = isprintable = encode = _no  # type: ignore[assignment]


MALFORMED: dict[str, Any] = {
    "a number": 5,
    "a truth value": True,
    "none": None,
    "bytes": b"state",
    "a list": ["state"],
    "a text subclass whose methods raise": Hostile("state"),
    "an empty text": "",
    "a blank text": "   ",
    "a tab": "\t",
    "a line feed inside": "sta\nte",
    "a control character": "sta\x00te",
    "a lone surrogate": "sta\ud800te",
    "a line separator": "sta\u2028te",
    "the key `type`": "type",
    "the key `scopes`": "scopes",
    "a name of 129 characters": "n" * sizes.over(STATUS_FIELD_LENGTH),
    "a very long name": "n" * sizes.FAR_OVER_TEXT,
    "a very long name with a control character": "n" * sizes.LONG_TEXT + "\x00",
}


def with_name(name: Any, types=("sheet",)) -> ProcessOntology:
    return replace(
        onto("default"),
        status_schemes=(
            StatusScheme(types, VALUES["sheet"], "draft", status_field=name),
            StatusScheme(("note",), VALUES["note"], "open"),
        ),
    )


@pytest.mark.parametrize("label", sorted(MALFORMED))
def test_a_malformed_status_field_name_is_refused_as_rr_90_naming_the_type(label):
    got = check_process(with_name(MALFORMED[label]))
    assert [r.id for r in got] == ["RR-90"], got
    (reason,) = got
    assert "sheet" in reason.where and reason.where.startswith("check 1, process ontology")
    for text in (reason.found, reason.where, reason.required):
        assert len(text) < 400, len(text)
    assert "type" in reason.required and "scopes" in reason.required


@pytest.mark.parametrize(
    "name",
    [
        "status",
        "state",
        "phase_2",
        "état",
        "a b",
        "x" * STATUS_FIELD_LENGTH,
        "Type",
        "scope",
        "scopes_",
        "_type",
    ],
)
def test_a_well_formed_status_field_name_is_accepted(name):
    assert check_process(with_name(name)) == ()
    assert with_name(name).status_fields()["sheet"] == name


def test_a_name_that_collides_with_a_declared_field_of_the_type_is_the_normal_case():
    # PC-2 lists the status field among the type's X_P fields: the field is a field of the domain type, so
    # check 1, which sees no domain, refuses nothing here (check 3 asks that a listed field exists, RR-49)
    assert check_process(with_name("title")) == ()


def test_a_type_given_two_different_field_names_by_two_status_sets_is_refused():
    o = replace(
        onto("default"),
        status_schemes=(
            StatusScheme(("sheet",), VALUES["sheet"], "draft", status_field="state"),
            StatusScheme(("sheet",), VALUES["sheet"], "draft", status_field="phase"),
            StatusScheme(("note",), VALUES["note"], "open"),
        ),
    )
    got = [r for r in check_process(o) if r.id == "RR-90"]
    assert len(got) == 1 and "sheet" in got[0].where
    same = replace(
        o, status_schemes=(o.status_schemes[0], o.status_schemes[0], o.status_schemes[2])
    )
    assert [r for r in check_process(same) if r.id == "RR-90"] == []


def test_a_field_name_for_no_status_bearing_type_is_refused():
    o = replace(
        onto("default"),
        status_schemes=(
            *onto("default").status_schemes,
            StatusScheme((), (), "", status_field="state"),
        ),
    )
    got = [r for r in check_process(o) if r.id == "RR-90"]
    assert len(got) == 1 and "no type" in got[0].where
    quiet = replace(
        onto("default"), status_schemes=(*onto("default").status_schemes, StatusScheme((), (), ""))
    )
    assert [r for r in check_process(quiet) if r.id == "RR-90"] == []


def test_every_malformed_name_is_reported_not_only_the_first():
    o = replace(
        onto("default"),
        status_schemes=(
            StatusScheme(("sheet",), VALUES["sheet"], "draft", status_field=""),
            StatusScheme(("note",), VALUES["note"], "open", status_field="type"),
        ),
    )
    got = [r for r in check_process(o) if r.id == "RR-90"]
    assert len(got) == 2 and "sheet" in got[0].where and "note" in got[1].where


def _rr90(*names):
    """The RR-90 findings of one type `sheet` whose status sets carry `names` (a name each, in order)."""
    schemes = tuple(
        StatusScheme(("sheet",), (f"a{i}", f"b{i}"), f"a{i}", status_field=n)
        for i, n in enumerate(names)
    )
    o = replace(onto("default"), status_schemes=(*schemes, onto("default").status_schemes[1]))
    return [r for r in check_process(o) if r.id == "RR-90"]


@pytest.mark.parametrize(
    ("names", "faults"),
    [
        (
            ("state", "bad\nname"),
            1,
        ),  # one is malformed, the other well formed: the malformed one only
        (("state", ""), 1),
        (("x" * sizes.over(STATUS_FIELD_LENGTH), "state"), 1),
        (("type", "state"), 1),  # reserved, and so unusable: one fault
        (
            ("x" * sizes.over(STATUS_FIELD_LENGTH), "y" * sizes.over(STATUS_FIELD_LENGTH, 2)),
            2,
        ),  # two sets, each malformed: one finding each, none for the difference
        (("", "type"), 2),
        (("state", "phase"), 1),  # both well formed, and different: the difference is the one fault
        (
            ("state", "phase", "bad\nname"),
            2,
        ),  # the difference of the well formed, and the malformed
    ],
)
def test_one_rr_90_finding_per_fault_of_a_types_status_sets(names, faults):
    assert len(_rr90(*names)) == faults


def test_a_malformed_name_is_not_compared_with_the_names_of_the_other_sets():
    got = _rr90("state", "bad\nname")
    assert len(got) == 1 and "not printable" in got[0].found and "for one type" not in got[0].found


def test_the_reserved_keys_are_the_ones_the_base_reads_of_a_record():
    from byoo.process import RESERVED_RECORD_KEYS
    from byoo.step import SCOPES

    assert RESERVED_RECORD_KEYS == frozenset({"type", SCOPES})
