"""WP6b-1 unit A7, SN-19 (D-4; R-9): an attachment's content lands and reads back equal through the records port.

`docs/records-store.md` (attachment content is typed content): `RecordsTrialPort` keeps the content of an
attachment that lands in X_P as the value the landing was given and gives the same value back, equal and of
the same kind: a mapping (nested, keys of their own kinds), a sequence, an empty string, text holding a control
character. The same holds for an attestation's content (a `SignOff`'s `note`) and a landing's parameters. Every
read here is made by a fresh port over the same directory, so nothing comes from a value held in memory.

What does not change: the bytes of a record whose content is an ordinary text (the golden records below were
written by the port before this unit), and so a store written before reads back as it did; WP5d's store and
its tests are untouched.
"""

from __future__ import annotations

import importlib.util
import json
import math
import sys
from pathlib import Path
from typing import Any

import pytest
from step_kit import SEED, T0, book, make, put

from byoo import records as records_module
from byoo.process import Refusal, RefusalKind
from byoo.records import Declaration, RecordStore, StoreError
from byoo.records.kinds import Refused
from byoo.step import (
    STEP_KINDS,
    InMemoryTrialPort,
    Landing,
    ProcessRecord,
    RecordsTrialPort,
    Request,
    TrajectoryEntry,
)

ROOT = Path(__file__).resolve().parents[2]
AT = T0.isoformat()

CONTROLS = [*range(0x20), 0x7F, 0x85, 0x2028, 0x2029]

CONTENTS: dict[str, Any] = {
    "mapping": {"a": 1, "b": "two"},
    "empty mapping": {},
    "nested": {"m": {"k": [1, {"x": None, "y": [True, 2.5]}]}, "t": (1, "two", (3,)), "s": ""},
    "keys of their own kinds": {1: "one", "1": "text one", (2, "b"): [None], None: {}, 2.5: False},
    "sequence": [1, "a", None, {"k": "v"}],
    "empty sequence": [],
    "tuple": (1, "b", [2]),
    "empty tuple": (),
    "empty string": "",
    "a blank": " ",
    "a line feed alone": "\n",
    "unicode": "Grüße, 世界, \U0001f600",
    "true": True,
    "false": False,
    "zero": 0,
    "integer": -12345678901234567890,
    "float": 1.5,
    "none inside": [None],
    "long text": "x" * 100_000,
    "long text with a control character": "y" * 50_000 + "\x00" + "z" * 50_000,
    "long mapping": {f"k{i:06d}": i for i in range(5_000)},
    "set": {1, 2, 3},
    "empty set": set(),
    "frozenset": frozenset({"a", "b"}),
    "empty frozenset": frozenset(),
    "mixed set": {1, "a", (2, "three"), None, b"x", frozenset({1, "f"}), 2.5},
    "bytes": b"\x00\xffab\n",
    "empty bytes": b"",
    "sets and bytes nested": {
        "s": {1, 2},
        "f": [frozenset({"a"}), (set(),)],
        b"key": {b"v", b""},
        frozenset({1, 2}): "a frozenset key",
    },
}
for code in CONTROLS:
    CONTENTS[f"text with U+{code:04X}"] = f"before{chr(code)}after"
    CONTENTS[f"U+{code:04X} alone"] = chr(code)

# texts that look like a typed content as the port might write it: each must read back as the same text
LOOKALIKES = [
    '{"map":[["a",1]]}',
    '{"tuple":[1,2]}',
    "[1,2,3]",
    '"quoted"',
    "null",
    "true",
    "0",
    "=json:{}",
    "=json:" + json.dumps({"a": 1}),
]


def same(a: Any, b: Any) -> bool:
    """Equal, and of the same kind all the way down (a tuple is not a list, 1 is not True or 1.0)."""
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(
            same(k, next(j for j in b if j == k)) and same(v, b[k]) for k, v in a.items()
        )
    if isinstance(a, list | tuple):
        return len(a) == len(b) and all(same(x, y) for x, y in zip(a, b, strict=True))
    return a == b


def store_at(directory: Path) -> RecordStore:
    return RecordStore(directory, Declaration(kinds=STEP_KINDS))


def fresh(directory: Path) -> RecordsTrialPort:
    """A new port over the directory: everything it gives back is read from the files."""
    return RecordsTrialPort(store_at(directory), stage="")


def stepped(directory: Path):
    port = RecordsTrialPort(store_at(directory), stage="", records=json.loads(json.dumps(SEED)))
    step, _ = make(port=port)
    return step, port


def land_both(directory: Path, content: Any) -> Landing:
    """One landing through the step whose two attachments (an `Attached` note and an attesting stamp,
    a `SignOff`) both carry `content`."""
    step, _ = stepped(directory)
    got = step.land(put({"b3": book("Three")}, attachments={"note": content, "stamp": content}))
    assert isinstance(got, Landing), got
    return got


def contents_of(port) -> dict[str, Any]:
    return {p.name: p.content for p in port.process_records()}


def files_of(directory: Path) -> dict[str, str]:
    return {p.name: p.read_text(encoding="utf-8") for p in sorted(directory.iterdir())}


# ---- the requirement: each content lands through the step and a fresh port reads it back equal ----------


@pytest.mark.parametrize("label", list(CONTENTS))
def test_a_content_lands_through_the_step_and_reads_back_equal(tmp_path, label):
    content = CONTENTS[label]
    land_both(tmp_path / "r", content)
    got = contents_of(fresh(tmp_path / "r"))
    assert set(got) == {"note", "stamp"}
    assert same(got["note"], content), (label, got["note"])
    assert same(got["stamp"], content), (label, got["stamp"])


@pytest.mark.parametrize("label", list(CONTENTS))
def test_the_records_port_gives_back_what_the_in_memory_port_gives_back(tmp_path, label):
    content = CONTENTS[label]
    step, memory = make()
    step.land(put({"b3": book("Three")}, attachments={"note": content, "stamp": content}))
    land_both(tmp_path / "r", content)
    stored = fresh(tmp_path / "r").process_records()
    assert len(stored) == len(memory.process_records()) == 2
    for m, s in zip(memory.process_records(), stored, strict=True):
        assert same(s.content, m.content)
        assert (s.name, s.action, s.actor, s.role, s.at, s.attests, s.over) == (
            m.name,
            m.action,
            m.actor,
            m.role,
            m.at,
            m.attests,
            m.over,
        )


@pytest.mark.parametrize("text", LOOKALIKES)
def test_a_text_that_looks_like_a_typed_content_reads_back_as_that_text(tmp_path, text):
    land_both(tmp_path / "r", text)
    got = contents_of(fresh(tmp_path / "r"))
    assert same(got["note"], text) and same(got["stamp"], text)


