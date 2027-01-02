"""The base's ledger entry and chain (WP43-L1): C-B3.2, C-B3.4, C-B3.5, C-B3.9 and C-B3.14, and base defect 27.

Version 1's byte form is S5's rules 1 to 7 as ``spec/`` merged them, so each entry here is compared with the one
``spec/functional/base.py::entry`` builds from the same covered values (R-7). Version 2 is added under the closure's
names (``notes/mission-3/closure/fishery/sequenced.py``, ``V2``) and moves no version 1 hash. The pipeline of
C-B3.14 is a stub standing in for the custodian's (test support, named in ``work-packages/WP43-L1-trace.md``).
"""

from __future__ import annotations

import copy
import hashlib
import json
import pickle
import sys
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from typing import ClassVar

import pytest
from functional import base as ex
from logical.clock import Stamper, TimedEnvelope, clock_sensor

from byoo import ledger as lg

PAYLOADS = [
    {"a": 1},
    {"none": None, "yes": True, "one": 1, "float": 1.0, "zero": 0.0, "minus zero": -0.0},
    {"text": "caf\u00e9 \u2603", "bytes": b"\x00\xff", "tiny": 1e-06, "huge": 2.9e20},
    {"seq": (1, [2, 3]), "set": {3, 1, 2}, "frozen": frozenset("ba"), "map": {2: "2", "1": 1}},
    {"dc": ex.Who("p", ("c",)), "nested": {"k": [{"deeper": (0.5, None)}]}, 7: "an integer key"},
]
COVERED = [  # kind, case, n, actor, roles
    ("note", "c1", 3, None, None),
    ("move", None, 0, ex.Who("ana", ("c",)), frozenset({"a", "b"})),
    ("decision", "c\u00e9", 2**70, ex.Who("bo"), frozenset()),
]


def pair(covered, payload, provenance="observed", predecessor=None):
    """The base's entry and ``spec/``'s, built from the same covered values and payload."""
    kind, case, n, actor, roles = covered
    at = {"versions": {"game": "1"}, "provenance": provenance, "predecessor": predecessor}
    mine = lg.entry(kind=kind, case=case, n=n, actor=actor, roles=roles, payload=payload, **at)
    return mine, ex.entry(ex.Event(kind, case, n, actor, roles, payload), **at)


def make(n=1, case="c1", payload=None, **kw):
    kw = {"kind": "note", "provenance": "observed", **kw}
    return lg.entry(case=case, n=n, payload=payload or {"a": 1}, **kw)


def linked(specs):
    """Entries linked in one chain, each from the one before."""
    out: list[lg.Entry] = []
    for n, case in specs:
        out.append(make(n, case, predecessor=out[-1].bundle.hash if out else None))
    return out


def remake(z, **payload):
    """An entry made again from altered content, with the same link."""
    b = z.bundle
    return make(b.n, b.case, {**z.payload, **payload}, predecessor=b.predecessor)


# R-7: version 1 is spec/'s, byte for byte.


@pytest.mark.parametrize("payload", PAYLOADS)
@pytest.mark.parametrize("covered", COVERED)
@pytest.mark.parametrize("provenance", lg.PROVENANCES)
def test_a_version_1_entry_has_the_hash_and_id_spec_gives(covered, payload, provenance):
    mine, theirs = pair(covered, payload, provenance, predecessor="ab" * 32)
    assert (mine.bundle.hash, mine.bundle.id) == (theirs.env.hash, theirs.env.id)
    assert lg.intact(mine) and mine.bundle.schema == 1


def test_a_covered_extension_is_hashed_as_spec_hashes_the_custodians_time():
    @dataclass(frozen=True)
    class Timed(lg.Bundle):
        time: str = ""
        covered_extra: ClassVar[tuple[str, ...]] = ("time",)

    at = datetime(2026, 12, 30, 9, tzinfo=UTC)
    event = ex.Event("note", "c1", 1, None, None, {"a": 1})
    theirs = Stamper(clock_sensor(lambda: at)).entry(event)
    assert isinstance(theirs.env, TimedEnvelope)
    mine = make(bundle=Timed, time=at.isoformat())
    assert (mine.bundle.hash, mine.bundle.id) == (theirs.env.hash, theirs.env.id)


