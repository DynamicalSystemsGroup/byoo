"""WP6b-1 unit A8, R-10 (N-2, SN-12; OD4 (b)): scope values on records, and reads restricted to a scope.

DC-7: a pairing may declare scope dimensions; a record carries one value per declared dimension. Here, on a
test pairing with two dimensions (`case`, with the members c1 and c2, and `view`, which lists none), a record
of a type that uses dimensions holds its values in its reserved key `scopes`, a dict of dimension to value;
the step refuses a written record whose values are not exactly one text per dimension its type uses; the
ports read the records of one scope (`records_in`, `TrialCopy.scoped`), and so does the step, against the
declaration (`Step.records_in`). A pairing declaring no dimension behaves as before: no key on a record, no
check, the same bytes. Judging per scope is not built (OD4 (b): a recorded gap).

The test pairing is this file's own: a sheet uses both dimensions, a note uses `case`, a ledger uses none.
Everything is run on both ports (the in-memory one and the records port) and, where it reads back, on a fresh
port instance.
"""

from __future__ import annotations

import hashlib
import json
import math
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest
from support import sizes

import byoo.step as step_module
from byoo.assembly import ConcreteTool, Pairing
from byoo.assembly.domain import DomainDeclaration, TypeDecl, check_domain
from byoo.assembly.tiers import TierDeclaration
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
    Step,
    TrialCopy,
)
from byoo.step.state import state_version

AT = datetime(2026, 12, 22, 12, 0, 0, tzinfo=UTC)

ONTOLOGY = ProcessOntology(
    roles=(Role("keeper", RoleKind.PERSON),),
    actions=(
        Action("look", Effect.READ),
        Action(
            "put",
            Effect.RECORD,
            writes=("sheet", "note", "ledger"),
            supports_trial=True,
        ),
        Action("plant", Effect.RECORD, writes=("sheet", "note", "ledger"), supports_trial=True),
        Action("drop", Effect.RECORD, writes=("sheet", "note", "ledger"), supports_trial=True),
        Action("stray", Effect.RECORD, writes=("sheet",), supports_trial=True),
        Action("mixed", Effect.RECORD, writes=("sheet",), supports_trial=True),
    ),
    admissibility=tuple(AdmissibilityEntry(a) for a in ("put", "plant", "drop", "stray", "mixed")),
    always_admissible=frozenset({"look"}),
)

DOMAIN = DomainDeclaration(
    types=(
        TypeDecl("sheet", identity="name", scopes=("case", "view")),
        TypeDecl("note", identity="name", scopes=("case",)),
        TypeDecl("ledger", identity="name"),
    ),
    dimensions={"case": ("c1", "c2"), "view": ()},
)

PLANTED: dict[str, Any] = {}
"""What the `plant` operation writes: records a request cannot carry (values the step's boundary refuses)."""


def _put(copy, params):
    for name, record in params["records"].items():
        copy.records[name] = json.loads(json.dumps(record))


def _plant(copy, params):
    for name, record in PLANTED.items():
        copy.records[name] = record


def _drop(copy, params):
    del copy.records[params["record"]]


def _stray(copy, params):
    copy.records[params["record"]] = {"type": "other"}


def _mixed(copy, params):
    copy.records["bad"] = {"type": "sheet"}  # no scope values
    copy.records["other"] = {"type": "other"}  # a type the action does not list


OPS = {"put": _put, "plant": _plant, "drop": _drop, "stray": _stray, "mixed": _mixed}


def clock():
    return AT


def sheet(case="c1", view="v1", **more):
    return {"type": "sheet", "title": "A sheet", "scopes": {"case": case, "view": view}, **more}


def note(case="c1"):
    return {"type": "note", "text": "a note", "scopes": {"case": case}}


def ledger():
    return {"type": "ledger", "total": "3"}


SEED = {
    "s1": sheet("c1", "v1"),
    "s2": sheet("c1", "v2"),
    "s3": sheet("c2", "v1"),
    "n1": note("c1"),
    "n2": note("c2"),
    "l1": ledger(),
}