def test_a_typed_content_and_the_text_of_its_written_form_are_two_contents(tmp_path):
    """The text the port writes for a mapping, landed as a text, reads back as that text, and the
    mapping reads back as the mapping."""
    mapping = {"a": [1, (2, 3)]}
    land_both(tmp_path / "m", mapping)
    (attached,) = [r for r in store_at(tmp_path / "m").records() if r.kind == "Attached"]
    written = attached["content"]
    land_both(tmp_path / "t", written)
    assert same(contents_of(fresh(tmp_path / "t"))["note"], written)
    assert same(contents_of(fresh(tmp_path / "m"))["note"], mapping)


def test_every_kind_in_one_landing_and_in_landings_one_after_another(tmp_path):
    step, _ = stepped(tmp_path / "r")
    labels = list(CONTENTS)
    for label in labels:
        got = step.land(
            put(
                {"b3": book("Three")},
                attachments={"note": CONTENTS[label], "stamp": CONTENTS[label]},
            )
        )
        assert isinstance(got, Landing), label
    records = fresh(tmp_path / "r").process_records()
    assert len(records) == 2 * len(labels)
    for i, label in enumerate(labels):
        note, stamp = records[2 * i], records[2 * i + 1]
        assert (note.name, stamp.name) == ("note", "stamp")
        assert same(note.content, CONTENTS[label]), label
        assert same(stamp.content, CONTENTS[label]), label
    assert len(fresh(tmp_path / "r").trajectory()) == len(labels)


# ---- what was not supplied stays absent, as before -------------------------------------------------


def test_an_attachment_not_supplied_has_no_record(tmp_path):
    step, _ = stepped(tmp_path / "r")
    assert isinstance(step.land(put({"b3": book("Three")})), Landing)
    assert isinstance(
        step.land(put({"b4": book("Four")}, attachments={"note": None, "stamp": None})), Landing
    )
    port = fresh(tmp_path / "r")
    assert port.process_records() == ()
    assert [e.attachments for e in port.trajectory()] == [(), ()]


def test_an_empty_string_is_a_content_and_not_an_absent_one(tmp_path):
    land_both(tmp_path / "r", "")
    port = fresh(tmp_path / "r")
    assert [(p.name, p.content) for p in port.process_records()] == [("note", ""), ("stamp", "")]
    assert port.trajectory()[0].attachments == ("note", "stamp")


def test_a_none_content_given_to_the_port_directly_is_refused_as_before(tmp_path):
    port = RecordsTrialPort(store_at(tmp_path / "r"), stage="")
    record = ProcessRecord("note", None, "put", "Kim", "keeper", AT)
    entry = TrajectoryEntry("put", "Kim", "keeper", None, AT, ("note",))
    with pytest.raises(Refused):
        port.replace(port.copy(), [record], entry)
    assert not (tmp_path / "r").exists() or list((tmp_path / "r").iterdir()) == []


def test_a_content_no_record_can_hold_is_refused_and_nothing_is_written(tmp_path):
    port = RecordsTrialPort(store_at(tmp_path / "r"), stage="", records={"b1": {"type": "book"}})
    entry = TrajectoryEntry("put", "Kim", "keeper", None, AT, ("note",))
    for content in (object(), bytearray(b"x"), {"k": {object()}}, {object(): 1}):
        record = ProcessRecord("note", content, "put", "Kim", "keeper", AT)
        with pytest.raises(Refused):
            port.replace(port.copy(), [record], entry)
    assert not (tmp_path / "r").exists() or list((tmp_path / "r").iterdir()) == []
    assert port.records == {"b1": {"type": "book"}}


# ---- an attestation's content and a landing's parameters (the same requirement) --------------------


@pytest.mark.parametrize(
    "params",
    ["", " ", "\n", "tab\there", "nul\x00here", "esc\x1bhere", "{}", '{"a": 1}', "x" * 100_000],
)
def test_a_landings_parameters_read_back_equal(tmp_path, params):
    port = RecordsTrialPort(store_at(tmp_path / "r"), stage="")
    entry = TrajectoryEntry("put", "Kim", "keeper", None, AT, (), (), params)
    port.replace(port.copy(), [], entry)
    (got,) = fresh(tmp_path / "r").trajectory()
    assert got == entry and same(got.params, params)


def test_parameters_with_control_characters_land_through_the_step(tmp_path):
    step, _ = stepped(tmp_path / "r")
    books = {"b3": book("Three\nwith a line\x00and a nul", colour="red\x1b")}
    assert isinstance(step.land(put(books)), Landing)
    (entry,) = fresh(tmp_path / "r").trajectory()
    assert entry.parameters == {"books": books}


def test_an_attestation_given_to_the_port_directly_keeps_its_content(tmp_path):
    content = {"signed": ["a", "b"], "with": "a\x00nul"}
    port = RecordsTrialPort(store_at(tmp_path / "r"), stage="")
    record = ProcessRecord(
        "stamp", content, "put", "Kim", "keeper", AT, attests=True, over="put {}"
    )
    entry = TrajectoryEntry("put", "Kim", "keeper", None, AT, ("stamp",))
    port.replace(port.copy(), [record], entry)
    (got,) = fresh(tmp_path / "r").process_records()
    assert got == record and same(got.content, content)


# ---- the waiver route: a justification holding control characters lands on the records port ---------


def _waiver_kit():
    name = "_waiver_kit_for_content"
    if name not in sys.modules:
        path = ROOT / "tests" / "tiers" / "test_waiver_step.py"
        spec = importlib.util.spec_from_file_location(name, path)
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        spec.loader.exec_module(module)
    return sys.modules[name]


@pytest.mark.parametrize(
    "justification",
    ["two lines\nof reasons", "a nul\x00and an escape\x1b", "\x7f\x85\u2028 and \x0c a form feed"],
)
def test_a_waiver_justification_lands_on_the_records_port_and_reads_back(tmp_path, justification):
    kit = _waiver_kit()
    decl = kit.with_rules(kit.SOURCES["lab"])
    seed = {"b1": {"type": "book"}, "b2": {"type": "book"}}
    memory = InMemoryTrialPort(stage="", records=json.loads(json.dumps(seed)))
    stored = RecordsTrialPort(
        store_at(tmp_path / "r"), stage="", records=json.loads(json.dumps(seed))
    )
    for port in (memory, stored):
        step, _, _, _ = kit.world(decl, port=port)
        got = step.land(kit.waive(kit.rule_of("flag"), "b1", justification=justification))
        assert isinstance(got, Landing), got
    again = fresh(tmp_path / "r")
    _, _, route, _ = kit.world(decl)
    from_store = route.ledger(again.trajectory(), again.process_records()).records()
    from_memory = route.ledger(memory.trajectory(), memory.process_records()).records()
    assert from_store == from_memory
    (waiver,) = from_store
    assert same(waiver.justification, justification)


