"""DC-7 and DC-8: a scope value may be shared. One text, or a non-empty list of distinct texts (a record shared
between members of a dimension); `records_in(scope)` matches a record whose value is that member or whose list
holds it.

The fixture is ANT's own: every record of ANT's worked cases, read by the entry's reader, with the scope the
entry gives it (the case, and the list of perspectives whose files state the record: a shared actant lists
several), judged against the entry's own scope declaration. Independent of the entry's reader, the records each
perspective's files state are read off the files themselves. A small pairing of this file's own (a dimension
that lists members, one that lists none) carries the refusals and the reads.
"""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

import pytest
from ant_entry import cases as ant_cases
from ant_entry import domain as ant_domain
from rdflib import URIRef
from support import sizes

from byoo.assembly.domain import DomainDeclaration, TypeDecl
from byoo.process import (
    Action,
    AdmissibilityEntry,
    Effect,
    ProcessOntology,
    Refusal,
    RefusalKind,
    Role,
    RoleKind,
)
from byoo.records import Declaration, RecordStore
from byoo.shown import SORT_CAP
from byoo.step import (
    STEP_KINDS,
    InMemoryTrialPort,
    Landing,
    RecordsTrialPort,
    Request,
    ScopeDeclaration,
    Step,
    TrialCopy,
)

AT = datetime(2026, 12, 23, 12, 0, 0, tzinfo=UTC)
PORTS = ("memory", "records")

# ---- ANT's own records -----------------------------------------------------------------------------------

CASE_NAMES = sorted(ant_domain.CASES)
DECLARATION = ScopeDeclaration.of(ant_domain.declaration())
NAMES = ant_cases.LOCAL
"""The process side's type names (ANT's class names) to the domain's: how the entry's records are typed."""


def ant_records(case):
    """One worked case's records as the step holds them: the entry's `scope` is the base's `scopes`, held by
    the types that use a dimension."""
    out = {}
    for name, rec in ant_cases.read_case(case).items():
        held = {"type": rec["type"], "fields": rec["fields"]}
        if rec["scope"]:
            held["scopes"] = rec["scope"]
        out[name] = held
    return out


def shared_in(records):
    return {n: r for n, r in records.items() if isinstance(r.get("scopes", {}).get("perspective"), list)
            and len(r["scopes"]["perspective"]) > 1}  # fmt: skip


def stated_in_files(case, perspective):
    """The subjects (of records whose type uses perspectives) that the files of `perspective` state, read off the
    files with no use of the entry's scope reader."""
    records = ant_cases.read_case(case)
    files = [s for s in ant_cases.scoped_graphs(case) if s.scope.get("perspective") == perspective]
    return {
        name
        for name, rec in records.items()
        if "perspective" in DECLARATION.uses.get(NAMES[rec["type"]], ())
        and any((URIRef(name), None, None) in s.graph for s in files)
    }


def perspectives_of(case):
    return sorted(
        {s.scope["perspective"] for s in ant_cases.scoped_graphs(case) if "perspective" in s.scope}
    )


def test_the_worked_cases_hold_shared_actants_to_test_with():
    shared = {c: shared_in(ant_records(c)) for c in CASE_NAMES}
    assert any(shared.values())
    assert all(r["type"] == "Actant" for found in shared.values() for r in found.values())


@pytest.mark.parametrize("case", CASE_NAMES)
def test_every_record_of_ants_worked_cases_meets_its_scope_declaration(case):
    records = ant_records(case)
    assert DECLARATION.refuse(sorted(records), records, NAMES) is None


@pytest.mark.parametrize("case", CASE_NAMES)
def test_a_trial_of_ants_records_through_the_step_is_not_refused_for_a_scope_value(case):
    records = ant_records(case)
    step = Step(
        ONT_ANT,
        InMemoryTrialPort("", {}),
        {"put": _put},
        clock=lambda: AT,
        scopes=DECLARATION,
        record_names=NAMES,
    )
    got = step.trial(Request("put", "Kim", "op", {}, {"records": records}))
    assert not (isinstance(got, Refusal) and got.cause == "scope-value"), got