def declaration():
    """`ScopeDeclaration.of(DOMAIN)`: read at call time, so that a missing API fails the test, not the collection."""
    return step_module.ScopeDeclaration.of(DOMAIN)


def store_at(directory: Path) -> RecordStore:
    return RecordStore(directory, Declaration(kinds=STEP_KINDS))


def port_of(label: str, tmp_path: Path, records=None, stage: str = ""):
    seed = json.loads(json.dumps(SEED if records is None else records))
    if label == "memory":
        return InMemoryTrialPort(stage, seed)
    return RecordsTrialPort(store_at(tmp_path / "store"), stage, seed)


def fresh_of(label: str, port, tmp_path: Path):
    """A new port instance over what the first one holds (the state's records, and the store's directory)."""
    records = json.loads(json.dumps(port.records))
    if label == "memory":
        return InMemoryTrialPort(port.stage, records)
    return RecordsTrialPort(store_at(tmp_path / "store"), port.stage, records)


def step_of(port, scopes="declared"):
    kept = declaration() if scopes == "declared" else scopes
    return Step(ONTOLOGY, port, operations=OPS, clock=clock, scopes=kept)


def put(**records):
    return Request("put", "Kim", "keeper", {}, {"records": records})


def plant(**records):
    PLANTED.clear()
    PLANTED.update(records)
    return Request("plant", "Kim", "keeper", {}, {})


@pytest.fixture(autouse=True)
def _clean_planted():
    PLANTED.clear()
    yield
    PLANTED.clear()


PORTS = ("memory", "records")


# ---- the declaration -------------------------------------------------------------------------------------


def test_the_declaration_is_read_from_the_domain_declaration():
    decl = declaration()
    assert dict(decl.dimensions) == {"case": ("c1", "c2"), "view": ()}
    assert dict(decl.uses) == {"sheet": ("case", "view"), "note": ("case",)}
    assert check_domain(DOMAIN) == ()  # check 2 accepts the test pairing's domain as it is


def test_a_domain_declaring_no_dimension_gives_an_empty_declaration():
    decl = step_module.ScopeDeclaration.of(DomainDeclaration(types=(TypeDecl("ledger"),)))
    assert dict(decl.dimensions) == {} and dict(decl.uses) == {}


MALFORMED = {
    "a dimension that is not a text": {"dimensions": {1: ("a",)}},
    "a blank dimension": {"dimensions": {" ": ("a",)}},
    "an empty dimension": {"dimensions": {"": ()}},
    "a dimension with a control character": {"dimensions": {"a\x00b": ()}},
    "a member that is not a text": {"dimensions": {"d": (1,)}},
    "a blank member": {"dimensions": {"d": ("",)}},
    "a member twice": {"dimensions": {"d": ("a", "a")}},
    "a members value that is a text": {"dimensions": {"d": "ab"}},
    "a type using an undeclared dimension": {"dimensions": {"d": ()}, "uses": {"t": ("e",)}},
    "a dimension used twice by a type": {"dimensions": {"d": ()}, "uses": {"t": ("d", "d")}},
    "a type that is not a text": {"dimensions": {"d": ()}, "uses": {3: ("d",)}},
}


@pytest.mark.parametrize("label", sorted(MALFORMED))
def test_a_malformed_declaration_is_refused_when_it_is_made(label):
    with pytest.raises(ValueError):
        step_module.ScopeDeclaration(**MALFORMED[label])


# ---- a record carries one value per dimension, and reads back equal ---------------------------------------


@pytest.mark.parametrize("label", PORTS)
def test_a_record_lands_with_its_values_and_reads_back_equal_on_both_ports_and_a_fresh_one(
    label, tmp_path
):
    port = port_of(label, tmp_path, records={})
    step = step_of(port)
    written = {"s9": sheet("c2", "v7"), "n9": note("c1"), "l9": ledger()}
    got = step.land(put(**written))
    assert isinstance(got, Landing), got
    assert port.records == written
    assert port.copy().records == written
    for name, record in written.items():
        assert port.records[name].get("scopes") == record.get("scopes")
    assert fresh_of(label, port, tmp_path).copy().records == written
    assert fresh_of(label, port, tmp_path).records_in({"case": "c2", "view": "v7"}) == {
        "s9": written["s9"]
    }