V1_HASH = "c9372540392177e4213ec9a64ece7b5beaf83d507fe679cb549cfd5461adad89"
"""``tests/functional/test_functional_base.py``'s pin, from before the schema version existed."""


def test_the_pinned_version_1_hash_holds_with_version_2_added():
    z = lg.entry(kind="k", case="c", n=3, provenance="observed", payload={"a": 1})
    assert 2 in lg.COVERED and (z.bundle.hash, z.bundle.id) == (V1_HASH, "z-" + V1_HASH[:16])


def test_the_text_is_a_written_rule_a_reader_with_json_and_hashlib_alone_recomputes():
    z = make(payload=PAYLOADS[2])
    text = lg.text(z)
    assert text.isascii() and text == json.dumps(json.loads(text), separators=(",", ":"))
    h = hashlib.sha256(text.encode()).hexdigest()
    assert (h, f"z-{h[:16]}") == (z.bundle.hash, z.bundle.id)
    names = [name for _, (name, _) in json.loads(text)[1][0][1]]
    assert names == list(lg.COVERED[1])


# C-B3.2: the provenance kind.


def test_each_provenance_kind_reads_back_as_itself_and_the_four_hash_apart():
    built = {p: make(provenance=p) for p in ("actuated", "observed", "reported", "deviation")}
    assert {p: z.bundle.provenance for p, z in built.items()} == {p: p for p in built}
    assert len({z.bundle.hash for z in built.values()}) == 4


@pytest.mark.parametrize("fifth", ["measured", "", None, "Observed"])
def test_a_fifth_provenance_value_is_refused(fifth):
    with pytest.raises(ValueError, match="provenance"):
        make(provenance=fifth)


# C-B3.4: the content hash over the versioned byte form.

V2_AT = {"sequence": 4, "batch": 1, "place": 0, "arrived": 10, "source": 9}


def v2(**kw):
    return make(schema=2, **{**V2_AT, **kw})


CHANGES = [
    ("case", "c2"),
    ("n", 2),
    ("actor", ex.Who("ana")),
    ("roles", frozenset({"r"})),
    ("versions", {"game": "2"}),
    ("kind", "other"),
    ("provenance", "actuated"),
    ("predecessor", "0" * 64),
]


@pytest.mark.parametrize("name, value", CHANGES + [(f, 99) for f in V2_AT])
def test_a_changed_covered_field_changes_the_hash_and_an_equal_build_does_not(name, value):
    first, again = v2(), v2()
    assert first.bundle.hash == again.bundle.hash
    assert v2(**{name: value}).bundle.hash != first.bundle.hash
    if name not in V2_AT:
        assert make(**{name: value}).bundle.hash != make().bundle.hash


def test_a_changed_payload_changes_the_hash_and_1_and_1_0_true_and_1_and_signed_zeros_differ():
    assert make(payload={"a": 2}).bundle.hash != make(payload={"a": 1}).bundle.hash
    for x, y in ((1, 1.0), (True, 1), (0.0, -0.0)):
        assert make(payload={"v": x}).bundle.hash != make(payload={"v": y}).bundle.hash
    p = {"a": 1}
    z = make(payload=p)
    p["a"] = 2  # the entry holds a copy of its payload
    assert lg.intact(z)


def test_a_field_neither_named_nor_declared_leaves_the_hash_unmoved():
    @dataclass(frozen=True)
    class Wider(lg.Bundle):
        note: str = ""

    a, b = (make(bundle=Wider, note=x) for x in ("x", "y"))
    assert a.bundle.note != b.bundle.note and a.bundle.hash == b.bundle.hash