# ---- determinism and the bytes of what was there before ---------------------------------------------


@pytest.mark.parametrize(
    "label",
    [
        "mapping",
        "nested",
        "keys of their own kinds",
        "empty string",
        "text with U+0000",
        "mixed set",
        "sets and bytes nested",
    ],
)
def test_the_same_content_writes_the_same_bytes_twice(tmp_path, label):
    land_both(tmp_path / "one", CONTENTS[label])
    land_both(tmp_path / "two", CONTENTS[label])
    assert files_of(tmp_path / "one") == files_of(tmp_path / "two")


def test_a_mapping_writes_the_same_bytes_whatever_the_order_of_its_keys(tmp_path):
    """Key order is not part of a mapping's equality (dicts compare equal in any order), so the
    written form is the same in any order and reads back equal."""
    first = {"b": 1, "a": {"y": 2, "x": 3}, 1: "one", "1": "text"}
    second = {"1": "text", 1: "one", "a": {"x": 3, "y": 2}, "b": 1}
    assert list(first) != list(second)
    land_both(tmp_path / "one", first)
    land_both(tmp_path / "two", second)
    assert files_of(tmp_path / "one") == files_of(tmp_path / "two")
    assert same(contents_of(fresh(tmp_path / "one"))["note"], first)
    assert contents_of(fresh(tmp_path / "two"))["note"] == second


def test_a_mapping_whose_values_repeat_writes_the_same_bytes_whatever_the_order(tmp_path):
    """The pairs are sorted by key, so keys with one value do not keep the order they were given in."""
    land_both(tmp_path / "one", {"b": 1, "a": 1, "c": [1]})
    land_both(tmp_path / "two", {"c": [1], "a": 1, "b": 1})
    assert files_of(tmp_path / "one") == files_of(tmp_path / "two")


def test_an_ordinary_text_attachment_writes_the_bytes_it_always_did(tmp_path):
    """The golden records were written by the port before typed content: the same landing writes them
    byte for byte."""
    step, _ = stepped(tmp_path / "g")
    step.land(
        put({"b3": book("Three")}, attachments={"note": ORDINARY_NOTE, "stamp": ORDINARY_STAMP})
    )
    assert files_of(tmp_path / "g") == GOLDEN


def test_a_store_written_before_reads_back_as_it_did(tmp_path):
    directory = tmp_path / "old"
    directory.mkdir()
    for name, text in GOLDEN.items():
        (directory / name).write_text(text, encoding="utf-8")
    port = fresh(directory)
    assert [(p.name, p.content, p.attests) for p in port.process_records()] == [
        ("note", ORDINARY_NOTE, False),
        ("stamp", ORDINARY_STAMP, True),
    ]
    (entry,) = port.trajectory()
    assert entry.parameters == {"books": {"b3": book("Three")}}
    assert entry.attachments == ("note", "stamp")


def test_a_typed_content_leaves_the_ordinary_records_of_a_landing_as_they_were(tmp_path):
    """A landing whose note is a mapping writes the stamp (an ordinary text) and the trajectory record
    byte for byte as a landing whose note is an ordinary text does, apart from the note itself."""
    step, _ = stepped(tmp_path / "t")
    step.land(put({"b3": book("Three")}, attachments={"note": {"a": 1}, "stamp": ORDINARY_STAMP}))
    typed = files_of(tmp_path / "t")
    signoff = next(k for k, v in GOLDEN.items() if "b:SignOff" in v)
    participation = next(k for k, v in GOLDEN.items() if "b:Participation" in v)
    assert typed[signoff] == GOLDEN[signoff]
    assert typed[participation] == GOLDEN[participation]
    landed = next(k for k, v in GOLDEN.items() if "b:Landed" in v)
    assert typed[landed] == GOLDEN[landed]


ORDINARY_NOTE = "plain words\twith a tab\nand a line"
ORDINARY_STAMP = "I attest"

GOLDEN = {
    "0913135c14a02f56ecd7f431088a80ef.ttl": (
        "@prefix b: <urn:byoo:> .\n"
        "@prefix r: <urn:byoo:rec/> .\n"
        "@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .\n"
        "\n"
        "r:0913135c14a02f56ecd7f431088a80ef a b:SignOff ;\n"
        '    b:action "put" ;\n'
        '    b:at "2026-12-21T12:00:00+00:00"^^xsd:dateTime ;\n'
        '    b:by "Kim" ;\n'
        '    b:name "stamp" ;\n'
        '    b:note "I attest" ;\n'
        '    b:over "put {\\"books\\": {\\"b3\\": {\\"colour\\": \\"red\\", \\"title\\": \\"Three\\", \\"type\\": \\"book\\"}}}" ;\n'
        '    b:role "keeper" ;\n'
        '    b:seq "00000001.002" .\n'
        "\n"
    ),
    "3f0198f9a703089c68808a4408b1d9d5.ttl": (
        "@prefix b: <urn:byoo:> .\n"
        "@prefix r: <urn:byoo:rec/> .\n"
        "@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .\n"
        "\n"
        "r:3f0198f9a703089c68808a4408b1d9d5 a b:Attached ;\n"
        '    b:action "put" ;\n'
        '    b:at "2026-12-21T12:00:00+00:00"^^xsd:dateTime ;\n'
        '    b:by "Kim" ;\n'
        '    b:content """plain words\twith a tab\n'
        'and a line""" ;\n'
        '    b:name "note" ;\n'
        '    b:role "keeper" ;\n'
        '    b:seq "00000001.001" .\n'
        "\n"
    ),
    "5e652464b82899977e84b091071dda73.ttl": (
        "@prefix b: <urn:byoo:> .\n"
        "@prefix r: <urn:byoo:rec/> .\n"
        "@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .\n"
        "\n"
        "r:5e652464b82899977e84b091071dda73 a b:Landed ;\n"
        '    b:action "put" ;\n'
        '    b:at "2026-12-21T12:00:00+00:00"^^xsd:dateTime ;\n'
        '    b:attachments "[\\"note\\", \\"stamp\\"]" ;\n'
        '    b:by "Kim" ;\n'
        '    b:params "{\\"books\\": {\\"b3\\": {\\"colour\\": \\"red\\", \\"title\\": \\"Three\\", \\"type\\": \\"book\\"}}}" ;\n'
        '    b:role "keeper" ;\n'
        '    b:seq "00000001" .\n'
        "\n"
    ),
    "7a10bd4c41b5c64dae75a78ccc29930d.ttl": (
        "@prefix b: <urn:byoo:> .\n"
        "@prefix r: <urn:byoo:rec/> .\n"
        "@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .\n"
        "\n"
        "r:7a10bd4c41b5c64dae75a78ccc29930d a b:Participation ;\n"
        '    b:at "2026-12-21T12:00:00+00:00"^^xsd:dateTime ;\n'
        '    b:role "keeper" ;\n'
        "    b:signoff r:0913135c14a02f56ecd7f431088a80ef ;\n"
        '    b:who "Kim" .\n'
        "\n"
    ),
}