def test_both_ports_hold_the_same_state_after_the_same_landings(tmp_path):
    (a, b) = (port_of("memory", tmp_path, {}), port_of("records", tmp_path, {}))
    for port in (a, b):
        step = step_of(port)
        assert isinstance(step.land(put(**SEED)), Landing)
        assert isinstance(step.land(put(s1=sheet("c2", "v3"))), Landing)
    assert a.records == b.records and a.version() == b.version()


def test_a_scope_value_changes_the_state_version_like_any_content(tmp_path):
    versions = set()
    for case in ("c1", "c2"):
        port = port_of("memory", tmp_path, {"s1": sheet(case, "v1")})
        versions.add(port.version())
    assert len(versions) == 2
    port = port_of("memory", tmp_path, {"s1": sheet("c1", "v1")})
    before = port.version()
    step = step_of(port)
    assert isinstance(step.land(put(s1=sheet("c1", "v2"))), Landing)
    assert port.version() != before
    assert port.version() == state_version("", port.records)
    assert port.copy().records["s1"]["scopes"] == {"case": "c1", "view": "v2"}


@pytest.mark.parametrize("label", PORTS)
def test_the_trial_copy_and_the_landed_state_agree(label, tmp_path):
    port = port_of(label, tmp_path)
    step = step_of(port)
    request = put(s4=sheet("c2", "v9"), n1=note("c2"))
    trial = step.trial(request)
    assert not isinstance(trial, Refusal), trial
    assert port.records == json.loads(json.dumps(SEED))  # a trial changes nothing
    after = {name: pair[1] for name, pair in trial.changes.items()}
    landed = step.land(request, trial)
    assert isinstance(landed, Landing), landed
    for name, record in after.items():
        assert port.records[name] == record
    assert port.records["n1"]["scopes"] == {"case": "c2"}
    assert port.records["s4"]["scopes"] == {"case": "c2", "view": "v9"}


# ---- reads restricted to a scope --------------------------------------------------------------------------

RESTRICTIONS = {
    "one dimension": ({"case": "c1"}, {"s1", "s2", "n1"}),
    "the other member": ({"case": "c2"}, {"s3", "n2"}),
    "the second dimension": ({"view": "v1"}, {"s1", "s3"}),
    "two dimensions": ({"case": "c1", "view": "v2"}, {"s2"}),
    "two dimensions, no record": ({"case": "c2", "view": "v2"}, set()),
    "a member nothing holds": ({"case": "c9"}, set()),
    "no restriction": ({}, set(SEED)),
}


@pytest.mark.parametrize("label", sorted(RESTRICTIONS))
@pytest.mark.parametrize("kind", PORTS)
def test_a_restricted_read_returns_exactly_the_records_of_the_scope(kind, label, tmp_path):
    scope, names = RESTRICTIONS[label]
    port = port_of(kind, tmp_path)
    got = port.records_in(scope)
    assert set(got) == names
    assert got == {n: SEED[n] for n in names}
    assert fresh_of(kind, port, tmp_path).records_in(scope) == got
    assert port.copy().scoped(scope) == got  # a read of one trial copy: the same
    assert TrialCopy("", json.loads(json.dumps(SEED))).scoped(scope) == got


@pytest.mark.parametrize("kind", PORTS)
def test_a_restricted_read_gives_copies_and_reads_nothing_into_the_state(kind, tmp_path):
    port = port_of(kind, tmp_path)
    got = port.records_in({"case": "c1"})
    got["s1"]["scopes"]["case"] = "c2"
    got["s1"]["title"] = "changed"
    got.pop("s2")
    assert port.records == json.loads(json.dumps(SEED))
    copy = port.copy()
    view = copy.scoped({"case": "c1"})
    view["s1"]["title"] = "changed"
    assert copy.records == json.loads(json.dumps(SEED))