ONT_ANT = ProcessOntology(
    roles=(Role("op", RoleKind.PERSON),),
    actions=(Action("put", Effect.RECORD, writes=tuple(NAMES), supports_trial=True),),
    admissibility=(AdmissibilityEntry("put"),),
    always_admissible=frozenset(),
)


def _put(copy_, params):
    for name, record in params["records"].items():
        copy_.records[name] = json.loads(json.dumps(record))


@pytest.mark.parametrize("case", [c for c in CASE_NAMES if shared_in(ant_records(c))])
def test_a_perspective_reads_the_records_its_files_state_a_shared_actant_among_them(case):
    records = ant_records(case)
    for perspective in perspectives_of(case):
        got = set(TrialCopy("", records).scoped({"perspective": perspective}))
        assert got == stated_in_files(case, perspective), perspective
    shared = shared_in(records)
    for name, rec in shared.items():
        for perspective in rec["scopes"]["perspective"]:
            assert name in TrialCopy("", records).scoped({"perspective": perspective})


@pytest.mark.parametrize("case", [c for c in CASE_NAMES if shared_in(ant_records(c))])
def test_a_perspective_that_does_not_state_a_shared_actant_does_not_read_it(case):
    records = ant_records(case)
    for name, rec in shared_in(records).items():
        for perspective in set(perspectives_of(case)) - set(rec["scopes"]["perspective"]):
            assert name not in TrialCopy("", records).scoped({"perspective": perspective})


@pytest.mark.parametrize("case", [c for c in CASE_NAMES if shared_in(ant_records(c))])
def test_the_case_and_the_perspective_together_read_the_records_of_both(case):
    records = ant_records(case)
    for perspective in perspectives_of(case):
        asked = {"case": case, "perspective": perspective}
        got = set(TrialCopy("", records).scoped(asked))
        assert got == stated_in_files(case, perspective)
        assert (
            set(TrialCopy("", records).scoped({"case": "elsewhere", "perspective": perspective}))
            == set()
        )


@pytest.mark.parametrize("kind", PORTS)
def test_the_step_reads_ants_shared_actants_in_each_perspective_on_both_ports(kind, tmp_path):
    case = next(c for c in CASE_NAMES if shared_in(ant_records(c)))
    records = ant_records(case)
    port = (
        InMemoryTrialPort("", json.loads(json.dumps(records)))
        if kind == "memory"
        else RecordsTrialPort(
            RecordStore(tmp_path / "store", Declaration(kinds=STEP_KINDS)),
            "",
            json.loads(json.dumps(records)),
        )
    )
    step = Step(
        ONT_ANT, port, {"put": _put}, clock=lambda: AT, scopes=DECLARATION, record_names=NAMES
    )
    for perspective in perspectives_of(case):
        assert set(step.records_in({"perspective": perspective})) == stated_in_files(
            case, perspective
        )
    name, rec = next(iter(shared_in(records).items()))
    first, second = rec["scopes"]["perspective"][:2]
    for perspective in (first, second):
        read = step.records_in({"perspective": perspective})
        assert name in read and read[name] == records[name]


# ---- a small pairing ---------------------------------------------------------------------------------------

DOMAIN = DomainDeclaration(
    types=(
        TypeDecl("sheet", identity="name", scopes=("case", "view")),
        TypeDecl("note", identity="name", scopes=("case",)),
        TypeDecl("ledger", identity="name"),
    ),
    dimensions={"case": ("c1", "c2"), "view": ()},
)
ONTOLOGY = ProcessOntology(
    roles=(Role("keeper", RoleKind.PERSON),),
    actions=(
        Action("put", Effect.RECORD, writes=("sheet", "note", "ledger"), supports_trial=True),
        Action("plant", Effect.RECORD, writes=("sheet", "note", "ledger"), supports_trial=True),
    ),
    admissibility=tuple(AdmissibilityEntry(a) for a in ("put", "plant")),
    always_admissible=frozenset(),
)
PLANTED: dict = {}