# ---- the review's round: the port's checks on the kinds and on what it reads -----------------------


def test_the_port_refuses_a_registry_whose_kinds_lack_the_typed_field(tmp_path):
    from byoo.records import KindRegistry, KindSpec

    specs = []
    for spec in STEP_KINDS:
        if spec.name == "SignOff":
            optional = {k: v for k, v in spec.optional.items() if k != "typed"}
            spec = KindSpec(spec.name, required=spec.required, optional=optional)
        specs.append(spec)
    registry = KindRegistry(specs)
    assert "seq" in registry["SignOff"].fields()
    with pytest.raises(ValueError):
        RecordsTrialPort(RecordStore(tmp_path / "r", Declaration(kinds=registry)), stage="")


@pytest.mark.parametrize(
    ("kind", "fields"),
    [
        ("Attached", {"action": "put", "name": "n", "content": "c", "seq": "1", "typed": "note"}),
        ("Attached", {"action": "put", "name": "n", "content": "c", "seq": "1", "typed": "name"}),
        ("Landed", {"action": "put", "seq": "1", "params": "p", "typed": "content"}),
        ("SignOff", {"over": "o", "note": "c", "seq": "1", "typed": "content"}),
        ("SignOff", {"over": "o", "note": "c", "seq": "1", "typed": "over"}),
    ],
)
def test_the_store_refuses_typed_naming_a_field_other_than_the_kinds_content(
    tmp_path, kind, fields
):
    with pytest.raises(Refused):
        store_at(tmp_path / "r").append(kind, at=AT, **fields)


@pytest.mark.parametrize("value", [math.nan, math.inf, -math.inf])
def test_a_float_that_is_not_finite_reads_back_as_itself(tmp_path, value):
    land_both(tmp_path / "r", {"x": value, "in": [value]})
    for content in contents_of(fresh(tmp_path / "r")).values():
        for got in (content["x"], content["in"][0]):
            assert type(got) is float
            if math.isnan(value):
                assert math.isnan(got)
            else:
                assert math.isinf(got) and got == value


@pytest.mark.parametrize(
    "text", ["not json", '{"tuple":[1],"extra":2}', '{"other":[1]}', '{"map":[[1]]}']
)
def test_a_typed_field_that_is_not_tagged_json_is_a_store_error_on_read(tmp_path, text):
    store_at(tmp_path / "r").append(
        "Attached",
        at=AT,
        action="put",
        name="note",
        content=text,
        seq="00000001.001",
        typed="content",
    )
    with pytest.raises(StoreError):
        fresh(tmp_path / "r").process_records()


def test_a_mapping_that_looks_like_a_tagged_tuple_reads_back_as_a_mapping(tmp_path):
    content = {"tuple": [1, 2], "extra": 3}
    land_both(tmp_path / "r", content)
    for got in contents_of(fresh(tmp_path / "r")).values():
        assert same(got, content)


# ---- sets and bytes keep their kind; un-encodable content is refused in PC-25's form (the ACE's F1 (b)) --


def _built(items) -> set:
    out = set()
    for item in items:
        out.add(item)
    return out


def takes_text(raw) -> bool:
    return records_module.takes_text(raw)


def test_a_set_writes_the_same_bytes_whatever_order_it_was_built_in(tmp_path):
    """1, 9 and 17 share a hash slot, so the two sets iterate in different orders in memory."""
    first, second = _built([1, 9, 17]), _built([17, 9, 1])
    assert list(first) != list(second)
    land_both(tmp_path / "one", {"s": first, "f": frozenset(first)})
    land_both(tmp_path / "two", {"s": second, "f": frozenset(second)})
    assert files_of(tmp_path / "one") == files_of(tmp_path / "two")
    assert same(contents_of(fresh(tmp_path / "two"))["note"], {"s": second, "f": frozenset(second)})


class _Opaque:
    pass


def _cycle() -> list:
    out: list = [1]
    out.append(out)
    return out


UNENCODABLE = {
    "an object": _Opaque(),
    "a self-referencing list": _cycle(),
    "a mapping with an object key": {_Opaque(): 1},
    "a set holding an object": {1, _Opaque()},
    "a bytearray": bytearray(b"x"),
    "an object nested": {"k": [1, (2, _Opaque())]},
}


@pytest.mark.parametrize("label", list(UNENCODABLE))
@pytest.mark.parametrize("attests", [False, True])
def test_a_content_no_record_can_hold_is_a_declaration_unmet_refusal_naming_the_field(
    tmp_path, label, attests
):
    port = RecordsTrialPort(store_at(tmp_path / "r"), stage="", records={"b1": {"type": "book"}})
    copy = port.copy()
    copy.records["b2"] = {"type": "book"}
    record = ProcessRecord(
        "note", UNENCODABLE[label], "put", "Kim", "keeper", AT, attests=attests, over="put {}"
    )
    entry = TrajectoryEntry("put", "Kim", "keeper", None, AT, ("note",))
    with pytest.raises(Refused) as caught:
        port.replace(copy, [record], entry)
    refusal = caught.value.refusal
    assert refusal is not None and refusal.kind is RefusalKind.DECLARATION_UNMET
    assert ("note" if attests else "content") in refusal.where
    assert not (tmp_path / "r").exists() or list((tmp_path / "r").iterdir()) == []
    assert port.records == {"b1": {"type": "book"}}


@pytest.mark.parametrize("label", ["an object", "a self-referencing list"])
def test_parameters_no_record_can_hold_are_a_declaration_unmet_refusal(tmp_path, label):
    port = RecordsTrialPort(store_at(tmp_path / "r"), stage="")
    entry = TrajectoryEntry("put", "Kim", "keeper", None, AT, (), (), UNENCODABLE[label])
    with pytest.raises(Refused) as caught:
        port.replace(port.copy(), [], entry)
    refusal = caught.value.refusal
    assert refusal is not None and refusal.kind is RefusalKind.DECLARATION_UNMET
    assert "params" in refusal.where
    assert not (tmp_path / "r").exists() or list((tmp_path / "r").iterdir()) == []