def test_a_record_that_uses_no_dimension_is_in_no_restricted_scope():
    copy = TrialCopy("", json.loads(json.dumps(SEED)))
    assert "l1" not in copy.scoped({"case": "c1"}) and "l1" in copy.scoped({})


@pytest.mark.parametrize(
    "bad",
    [
        {"scopes": "c1"},
        {"scopes": ["case", "c1"]},
        {"scopes": {"case": None}},
        {"scopes": {"case": []}},
        {"scopes": {1: "c1"}},
        {"scopes": {"case": 1}},
        {"scopes": {"case": True}},
        {},
    ],
)
def test_a_record_with_malformed_scope_values_is_in_no_scope_and_never_breaks_a_read(bad):
    copy = TrialCopy("", {"x": {"type": "sheet", **bad}, "s1": sheet("c1", "v1")})
    assert set(copy.scoped({"case": "c1"})) == {"s1"}


def test_a_value_matches_by_its_exact_text_only():
    class Same(str):
        def __eq__(self, other):
            return True

        def __ne__(self, other):
            return False

        __hash__ = str.__hash__

    copy = TrialCopy(
        "",
        {
            "a": {"type": "note", "scopes": {"case": Same("c9")}},
            "b": {"type": "note", "scopes": {"case": "c1"}},
        },
    )
    assert set(copy.scoped({"case": "c1"})) == {"b"}


@pytest.mark.parametrize("kind", PORTS)
def test_the_step_reads_a_scope_against_the_declaration(kind, tmp_path):
    step = step_of(port_of(kind, tmp_path))
    assert set(step.records_in({"case": "c1"})) == {"s1", "s2", "n1"}
    assert set(step.records_in({"case": "c1", "view": "v2"})) == {"s2"}
    assert set(step.records_in({})) == set(SEED)
    for scope in (
        {"colour": "red"},  # no such dimension
        {"case": "c9"},  # not a member the dimension lists
        {"case": ""},
        {"case": " "},
        {"case": 1},
        {"case": None},
        {"case": "c1", "colour": "red"},
        {1: "c1"},
        {"view": "a\x00b"},
    ):
        with pytest.raises(ValueError):
            step.records_in(scope)
    assert set(step.records_in({"view": "anything"})) == set()  # `view` lists no members


def test_a_step_with_no_declaration_reads_one_scope_and_refuses_any_dimension(tmp_path):
    for scopes in (None, step_module.ScopeDeclaration.of(DomainDeclaration())):
        step = step_of(port_of("memory", tmp_path), scopes)
        assert set(step.records_in({})) == set(SEED)
        with pytest.raises(ValueError):
            step.records_in({"case": "c1"})


# ---- a pairing declaring no dimension behaves exactly as before -------------------------------------------

PLAIN = {
    "b1": {"type": "ledger", "title": "One"},
    "b2": {"type": "ledger", "title": "Two", "colour": "red"},
}
GOLDEN_VERSION = "6243d3bbeb59a99d484b337edf5494ea9dce62f923622e27a2353e6827926506"
GOLDEN_EMPTY = "1ad7fbb5dd8a2a2f169e25d23c8a19bfc68bf0fd5087aa463172bb0b8466bf2f"


def test_golden_state_bytes_of_records_with_no_scope_are_unchanged():
    legacy = {
        "b1": {"type": "book", "title": "One"},
        "b2": {"type": "book", "title": "Two", "colour": "red"},
    }
    assert state_version("", legacy) == GOLDEN_VERSION
    assert state_version("open", {}) == GOLDEN_EMPTY
    blob = json.dumps(["", legacy], sort_keys=True, default=repr)
    assert hashlib.sha256(blob.encode()).hexdigest() == GOLDEN_VERSION