def _plant(copy_, params):
    for name, record in PLANTED.items():
        copy_.records[name] = record


@pytest.fixture(autouse=True)
def _clean_planted():
    PLANTED.clear()
    yield
    PLANTED.clear()


def sheet(case="c1", view="v1"):
    return {"type": "sheet", "scopes": {"case": case, "view": view}}


def note(case="c1"):
    return {"type": "note", "scopes": {"case": case}}


def port_of(kind, tmp_path, records=None):
    seed = json.loads(json.dumps(records or {}))
    if kind == "memory":
        return InMemoryTrialPort("", seed)
    return RecordsTrialPort(
        RecordStore(tmp_path / "store", Declaration(kinds=STEP_KINDS)), "", seed
    )


def step_of(port):
    return Step(
        ONTOLOGY,
        port,
        {"put": _put, "plant": _plant},
        clock=lambda: AT,
        scopes=ScopeDeclaration.of(DOMAIN),
    )


def put(**records):
    return Request("put", "Kim", "keeper", {}, {"records": records})


def plant(**records):
    PLANTED.clear()
    PLANTED.update(records)
    return Request("plant", "Kim", "keeper", {}, {})


def refusal_of(step, request):
    """The refusal of a request as a trial and as a landing (the same), else a failure."""
    seen = []
    for act in ("trial", "land"):
        got = getattr(step, act)(request)
        assert isinstance(got, Refusal), (act, got)
        assert got.kind is RefusalKind.DECLARATION_UNMET and got.cause == "scope-value", got
        seen.append(got)
    assert seen[0] == seen[1]
    return seen[0]


def one_line(text):
    return len(text.splitlines()) == 1 and text.isprintable()


# ---- what is accepted -------------------------------------------------------------------------------------

ACCEPTED = {
    "a list of one member": note(["c1"]),
    "a list of two members": note(["c1", "c2"]),
    "the members in the other order": note(["c2", "c1"]),
    "a list for a dimension that lists none": sheet("c1", ["v1", "v2", "v3"]),
    "a list of one for a dimension that lists none": sheet("c1", ["v1"]),
    "lists for both dimensions": sheet(["c1", "c2"], ["v1", "v2"]),
    "a text beside a list": sheet("c1", ["v1", "v2"]),
    "a list of long texts": sheet("c1", ["x" * 1000, "y" * 1000]),
    "members that differ only by case": sheet("c1", ["v1", "V1"]),
    "members one of which holds another": sheet("c1", ["v1", "v10"]),
}


@pytest.mark.parametrize("label", sorted(ACCEPTED))
@pytest.mark.parametrize("kind", PORTS)
def test_a_record_shared_between_members_is_accepted_and_lands(kind, label, tmp_path):
    record = ACCEPTED[label]
    port = port_of(kind, tmp_path)
    step = step_of(port)
    assert not isinstance(step.trial(put(x=record)), Refusal)
    landed = step.land(put(x=record))
    assert isinstance(landed, Landing), landed
    assert port.records["x"] == record


@pytest.mark.parametrize("kind", PORTS)
def test_a_list_keeps_its_order_and_a_second_port_reads_it_back(kind, tmp_path):
    record = note(["c2", "c1"])
    port = port_of(kind, tmp_path)
    assert isinstance(step_of(port).land(put(x=record)), Landing)
    again = port_of(kind, tmp_path, port.records)
    assert again.records["x"]["scopes"]["case"] == ["c2", "c1"]