# ---- the store's text rule is one public predicate, and the port and the store agree on it ------------

CHARACTERS = [*range(0x100), 0x2028, 0x2029, 0xFFFE, 0xFFFF, 0xD800, 0xDBFF, 0xDC00, 0xDFFF]


@pytest.mark.parametrize("code", CHARACTERS)
def test_the_store_refuses_a_text_exactly_when_the_predicate_says_no(tmp_path, code):
    for i, text in enumerate((chr(code), f"a{chr(code)}b")):
        store = store_at(tmp_path / str(i))
        if takes_text(text):
            store.append("SignOff", at=AT, over="o", note=text)
        else:
            with pytest.raises(Refused):
                store.append("SignOff", at=AT, over="o", note=text)


@pytest.mark.parametrize("code", CHARACTERS)
def test_the_port_writes_a_text_as_it_is_exactly_when_the_predicate_says_yes(tmp_path, code):
    text = f"a{chr(code)}b"
    land_both(tmp_path / "r", text)
    (attached,) = [r for r in store_at(tmp_path / "r").records() if r.kind == "Attached"]
    assert (attached["content"] == text) is takes_text(text)
    assert ("typed" not in attached.fields) is takes_text(text)
    assert same(contents_of(fresh(tmp_path / "r"))["note"], text)


@pytest.mark.parametrize(
    ("raw", "taken"),
    [
        ("a", True),
        (" a ", True),
        ("a\tb\nc\r", True),
        ("", False),
        (" \n\t", False),
        (1, False),
        (None, False),
        (b"a", False),
        ("a\x00", False),
        ("\x7f", False),
        ("\ud800", False),
    ],
)
def test_takes_text_is_the_text_fields_rule(raw, taken):
    assert takes_text(raw) is taken


# ---- the step returns the refusal, never raises; both ports give the same one (the ACE's ruling) ------


def _ports(tmp_path):
    seed = json.loads(json.dumps(SEED))
    return {
        "memory": InMemoryTrialPort(stage="", records=json.loads(json.dumps(seed))),
        "records": RecordsTrialPort(store_at(tmp_path / "r"), stage="", records=seed),
    }


UNHELD_PARAMS = {
    "an object": _Opaque(),
    "a self-referencing list": _cycle(),
    "a set": {1, 2},
    "bytes": b"x",
    "a mapping with a number key": {1: "one"},
    "an object nested": [{"k": (1, _Opaque())}],
}


def _refused_on_both(tmp_path, request, where):
    got = {}
    for kind, port in _ports(tmp_path).items():
        step, _ = make(port=port)
        before = (port.records, port.trajectory(), port.process_records())
        before = json.loads(json.dumps(before[0])), before[1], before[2]
        refusal = step.land(request)
        assert isinstance(refusal, Refusal), (kind, refusal)
        assert refusal.kind is RefusalKind.DECLARATION_UNMET, (kind, refusal)
        assert refusal.where == where, (kind, refusal.where)
        assert (port.records, port.trajectory(), port.process_records()) == before, kind
        got[kind] = refusal
    assert got["memory"] == got["records"]
    assert not (tmp_path / "r").exists() or list((tmp_path / "r").iterdir()) == []


@pytest.mark.parametrize("label", list(UNENCODABLE))
@pytest.mark.parametrize("name", ["note", "stamp"])
def test_an_attachment_no_record_can_hold_is_a_refusal_naming_it_on_both_ports(
    tmp_path, label, name
):
    request = put({"b3": book("Three")}, attachments={name: UNENCODABLE[label]})
    _refused_on_both(tmp_path, request, f"attachment `{name}` of action `put`")


@pytest.mark.parametrize("label", list(UNHELD_PARAMS))
def test_a_parameter_no_record_can_hold_is_a_refusal_naming_it_on_both_ports(tmp_path, label):
    request = put({"b3": book("Three")}, odd=UNHELD_PARAMS[label])
    _refused_on_both(tmp_path, request, "parameter `odd` of action `put`")


def test_parameters_canonical_json_holds_still_land_on_both_ports(tmp_path):
    params = {"n": None, "t": True, "i": 3, "f": 1.5, "s": "a\x00b", "l": [1, {"k": "v"}]}
    for port in _ports(tmp_path).values():
        step, _ = make(port=port)
        assert isinstance(step.land(put({"b3": book("Three")}, **params)), Landing)
        assert port.trajectory()[-1].parameters == {"books": {"b3": book("Three")}, **params}


class _RefusingPort(InMemoryTrialPort):
    def __init__(self, error):
        super().__init__(stage="", records=json.loads(json.dumps(SEED)))
        self.error = error

    def replace(self, copy, records, entry):
        raise self.error


def test_a_refusal_the_port_raises_is_returned_by_the_step():
    raised = Refused("x", "the port", "y", RefusalKind.ACTOR_MISSING)
    step, _ = make(port=_RefusingPort(raised))
    got = step.land(put({"b3": book("Three")}))
    assert got == raised.refusal


@pytest.mark.parametrize(
    "error", [RuntimeError("boom"), StoreError("altered"), Refused("x", "record", "y")]
)
def test_a_port_failure_that_is_no_refusal_is_raised(error):
    step, _ = make(port=_RefusingPort(error))
    with pytest.raises(type(error)):
        step.land(put({"b3": book("Three")}))


# ---- the review's third round: depth, hostile values, set and bytes forms, the waiver's parameters ----

import byoo.step.step as step_module


def _depth() -> int:
    return step_module.CONTENT_DEPTH


def _deep(kind: str, n: int) -> Any:
    x: Any = 0
    for _ in range(n):
        x = {
            "list": lambda v: [v],
            "mapping": lambda v: {"k": v},
            "tuple": lambda v: (v,),
            "frozenset": lambda v: frozenset({v}),
        }[kind](x)
    return x


DEEP_KINDS = ["list", "mapping", "tuple", "frozenset"]


@pytest.mark.parametrize("kind", DEEP_KINDS)
@pytest.mark.parametrize("extra", [1, 2000, 10_000])
@pytest.mark.parametrize("name", ["note", "stamp"])
def test_content_nested_too_deeply_is_the_same_refusal_on_both_ports(tmp_path, kind, extra, name):
    content = _deep(kind, _depth() + extra)
    request = put({"b3": book("Three")}, attachments={name: content})
    _refused_on_both(tmp_path, request, f"attachment `{name}` of action `put`")