@pytest.mark.parametrize("scopes", ["none", "empty"])
@pytest.mark.parametrize("kind", PORTS)
def test_no_declaration_adds_no_field_and_checks_nothing(kind, scopes, tmp_path):
    kept = None if scopes == "none" else step_module.ScopeDeclaration.of(DomainDeclaration())
    port = port_of(kind, tmp_path, dict(PLAIN))
    step = step_of(port, kept)
    request = put(b3={"type": "ledger", "title": "Three"})
    trial = step.trial(request)
    assert not isinstance(trial, Refusal), trial
    assert isinstance(step.land(request, trial), Landing)
    assert port.records["b3"] == {
        "type": "ledger",
        "title": "Three",
    }  # no `scopes` came from nowhere
    assert all("scopes" not in r for r in port.records.values())
    assert port.version() == state_version("", port.records)


@pytest.mark.parametrize("kept", [None, "empty"])
def test_a_domain_field_named_scopes_is_ordinary_content_when_no_dimension_is_declared(kept):
    scopes = None if kept is None else step_module.ScopeDeclaration.of(DomainDeclaration())
    port = InMemoryTrialPort("", {})
    step = step_of(port, scopes)
    odd = {"type": "ledger", "scopes": 42}
    assert isinstance(step.land(put(l1=odd)), Landing) and port.records["l1"] == odd


def _store_files(directory: Path) -> dict[str, str]:
    return {p.name: p.read_text(encoding="utf-8") for p in sorted(directory.iterdir())}


def test_the_store_holds_the_same_bytes_with_a_declaration_as_without_for_the_same_landing(
    tmp_path,
):
    out = {}
    for label, scopes in (("a", None), ("b", step_module.ScopeDeclaration.of(DomainDeclaration()))):
        port = RecordsTrialPort(store_at(tmp_path / label), "", {})
        step = step_of(port, scopes)
        assert isinstance(step.land(put(b1={"type": "ledger", "title": "One"})), Landing)
        out[label] = _store_files(tmp_path / label)
    assert out["a"] and out["a"] == out["b"]


def test_the_store_does_not_hold_the_values_of_the_domain_records(tmp_path):
    port = port_of("records", tmp_path, {})
    step = step_of(port)
    # the operation writes the record; the request carries no copy of it (a landing's parameters are kept)
    assert isinstance(step.land(plant(s1=sheet("c1", "v-unique-1"))), Landing)
    assert port.records["s1"]["scopes"]["view"] == "v-unique-1"
    held = "".join(_store_files(tmp_path / "store").values())
    assert (
        "v-unique-1" not in held and "scopes" not in held
    )  # the on-disk records of X_P are unchanged


# ---- refusals -----------------------------------------------------------------------------------------------


def refused_on_both_acts(step, port, request, *, planted=None):
    """The request refused as a trial and as a landing, with the state, X_P and the trajectory untouched."""
    before = (port.version(), len(step.trajectory()), len(step.process_records()))
    seen = []
    for act in ("trial", "land"):
        got = getattr(step, act)(request)
        assert isinstance(got, Refusal), (act, got)
        assert got.kind is RefusalKind.DECLARATION_UNMET and got.cause == "scope-value", got
        seen.append(got)
    assert before == (port.version(), len(step.trajectory()), len(step.process_records()))
    assert seen[0] == seen[1]
    return seen[0]