READS = {
    ("case", "c1"): {"a", "b", "c", "e"},
    ("case", "c2"): {"b", "d", "e"},
    ("view", "v1"): {"a", "b", "d"},
    ("view", "v2"): {"b", "c"},
    ("view", "v"): set(),
    ("view", "V1"): set(),
    ("case", "c9"): None,
}
SHARED_SEED = {
    "a": sheet("c1", "v1"),
    "b": sheet(["c1", "c2"], ["v1", "v2"]),
    "c": sheet("c1", ["v2", "v10"]),
    "d": sheet("c2", ["v1"]),
    "e": note(["c2", "c1"]),
    "l": {"type": "ledger", "total": "3"},
}


@pytest.mark.parametrize(
    ("asked", "expected"), sorted(READS.items()), ids=[f"{d}={v}" for d, v in sorted(READS)]
)
@pytest.mark.parametrize("kind", PORTS)
def test_a_read_returns_the_records_whose_value_is_the_member_or_whose_list_holds_it(
    kind, asked, expected, tmp_path
):
    step = step_of(port_of(kind, tmp_path, SHARED_SEED))
    scope = {asked[0]: asked[1]}
    if expected is None:  # a member the dimension does not list
        with pytest.raises(ValueError, match="c9"):
            step.records_in(scope)
        return
    got = step.records_in(scope)
    assert set(got) == expected
    assert got == {n: SHARED_SEED[n] for n in expected}


def test_a_read_restricted_by_two_dimensions_needs_each_to_match():
    copy_ = TrialCopy("", json.loads(json.dumps(SHARED_SEED)))
    assert set(copy_.scoped({"case": "c1", "view": "v2"})) == {"b", "c"}
    assert set(copy_.scoped({"case": "c2", "view": "v2"})) == {"b"}
    assert set(copy_.scoped({"case": "c2", "view": "v10"})) == set()


def test_a_list_leaves_the_records_it_is_read_from_unchanged():
    records = json.loads(json.dumps(SHARED_SEED))
    got = TrialCopy("", records).scoped({"case": "c1"})
    assert "b" in got
    got["b"]["scopes"]["case"].append("c3")
    assert records == SHARED_SEED


# ---- what is refused --------------------------------------------------------------------------------------


class HostileText(str):
    def _no(self, *a, **k):
        raise RuntimeError("a method of the value was called")

    __eq__ = __ne__ = __hash__ = __str__ = __repr__ = __len__ = __iter__ = __bool__ = _no
    __format__ = __getitem__ = __contains__ = strip = encode = _no  # type: ignore[assignment]


class HostileList(list):
    def _no(self, *a, **k):
        raise RuntimeError("a method of the list was called")

    __iter__ = __len__ = __getitem__ = __contains__ = __eq__ = __repr__ = __bool__ = _no  # type: ignore[assignment]


class Boom:
    def __eq__(self, other):
        raise RuntimeError("a method of the element was called")

    __hash__ = None  # type: ignore[assignment]