def test_raising_the_schema_version_moves_the_form_with_it():
    z1, z2 = make(), v2()
    assert lg.COVERED[1] == ex.COVERED[1]
    assert lg.COVERED[2] == (*lg.COVERED[1], *V2_AT, "schema")  # the closure's V2, in its order
    assert z2.bundle.hash != z1.bundle.hash and lg.intact(z2)
    assert not lg.intact(replace(z2, bundle=replace(z2.bundle, schema=1)))
    assert not lg.intact(replace(z1, bundle=replace(z1.bundle, schema=99)))
    for wrong, said in (({"schema": 99}, "schema"), ({"sequence": 1}, "version 1")):
        with pytest.raises(ValueError, match=said):
            make(**wrong)


@pytest.mark.parametrize(
    "payload",
    [{"x": object()}, {"x": float("nan")}, {"x": float("inf")}, {"deep": [[[[]]]]}],
    ids=["no canonical form", "nan", "infinity", "past the bound"],
)
def test_a_value_with_no_text_is_refused_when_the_entry_is_built(payload, monkeypatch):
    monkeypatch.setattr(lg, "BOUND", 3)
    with pytest.raises((TypeError, ValueError)):
        make(payload=payload)


def test_the_bound_is_spec_s_64_as_its_loggable_reads_it_and_a_value_that_holds_itself_is_refused():
    deep: list = []
    for _ in range(62):
        deep = [deep]
    mine, theirs = pair(COVERED[0], {"d": deep})
    assert lg.BOUND == 64 and ex.loggable({"d": deep}) and mine.bundle.hash == theirs.env.hash
    assert not ex.loggable({"d": [deep]})
    with pytest.raises(ValueError, match="deep"):
        make(payload={"d": [deep]})
    loop: list = []
    loop.append(loop)
    with pytest.raises(ValueError, match="deep"):
        make(payload={"d": loop})


def test_a_value_of_more_parts_than_the_bound_is_refused_one_shared_list_counted_at_each_place():
    x: list = []
    for _ in range(18):  # 2**19 places, each walked: refused at the bound, not after seconds
        x = [x, x]
    with pytest.raises(ValueError, match="parts"):
        make(payload={"x": x})


def test_an_integer_of_more_than_2126_bits_is_refused_whatever_the_interpreters_digit_limit():
    limit = sys.get_int_max_str_digits()
    try:
        sys.set_int_max_str_digits(640)  # the lowest setting the interpreter allows
        assert lg.intact(make(payload={"v": 2**lg.INT_BITS - 1}))  # 640 digits
    finally:
        sys.set_int_max_str_digits(limit)
    for past in (2**lg.INT_BITS, 10**4300):
        with pytest.raises(ValueError, match="bits"):
            make(payload={"v": past})


# C-B3.5: the id from content.


def test_the_same_event_built_twice_has_one_id_and_a_changed_field_another():
    assert make().bundle.id == make().bundle.id == "z-" + make().bundle.hash[:16]
    assert make(n=2).bundle.id != make().bundle.id
    assert make(payload={"a": 9}).bundle.id != make().bundle.id


# C-B3.9: the check over one chain, a case's and the chain of no case.

CHAINS = [[(1, "c1"), (2, "c1"), (3, "c1")], [(1, None), (2, "c9"), (3, None)]]


@pytest.mark.parametrize("specs", CHAINS, ids=["a case's chain", "the chain of no case"])
def test_a_whole_chain_holds_and_the_check_runs_with_no_anchor(specs):
    assert lg.check_chain(linked(specs)) == lg.Chain(True, None, None)
    assert lg.check_chain([]) == lg.Chain(True, None, None)