MISSING_OR_WRONG = {
    "no values at all": (sheet(), lambda r: r.pop("scopes"), "scopes"),
    "a missing dimension": (sheet(), lambda r: r["scopes"].pop("view"), "view"),
    "the other missing dimension": (sheet(), lambda r: r["scopes"].pop("case"), "case"),
    "an empty mapping": (note(), lambda r: r.update(scopes={}), "case"),
    "an undeclared dimension": (note(), lambda r: r["scopes"].update(colour="red"), "colour"),
    "a dimension of another type": (note(), lambda r: r["scopes"].update(view="v1"), "view"),
    "values on a type using none": (ledger(), lambda r: r.update(scopes={"case": "c1"}), "scopes"),
    "an empty mapping on a type using none": (ledger(), lambda r: r.update(scopes={}), "scopes"),
    "a value that is not a member": (note(), lambda r: r["scopes"].update(case="c9"), "case"),
    "a value that is a number": (note(), lambda r: r["scopes"].update(case=1), "case"),
    "a value that is a truth value": (note(), lambda r: r["scopes"].update(case=True), "case"),
    "a value that is none": (note(), lambda r: r["scopes"].update(case=None), "case"),
    "a value that is an empty list": (note(), lambda r: r["scopes"].update(case=[]), "case"),
    "a value that is a mapping": (note(), lambda r: r["scopes"].update(case={"c1": 1}), "case"),
    "a blank value": (sheet(), lambda r: r["scopes"].update(view=" "), "view"),
    "an empty value": (sheet(), lambda r: r["scopes"].update(view=""), "view"),
    "a value with a control character": (
        sheet(),
        lambda r: r["scopes"].update(view="a\x00b"),
        "view",
    ),
    "a value with a lone surrogate": (
        sheet(),
        lambda r: r["scopes"].update(view="a\ud800b"),
        "view",
    ),
    "a scopes value that is a text": (note(), lambda r: r.update(scopes="c1"), "scopes"),
    "a scopes value that is a list": (
        note(),
        lambda r: r.update(scopes=[["case", "c1"]]),
        "scopes",
    ),
    "a scopes value that is none": (note(), lambda r: r.update(scopes=None), "scopes"),
}


@pytest.mark.parametrize("label", sorted(MISSING_OR_WRONG))
@pytest.mark.parametrize("kind", PORTS)
def test_a_written_record_whose_values_are_not_one_per_dimension_is_refused_naming_the_field(
    kind, label, tmp_path
):
    base, spoil, named = MISSING_OR_WRONG[label]
    record = json.loads(json.dumps(base))
    spoil(record)
    port = port_of(kind, tmp_path)
    step = step_of(port)
    refusal = refused_on_both_acts(step, port, put(bad=record))
    text = f"{refusal.found} | {refusal.where} | {refusal.required}"
    assert "bad" in text and "`scopes`" in text and f"`{named}`" in text, text
    assert len(text) < 2000


class Hostile(str):
    """A text whose every method raises: none may be called."""

    def _no(self, *a, **k):
        raise RuntimeError("a method of the value was called")

    __eq__ = __ne__ = __hash__ = __str__ = __repr__ = __len__ = __iter__ = __bool__ = _no
    __format__ = __getitem__ = __contains__ = strip = encode = _no  # type: ignore[assignment]


class HostileKey(str):
    """A text key that hashes but whose comparison raises."""

    def __eq__(self, other):
        raise RuntimeError("a method of the key was called")

    __hash__ = str.__hash__


class HostileDict(dict):
    def _no(self, *a, **k):
        raise RuntimeError("a method of the mapping was called")

    items = keys = values = get = __getitem__ = __iter__ = __len__ = __contains__ = _no  # type: ignore[assignment]


class HostileKind(type):
    def __getattribute__(cls, name):
        raise RuntimeError("an attribute of the kind was read")


Weird = HostileKind("Weird", (), {})


def _planted(case_value, scopes=None):
    return {"type": "note", "scopes": {"case": case_value} if scopes is None else scopes}


HOSTILE = {
    "a text subclass that raises": _planted(Hostile("c1")),
    "bytes": _planted(b"c1"),
    "a NaN": _planted(math.nan),
    "an infinity": _planted(math.inf),
    "a very large integer": _planted(sizes.PAST_INT_DIGITS),
    "a tuple": _planted(("c1",)),
    "a set": _planted({"c1"}),
    "a frozenset": _planted(frozenset({"c1"})),
    "an object of a kind that raises on a read of its attributes": _planted(Weird()),
    "a value whose kind has a very long name": _planted(type("N" * 5000, (), {})()),
    "a very long text": _planted("x" * sizes.FAR_OVER_TEXT),
    "a very long member name text": _planted("c" * 5000),
    "a scopes mapping that raises": _planted(None, HostileDict(case="c1")),
    "a scopes key that raises": _planted(None, {HostileKey("case"): "c1"}),
    "a scopes key that is not a text": _planted(None, {1: "c1", "case": "c1"}),
    "a scopes key that is a very long text": _planted(None, {"k" * SORT_CAP: "c1", "case": "c1"}),
    "a scopes key that is a control character text": _planted(None, {"a\x00": "c1", "case": "c1"}),
    "a deeply nested value": _planted([[[[[[["c1"]]]]]]]),
}