@pytest.mark.parametrize("kind", ["list", "mapping", "tuple"])
@pytest.mark.parametrize("extra", [1, 10_000])
def test_a_parameter_nested_too_deeply_is_the_same_refusal_on_both_ports(tmp_path, kind, extra):
    request = put({"b3": book("Three")}, odd=_deep(kind, _depth() + extra))
    _refused_on_both(tmp_path, request, "parameter `odd` of action `put`")


@pytest.mark.parametrize("kind", DEEP_KINDS)
def test_content_just_within_the_depth_lands_and_reads_back_on_both_ports(tmp_path, kind):
    content = _deep(kind, _depth())
    for port_kind, port in _ports(tmp_path).items():
        step, _ = make(port=port)
        got = step.land(put({"b3": book("Three")}, attachments={"note": content, "stamp": content}))
        assert isinstance(got, Landing), (port_kind, got)
    again = contents_of(fresh(tmp_path / "r"))
    assert again["note"] == content and again["stamp"] == content


def test_parameters_just_within_the_depth_land_on_both_ports(tmp_path):
    for port in _ports(tmp_path).values():
        step, _ = make(port=port)
        assert isinstance(
            step.land(put({"b3": book("Three")}, odd=_deep("list", _depth() - 1))), Landing
        )


def test_the_records_port_refuses_content_nested_too_deeply_given_directly(tmp_path):
    port = RecordsTrialPort(store_at(tmp_path / "r"), stage="")
    record = ProcessRecord("note", _deep("list", 10_000), "put", "Kim", "keeper", AT)
    entry = TrajectoryEntry("put", "Kim", "keeper", None, AT, ("note",))
    with pytest.raises(Refused) as caught:
        port.replace(port.copy(), [record], entry)
    assert caught.value.refusal.kind is RefusalKind.DECLARATION_UNMET


class _Hostile:
    @property
    def __class__(self):
        raise RuntimeError("no class")

    def __getattr__(self, name):
        raise RuntimeError(name)


class _BadMapping(dict):
    def items(self):
        raise RuntimeError("no items")

    def keys(self):
        raise RuntimeError("no keys")

    def values(self):
        raise RuntimeError("no values")

    def __iter__(self):
        raise RuntimeError("no iteration")


HOSTILE = {
    "a class that raises": _Hostile(),
    "nested": [1, {"k": _Hostile()}],
    "a mapping that raises": _BadMapping(a=1),
}


@pytest.mark.parametrize("label", list(HOSTILE))
def test_a_hostile_value_is_a_refusal_on_both_ports(tmp_path, label):
    request = put({"b3": book("Three")}, attachments={"note": HOSTILE[label]})
    _refused_on_both(tmp_path, request, "attachment `note` of action `put`")
    request = put({"b3": book("Three")}, odd=HOSTILE[label])
    _refused_on_both(tmp_path / "p", request, "parameter `odd` of action `put`")


@pytest.mark.parametrize("label", list(HOSTILE))
def test_the_records_port_refuses_a_hostile_value_given_directly(tmp_path, label):
    port = RecordsTrialPort(store_at(tmp_path / "r"), stage="")
    record = ProcessRecord("note", HOSTILE[label], "put", "Kim", "keeper", AT)
    entry = TrajectoryEntry("put", "Kim", "keeper", None, AT, ("note",))
    with pytest.raises(Refused) as caught:
        port.replace(port.copy(), [record], entry)
    assert caught.value.refusal.kind is RefusalKind.DECLARATION_UNMET


def _deeper_cycle() -> list:
    a: list = []
    a.append([a])
    return a


def test_a_cycle_two_levels_down_is_refused_on_both_ports_and_by_the_records_port(tmp_path):
    request = put({"b3": book("Three")}, attachments={"note": _deeper_cycle()})
    _refused_on_both(tmp_path, request, "attachment `note` of action `put`")
    port = RecordsTrialPort(store_at(tmp_path / "d"), stage="")
    record = ProcessRecord("note", _deeper_cycle(), "put", "Kim", "keeper", AT)
    entry = TrajectoryEntry("put", "Kim", "keeper", None, AT, ("note",))
    with pytest.raises(Refused):
        port.replace(port.copy(), [record], entry)


def test_a_shared_value_that_is_no_cycle_lands(tmp_path):
    shared = [1, 2]
    content = {"a": shared, "b": [shared, shared]}
    land_both(tmp_path / "r", content)
    assert same(contents_of(fresh(tmp_path / "r"))["note"], content)


def _written_content(directory: Path) -> str:
    (attached,) = [r for r in store_at(directory).records() if r.kind == "Attached"]
    return attached["content"]


@pytest.mark.parametrize(
    ("content", "written"),
    [
        ({"b", "a", "c", "aa"}, '{"set":["a","aa","b","c"]}'),
        (
            frozenset({"z", 1, None, (1,), b"q"}),
            '{"frozenset":["z",1,null,{"bytes":"cQ=="},{"tuple":[1]}]}',
        ),
        (bytes(range(256)), None),
        (b"\xfb\xff\xfe>?", '{"bytes":"+//+Pj8="}'),
        (b"a", '{"bytes":"YQ=="}'),
    ],
)
def test_the_written_form_of_sets_and_bytes(tmp_path, content, written):
    land_both(tmp_path / "r", content)
    import base64

    expected = written or '{"bytes":"' + base64.b64encode(content).decode("ascii") + '"}'
    assert _written_content(tmp_path / "r") == expected
    assert same(contents_of(fresh(tmp_path / "r"))["note"], content)


def test_bytes_with_every_value_round_trip(tmp_path):
    content = {"all": bytes(range(256)), "again": bytes(range(255, -1, -1))}
    land_both(tmp_path / "r", content)
    assert same(contents_of(fresh(tmp_path / "r"))["note"], content)


@pytest.mark.parametrize("text", ['{"bytes":"@@@"}', '{"bytes":"YQ"}', '{"bytes":"Y-_Q"}'])
def test_a_typed_bytes_that_is_not_strict_base64_is_a_store_error_on_read(tmp_path, text):
    store_at(tmp_path / "r").append(
        "Attached",
        at=AT,
        action="put",
        name="note",
        content=text,
        seq="00000001.001",
        typed="content",
    )
    with pytest.raises(StoreError):
        fresh(tmp_path / "r").process_records()


_SEEDED = """
import json, pathlib, sys
sys.path.insert(0, {kit!r})
from step_kit import SEED, book, make, put
from byoo.records import Declaration, RecordStore
from byoo.step import STEP_KINDS, RecordsTrialPort
d = pathlib.Path(sys.argv[1])
port = RecordsTrialPort(RecordStore(d, Declaration(kinds=STEP_KINDS)), stage="", records=json.loads(json.dumps(SEED)))
step, _ = make(port=port)
content = {{"s": {{"alpha", "beta", "gamma", "delta", "x", "y", 1, 2.5, None, (1, "t")}},
           "f": frozenset({{"one", "two", "three", b"b", b"a"}}), "k": {{frozenset({{"p", "q"}}): "v"}}}}
step.land(put({{"b3": book("Three")}}, attachments={{"note": content, "stamp": content}}))
"""


