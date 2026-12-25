"""WP6b-1 unit A8: the reviewer's probes on scope values, committed as tests (the standing rule: probes as tests).

Their source: the scratchpad directory `rv-a8/probes` (`common.py`, `test_mapping_block.py`, `test_killers.py`,
`p4_refusals.py`), made self-contained here, with this unit's own tests of the same faults added:

- a read restricted to a scope takes any mapping (`dict`, `OrderedDict`, `defaultdict`, `MappingProxyType`, none),
  and the three reads (`Step.records_in`, `port.records_in`, `TrialCopy.scoped`) agree;
- a scope value is one printable line of at most 1000 characters, and what a refusal shows of a name is one line;
- a record type that is a text subclass is no type; a record that cannot be read is in no scope.
"""

from __future__ import annotations

import collections
import collections.abc
import enum
import json
import types
from datetime import UTC, datetime
from pathlib import Path

import pytest
from support import sizes
from support.hostile import combined

from byoo import shown as formatter
from byoo.assembly.domain import DomainDeclaration, TypeDecl
from byoo.process import (
    Action,
    AdmissibilityEntry,
    Effect,
    ProcessOntology,
    Refusal,
    Role,
    RoleKind,
    StatusScheme,
)
from byoo.records import Declaration, RecordStore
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
from byoo.step.scopes import in_scope

AT = datetime(2026, 12, 22, 12, tzinfo=UTC)
ONT = ProcessOntology(
    roles=(Role("op", RoleKind.PERSON),),
    actions=(
        Action("put", Effect.RECORD, writes=("doc", "tag", "plain", "loner"), supports_trial=True),
        Action(
            "plant", Effect.RECORD, writes=("doc", "tag", "plain", "loner"), supports_trial=True
        ),
    ),
    admissibility=tuple(AdmissibilityEntry(a) for a in ("put", "plant")),
    always_admissible=frozenset(),
)
DOM = DomainDeclaration(
    types=(
        TypeDecl("doc", identity="name", scopes=("region", "phase")),
        TypeDecl("tag", identity="name", scopes=("region",)),
        TypeDecl("plain", identity="name"),
        TypeDecl("loner", identity="name", scopes=("phase",)),
    ),
    dimensions={"region": ("r1", "r2", "r3"), "phase": (), "epoch": ("e1",)},
)
PLANT: dict = {}  # the records `plant` hands its operation; each test has its own (`_own_plant`)


@pytest.fixture(autouse=True)
def _own_plant(monkeypatch):
    """A test's planted records are its own, and are let go after it (they may be hostile or a million long)."""
    monkeypatch.setitem(globals(), "PLANT", {})


def _put(copy_, params):
    for n, r in params["records"].items():
        copy_.records[n] = json.loads(json.dumps(r))


def _plant(copy_, params):
    for n, r in PLANT.items():
        copy_.records[n] = r


OPS = {"put": _put, "plant": _plant}


def clock():
    return AT


def decl():
    return ScopeDeclaration.of(DOM)


def doc(region="r1", phase="p1"):
    return {"type": "doc", "scopes": {"region": region, "phase": phase}}


def tag(region="r1"):
    return {"type": "tag", "scopes": {"region": region}}


def plain():
    return {"type": "plain", "x": "1"}


def loner(phase="p1"):
    return {"type": "loner", "scopes": {"phase": phase}}


def mkport(label, d, records=None, stage=""):
    records = json.loads(json.dumps(records or {}))
    if label == "memory":
        return InMemoryTrialPort(stage, records)
    return RecordsTrialPort(
        RecordStore(Path(d) / "store", Declaration(kinds=STEP_KINDS)), stage, records
    )


def mkstep(port, scopes="decl"):
    return Step(
        ONT, port, operations=OPS, clock=clock, scopes=decl() if scopes == "decl" else scopes
    )


def put(**r):
    return Request("put", "Kim", "op", {}, {"records": r})


def plant(**r):
    PLANT.clear()
    PLANT.update(r)
    return Request("plant", "Kim", "op", {}, {})


@pytest.mark.parametrize("label", ("memory", "records"))
def test_exact_match_not_substring_and_not_prefix(label, tmp_path):
    port = mkport(label, tmp_path, {"a": loner("p1"), "b": loner("p10"), "c": loner("xp1x")})
    st = mkstep(port)
    assert set(st.records_in({"phase": "p1"})) == {"a"}
    assert set(port.records_in({"phase": "p1"})) == {"a"}
    assert set(port.copy().scoped({"phase": "p1"})) == {"a"}