REFUSED = {
    "an empty list": (note([]), "case", "empty"),
    "an empty list for a dimension that lists none": (sheet("c1", []), "view", "empty"),
    "a member twice": (note(["c1", "c1"]), "case", "`c1`"),
    "a member twice, apart": (note(["c1", "c2", "c1"]), "case", "`c1`"),
    "a text twice for a dimension that lists none": (sheet("c1", ["v1", "v1"]), "view", "`v1`"),
    "a member the dimension does not list": (note(["c1", "c9"]), "case", "`c9`"),
    "the only member not listed": (note(["c9"]), "case", "`c9`"),
    "an entry that is a number": (sheet("c1", ["v1", 2]), "view", "`int`"),
    "an entry that is none": (sheet("c1", [None]), "view", "None"),
    "an entry that is a truth value": (sheet("c1", [True]), "view", "`bool`"),
    "an entry that is a list": (sheet("c1", [["v1"]]), "view", "`list`"),
    "an entry that is a mapping": (sheet("c1", [{"v1": 1}]), "view", "`dict`"),
    "an entry that is bytes": (sheet("c1", [b"v1"]), "view", "`bytes`"),
    "an entry that is blank": (sheet("c1", ["v1", " "]), "view", "printable"),
    "an entry that is empty": (sheet("c1", [""]), "view", "printable"),
    "an entry with a line break": (sheet("c1", ["a\nb"]), "view", "printable"),
    "an entry with a tab": (sheet("c1", ["a\tb"]), "view", "printable"),
    "an entry with a line separator": (sheet("c1", ["a\u2028b"]), "view", "printable"),
    "an entry with a control character": (sheet("c1", ["a\x00b"]), "view", "printable"),
    "an entry with a lone surrogate": (sheet("c1", ["a\ud800b"]), "view", "printable"),
    "an entry of 1001 characters": (sheet("c1", ["x" * 1001]), "view", "1000"),
    "an entry of a million characters": (sheet("c1", ["x" * sizes.FAR_OVER_TEXT]), "view", "1000"),
    "a tuple": (sheet("c1", ("v1", "v2")), "view", "`tuple`"),
    "a set": (sheet("c1", {"v1", "v2"}), "view", "`set`"),
    "a frozenset": (sheet("c1", frozenset({"v1"})), "view", "`frozenset`"),
    "a mapping": (sheet("c1", {"v1": "v2"}), "view", "`dict`"),
    "a list that raises on any read": (sheet("c1", HostileList(["v1"])), "view", "HostileList"),
    "an entry that is a text whose methods raise": (
        sheet("c1", [HostileText("v1")]),
        "view",
        "HostileText",
    ),
    "an entry whose comparison raises": (sheet("c1", ["v1", Boom()]), "view", "Boom"),
    "a deeply nested entry": (sheet("c1", [[[[[[["v1"]]]]]]]), "view", "`list`"),
    "a long entry ahead of a bad one": (sheet("c1", ["y" * 5000, 3]), "view", "1000"),
    "a very long list of one text twice": (sheet("c1", ["v"] * (2 * SORT_CAP)), "view", "`v`"),
    "a very long list with a bad last entry": (
        sheet("c1", [f"m{i}" for i in range(2 * SORT_CAP)] + [3]),
        "view",
        "`int`",
    ),
}


@pytest.mark.parametrize("label", sorted(REFUSED))
@pytest.mark.parametrize("kind", PORTS)
def test_a_list_that_is_not_a_set_of_distinct_texts_is_refused_naming_the_field_and_the_entry(
    kind, label, tmp_path
):
    record, dimension, shown = REFUSED[label]
    port = port_of(kind, tmp_path)
    step = step_of(port)
    before = port.version()
    refusal = refusal_of(step, plant(bad=record))
    assert port.version() == before
    for part in (refusal.found, refusal.where, refusal.required):
        assert one_line(part) and len(part) <= 4000, part
    text = f"{refusal.found} | {refusal.where} | {refusal.required}"
    assert "bad" in text and "`scopes`" in text and f"`{dimension}`" in text, text
    assert shown in refusal.found, refusal.found
    assert "list" in refusal.required


def test_the_refusal_of_an_entry_names_where_in_the_list_it_is():
    refusal = refusal_of(
        step_of(port_of("memory", None)), plant(bad=sheet("c1", ["a", "b", 3, "d"]))
    )
    assert "entry 3" in refusal.found, refusal.found
    refusal = refusal_of(step_of(port_of("memory", None)), plant(bad=sheet("c1", ["a", "b", "a"])))
    assert "entry 3" in refusal.found and "`a`" in refusal.found, refusal.found


def test_what_a_refusal_shows_of_a_list_is_the_same_whatever_its_length():
    short = refusal_of(step_of(port_of("memory", None)), plant(bad=sheet("c1", ["v", "v"])))
    long = refusal_of(step_of(port_of("memory", None)), plant(bad=sheet("c1", ["v"] * SORT_CAP)))
    assert len(long.found) <= len(short.found) + 40