def test_the_same_sets_write_the_same_bytes_under_any_hash_seed(tmp_path):
    import os
    import subprocess

    script = tmp_path / "seeded.py"
    script.write_text(_SEEDED.format(kit=str(ROOT / "tests" / "step")), encoding="utf-8")
    out = {}
    for seed in ("0", "1", "2"):
        directory = tmp_path / f"seed{seed}"
        env = {**os.environ, "PYTHONHASHSEED": seed}
        subprocess.run([sys.executable, str(script), str(directory)], check=True, env=env)
        out[seed] = files_of(directory)
    assert out["0"] == out["1"] == out["2"]
    assert len(out["0"]) == 4


def test_a_waiver_landing_with_a_parameter_no_record_can_hold_is_refused_on_both_ports(tmp_path):
    kit = _waiver_kit()
    decl = kit.with_rules(kit.SOURCES["lab"])
    seed = {"b1": {"type": "book"}, "b2": {"type": "book"}}
    got = {}
    ports = {
        "memory": InMemoryTrialPort(stage="", records=json.loads(json.dumps(seed))),
        "records": RecordsTrialPort(
            store_at(tmp_path / "r"), stage="", records=json.loads(json.dumps(seed))
        ),
    }
    for kind, port in ports.items():
        step, _, _, _ = kit.world(decl, port=port)
        request = kit.waive(kit.rule_of("flag"), "b1", justification="known")
        request = Request(
            request.action,
            request.actor,
            request.role,
            request.attachments,
            {**request.params, "odd": _Opaque()},
        )
        refusal = step.land(request)
        assert isinstance(refusal, Refusal), (kind, refusal)
        assert refusal.kind is RefusalKind.DECLARATION_UNMET
        assert refusal.where == "parameter `odd` of action `waive`"
        assert port.trajectory() == ()
        got[kind] = refusal
    assert got["memory"] == got["records"]


# subclasses: the records port gives back the base kind (equal); the in-memory port keeps the instance

import collections
import enum


class _Bytes(bytes):
    pass


class _Set(set):
    pass


class _Int(enum.IntEnum):
    ONE = 1


class _Str(enum.StrEnum):
    A = "a text"


_Pair = collections.namedtuple("_Pair", "x y")

SUBCLASSED = {
    "bytes": (_Bytes(b"ab"), bytes),
    "set": (_Set({1, 2}), set),
    "namedtuple": (_Pair(1, "y"), tuple),
    "IntEnum": (_Int.ONE, int),
    "StrEnum": (_Str.A, str),
    "OrderedDict": (collections.OrderedDict([("b", 1), ("a", 2)]), dict),
}


@pytest.mark.parametrize("label", list(SUBCLASSED))
def test_a_subclass_reads_back_from_the_records_port_as_its_base_kind(tmp_path, label):
    value, base = SUBCLASSED[label]
    step, memory = make()
    step.land(put({"b3": book("Three")}, attachments={"note": value}))
    assert memory.process_records()[0].content is value
    land_both(tmp_path / "r", value)
    got = contents_of(fresh(tmp_path / "r"))["note"]
    assert type(got) is base and got == value


# ---- what each refusal found (kills mutants whose refusal arrives by another road) -------------------


def _found_on_both(tmp_path, request) -> str:
    found = set()
    for port in _ports(tmp_path).values():
        step, _ = make(port=port)
        refusal = step.land(request)
        assert isinstance(refusal, Refusal) and refusal.kind is RefusalKind.DECLARATION_UNMET
        found.add(refusal.found)
    (one,) = found
    return one


def test_a_cycle_two_levels_down_is_found_as_a_cycle(tmp_path):
    request = put({"b3": book("Three")}, attachments={"note": _deeper_cycle()})
    assert _found_on_both(tmp_path, request) == "a value that holds itself"
    port = RecordsTrialPort(store_at(tmp_path / "d"), stage="")
    record = ProcessRecord("note", _deeper_cycle(), "put", "Kim", "keeper", AT)
    entry = TrajectoryEntry("put", "Kim", "keeper", None, AT, ("note",))
    with pytest.raises(Refused) as caught:
        port.replace(port.copy(), [record], entry)
    assert caught.value.found == "a content that holds itself"


def test_depth_is_found_as_depth(tmp_path):
    request = put({"b3": book("Three")}, attachments={"note": _deep("list", _depth() + 1)})
    assert "nested too deeply" in _found_on_both(tmp_path, request)


@pytest.mark.parametrize("extra", [1, 10_000])
def test_the_records_port_finds_depth_as_depth(tmp_path, extra):
    port = RecordsTrialPort(store_at(tmp_path / "r"), stage="")
    record = ProcessRecord("note", _deep("list", _depth() + extra), "put", "Kim", "keeper", AT)
    entry = TrajectoryEntry("put", "Kim", "keeper", None, AT, ("note",))
    with pytest.raises(Refused) as caught:
        port.replace(port.copy(), [record], entry)
    assert "nested too deeply" in caught.value.found
    assert not (tmp_path / "r").exists() or list((tmp_path / "r").iterdir()) == []


def test_a_value_whose_class_raises_is_found_by_its_type(tmp_path):
    request = put({"b3": book("Three")}, attachments={"note": _Hostile()})
    assert _found_on_both(tmp_path, request) == "a value of kind _Hostile"


def test_a_set_of_texts_with_a_quote_is_sorted_by_its_written_form(tmp_path):
    land_both(tmp_path / "r", {"it's", "b"})
    assert _written_content(tmp_path / "r") == '{"set":["b","it\'s"]}'


# ---- the review's fourth round: numbers too long to write, hostile texts, a property sweep -------------

import random

HUGE = 10**5000  # over the interpreter's digit limit for writing an int as text


def test_the_documented_depth_is_200():
    assert step_module.CONTENT_DEPTH == 200


@pytest.mark.parametrize(
    "value",
    [HUGE, -HUGE, [1, {"k": HUGE}], {HUGE: 1}, {HUGE}],
    ids=["huge", "minus huge", "nested", "a key", "in a set"],
)
def test_a_number_too_long_to_write_is_the_same_refusal_as_content_and_as_a_parameter(
    tmp_path, value
):
    request = put({"b3": book("Three")}, attachments={"note": value})
    _refused_on_both(tmp_path / "a", request, "attachment `note` of action `put`")
    if not isinstance(value, set) and not (isinstance(value, dict) and HUGE in value):
        request = put({"b3": book("Three")}, odd=value)
        _refused_on_both(tmp_path / "p", request, "parameter `odd` of action `put`")