@pytest.mark.parametrize("label", ("memory", "records"))
@pytest.mark.parametrize("value", ["r1x", "r", "r1r2", "xr1"])
def test_member_must_equal_not_start_with(label, value, tmp_path):
    st = mkstep(mkport(label, tmp_path))
    r = st.trial(plant(x=tag(value)))
    assert isinstance(r, Refusal) and r.cause == "scope-value"


@pytest.mark.parametrize("label", ("memory", "records"))
def test_where_and_required_name_the_field(label, tmp_path):
    r = mkstep(mkport(label, tmp_path)).trial(plant(x={"type": "doc"}))
    assert "`scopes`" in r.where and "`x`" in r.where
    assert "scopes" in r.required and "dimension" in r.required


@pytest.mark.parametrize("label", ("memory", "records"))
def test_land_lists_before_scope_values(label, tmp_path):
    port = mkport(label, tmp_path)
    st = mkstep(port)
    # a record of a type the action does not list, also without its values: the listing is named
    ont = ProcessOntology(
        roles=ONT.roles,
        actions=(Action("plant", Effect.RECORD, writes=("tag",), supports_trial=True),),
        admissibility=(AdmissibilityEntry("plant"),),
        always_admissible=frozenset(),
    )
    st = Step(ont, port, operations=OPS, clock=clock, scopes=decl())
    for how in (st.trial, st.land):
        r = how(plant(x={"type": "doc"}))
        assert isinstance(r, Refusal) and r.cause != "scope-value", r


@pytest.mark.parametrize("label", ("memory", "records"))
def test_reads_in_insertion_order_and_step_read_is_a_copy(label, tmp_path):
    port = mkport(label, tmp_path, {"z": tag("r1"), "a": tag("r1"), "m": tag("r1")})
    st = mkstep(port)
    assert (
        list(st.records_in({"region": "r1"}))
        == ["z", "a", "m"]
        == list(port.records_in({"region": "r1"}))
    )
    got = st.records_in({"region": "r1"})
    got["z"]["scopes"]["region"] = "r3"
    got["z"]["extra"] = 1
    got.pop("a")
    assert port.records["z"] == tag("r1") and "a" in port.records


def test_step_read_accepts_any_mapping(tmp_path):
    st = mkstep(mkport("memory", tmp_path, {"a": tag("r1")}))
    for m in (types.MappingProxyType({"region": "r1"}), collections.OrderedDict(region="r1")):
        assert _outcome(st.records_in, m) == {"a"}
    assert _outcome(st.records_in, collections.OrderedDict()) == {"a"}


# ---- this unit's own tests of the same faults --------------------------------------------------------------

PORTS = ("memory", "records")
KINDS = {
    "dict": lambda d: dict(d),
    "ordered": collections.OrderedDict,
    "default": lambda d: collections.defaultdict(str, d),
    "proxy": types.MappingProxyType,
}


def _outcome(read, scope):
    """The names a read gives, or the name of the error it raised (so that a wrong error fails on an assertion)."""
    try:
        return set(read(scope))
    except Exception as err:  # noqa: BLE001
        return type(err).__name__


def _reads(label, tmp_path, scope):
    port = mkport(label, tmp_path, {"a": tag("r1"), "b": tag("r2"), "c": loner("p1")})
    reads = (
        mkstep(port).records_in,
        port.records_in,
        port.copy().scoped,
        TrialCopy("", dict(port.records)).scoped,
    )
    return tuple(_outcome(read, scope) for read in reads)


@pytest.mark.parametrize("label", PORTS)
@pytest.mark.parametrize("kind", sorted(KINDS))
def test_the_three_reads_take_any_mapping_and_agree(label, kind, tmp_path):
    make = KINDS[kind]
    assert _reads(label, tmp_path, make({"region": "r1"})) == ({"a"},) * 4
    assert _reads(label, tmp_path, make({})) == ({"a", "b", "c"},) * 4
    assert _reads(label, tmp_path, make({"region": "r3"})) == (set(),) * 4


@pytest.mark.parametrize("label", PORTS)
def test_none_is_no_restriction_for_the_three_reads(label, tmp_path):
    assert _reads(label, tmp_path, None) == ({"a", "b", "c"},) * 4


class OtherMapping(collections.abc.Mapping):
    def __getitem__(self, key):
        raise RuntimeError("a method of the mapping was called")

    def __iter__(self):
        raise RuntimeError("a method of the mapping was called")

    def __len__(self):
        raise RuntimeError("a method of the mapping was called")


class SubDict(dict):
    def items(self):
        raise RuntimeError("a method of the mapping was called")

    __iter__ = __len__ = __getitem__ = items