@pytest.mark.parametrize("label", sorted(HOSTILE))
@pytest.mark.parametrize("kind", PORTS)
def test_a_hostile_value_is_a_refusal_naming_the_field_and_never_a_raise(kind, label, tmp_path):
    port = port_of(kind, tmp_path)
    step = step_of(port)
    refusal = refused_on_both_acts(step, port, plant(bad=HOSTILE[label]))
    text = f"{refusal.found} | {refusal.where} | {refusal.required}"
    assert "`scopes`" in text and "bad" in text, text
    assert len(json.dumps(refusal.found)) + len(json.dumps(refusal.where)) < 4096
    assert len(json.dumps(refusal.required)) < 4096


@pytest.mark.parametrize("record", [[], "text", 3, ("a",), {"type": "note"}.items()])
def test_a_record_that_is_not_a_dict_is_refused_not_read(record):
    port = InMemoryTrialPort("", {})
    step = step_of(port)
    refusal = refused_on_both_acts(step, port, plant(bad=record))
    assert "bad" in refusal.found + refusal.where


def test_a_record_of_a_plain_dict_subclass_is_read_through_the_dicts_own_operations():
    class Sub(dict):
        pass

    port = InMemoryTrialPort("", {})
    step = step_of(port)
    PLANTED["h"] = Sub(type="note", scopes={"case": "c1"})
    got = step.land(Request("plant", "Kim", "keeper", {}, {}))
    assert isinstance(got, Landing), got
    PLANTED["h"] = Sub(type="note", scopes={"case": "c9"})
    assert isinstance(step.land(Request("plant", "Kim", "keeper", {}, {})), Refusal)


def test_a_record_with_no_type_uses_no_dimension():
    port = InMemoryTrialPort("", {})
    step = step_of(port)
    refusal = refused_on_both_acts(step, port, plant(bad={"scopes": {"case": "c1"}}))
    assert "`scopes`" in refusal.found + refusal.where


def test_every_problem_of_a_record_is_named_in_a_fixed_order():
    port = InMemoryTrialPort("", {})
    step = step_of(port)
    first = {"type": "sheet", "scopes": {"zeta": "1", "alpha": "2", "view": 3}}
    second = {"type": "sheet", "scopes": {"view": 3, "alpha": "2", "zeta": "1"}}
    a = refused_on_both_acts(step, port, plant(bad=first))
    b = refused_on_both_acts(step, port, plant(bad=second))
    assert a == b
    text = a.found
    for name in ("alpha", "zeta", "case", "view"):
        assert f"`{name}`" in text
    assert text == b.found and text.index("alpha") < text.index("zeta")


def test_the_first_record_by_name_is_the_one_refused_whatever_the_order_written():
    port = InMemoryTrialPort("", {})
    step = step_of(port)
    names = [f"bad{n:02d}" for n in range(40)]
    PLANTED.update({name: {"type": "sheet"} for name in reversed(names)})
    got = step.trial(Request("plant", "Kim", "keeper", {}, {}))
    assert isinstance(got, Refusal) and got.detail == "bad00" and "`bad00`" in got.found
    records = {name: {"type": "sheet"} for name in reversed(names)}
    direct = declaration().refuse(frozenset(names), records)  # a set has no order of its own
    assert direct is not None and direct.detail == "bad00"


@pytest.mark.parametrize("kind", PORTS)
def test_a_refusal_is_deterministic(kind, tmp_path):
    record = sheet()
    record["scopes"].pop("view")
    results = []
    for _ in range(3):
        port = port_of(kind, tmp_path / str(len(results)))
        step = step_of(port)
        results.append(step.trial(put(bad=record)))
    assert results[0] == results[1] == results[2] and isinstance(results[0], Refusal)