def test_the_records_port_refuses_a_number_too_long_to_write_given_directly(tmp_path):
    port = RecordsTrialPort(store_at(tmp_path / "r"), stage="")
    record = ProcessRecord("note", {"n": HUGE}, "put", "Kim", "keeper", AT)
    entry = TrajectoryEntry("put", "Kim", "keeper", None, AT, ("note",))
    with pytest.raises(Refused) as caught:
        port.replace(port.copy(), [record], entry)
    assert caught.value.refusal.kind is RefusalKind.DECLARATION_UNMET
    assert not (tmp_path / "r").exists() or list((tmp_path / "r").iterdir()) == []


class _BadStr(str):
    def strip(self, *args):
        raise RuntimeError("no strip")


def test_takes_text_does_not_raise_on_a_text_whose_strip_raises():
    """It reads the text with `str`'s own methods, so an override is never called."""
    assert records_module.takes_text(_BadStr("a")) is True
    assert records_module.takes_text(_BadStr(" ")) is False
    assert records_module.takes_text(_BadStr("a\x00")) is False


def test_a_text_whose_strip_raises_lands_on_both_ports_and_reads_back_as_text(tmp_path):
    value = _BadStr("a text")
    for kind, port in _ports(tmp_path).items():
        step, _ = make(port=port)
        got = step.land(put({"b3": book("Three")}, attachments={"note": value}))
        assert isinstance(got, Landing), (kind, got)
    again = contents_of(fresh(tmp_path / "r"))["note"]
    assert type(again) is str and again == "a text"


def test_a_depth_of_ten_thousand_is_found_as_depth_through_the_step(tmp_path):
    for kind in DEEP_KINDS:
        request = put({"b3": book("Three")}, attachments={"note": _deep(kind, 10_000)})
        assert "nested too deeply" in _found_on_both(tmp_path / kind, request)


def test_the_records_port_counts_frozenset_depth(tmp_path):
    port = RecordsTrialPort(store_at(tmp_path / "r"), stage="")
    record = ProcessRecord("note", _deep("frozenset", _depth() + 1), "put", "Kim", "keeper", AT)
    entry = TrajectoryEntry("put", "Kim", "keeper", None, AT, ("note",))
    with pytest.raises(Refused) as caught:
        port.replace(port.copy(), [record], entry)
    assert "nested too deeply" in caught.value.found


class _Plain(enum.Enum):
    A = 1


class _Flags(enum.Flag):
    X = 1


@pytest.mark.parametrize("member", [_Plain.A, _Flags.X])
def test_an_enum_member_not_based_on_int_or_str_is_refused_on_both_ports(tmp_path, member):
    request = put({"b3": book("Three")}, attachments={"note": member})
    _refused_on_both(tmp_path, request, "attachment `note` of action `put`")


@pytest.mark.parametrize("member", [_Int.ONE, _Str.A])
def test_an_int_or_str_based_enum_member_reads_back_as_its_base_kind(tmp_path, member):
    land_both(tmp_path / "r", member)
    got = contents_of(fresh(tmp_path / "r"))["note"]
    assert type(got) in (int, str) and type(got) is not type(member) and got == member


def _random_value(rng: random.Random, depth: int = 0) -> Any:
    leaves = [
        lambda: rng.randint(-(10**20), 10**20),
        lambda: HUGE * rng.choice([1, -1]),
        lambda: rng.choice([0.0, -0.0, 1e308, -1e308, 5e-324, math.inf, -math.inf, math.nan]),
        lambda: rng.random(),
        lambda: rng.choice([True, False, None]),
        lambda: "".join(
            chr(
                rng.choice(
                    [
                        0,
                        9,
                        10,
                        13,
                        31,
                        65,
                        127,
                        0x85,
                        0x2028,
                        0xD800,
                        0xDFFF,
                        0xFFFE,
                        0xFFFF,
                        0x1F600,
                        0xE9,
                    ]
                )
            )
            for _ in range(rng.randint(0, 6))
        ),
        lambda: bytes(rng.randrange(256) for _ in range(rng.randint(0, 8))),
        lambda: _BadStr("bad"),
        lambda: _Opaque(),
        lambda: _Hostile(),
        lambda: _deep(rng.choice(DEEP_KINDS), rng.choice([_depth() - 2, _depth() + 1, 3000])),
        lambda: _cycle(),
        lambda: _deeper_cycle(),
        lambda: _Plain.A,
        lambda: bytearray(b"z"),
    ]
    if depth >= 3 or rng.random() < 0.4:
        return rng.choice(leaves)()
    shape = rng.choice(["list", "tuple", "set", "frozenset", "dict", "strdict"])
    items = [_random_value(rng, depth + 1) for _ in range(rng.randint(0, 4))]
    try:
        if shape == "list":
            return items
        if shape == "tuple":
            return tuple(items)
        if shape == "set":
            return set(items)
        if shape == "frozenset":
            return frozenset(items)
        if shape == "dict":
            return {k: v for k, v in zip(items, reversed(items), strict=True)}
        return {f"k{i}": v for i, v in enumerate(items)}
    except TypeError:  # an unhashable item
        return items


def _self_equal(value: Any) -> bool:
    try:
        return bool(value == value)  # noqa: PLR0124 (NaN is not equal to itself)
    except Exception:  # noqa: BLE001
        return False


@pytest.mark.parametrize("seed", range(120))
def test_any_value_never_makes_the_step_raise_and_both_ports_agree(tmp_path, seed):
    rng = random.Random(seed)
    value = _random_value(rng)
    for route in ("attachment", "parameter"):
        outcomes = {}
        for kind, port in _ports(tmp_path / route).items():
            step, _ = make(port=port)
            if route == "attachment":
                request = put({"b3": book("Three")}, attachments={"note": value})
            else:
                request = put({"b3": book("Three")}, odd=value)
            got = step.land(request)  # must not raise
            assert isinstance(got, Landing | Refusal), (kind, got)
            outcomes[kind] = got
        memory, stored = outcomes["memory"], outcomes["records"]
        assert type(memory) is type(stored), (route, memory, stored)
        if isinstance(memory, Refusal):
            assert memory == stored
            assert not (tmp_path / route / "r").exists() or not list(
                (tmp_path / route / "r").iterdir()
            )
        elif route == "attachment" and _self_equal(value):
            assert contents_of(fresh(tmp_path / route / "r"))["note"] == value