def test_a_refusal_shows_an_entry_that_is_a_control_character_as_an_escape():
    refusal = refusal_of(step_of(port_of("memory", None)), plant(bad=sheet("c1", ["a\x1bb"])))
    assert "\x1b" not in refusal.found and one_line(refusal.found)


def _malformed_dimension(record):
    """The dimension whose value is neither a text nor a list of texts, or None."""
    for dimension, value in record["scopes"].items():
        if type(value) is str:
            continue
        if not (type(value) is list and all(type(m) is str for m in value)):
            return dimension
    return None


UNREADABLE = sorted(
    label for label, (record, _, _) in REFUSED.items() if _malformed_dimension(record)
)


@pytest.mark.parametrize("label", UNREADABLE)
def test_a_record_whose_value_is_not_a_list_of_texts_is_in_no_restricted_scope(label):
    record = REFUSED[label][0]
    dimension = _malformed_dimension(record)
    member = "v1" if dimension == "view" else "c1"
    copy_ = TrialCopy("", {"x": record, "s": sheet("c1", ["v1"])})
    assert set(copy_.scoped({dimension: member})) == {"s"}


def test_a_scope_to_read_holds_one_member_not_a_list():
    declaration = ScopeDeclaration.of(DOMAIN)
    for asked in ({"case": ["c1"]}, {"view": ["v1"]}, {"case": []}):
        with pytest.raises(ValueError, match="not a text") as caught:
            declaration.restriction(asked)
        assert one_line(str(caught.value)) and len(str(caught.value)) < 400
    assert declaration.restriction({"case": "c1", "view": "v1"}) == {"case": "c1", "view": "v1"}


@pytest.mark.parametrize("asked", [{"case": ["c1"]}, {"case": ("c1",)}, {"view": ["v1", "v2"]}])
def test_a_trial_copy_asked_for_a_list_reads_nothing_and_never_breaks(asked):
    copy_ = TrialCopy("", json.loads(json.dumps(SHARED_SEED)))
    assert copy_.scoped(asked) == {}


def test_a_dimension_that_lists_members_still_asks_each_of_a_list():
    step = step_of(port_of("memory", None))
    assert not isinstance(step.trial(put(x=note(["c1", "c2"]))), Refusal)
    refusal = refusal_of(step, plant(bad=note(["c2", "c3"])))
    assert "`c3`" in refusal.found


def test_the_declaration_names_the_list_form_in_what_it_requires():
    refusal = refusal_of(step_of(port_of("memory", None)), plant(bad=note("c9")))
    assert "list" in refusal.required and "distinct" in refusal.required, refusal.required


# ---- the contract ------------------------------------------------------------------------------------------


def _row(name):
    path = Path(__file__).resolve().parents[2] / "docs" / "contracts" / "domain-contract.md"
    return next(
        line
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.startswith(f"| {name} ")
    )


def test_the_contract_row_of_scopes_states_the_list_form_and_the_read():
    row = _row("DC-7")
    for phrase in ("non-empty list of distinct", "shared", "its list holds"):
        assert phrase in row, phrase


# ---- a malformed list is in no restricted scope, through each read -----------------------------------------

MALFORMED_LISTS = {
    "an empty list": [],
    "a repeat": ["v1", "v1"],
    "a repeat, apart": ["v1", "v2", "v1"],
    "an empty entry": ["v1", ""],
    "a blank entry": ["v1", " "],
    "an entry with a line break": ["v1", "a\nb"],
    "an entry with a tab": ["v1", "a\tb"],
    "an entry with an escape": ["v1", "a\x1bb"],
    "an entry with a null": ["v1", "a\x00b"],
    "an entry with a bidirectional control": ["v1", "a\u202eb"],
    "an entry with a line separator": ["v1", "a\u2028b"],
    "an entry with a lone surrogate": ["v1", "a\ud800b"],
    "an entry of 1001 characters": ["v1", "x" * 1001],
    "a bad entry first": ["", "v1"],
}