# ---- which records are judged -----------------------------------------------------------------------------


@pytest.mark.parametrize("kind", PORTS)
def test_only_the_records_an_action_changes_are_read(kind, tmp_path):
    old = {
        "s1": {"type": "sheet", "title": "old"},
        "l1": ledger(),
    }  # a state made before dimensions
    port = port_of(kind, tmp_path, old)
    step = step_of(port)
    assert isinstance(
        step.land(put(l1={"type": "ledger", "total": "4"})), Landing
    )  # s1 is not touched
    assert isinstance(step.land(Request("drop", "Kim", "keeper", {}, {"record": "s1"})), Landing)
    port = port_of(kind, tmp_path / "again", old)
    step = step_of(port)
    refusal = step.land(put(s1={"type": "sheet", "title": "new"}))  # altering it is a write
    assert isinstance(refusal, Refusal) and refusal.cause == "scope-value"
    assert port.records["s1"] == old["s1"]


def test_moving_a_record_to_another_scope_is_a_write_like_any_other(tmp_path):
    port = port_of("memory", tmp_path)
    step = step_of(port)
    assert isinstance(step.land(put(s1=sheet("c2", "v1"))), Landing)
    assert set(port.records_in({"case": "c2"})) == {"s1", "s3", "n2"}
    assert set(port.records_in({"case": "c1"})) == {"s2", "n1"}


def test_the_refusal_of_a_type_the_action_does_not_list_comes_first():
    port = InMemoryTrialPort("", {})
    step = step_of(port)
    got = step.trial(Request("stray", "Kim", "keeper", {}, {"record": "x"}))
    assert isinstance(got, Refusal) and got.cause == "write-undeclared"
    both = step.trial(
        Request("mixed", "Kim", "keeper", {}, {})
    )  # both faults: the listing is judged first
    assert isinstance(both, Refusal) and both.cause == "write-undeclared"
    only = step.trial(
        plant(bad={"type": "sheet"})
    )  # `plant` lists the type: the scope refusal stands
    assert isinstance(only, Refusal) and only.cause == "scope-value"


def test_the_other_checks_are_unchanged_by_a_declaration(tmp_path):
    port = port_of("memory", tmp_path)
    step = step_of(port)
    unknown = step.trial(Request("nothing", "Kim", "keeper", {}, {}))
    plain = Step(ONTOLOGY, InMemoryTrialPort("", {}), operations=OPS, clock=clock).trial(
        Request("nothing", "Kim", "keeper", {}, {})
    )
    assert unknown == plain


# ---- the concrete tool -------------------------------------------------------------------------------------


def test_the_concrete_tool_hands_out_the_declaration_and_a_step_that_uses_it(tmp_path):
    tool = ConcreteTool(Pairing(ONTOLOGY, DOMAIN, TierDeclaration()))
    decl = tool.scope_declaration()
    assert decl == declaration()
    port = port_of("memory", tmp_path, {})
    step = tool.step(port, OPS, clock=clock, scopes=decl)
    bad = replace_scope(sheet(), view=None)
    refusal = step.trial(put(bad=bad))
    assert isinstance(refusal, Refusal) and refusal.cause == "scope-value"
    # a tool that is not given the declaration builds the step it always built (no value is asked of a record)
    plain = tool.step(port_of("memory", tmp_path / "x", {}), OPS, clock=clock)
    assert not isinstance(plain.trial(put(bad=bad)), Refusal)
    assert tool.scope_declaration() is not None
    bare = ConcreteTool(
        Pairing(ONTOLOGY, replace(DOMAIN, dimensions={}, types=()), TierDeclaration())
    )
    assert dict(bare.scope_declaration().dimensions) == {}


def replace_scope(record, **values):
    out = json.loads(json.dumps(record))
    for k, v in values.items():
        out["scopes"][k] = v
    return out