@pytest.mark.parametrize("label", PORTS)
@pytest.mark.parametrize("scope", [OtherMapping(), SubDict(region="r1"), "region", ["region"], 5])
def test_a_scope_of_another_kind_is_refused_alike_by_the_three_never_by_a_raw_error(
    label, scope, tmp_path
):
    assert _reads(label, tmp_path, scope) == ("ValueError",) * 4


class Line(str):
    """A text subclass whose methods raise."""

    def _no(self, *a, **k):
        raise RuntimeError("a method of the value was called")

    __eq__ = __ne__ = __hash__ = __repr__ = __len__ = __iter__ = __bool__ = __getitem__ = _no
    __format__ = __contains__ = strip = isprintable = encode = _no  # type: ignore[assignment]


class Sort(enum.StrEnum):
    DOC = "doc"


def refused(label, tmp_path, records):
    port = mkport(label, tmp_path)
    st = mkstep(port)
    before = port.version()
    out = []
    for how in (st.trial, st.land):
        r = how(plant(**records))
        assert isinstance(r, Refusal) and r.cause == "scope-value", r
        out.append(r)
    assert port.version() == before and out[0] == out[1]
    return out[0]


@pytest.mark.parametrize("label", PORTS)
@pytest.mark.parametrize(
    "value",
    [
        "a\nb",
        "a\rb",
        "a\tb",
        "\n",
        "x" * 1001,
        "x" * sizes.FAR_OVER_TEXT,
        "\u2028",
        "a\x00b",
        "\x1b[0m",
        " ",
        "\x85",
    ],
    ids=lambda v: repr(v)[:20],
)
def test_a_value_that_is_not_one_printable_line_of_at_most_1000_characters_is_refused(
    label, value, tmp_path
):
    r = refused(label, tmp_path, {"x": {"type": "loner", "scopes": {"phase": value}}})
    text = r.found + r.where + r.required
    assert "`scopes`" in text and "`phase`" in text and len(text) < 3000
    assert "\n" not in text and "\x00" not in text


@pytest.mark.parametrize("label", PORTS)
@pytest.mark.parametrize("value", ["p", "a b", "x" * 1000, "é世界"])
def test_a_value_of_one_printable_line_of_at_most_1000_characters_lands(label, value, tmp_path):
    port = mkport(label, tmp_path)
    got = mkstep(port).land(plant(x={"type": "loner", "scopes": {"phase": value}}))
    assert isinstance(got, Landing), got
    assert port.records["x"]["scopes"]["phase"] == value


@pytest.mark.parametrize("label", PORTS)
# the combined hostile name; every hostile name runs once at the formatter itself
@pytest.mark.parametrize("name", [combined()], ids=["combined"])
def test_what_a_refusal_shows_of_a_record_name_is_one_bounded_line(label, name, tmp_path):
    r = refused(label, tmp_path, {name: {"type": "doc"}})
    for text in (r.found, r.where):
        assert text.isprintable() and len(text) < 3000, text[:80]


@pytest.mark.parametrize("label", PORTS)
def test_a_scope_refusal_echoes_the_formatters_own_writing_of_a_record_name(
    label, tmp_path, monkeypatch
):
    """The routing check: where the refusal names the record, the formatter's writing of the name is there (every
    text the formatter writes begins with a mark, a stand-in for the shared tagging spy)."""
    name, mark, escape = combined(), "\u2983", formatter._escape
    monkeypatch.setattr(formatter, "_escape", lambda text: mark + escape(text))
    r = mkstep(mkport(label, tmp_path)).trial(plant(**{name: {"type": "doc"}}))
    assert isinstance(r, Refusal) and mark + escape(name[:20]) in r.found, ascii(r.found[:200])
    head = escape(name[:20])
    for part in (r.found, r.where, r.required):
        # any trace of the name in a part is the formatter's writing of it
        assert part.count(head) == part.count(mark + head) and ascii(name[:20])[1:-1] not in part, (
            ascii(part[:200])
        )


@pytest.mark.parametrize("label", PORTS)
def test_what_a_refusal_shows_of_a_key_or_a_value_is_one_line(label, tmp_path):
    key = "k\nz\x00"
    r = refused(label, tmp_path, {"x": {"type": "tag", "scopes": {"region": "r1", key: "v"}}})
    assert r.found.isprintable() and "k" in r.found
    r = refused(label, tmp_path, {"x": {"type": "tag", "scopes": {"region": "r\n9"}}})
    assert r.found.isprintable() and "`region`" in r.found
    odd = {"type": "d\no" + "c" * 5000, "scopes": {"region": "r1"}}
    r = decl().refuse(
        frozenset({"x"}), {"x": odd}
    )  # a type no action lists is judged here, not by the listing
    assert r is not None and r.found.isprintable() and len(r.found) < 3000