@pytest.mark.parametrize("specs", CHAINS, ids=["a case's chain", "the chain of no case"])
@pytest.mark.parametrize(
    "alter, position",
    [
        (lambda z: [z[0], replace(z[1], payload={"a": 9}), z[2]], 1),  # altered
        (lambda z: [z[0], z[2]], 1),  # dropped before the last
        (lambda z: z[1:], 0),  # the first dropped
        (lambda z: [*z, z[1]], 3),  # repeated
        (lambda z: [z[0], z[2], z[1]], 1),  # reordered
        (lambda z: [remake(z[0], a=7), z[1], z[2]], 1),  # remade, not the last
        (lambda z: [z[0], remake(z[1], a=7), z[2]], 2),
    ],
    ids=["altered", "dropped", "first dropped", "repeated", "reordered", "remade 0", "remade 1"],
)
def test_each_break_is_shown_naming_the_first_position(specs, alter, position):
    z = linked(specs)
    assert lg.check_chain(alter(z)) == lg.Chain(False, position, None)
    assert lg.check_chain(alter(z), z[-1].bundle.hash).position == position


@pytest.mark.parametrize("specs", CHAINS, ids=["a case's chain", "the chain of no case"])
def test_a_remade_or_dropped_last_entry_is_shown_only_with_the_anchor(specs):
    z = linked(specs)
    anchor = z[-1].bundle.hash
    for broken, position in (([*z[:2], remake(z[2], a=7)], 2), (z[:2], 1)):
        assert lg.check_chain(broken) == lg.Chain(True, None, None)
        assert lg.check_chain(broken, anchor) == lg.Chain(False, position, False)
    assert lg.check_chain(z, anchor) == lg.Chain(True, None, True)
    assert lg.check_chain([], anchor) == lg.Chain(False, 0, False)


def test_a_failure_names_the_position_and_never_the_content():
    z = linked([(1, "c1"), (2, "c1")])
    r = lg.check_chain([z[0], replace(z[1], payload={"secret": "s3cret"})])
    assert (r.ok, r.position) == (False, 1) and "s3cret" not in repr(r)
    assert set(vars(r)) == {"ok", "position", "anchored"}
    no_text = replace(z[1], payload={"x": object()})  # fails at its position, not with a crash
    assert lg.check_chain([z[0], no_text]) == lg.Chain(False, 1, None)
    wrong_id = replace(z[1], bundle=replace(z[1].bundle, id="z-" + "0" * 16))
    assert lg.check_chain([z[0], wrong_id]) == lg.Chain(False, 1, None)


# C-B3.14: the schema version is the bundle's, independent of any store.


def test_entries_at_two_versions_are_read_from_what_a_pipeline_stub_received_each_by_its_own_list():
    z = [make(1), v2(n=2, predecessor=make(1).bundle.hash)]
    listed, by_id = [], {}  # two stubs of the custodian's pipeline (test support)
    for pipe, held in (
        (listed.append, listed),
        (lambda x: by_id.setdefault(x.bundle.id, x), by_id),
    ):
        for x in z:
            pipe(x)
        received = list(held.values() if isinstance(held, dict) else held)
        assert [x.bundle.schema for x in received] == [1, 2] and all(map(lg.intact, received))
        assert lg.check_chain(received) == lg.Chain(True, None, None)


def test_a_version_1_entry_keeps_its_hash_and_passes_the_check_with_version_2_added():
    z = linked([(1, "c1"), (2, "c1")])
    first = ex.entry(ex.Event("note", "c1", 1, None, None, {"a": 1}), provenance="observed")
    assert 2 in lg.COVERED
    assert z[0].bundle.hash == first.env.hash and lg.check_chain(z).ok


# The heads value (D-1): one head per chain, moved one entry at a time.


def test_each_head_is_its_chains_last_and_moves_one_entry_at_a_time():
    heads, last = lg.Heads(), {}
    for n, chain in ((1, "c1"), (2, None), (3, "c1"), (4, None), (5, "c1")):
        z = make(n, chain, predecessor=heads.of(chain))
        heads, last[chain] = heads.moved(chain, z), z.bundle.hash
    assert dict(heads.last) == last
    assert heads.of("c2") is None
    with pytest.raises(ValueError, match="head"):
        heads.moved("c1", make(6, "c1"))  # does not link from the head
    assert lg.Heads() == lg.Heads({}) and heads == lg.Heads(dict(heads.last))
    assert (
        pickle.loads(pickle.dumps(heads)) == heads == copy.deepcopy(heads)
    )  # a plain value to store