def _in_scope_reads(record):
    """The names a read of the view `v1` returns, through each of the three reads (the function, the trial copy
    and the step over a port), for one record beside a legitimate one."""
    from byoo.step.scopes import in_scope

    seed = {"x": record, "s": sheet("c1", ["v1"])}
    asked = {"view": "v1"}
    copy_ = TrialCopy("", json.loads(json.dumps(seed)))
    step = step_of(InMemoryTrialPort("", json.loads(json.dumps(seed))))
    return {
        "in_scope": {n for n, r in seed.items() if in_scope(r, asked)},
        "TrialCopy.scoped": set(copy_.scoped(asked)),
        "Step.records_in": set(step.records_in(asked)),
    }


@pytest.mark.parametrize("label", sorted(MALFORMED_LISTS))
def test_a_malformed_list_is_in_no_restricted_scope_through_every_read(label):
    reads = _in_scope_reads(sheet("c1", MALFORMED_LISTS[label]))
    assert reads == {
        "in_scope": {"s"},
        "TrialCopy.scoped": {"s"},
        "Step.records_in": {"s"},
    }


@pytest.mark.parametrize("label", sorted(MALFORMED_LISTS))
def test_a_malformed_list_for_the_case_is_in_no_restricted_scope_either(label):
    entries = [e if e != "v1" else "c1" for e in MALFORMED_LISTS[label]]
    seed = {"x": note(entries), "n": note(["c1"])}
    assert set(TrialCopy("", seed).scoped({"case": "c1"})) == {"n"}
    step = step_of(InMemoryTrialPort("", json.loads(json.dumps(seed))))
    assert set(step.records_in({"case": "c1"})) == {"n"}


@pytest.mark.parametrize("entries", [["v1"], ["v1", "v2"], ["v2", "v1"], ["v2", "v3", "v1", "v4"]])
def test_a_legitimate_list_matches_by_member_at_any_position(entries):
    reads = _in_scope_reads(sheet("c1", entries))
    assert all(names == {"x", "s"} for names in reads.values()), reads


# ---- a single text that is no printable line is in no restricted scope, through each read -------------------

MALFORMED_TEXTS = {
    "an empty text": "",
    "a blank text": " ",
    "a text with a line break": "a\nb",
    "a text with a tab": "a\tb",
    "a text with an escape": "a\x1bb",
    "a text with a null": "a\x00b",
    "a text with a bidirectional control": "a\u202eb",
    "a text with a line separator": "a\u2028b",
    "a text with a lone surrogate": "a\ud800b",
    "a text of 1001 characters": "x" * 1001,
}


@pytest.mark.parametrize("label", sorted(MALFORMED_TEXTS))
def test_a_single_text_that_is_no_printable_line_is_in_no_restricted_scope(label):
    from byoo.step.scopes import in_scope

    text = MALFORMED_TEXTS[label]
    record = sheet("c1", text)
    asked = {"view": text}  # even when the scope asked is the very text held
    assert not in_scope(record, asked)
    assert set(TrialCopy("", {"x": record}).scoped(asked)) == set()
    assert not in_scope(sheet(text, "v1"), {"case": text})


@pytest.mark.parametrize("label", sorted(MALFORMED_TEXTS))
def test_a_record_holding_such_a_text_is_not_read_for_another_member(label):
    reads = _in_scope_reads(sheet("c1", MALFORMED_TEXTS[label]))
    assert reads == {"in_scope": {"s"}, "TrialCopy.scoped": {"s"}, "Step.records_in": {"s"}}


@pytest.mark.parametrize("text", ["v1", "x" * 1000, "a b", "é", "a\\nb"])
def test_a_legitimate_single_text_still_matches(text):
    from byoo.step.scopes import in_scope

    record = sheet("c1", text)
    assert in_scope(record, {"view": text})
    assert set(TrialCopy("", {"x": record}).scoped({"view": text})) == {"x"}