@pytest.mark.parametrize("kind", [Sort.DOC, Line("doc")], ids=["a str enum", "a hostile text"])
def test_a_record_type_that_is_a_text_subclass_is_no_type(kind):
    ours = decl()
    record = {"type": kind, "scopes": {"region": "r1", "phase": "p"}}
    refusal = ours.refuse(
        frozenset({"x"}), {"x": record}
    )  # read by the exact-type rule, no method called
    assert refusal is not None and refusal.cause == "scope-value"
    assert "uses no scope dimension" in refusal.found
    assert (
        ours.refuse(frozenset({"x"}), {"x": {"type": kind}}) is None
    )  # no values asked of it either


def test_a_record_whose_scopes_cannot_be_read_is_in_no_scope_and_nothing_is_raised():
    class Key(str):
        def __eq__(self, other):
            raise RuntimeError("a method of the key was called")

        __hash__ = str.__hash__

    record = {"type": "tag", "scopes": {Key("region"): "r1"}}
    assert in_scope(record, {"region": "r1"}) is False
    assert set(TrialCopy("", {"x": record, "y": tag("r1")}).scoped({"region": "r1"})) == {"y"}


# ---- three bounds the review asked of a read, a proxy and a refusal ---------------------------------------


@pytest.mark.parametrize(
    "bad", ["x" * sizes.FAR_OVER_TEXT, "x\ny" * 5000], ids=["a million characters", "many lines"]
)
def test_an_undeclared_dimension_in_a_read_is_a_value_error_of_bounded_one_line_text(bad):
    with pytest.raises(ValueError) as error:
        decl().restriction({bad: "v"})
    assert len(str(error.value)) <= 4000 and "\n" not in str(error.value)


def test_a_proxy_over_a_mapping_that_cannot_be_iterated_is_a_value_error_not_a_raw_error():
    class Broken(collections.abc.Mapping):
        def __getitem__(self, key):
            raise KeyError(key)

        def __iter__(self):
            raise RuntimeError("cannot be iterated")

        def __len__(self):
            return 1

    with pytest.raises(ValueError):
        decl().restriction(types.MappingProxyType(Broken()))


def test_a_long_record_name_in_a_refusal_shows_its_length():
    name = "a" * 5000
    refusal = decl().refuse([name], {name: {"type": "doc"}})
    assert refusal is not None and "5000 characters" in refusal.found


# ---- a record type that is a text subclass with a hostile hash or equality is no type to the status read ---


class HostileHash(str):
    def __hash__(self):
        raise RuntimeError("the hash of a type was asked")


class HostileEq(str):
    __hash__ = str.__hash__

    def __eq__(self, other):
        raise RuntimeError("the equality of a type was asked")


STATUS_ONT = ProcessOntology(
    roles=(Role("op", RoleKind.PERSON),),
    status_schemes=(StatusScheme(("a",), ("x", "y"), "x", status_field="state"),),
    actions=(Action("put", Effect.RECORD, writes=("a",), supports_trial=True),),
    admissibility=(AdmissibilityEntry("put"),),
    always_admissible=frozenset(),
)


def _what_happened(call):
    try:
        return call()
    except Exception as error:  # noqa: BLE001 (the test reads what happened; it asserts after)
        return f"raised {type(error).__name__}"


@pytest.mark.parametrize("kind", [HostileHash, HostileEq], ids=["hash", "eq"])
@pytest.mark.parametrize("fields", [None, {"a": "state"}], ids=["default map", "renamed map"])
def test_the_status_of_a_record_of_a_hostile_type_is_read_from_the_default_field(kind, fields):
    records = {"r": {"type": kind("a"), "state": "x", "status": "s"}}
    copy_ = TrialCopy("", records) if fields is None else TrialCopy("", records, fields)
    assert _what_happened(lambda: copy_.status_of("r")) == "s"


def test_a_trial_that_touches_a_record_of_a_hostile_hash_type_does_not_raise():
    # (a record of a type with a hostile equality is compared by the step itself when it finds what an action
    # changed; that is not the status read, and is not tested here)
    seeded = {"r": {"type": HostileHash("a"), "state": "x"}, "q": {"type": "a", "state": "y"}}
    step = Step(STATUS_ONT, InMemoryTrialPort("", seeded), {"put": lambda c, p: None}, judge=None)
    got = _what_happened(lambda: step.trial(Request("put", "Kim", "op", {}, {"record": "r"})))
    assert not isinstance(got, str), got
