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
from support import budgets, sizes
from support.hostile import formatter_spy, shown_through_formatter

from byoo import bounded
from byoo import records as records_module
from byoo.bounded import NODES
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
from byoo.step.canonical import INT_BITS, PARAM_INT_BITS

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
    "long text": "x" * sizes.LONG_TEXT,
    "long text with a control character": "y" * (sizes.LONG_TEXT // 2)
    + "\x00"
    + "z" * (sizes.LONG_TEXT // 2),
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
    [
        "",
        " ",
        "\n",
        "tab\there",
        "nul\x00here",
        "esc\x1bhere",
        "{}",
        '{"a": 1}',
        "x" * sizes.LONG_TEXT,
    ],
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


@pytest.mark.parametrize("error", [RuntimeError("boom"), StoreError("altered")])
def test_a_port_failure_that_is_no_refusal_is_raised(error):
    step, _ = make(port=_RefusingPort(error))
    with pytest.raises(type(error)):
        step.land(put({"b3": book("Three")}))


def test_a_store_refusal_without_a_kind_is_returned_as_the_declaration_unmet():
    """Round 11 (D1): every store refusal is a refusal, never raised; it used to be raised."""
    step, _ = make(port=_RefusingPort(Refused("x", "record", "y")))
    got = step.land(put({"b3": book("Three")}))
    assert got == Refusal(RefusalKind.DECLARATION_UNMET, "x", "record", "y")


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

    from child import run_child

    script = _SEEDED.format()
    out = {}
    for seed in ("0", "1", "2"):
        directory = tmp_path / f"seed{seed}"
        env = {**os.environ, "PYTHONHASHSEED": seed}
        done = run_child(script, args=[str(directory)], env=env)
        assert done.returncode == 0, done.stderr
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
    kept = memory.process_records()[0].content
    assert type(kept) is base and kept == value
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
    assert caught.value.found == "a value that holds itself"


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


def test_a_text_whose_strip_raises_is_refused_as_a_str_subclass(tmp_path):
    request = put({"b3": book("Three")}, attachments={"note": _BadStr("a text")})
    assert _refusal_text_on_both(tmp_path, request) == subclass_wording(
        "attachment `note`", "str", "_BadStr"
    )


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


# ---- round 5: one canonical plain copy at the step's boundary (the ACE's structural ruling) ------------

import ast
import contextlib
import os
import time

import rdflib


def _canonical_module():
    return importlib.import_module("byoo.step.canonical")


DEFAULT_LIMIT = sys.get_int_max_str_digits()
LIMITS = [0, 640, DEFAULT_LIMIT, 100_000]


@contextlib.contextmanager
def digit_limit(limit: int):
    before = sys.get_int_max_str_digits()
    sys.set_int_max_str_digits(limit)
    try:
        yield
    finally:
        sys.set_int_max_str_digits(before)


def test_the_documented_bounds():
    canonical_module = _canonical_module()
    assert canonical_module.CONTENT_DEPTH == 200
    assert canonical_module.INT_BITS == 14284
    assert canonical_module.PARAM_INT_BITS == 2126
    assert step_module.CONTENT_DEPTH == 200


def _refusal_text_on_both(tmp_path, request) -> str:
    found = set()
    for kind, port in _ports(tmp_path).items():
        step, _ = make(port=port)
        before = json.loads(json.dumps(port.records)), port.trajectory(), port.process_records()
        refusal = step.land(request)
        assert isinstance(refusal, Refusal), kind
        assert refusal.kind is RefusalKind.DECLARATION_UNMET
        assert (port.records, port.trajectory(), port.process_records()) == before
        found.add(refusal.found)
    assert not (tmp_path / "r").exists() or list((tmp_path / "r").iterdir()) == []
    (one,) = found
    return one


class _Lt(str):
    def __lt__(self, other):
        raise RuntimeError("no lt")

    def __gt__(self, other):
        raise RuntimeError("no gt")

    def __le__(self, other):
        raise RuntimeError("no le")

    def __ge__(self, other):
        raise RuntimeError("no ge")


class _Twin(str):
    """Two of these with one text are two keys: equal hashes, never equal to each other."""

    def __eq__(self, other):
        return self is other

    def __hash__(self):
        return 1


class _TwinT(tuple):
    """Two of these with one content are two keys: equal hashes, never equal to each other."""

    def __eq__(self, other):
        return self is other

    def __hash__(self):
        return 1


def subclass_wording(field: str, base: str, kind: str) -> str:
    return (
        f"{field}: {'an' if base[0] in 'aeiou' else 'a'} {base} subclass (kind {kind}): pass the plain "
        "value and encode a term's "
        "language and datatype explicitly"
    )


CAUSES = [
    ("holds itself", {"attachments": {"note": _cycle()}}, "a value that holds itself"),
    (
        "too deep",
        {"attachments": {"note": None}, "deep": True},
        "a value nested too deeply (more than 200 levels)",
    ),
    ("too long", {"attachments": {"note": 1 << INT_BITS}}, "a number too long to write as text"),
    (
        "too long negative",
        {"attachments": {"note": -(1 << INT_BITS)}},
        "a number too long to write as text",
    ),
    ("parameter too long", {"odd": 1 << PARAM_INT_BITS}, "a number too long to write as text"),
    ("kind", {"attachments": {"note": _Opaque()}}, "a value of kind _Opaque"),
    ("enum", {"attachments": {"note": _Plain.A}}, "a value of kind _Plain"),
    ("generator", {"attachments": {"note": (i for i in range(2))}}, "a value of kind generator"),
    ("parameter key", {"odd": {1: "one"}}, "a mapping with a key that is not a text"),
    ("parameter set", {"odd": {1}}, "a value of kind set"),
    ("parameter bytes", {"odd": b"x"}, "a value of kind bytes"),
    (
        "keys merge",
        {"attachments": {"note": {_TwinT((1,)): 1, _TwinT((1,)): 2}}},
        "a mapping whose keys are equal once copied",
    ),
    (
        "elements merge",
        {"attachments": {"note": {_TwinT((1,)), _TwinT((1,))}}},
        "a set whose elements are equal once copied",
    ),
]


@pytest.mark.parametrize(("label", "given", "text"), CAUSES, ids=[c[0] for c in CAUSES])
def test_each_cause_has_its_one_wording_on_both_ports(tmp_path, label, given, text):
    given = dict(given)
    attachments = given.pop("attachments", {})
    if given.pop("deep", False):
        attachments = {"note": _deep("list", 201)}
    request = put({"b3": book("Three")}, attachments=attachments, **given)
    assert _refusal_text_on_both(tmp_path, request) == text


def test_an_error_inside_the_copy_is_the_raised_wording_never_an_exception(tmp_path, monkeypatch):
    def broken(*args):
        raise RuntimeError("inside the copy")

    monkeypatch.setattr(_canonical_module(), "_built", broken)
    request = put({"b3": book("Three")}, attachments={"note": [1]})
    assert _refusal_text_on_both(tmp_path, request) == "a value that raised an error when read"


# hostile subclasses of plain kinds: read through the base type, they land as the base kind


def _raiser(name):
    def method(self, *args, **kwargs):
        raise RuntimeError(name)

    return method


_DUNDERS = [
    "__eq__",
    "__ne__",
    "__hash__",
    "__repr__",
    "__str__",
    "__lt__",
    "__gt__",
    "__le__",
    "__ge__",
    "__iter__",
    "__len__",
    "__getitem__",
    "__contains__",
    "__bool__",
    "__reduce__",
    "__reduce_ex__",
    "__format__",
    "__index__",
    "__int__",
    "__float__",
    "__bytes__",
    "__deepcopy__",
    "__copy__",
]


def _hostile_class(base, extra=()):
    body = {name: _raiser(name) for name in (*_DUNDERS, *extra)}
    body["__class__"] = property(_raiser("__class__"))
    if base in (dict,):
        body.update({n: _raiser(n) for n in ("items", "keys", "values", "get")})
    if base is str:
        body.update({n: _raiser(n) for n in ("strip", "encode", "replace", "startswith")})
    return type(f"Hostile{base.__name__.title()}", (base,), body)


HostileStr = _hostile_class(str)
HostileInt = _hostile_class(int)
HostileFloat = _hostile_class(float)
HostileBytes = _hostile_class(bytes)
HostileList = _hostile_class(list)
HostileTuple = _hostile_class(tuple)
HostileDict = _hostile_class(dict)
HostileFrozenset = _hostile_class(frozenset)


def _hostile_set():
    return type(
        "HostileSet",
        (set,),
        {n: _raiser(n) for n in ("__iter__", "__len__", "__contains__", "__repr__")},
    )({1, 2})


def _hostile_values():
    """Built fresh each time (a hostile __hash__ is set after construction would be too late)."""
    return {
        "str": (HostileStr("a text"), "a text"),
        "int": (HostileInt(7), 7),
        "float": (HostileFloat(1.5), 1.5),
        "bytes": (HostileBytes(b"ab"), b"ab"),
        "list": (HostileList([1, "x"]), [1, "x"]),
        "str in a list": (HostileList([1, HostileStr("x")]), None),
        "tuple": (HostileTuple((1, 2)), (1, 2)),
        "dict": (HostileDict({"k": HostileList([1])}), {"k": [1]}),
        "frozenset": (HostileFrozenset({1, 2}), frozenset({1, 2})),
        "set": (_hostile_set(), {1, 2}),
        "URIRef": (rdflib.URIRef("urn:x:y"), "urn:x:y"),
        "Literal": (rdflib.Literal("a literal"), "a literal"),
        "nested": ({"a": (HostileInt(1), [HostileBytes(b"z")])}, None),
    }


HOSTILE_CONTAINERS = ["list", "tuple", "dict", "frozenset", "set"]
HOSTILE_SCALARS = {
    "str": ("str", "HostileStr"),
    "int": ("int", "HostileInt"),
    "float": ("float", "HostileFloat"),
    "bytes": ("bytes", "HostileBytes"),
    "URIRef": ("str", "URIRef"),
    "Literal": ("str", "Literal"),
    "nested": ("int", "HostileInt"),
    "str in a list": ("str", "HostileStr"),
}


@pytest.mark.parametrize("label", HOSTILE_CONTAINERS)
def test_a_hostile_container_subclass_lands_as_its_base_kind_on_both_ports(tmp_path, label):
    value, expected = _hostile_values()[label]
    for kind, port in _ports(tmp_path).items():
        step, _ = make(port=port)
        got = step.land(put({"b3": book("Three")}, attachments={"note": value, "stamp": value}))
        assert isinstance(got, Landing), kind
        for record in port.process_records():
            assert same(record.content, expected), (kind, label)
    for content in contents_of(fresh(tmp_path / "r")).values():
        assert same(content, expected)


# each of these three is tried on both ports with one value (a str subclass); every one is tried at the shared copy
# (`canonical`), which both ports ask (`test_the_shared_copy_refuses_every_scalar_subclass_naming_its_kind`)
@pytest.mark.parametrize("label", ["str"])
def test_a_hostile_scalar_subclass_is_refused_naming_the_field_on_both_ports(tmp_path, label):
    value = _hostile_values()[label][0]
    base, kind = HOSTILE_SCALARS[label]
    request = put({"b3": book("Three")}, attachments={"note": value})
    assert _refusal_text_on_both(tmp_path, request) == subclass_wording(
        "attachment `note`", base, kind
    )


def test_the_reviewers_str_subclass_is_refused_on_both_ports(tmp_path):
    class Loud(str):
        __str__ = _raiser("__str__")
        __repr__ = _raiser("__repr__")
        __eq__ = _raiser("__eq__")
        __hash__ = str.__hash__
        __class__ = property(_raiser("__class__"))

    request = put({"b3": book("Three")}, attachments={"note": Loud("loud text")})
    assert _refusal_text_on_both(tmp_path, request) == subclass_wording(
        "attachment `note`", "str", "Loud"
    )


def test_the_reviewers_parameter_with_keys_that_refuse_comparison_is_refused(tmp_path):
    request = put({"b3": book("Three")}, odd={_Lt("a"): 1, _Lt("b"): 2})
    assert _refusal_text_on_both(tmp_path, request) == subclass_wording(
        "parameter `odd`", "str", "_Lt"
    )


def test_a_dict_subclass_whose_methods_raise_lands_as_a_dict(tmp_path):
    land_both(tmp_path / "r", _BadMapping(a=1))
    assert same(contents_of(fresh(tmp_path / "r"))["note"], {"a": 1})


# integers: bounded by bits, written and read independent of the interpreter's digit limit


@pytest.mark.parametrize("bits", [64, 65, 2126, INT_BITS])
@pytest.mark.parametrize(
    ("write", "read"), [(0, DEFAULT_LIMIT), (DEFAULT_LIMIT, 0), (640, 0), (0, 640)]
)
def test_an_integer_is_written_and_read_whatever_the_digit_limit(tmp_path, bits, write, read):
    content = {"pos": (1 << bits) - 1, "neg": -((1 << bits) - 1), "in": [1 << (bits - 1)]}
    with digit_limit(write):
        land_both(tmp_path / "r", content)
    with digit_limit(read):
        got = contents_of(fresh(tmp_path / "r"))
        assert got["note"] == content and got["stamp"] == content


@pytest.mark.parametrize(
    ("write", "read"), [(0, DEFAULT_LIMIT), (DEFAULT_LIMIT, 0), (640, 0), (0, 640)]
)
def test_a_parameter_integer_is_written_and_read_whatever_the_digit_limit(tmp_path, write, read):
    big = (1 << PARAM_INT_BITS) - 1
    with digit_limit(write):
        step, _ = stepped(tmp_path / "r")
        assert isinstance(step.land(put({"b3": book("Three")}, odd=[big, -big])), Landing)
    with digit_limit(read):
        (entry,) = fresh(tmp_path / "r").trajectory()
        assert entry.parameters["odd"] == [big, -big]


def test_a_large_integer_is_written_in_hex(tmp_path):
    land_both(tmp_path / "r", [1 << 100, -(1 << 65), (1 << 64) - 1])
    assert _written_content(tmp_path / "r") == (
        '[{"int":"10000000000000000000000000"},{"int":"-20000000000000000"},18446744073709551615]'
    )


@pytest.mark.parametrize(
    "text", ['{"int":"0x10"}', '{"int":"1_0"}', '{"int":"zz"}', '{"int":""}', '{"int":5}']
)
def test_a_typed_integer_that_is_not_plain_hex_is_a_store_error_on_read(tmp_path, text):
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


# the property: no value makes the step raise, under any digit limit, and both ports agree


def _hostile_leaf(rng: random.Random) -> Any:
    choices = [
        lambda: rng.choice(list(_hostile_values().values()))[0],
        lambda: HUGE * rng.choice([1, -1]),
        lambda: (
            (1 << rng.choice([63, 64, 65, 2126, 2127, INT_BITS, INT_BITS + 1]))
            * rng.choice([1, -1])
        ),
        lambda: rng.choice([math.nan, math.inf, -math.inf, 1e308, -0.0]),
        lambda: chr(rng.choice([0xD800, 0xDFFF, 0, 0x2028])) + "x",
        lambda: _BadStr(rng.choice([" ", "a", "b\x00"])),
        lambda: _Lt(rng.choice("abc")),
        lambda: rdflib.URIRef(f"urn:x:{rng.randrange(9)}"),
        lambda: _Opaque(),
        lambda: _Hostile(),
        lambda: (i for i in range(1)),
        lambda: _Plain.A,
        lambda: _Int.ONE,
        lambda: _cycle(),
        lambda: _deeper_cycle(),
        lambda: _deep(rng.choice(DEEP_KINDS), rng.choice([199, 200, 201, 5000])),
        lambda: _BadMapping(k=1),
        lambda: rng.randint(-5, 5),
    ]
    return rng.choice(choices)()


def _hostile_value(rng: random.Random, depth: int = 0) -> Any:
    if depth >= 3 or rng.random() < 0.45:
        return _hostile_leaf(rng)
    items = [_hostile_value(rng, depth + 1) for _ in range(rng.randint(0, 3))]
    shape = rng.choice(["list", "tuple", "dict", "hdict", "hlist", "set"])
    with contextlib.suppress(Exception):
        if shape == "list":
            return items
        if shape == "tuple":
            return tuple(items)
        if shape == "hlist":
            return HostileList(items)
        if shape == "dict":
            return {f"k{i}": v for i, v in enumerate(items)}
        if shape == "hdict":
            return HostileDict({HostileStr(f"k{i}"): v for i, v in enumerate(items)})
        return set(items)
    return items


SEEDS = range(200)
FIXED = [  # the deterministic cases the integer mutants must fail on, whatever the seed count
    1 << INT_BITS,
    -(1 << INT_BITS),
    {"k": [1 << (INT_BITS + 1)]},
    (1 << INT_BITS) - 1,
    1 << 2127,
]


def _sweep_one(tmp_path, value, limit):
    with digit_limit(limit):
        for route in ("attachment", "parameter"):
            outcomes = {}
            for kind, port in _ports(tmp_path / route).items():
                step, _ = make(port=port)
                if route == "attachment":
                    request = put({"b3": book("Three")}, attachments={"note": value})
                else:
                    request = put({"b3": book("Three")}, odd=value)
                before = json.loads(json.dumps(port.records)), port.trajectory()
                got = step.land(request)  # never raises
                assert isinstance(got, Landing | Refusal)
                if isinstance(got, Refusal):
                    assert (port.records, port.trajectory()) == before
                outcomes[kind] = got
            memory, stored = outcomes["memory"], outcomes["records"]
            assert type(memory) is type(stored), route
            if isinstance(memory, Refusal):
                assert memory == stored
            elif route == "attachment":
                kept = stored.process_records[-1].content
                again = contents_of(fresh(tmp_path / route / "r"))["note"]
                assert _same(again, kept), (again, kept)
                assert _only_builtins(again)


def _same(a: Any, b: Any) -> bool:
    """Structural equality, type-exact, that reads a NaN as equal to a NaN and keeps the sign of a zero (the
    store gives both back as they were): through lists, tuples, dicts, sets and frozensets."""
    t = type(a)
    if t is not type(b):
        return False
    if t is float:
        if math.isnan(a) or math.isnan(b):
            return math.isnan(a) and math.isnan(b)
        return a == b and math.copysign(1.0, a) == math.copysign(1.0, b)
    if t in (list, tuple):
        return len(a) == len(b) and all(_same(x, y) for x, y in zip(a, b, strict=True))
    if t is dict:
        return a.keys() == b.keys() and all(_same(a[k], b[k]) for k in a)
    if t in (set, frozenset):
        rest = list(b)
        for x in a:
            match = next((i for i, y in enumerate(rest) if _same(x, y)), None)
            if match is None:
                return False
            rest.pop(match)
        return not rest
    return a == b


def _only_builtins(value: Any) -> bool:
    t = type(value)
    if value is None or t in (bool, int, float, str, bytes):
        return True
    if t in (list, tuple, set, frozenset):
        return all(_only_builtins(v) for v in value)
    if t is dict:
        return all(_only_builtins(k) and _only_builtins(v) for k, v in value.items())
    return False


@pytest.mark.parametrize("limit", LIMITS)
@pytest.mark.parametrize("index", range(len(FIXED)))
def test_the_fixed_integer_cases_under_every_digit_limit(tmp_path, limit, index):
    _sweep_one(tmp_path, FIXED[index], limit)


FAST_SEEDS = 40  # always run; the rest run under scripts/check.sh --full


def _sweep(tmp_path, seeds):
    for seed in seeds:
        rng = random.Random(seed)
        value = _hostile_value(rng)
        limit = LIMITS[seed % len(LIMITS)]
        _sweep_one(tmp_path / str(seed), value, limit)


def test_hostile_values_never_make_the_step_raise_and_both_ports_agree(tmp_path):
    _sweep(tmp_path, SEEDS[:FAST_SEEDS])


def test_sweep_seed_127_a_bare_nan_lands_and_reads_back_alike(tmp_path):
    """The gate's one failure under --full: seed 127's value is a bare NaN, which lands and reads back as a NaN;
    the sweep compared it with `==` (nan != nan). Pinned here so the fast tier runs it."""
    value = _hostile_value(random.Random(127))
    assert isinstance(value, float) and math.isnan(value)
    _sweep_one(tmp_path, value, LIMITS[127 % len(LIMITS)])


@pytest.mark.parametrize("value", [float("nan"), [float("nan"), -0.0], {"k": (float("nan"), 0.0)}])
def test_a_nan_or_a_signed_zero_lands_and_reads_back_alike(tmp_path, value):
    _sweep_one(tmp_path, value, LIMITS[0])


@pytest.mark.skipif(
    os.environ.get("BYOO_FULL") != "1",
    reason="slow (the other 160 seeds): run with scripts/check.sh --full (BYOO_FULL=1)",
)
def test_hostile_values_never_make_the_step_raise_at_every_seed(tmp_path):
    _sweep(tmp_path, SEEDS[FAST_SEEDS:])


# the boundary: after the copy, the step reads only the copy


def _function(tree: ast.Module, cls: str, name: str) -> ast.FunctionDef:
    (klass,) = [n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == cls]
    (fn,) = [n for n in klass.body if isinstance(n, ast.FunctionDef) and n.name == name]
    return fn


@pytest.mark.parametrize("name", ["land", "trial"])
def test_the_step_reads_only_the_canonical_copy_after_its_boundary(name):
    tree = ast.parse((ROOT / "src" / "byoo" / "step" / "step.py").read_text(encoding="utf-8"))
    fn = _function(tree, "Step", name)
    body = [
        n for n in fn.body if not (isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant))
    ]
    first, second, third = body[:3]
    # copied = _canonical_request(request)
    assert isinstance(first, ast.Assign) and [t.id for t in first.targets] == ["copied"]
    assert isinstance(first.value, ast.Call) and first.value.func.id == "_canonical_request"
    assert [a.id for a in first.value.args] == ["request"]
    # if isinstance(copied, Refusal): return copied
    assert isinstance(second, ast.If) and isinstance(second.body[0], ast.Return)
    # request = copied
    assert isinstance(third, ast.Assign) and [t.id for t in third.targets] == ["request"]
    assert isinstance(third.value, ast.Name) and third.value.id == "copied"
    # nothing before the boundary keeps the original, and nothing rebinds `request` after it
    for node in body[3:]:
        for sub in ast.walk(node):
            if isinstance(sub, ast.Name) and isinstance(sub.ctx, ast.Store):
                assert sub.id != "request"


def test_every_port_write_in_the_landing_path_reads_from_request_after_the_boundary():
    """`_landed`, `_declaration`, `_second_act`, `_admit` and `_run` take `request` as their argument, the
    rebound copy; none of them is handed the original another way."""
    tree = ast.parse((ROOT / "src" / "byoo" / "step" / "step.py").read_text(encoding="utf-8"))
    fn = _function(tree, "Step", "land")
    for sub in ast.walk(fn):
        if isinstance(sub, ast.Call) and isinstance(sub.func, ast.Attribute):
            for arg in sub.args:
                if isinstance(arg, ast.Attribute) and isinstance(arg.value, ast.Name):
                    assert arg.value.id != "trial" or arg.attr != "params"


def test_a_mapping_that_is_not_a_dict_is_refused_on_both_ports(tmp_path):
    import types

    request = put({"b3": book("Three")}, attachments={"note": types.MappingProxyType({"a": 1})})
    assert (
        _refusal_text_on_both(tmp_path, request)
        == "a mapping that is not a dict (kind mappingproxy): pass a dict"
    )


def test_the_copy_is_iterative_it_needs_no_stack_for_depth(tmp_path):
    """With the recursion limit just above what the step itself uses, a 200-deep content still lands on the
    in-memory port: the copy holds its own stack."""
    import inspect

    content = _deep("list", 200)
    step, port = make()
    limit = sys.getrecursionlimit()
    sys.setrecursionlimit(len(inspect.stack(0)) + 120)
    try:
        got = step.land(put({"b3": book("Three")}, attachments={"note": content}))
    finally:
        sys.setrecursionlimit(limit)
    assert isinstance(got, Landing)
    assert port.process_records()[0].content == content


def test_a_name_that_is_a_str_subclass_is_refused(tmp_path):
    request = Request(
        "put", "Kim", "keeper", {_Lt("note"): "n"}, {_Lt("books"): {"b3": book("Three")}}
    )
    assert _refusal_on_both(tmp_path, request) == (
        RefusalKind.DECLARATION_UNMET,
        subclass_wording("a name", "str", "_Lt"),
        "the attachments of action `put`",
    )
    request = Request("put", "Kim", "keeper", {}, {_Lt("books"): {"b3": book("Three")}})
    assert _refusal_on_both(tmp_path / "p", request) == (
        RefusalKind.DECLARATION_UNMET,
        subclass_wording("a name", "str", "_Lt"),
        "the parameters of action `put`",
    )


def test_a_name_that_is_not_a_text_is_refused_on_both_ports(tmp_path):
    got = set()
    for port in _ports(tmp_path).values():
        step, _ = make(port=port)
        refusal = step.land(Request("put", "Kim", "keeper", {}, {"books": {}, 3: "x"}))
        assert isinstance(refusal, Refusal) and refusal.kind is RefusalKind.DECLARATION_UNMET
        got.add((refusal.found, refusal.where))
    assert got == {
        (
            "a name that is not a text, or a mapping that cannot be read",
            "the parameters of action `put`",
        )
    }


# ---- round 6: the request's own mappings, NaN keys, the trial's parameters, every binding form ----------

import dataclasses as _dataclasses
import inspect as _inspect
import textwrap as _textwrap
import types as _types


def _never_raises(call, *args):
    try:
        return call(*args)
    except Exception as err:  # noqa: BLE001
        pytest.fail(f"step.land raised {type(err).__name__}")


def _refusal_on_both(tmp_path, request, trial_of=None):
    got = set()
    for kind, port in _ports(tmp_path).items():
        step, _ = make(port=port)
        before = json.loads(json.dumps(port.records)), port.trajectory(), port.process_records()
        trial = trial_of(step) if trial_of else None
        args = (request, trial) if trial is not None else (request,)
        refusal = _never_raises(step.land, *args)
        assert isinstance(refusal, Refusal), (kind, refusal)
        assert (port.records, port.trajectory(), port.process_records()) == before
        got.add((refusal.kind, refusal.found, refusal.where))
    assert not (tmp_path / "r").exists() or list((tmp_path / "r").iterdir()) == []
    (one,) = got
    return one


def test_attachment_names_that_would_collide_are_refused_as_subclasses(tmp_path):
    request = Request(
        "put", "Kim", "keeper", {_Twin("note"): "first", "note": "second"}, {"books": {}}
    )
    assert _refusal_on_both(tmp_path, request) == (
        RefusalKind.DECLARATION_UNMET,
        subclass_wording("a name", "str", "_Twin"),
        "the attachments of action `put`",
    )


def test_parameter_names_that_would_collide_are_refused_as_subclasses(tmp_path):
    request = Request(
        "put", "Kim", "keeper", {}, {"books": {}, _Twin("books"): {"b3": book("Three")}}
    )
    assert _refusal_on_both(tmp_path, request) == (
        RefusalKind.DECLARATION_UNMET,
        subclass_wording("a name", "str", "_Twin"),
        "the parameters of action `put`",
    )


class _Counting(collections.abc.Mapping):
    calls = 0

    def __init__(self, data):
        self.data = data

    def __getitem__(self, key):
        type(self).calls += 1
        return self.data[key]

    def __iter__(self):
        type(self).calls += 1
        return iter(self.data)

    def __len__(self):
        type(self).calls += 1
        return len(self.data)

    def items(self):
        type(self).calls += 1
        return self.data.items()


@pytest.mark.parametrize("where", ["attachments", "parameters"])
@pytest.mark.parametrize(
    "make_mapping", [_types.MappingProxyType, _Counting], ids=["proxy", "counting"]
)
def test_a_request_mapping_that_is_not_a_dict_is_refused_and_never_read(
    tmp_path, where, make_mapping
):
    _Counting.calls = 0
    if where == "attachments":
        request = Request("put", "Kim", "keeper", make_mapping({"note": "n"}), {"books": {}})
    else:
        request = Request("put", "Kim", "keeper", {}, make_mapping({"books": {}}))
    assert _refusal_on_both(tmp_path, request) == (
        RefusalKind.DECLARATION_UNMET,
        "a mapping that is not a dict: pass a dict",
        f"the {where} of action `put`",
    )
    assert _Counting.calls == 0


def _trial_with(params):
    def made(step):
        trial = step.trial(put({"b3": book("Three")}))
        assert not isinstance(trial, Refusal)
        return _dataclasses.replace(trial, params=params)

    return made


def test_a_trial_whose_parameters_are_a_hostile_dict_is_read_as_a_dict(tmp_path):
    for kind, port in _ports(tmp_path).items():
        step, _ = make(port=port)
        trial = _trial_with(HostileDict({"books": {"b3": book("Three")}}))(step)
        got = _never_raises(step.land, put({"b3": book("Three")}), trial)
        assert isinstance(got, Landing), kind


def test_a_trial_whose_hostile_parameters_differ_is_not_a_trial_of_the_request(tmp_path):
    request = put({"b3": book("Three")})
    kind, _, _ = _refusal_on_both(tmp_path, request, _trial_with(HostileDict({"books": {}})))
    assert kind is RefusalKind.PLAN_WITHOUT_PERSON


def test_a_trial_whose_parameters_are_not_a_dict_is_refused(tmp_path):
    request = put({"b3": book("Three")})
    trial_of = _trial_with(_types.MappingProxyType({"books": {"b3": book("Three")}}))
    assert _refusal_on_both(tmp_path, request, trial_of) == (
        RefusalKind.DECLARATION_UNMET,
        "a mapping that is not a dict: pass a dict",
        "the trial's parameters of action `put`",
    )


def _two_nan_tuple_keys() -> dict:
    out = {}
    for i in (1, 2):
        out[(1, float("nan"))] = i
    return out


NAN_WORDING = "a NaN in a mapping key or a set element (it does not read back as itself)"
NAN_CASES = {
    "two NaN keys": lambda: {math.nan: 1, float("nan"): 2},
    "one NaN key": lambda: {math.nan: 1},
    "NaN inside a tuple key": lambda: _two_nan_tuple_keys(),
    "a NaN element": lambda: {math.nan, 1},
    "a NaN in a frozenset": lambda: frozenset({float("nan")}),
    "nested": lambda: [{"k": {frozenset({(math.nan,)})}}],
}


@pytest.mark.parametrize("label", list(NAN_CASES))
def test_a_nan_key_or_element_is_refused_on_both_ports(tmp_path, label):
    request = put({"b3": book("Three")}, attachments={"note": NAN_CASES[label]()})
    assert _refusal_on_both(tmp_path, request) == (
        RefusalKind.DECLARATION_UNMET,
        NAN_WORDING,
        "attachment `note` of action `put`",
    )


def test_a_nan_value_still_lands(tmp_path):
    land_both(tmp_path / "r", {"k": math.nan, "l": [math.nan, math.nan]})
    got = contents_of(fresh(tmp_path / "r"))["note"]
    assert math.isnan(got["k"]) and all(math.isnan(v) for v in got["l"]) and len(got["l"]) == 2


# every binding form of `request` after the boundary is caught


def _binds(fn: ast.AST, name: str) -> list[str]:
    """Every way `fn` (any nesting) binds or unbinds `name` after its first three statements."""
    found = []
    body = [
        n for n in fn.body if not (isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant))
    ]
    for node in body[3:]:
        for sub in ast.walk(node):
            if (
                isinstance(sub, ast.Name)
                and sub.id == name
                and isinstance(sub.ctx, ast.Store | ast.Del)
            ):
                found.append(type(sub.ctx).__name__)
            elif isinstance(sub, ast.ExceptHandler) and sub.name == name:
                found.append("except")
            elif isinstance(sub, ast.MatchAs | ast.MatchStar) and sub.name == name:
                found.append("match")
            elif isinstance(sub, ast.MatchMapping) and sub.rest == name:
                found.append("match rest")
            elif isinstance(sub, ast.alias) and (sub.asname or sub.name.split(".")[0]) == name:
                found.append("import")
            elif (
                isinstance(sub, ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef)
                and sub.name == name
            ):
                found.append("def")
            elif isinstance(sub, ast.Global | ast.Nonlocal) and name in sub.names:
                found.append("global")
            elif isinstance(sub, ast.arg) and sub.arg == name:
                found.append("argument")
    return found


@pytest.mark.parametrize("name", ["land", "trial"])
def test_nothing_after_the_boundary_binds_request_in_any_form(name):
    tree = ast.parse((ROOT / "src" / "byoo" / "step" / "step.py").read_text(encoding="utf-8"))
    assert _binds(_function(tree, "Step", name), "request") == []


PLANTED = {
    "assign": "request = 1",
    "except": "try:\n    pass\nexcept Exception as request:\n    pass",
    "match": "match 1:\n    case int() as request:\n        pass",
    "match star": "match []:\n    case [*request]:\n        pass",
    "match rest": "match {}:\n    case {**request}:\n        pass",
    "import": "import json as request",
    "import plain": "import request",
    "with": "with open('x') as request:\n    pass",
    "for": "for request in ():\n    pass",
    "walrus": "(request := 1)",
    "del": "del request",
    "nested": "def inner():\n    nonlocal request\n    request = 2",
    "nested argument": "lambda request: request",
    "def": "def request():\n    pass",
    "augmented": "request += 1",
    "tuple target": "a, request = 1, 2",
}


@pytest.mark.parametrize("label", list(PLANTED))
def test_the_binding_check_catches_each_planted_form(label):
    source = _textwrap.dedent(_inspect.getsource(step_module.Step.land))
    lines = source.splitlines()
    (at,) = [i for i, line in enumerate(lines) if line.strip() == "request = copied"]
    indent = lines[at][: len(lines[at]) - len(lines[at].lstrip())]
    planted = [indent + line for line in PLANTED[label].splitlines()]
    fn = ast.parse("\n".join([*lines[: at + 1], *planted, *lines[at + 1 :]])).body[0]
    assert _binds(fn, "request"), label


@pytest.mark.parametrize(
    ("term", "kind"),
    [
        (rdflib.Literal("lit", lang="en"), "Literal"),
        (rdflib.Literal(5), "Literal"),
        (rdflib.URIRef("urn:x"), "URIRef"),
        (rdflib.BNode("b0"), "BNode"),
        (rdflib.RDF.type, "URIRef"),
    ],
)
def test_an_rdflib_term_is_refused_naming_the_field(tmp_path, term, kind):
    """A term's language and datatype would be lost: the caller encodes the term explicitly."""
    request = put({"b3": book("Three")}, attachments={"note": [term]})
    assert _refusal_text_on_both(tmp_path, request) == subclass_wording(
        "attachment `note`", "str", kind
    )


def test_nan_and_infinity_are_written_as_json_does(tmp_path):
    land_both(tmp_path / "r", [math.nan, math.inf, -math.inf])
    assert _written_content(tmp_path / "r") == "[NaN,Infinity,-Infinity]"


# ---- scalar subclasses: refused, the one behaviour (the ACE's final ruling) ---------------------------


class _S(str):
    pass


class _I(int):
    pass


class _F(float):
    pass


class _B(bytes):
    pass


SCALAR_SUBCLASSES = {
    "str subclass": (_S("t"), "t", "_S", "str"),
    "int subclass": (_I(3), 3, "_I", "int"),
    "float subclass": (_F(2.5), 2.5, "_F", "float"),
    "bytes subclass": (_B(b"b"), b"b", "_B", "bytes"),
    "URIRef": (rdflib.URIRef("urn:x"), "urn:x", "URIRef", "str"),
    "Literal": (rdflib.Literal("lit", lang="en"), "lit", "Literal", "str"),
}
STILL_LAND = {
    "IntEnum member": (_Int.ONE, 1),
    "StrEnum member": (_Str.A, "a text"),
    "bool": (True, True),
    "exact str": ("plain", "plain"),
    "exact int": (4, 4),
    "exact float": (0.5, 0.5),
    "exact bytes": (b"x", b"x"),
}


@pytest.mark.parametrize("label", ["str subclass"])
def test_a_scalar_subclass_is_refused_on_both_ports(tmp_path, label):
    _, _, kind, base = SCALAR_SUBCLASSES[label]
    request = put({"b3": book("Three")}, attachments={"note": [SCALAR_SUBCLASSES[label][0]]})
    assert _refusal_text_on_both(tmp_path, request) == subclass_wording(
        "attachment `note`", base, kind
    )


def test_the_scalar_subclass_rule_has_no_switch():
    """One behaviour: no policy to flip and no converting path for a scalar subclass."""
    module = _canonical_module()
    assert not hasattr(module, "SCALAR_SUBCLASS_POLICY")
    for value, _, _, _ in SCALAR_SUBCLASSES.values():
        with pytest.raises(module.Uncopyable):
            module.canonical(value)


@pytest.mark.parametrize("label", list(STILL_LAND))
def test_enum_members_bool_and_exact_builtins_land_and_read_back(tmp_path, label):
    value, plain = STILL_LAND[label]
    for port in _ports(tmp_path).values():
        step, _ = make(port=port)
        got = step.land(put({"b3": book("Three")}, attachments={"note": [value]}))
        assert isinstance(got, Landing), label
    assert same(contents_of(fresh(tmp_path / "r"))["note"], [plain])


# ---- round 7: scalar subclasses refused at every level, the field named --------------------------------


def test_a_bytes_subclass_is_refused(tmp_path):
    request = put({"b3": book("Three")}, attachments={"note": _Bytes(b"ab")})
    assert _refusal_text_on_both(tmp_path, request) == subclass_wording(
        "attachment `note`", "bytes", "_Bytes"
    )


LEVELS = {
    "content": lambda v: ({"note": v}, {}),
    "nested content": lambda v: ({"note": [{"k": (1, [v])}]}, {}),
    "a dict key": lambda v: ({"note": {v: 1}}, {}),
    "a set element": lambda v: ({"note": {v}}, {}),
    "a frozenset element": lambda v: ({"note": frozenset({v})}, {}),
    "a parameter": lambda v: ({}, {"odd": v}),
    "a nested parameter": lambda v: ({}, {"odd": {"k": [v]}}),
}


@pytest.mark.parametrize("level", ["a dict key"])
def test_a_scalar_subclass_is_refused_at_every_level(tmp_path, level):
    attachments, params = LEVELS[level](_S("t"))
    request = put({"b3": book("Three")}, attachments=attachments, **params)
    field = "attachment `note`" if attachments else "parameter `odd`"
    assert _refusal_text_on_both(tmp_path, request) == subclass_wording(field, "str", "_S")


@pytest.mark.parametrize("level", ["content", "a parameter"])
def test_a_content_and_a_parameter_ask_the_shared_rule_of_a_scalar_subclass(
    tmp_path, level, monkeypatch
):
    module = _canonical_module()
    asked = []
    real = module.scalar_subclass_refusal

    def spy(t, base):
        asked.append(t)
        return real(t, base)

    monkeypatch.setattr(module, "scalar_subclass_refusal", spy)
    attachments, params = LEVELS[level](_S("t"))
    _refusal_text_on_both(tmp_path, put({"b3": book("Three")}, attachments=attachments, **params))
    assert _S in asked, asked


def _at_level(level):
    attachments, params = LEVELS[level](_S("t"))
    return (
        (attachments["note"], "str", "_S", False)
        if attachments
        else (params["odd"], "str", "_S", True)
    )


SCALAR_CASES = {  # value, base kind, kind, whether a parameter: every value of the three tests above
    **{
        f"hostile {k}": lambda k=k: (_hostile_values()[k][0], *HOSTILE_SCALARS[k], False)
        for k in HOSTILE_SCALARS
    },
    **{
        k: lambda k=k: (
            [SCALAR_SUBCLASSES[k][0]],
            SCALAR_SUBCLASSES[k][3],
            SCALAR_SUBCLASSES[k][2],
            False,
        )
        for k in SCALAR_SUBCLASSES
    },
    **{f"at {k}": lambda k=k: _at_level(k) for k in LEVELS},
}


@pytest.mark.parametrize("case", SCALAR_CASES)
def test_the_shared_copy_refuses_every_scalar_subclass_naming_its_kind(case):
    value, base, kind, params = SCALAR_CASES[case]()
    module = _canonical_module()
    with pytest.raises(module.Uncopyable) as caught:
        module.canonical(value, params=params)
    assert caught.value.found_at("field") == subclass_wording("field", base, kind)


def test_a_scalar_subclass_in_a_trials_parameters_is_refused(tmp_path):
    request = put({"b3": book("Three")})
    trial_of = _trial_with({"books": {"b3": book("Three")}, "odd": _I(1)})
    assert _refusal_on_both(tmp_path, request, trial_of) == (
        RefusalKind.DECLARATION_UNMET,
        subclass_wording("parameter `odd`", "int", "_I"),
        "parameter `odd` of action `put`",
    )


def test_the_records_port_refuses_a_scalar_subclass_given_directly(tmp_path):
    port = RecordsTrialPort(store_at(tmp_path / "r"), stage="")
    record = ProcessRecord("note", [_F(1.5)], "put", "Kim", "keeper", AT)
    entry = TrajectoryEntry("put", "Kim", "keeper", None, AT, ("note",))
    with pytest.raises(Refused) as caught:
        port.replace(port.copy(), [record], entry)
    assert caught.value.found == subclass_wording("Attached field `content`", "float", "_F")
    assert not (tmp_path / "r").exists() or list((tmp_path / "r").iterdir()) == []


def test_a_long_kind_name_is_bounded_in_the_refusal(tmp_path):
    long_kind = type("K" * 5000, (str,), {})
    request = put({"b3": book("Three")}, attachments={"note": long_kind("x")})
    found = _refusal_text_on_both(tmp_path, request)
    assert len(found) < 300 and found.startswith("attachment `note`: a str subclass (kind KKK")


@pytest.mark.parametrize("value", [_Int.ONE, _Str.A, True, False, "s", 1, 1.5, b"b"])
def test_enum_members_bool_and_exact_builtins_still_land_at_every_level(tmp_path, value):
    for level, build in LEVELS.items():
        if level in ("a parameter", "a nested parameter") and type(value) is bytes:
            continue
        attachments, params = build(value)
        for kind, port in _ports(tmp_path / level).items():
            step, _ = make(port=port)
            got = step.land(put({"b3": book("Three")}, attachments=attachments, **params))
            assert isinstance(got, Landing), (level, kind)


# ---- no refusal text is unbounded: the expiry named by kind, never repr (the ACE's expiry round) ---------

TEXT_BOUND = 4000  # round 9: the clamp at Refusal construction (evidence in docs/records-store.md)
TEN_MILLION = "x" * sizes.HUGE_TEXT
HOSTILE_PIECES = {
    "huge int": 1 << 20000,
    "ten-million-character str": TEN_MILLION,
    "deep": None,  # built per use: _deep("list", 10_000)
    "a million items": None,  # built per use: list(range(1_000_000))
    "a hundred thousand entries": None,  # built per use
}


def _hostile_piece(label):
    if label == "deep":
        return _deep("list", 10_000)
    if label == "a million items":
        return list(range(1_000_000))
    if label == "a hundred thousand entries":
        return {str(i): i for i in range(100_000)}
    return HOSTILE_PIECES[label]


def _bounded(refusal, context, name=None):
    assert isinstance(refusal, Refusal), context
    for part in (refusal.found, refusal.where, refusal.required):
        assert isinstance(part, str) and len(part) <= TEXT_BOUND, (context, len(part), part[:120])
    if name is not None:  # (`formatter_spy` on) the refusal names `name` as the formatter wrote it
        assert shown_through_formatter(refusal.where, name), (context, ascii(refusal.where[:200]))


def _bounded_on_both(tmp_path, request, step_of=None, name=None):
    """`request` is refused by land and by trial on both ports, every text at most TEXT_BOUND characters (and,
    `name` given, named in the refusal's place only as the formatter wrote it)."""
    for kind, port in _ports(tmp_path).items():
        step = step_of(port) if step_of else make(port=port)[0]
        _bounded(_never_raises(step.land, request), (kind, "land"), name)
        _bounded(_never_raises(step.trial, request), (kind, "trial"), name)


LONG_NAME = "n" * sizes.HUGE_TEXT


@pytest.mark.parametrize(("label", "given", "text"), CAUSES, ids=[c[0] for c in CAUSES])
@pytest.mark.parametrize("variant", ["as is", "hostile sibling", "long name"])
def test_no_refusal_text_is_longer_than_the_bound_for_any_cause(
    tmp_path, label, given, text, variant
):
    given = dict(given)
    attachments = dict(given.pop("attachments", {}))
    if given.pop("deep", False):
        attachments = {"note": _deep("list", 201)}
    if variant == "hostile sibling":
        attachments["stamp"] = TEN_MILLION
    if variant == "long name":
        attachments = {(LONG_NAME if k == "note" else k): v for k, v in attachments.items()}
        given = {(LONG_NAME if k == "odd" else k): v for k, v in given.items()}
    _bounded_on_both(tmp_path, put({"b3": book("Three")}, attachments=attachments, **given))


SHOWN_PIECES = ["ten-million-character str"]
"""The hostile piece the long name's site runs: the name is shown by the formatter whatever the piece; the other
pieces reach a check of their own (a number too long, a value nested too deeply) that `CAUSES` runs with the
long name, or the same check of kinds as this one."""


@pytest.mark.parametrize("label", SHOWN_PIECES)
def test_a_hostile_value_under_a_long_name_is_refused_with_bounded_text(
    tmp_path, monkeypatch, label
):
    value = [_hostile_piece(label), _Opaque()]
    formatter_spy(monkeypatch)
    request = put({"b3": book("Three")}, attachments={LONG_NAME: value})
    _bounded_on_both(tmp_path, request, name=LONG_NAME)
    _bounded_on_both(
        tmp_path / "p", put({"b3": book("Three")}, **{LONG_NAME: value}), name=LONG_NAME
    )


def _waiver_world(port):
    kit = _waiver_kit()
    step, _, _, _ = kit.world(kit.with_rules(kit.SOURCES["lab"]), port=port)
    return step


def _waiver_ports(tmp_path):
    seed = {"b1": {"type": "book"}, "b2": {"type": "book"}}
    return {
        "memory": InMemoryTrialPort(stage="", records=json.loads(json.dumps(seed))),
        "records": RecordsTrialPort(
            store_at(tmp_path / "r"), stage="", records=json.loads(json.dumps(seed))
        ),
    }


def _waiver_refusals(tmp_path, request):
    got = {}
    for kind, port in _waiver_ports(tmp_path).items():
        step = _waiver_world(port)
        for how in ("land", "trial"):
            refusal = _never_raises(getattr(step, how), request)
            _bounded(refusal, (kind, how))
            if (
                how == "land"
            ):  # a waive action is not declared to support trials: its trial is refused first
                got[(kind, how)] = refusal
    return got


EXPIRIES = {
    "ten-million-character str": (
        TEN_MILLION,
        f'a str of {sizes.HUGE_TEXT} characters (first 40 shown: "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx")',
    ),
    "short words": ("next week", 'the str "next week"'),
    "control characters": ("a\x00b\u2028", 'the str "a\\u0000b\\u2028"'),
    "a long run of escapes": ("\x00" * 1000, None),
    "int": (1 << 60, "the int 1152921504606846976"),
    "int over 64 bits": (1 << 1000, "an int of 1001 bits"),
    "float": (2.5, "the float 2.5"),
    "bool": (True, "the bool True"),
    "list": ([1] * 1_000_000, "a list of 1000000 items"),
    "dict": ({str(i): i for i in range(100_000)}, "a dict of 100000 entries"),
    "tuple": ((1, 2), "a tuple of 2 items"),
    "frozenset": (frozenset({1}), "a frozenset of 1 items"),
    "bytes": (b"\x00" * sizes.LONG_TEXT, f"bytes of {sizes.LONG_TEXT} bytes"),
    "deep": (_deep("list", 150), "a list of 1 items"),
}


@pytest.mark.parametrize("label", list(EXPIRIES))
def test_a_malformed_expiry_is_named_by_its_kind_in_a_bounded_form(tmp_path, label):
    kit = _waiver_kit()
    expiry, shown = EXPIRIES[label]
    request = kit.waive(kit.rule_of("flag"), "b1", expiry=expiry)
    got = _waiver_refusals(tmp_path, request)
    founds = {r.found for r in got.values()}
    assert len(founds) == 1
    (found,) = founds
    assert all(r.cause == "waiver-expiry-malformed" for r in got.values())
    if shown is not None:
        assert found == (
            f"expiry `{kit.EXP}` {shown}, which is not an ISO 8601 time with a UTC offset"
        )


def test_an_expired_expiry_is_named_by_its_kind(tmp_path):
    kit = _waiver_kit()
    got = _waiver_refusals(tmp_path, kit.waive(kit.rule_of("flag"), "b1", expiry=kit.EARLIER))
    (found,) = {r.found for r in got.values()}
    assert found == (
        f'expiry `{kit.EXP}` the str "{kit.EARLIER}", at or before the landing\'s time {kit.AT}'
    )


@pytest.mark.parametrize("label", list(HOSTILE_PIECES))
def test_a_waiver_naming_no_finding_names_its_parameters_in_a_bounded_form(tmp_path, label):
    kit = _waiver_kit()
    piece = _hostile_piece(label)
    request = kit.waive(None, None)
    request = Request(
        request.action,
        request.actor,
        request.role,
        request.attachments,
        {kit.RULE_P: piece, kit.RECORD_P: [TEN_MILLION]},
    )
    for refusal in _waiver_refusals(tmp_path, request).values():
        assert TEN_MILLION[:100] not in refusal.found


def test_the_waiver_records_messages_name_a_time_by_its_kind():
    kit = _waiver_kit()
    with pytest.raises(ValueError) as caught:
        kit.Waiver("c", "s", "known", "Kim", TEN_MILLION)
    assert len(str(caught.value)) <= TEXT_BOUND
    assert str(caught.value) == (
        f'at a str of {sizes.HUGE_TEXT} characters (first 40 shown: "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx") is not an ISO 8601 time'
    )
    with pytest.raises(ValueError) as caught:
        kit.Waiver("c", "s", "known", "Kim", "2027-01-01T00:00:00")
    assert str(caught.value) == 'at the str "2027-01-01T00:00:00" carries no UTC offset'


@pytest.mark.parametrize("where", ["attachment", "parameter"])
def test_a_scalar_subclass_under_a_long_name_shows_the_name_bounded(tmp_path, where):
    given = {"attachments": {LONG_NAME: _S("t")}} if where == "attachment" else {LONG_NAME: _S("t")}
    request = put({"b3": book("Three")}, **given)
    assert _refusal_text_on_both(tmp_path, request) == subclass_wording(
        f"{where} `{'n' * 1000}... ({sizes.HUGE_TEXT} characters)`", "str", "_S"
    )


# ---- round 9: one choke point: every Refusal's text bounded at construction ----------------------------

import ant_entry.pairing as _ant_pairing

BIG = "y" * sizes.HUGE_TEXT
NAME_SHOWN = 1000


def _clamped(text: str) -> str:
    return f"{text[: TEXT_BOUND - 100]}... (first {TEXT_BOUND - 100} shown, {len(text)} characters)"


def _shown_name(name: str) -> str:
    return name if len(name) <= NAME_SHOWN else f"{name[:NAME_SHOWN]}... ({len(name)} characters)"


def _strings(x, depth=0):
    """Every string anywhere in `x` (keys, values, elements, dataclass fields), nested."""
    assert depth < 300
    if isinstance(x, str):
        yield x
    elif isinstance(x, dict):
        for k, v in x.items():
            yield from _strings(k, depth + 1)
            yield from _strings(v, depth + 1)
    elif isinstance(x, (list, tuple, set, frozenset)):
        for v in x:
            yield from _strings(v, depth + 1)
    elif _dataclasses.is_dataclass(x) and not isinstance(x, type):
        for f in _dataclasses.fields(x):
            yield from _strings(getattr(x, f.name), depth + 1)


def _all_bounded(refusal, context=None):
    assert isinstance(refusal, Refusal), (context, refusal)
    for name in ("found", "where", "required", "cause", "detail"):
        for text in _strings(getattr(refusal, name)):
            assert len(text) <= TEXT_BOUND, (context, name, len(text), text[:100])


@_dataclasses.dataclass(frozen=True)
class _Evidence:
    rule: str
    seen: tuple


_Point = collections.namedtuple("_Point", "label value")


def test_the_refusal_type_carries_the_bound():
    from byoo.process import refusal as refusal_module

    assert getattr(refusal_module, "REFUSAL_TEXT_BOUND", None) == TEXT_BOUND


def test_a_refusal_built_with_huge_texts_anywhere_is_bounded_at_construction():
    detail = {
        BIG: [BIG, (BIG, {BIG}), frozenset({BIG})],
        "point": _Point(BIG, [BIG]),
        "evidence": _Evidence(BIG, (BIG, 1)),
    }
    got = Refusal(RefusalKind.DECLARATION_UNMET, BIG, BIG, BIG, cause=BIG, detail=detail)
    _all_bounded(got)
    assert got.found == got.where == got.required == got.cause == _clamped(BIG)
    assert got.detail["point"] == _Point(_clamped(BIG), [_clamped(BIG)])
    assert type(got.detail["point"]) is _Point
    assert got.detail["evidence"] == _Evidence(_clamped(BIG), (_clamped(BIG), 1))
    assert got.detail[_clamped(BIG)][1] == (_clamped(BIG), {_clamped(BIG)})
    again = _dataclasses.replace(got, found=BIG + "z", detail=[BIG])
    _all_bounded(again)
    assert again.found == _clamped(BIG + "z")
    _all_bounded(Refusal(RefusalKind.NOT_PERMITTED, "f", "w", "r", detail=BIG))


def test_a_refusal_with_real_texts_is_unchanged():
    ant = sorted(set(_strings(_ant_pairing.ONTOLOGY)) | set(_strings(_ant_pairing.DOMAIN)), key=len)
    longest = ant[-1]
    names = [t for t in ant if " " not in t]
    detail = {"names": tuple(names), "longest": longest}
    got = Refusal(
        RefusalKind.NOT_ADMISSIBLE, longest, names[-1], "r" * 260, cause="c", detail=detail
    )
    assert (got.found, got.where, got.required) == (longest, names[-1], "r" * 260)
    assert got.detail == detail and got.detail["names"] is detail["names"]
    member = RefusalKind.NOT_PERMITTED
    assert Refusal(member, "f", "w", "r", detail=member).detail is member


def test_a_real_name_up_to_the_shown_length_passes_through_a_refusal_intact(tmp_path):
    name = "n" * NAME_SHOWN
    got = set()
    for port in _ports(tmp_path).values():
        step, _ = make(port=port)
        refusal = step.land(put({"b3": book("Three")}, attachments={name: "fine"}))
        assert isinstance(refusal, Refusal)
        got.add((refusal.found, refusal.detail))
    assert got == {(f"attachment `{name}`, which `put` does not declare", name)}


SITES = [
    "content",
    "parameter",
    "attachment name",
    "parameter name",
    "action",
    "actor",
    "role",
    "guidance",
]


def _site_request(site, value):
    base = put({"b3": book("Three")})
    fields = {
        "action": base.action,
        "actor": base.actor,
        "role": base.role,
        "attachments": dict(base.attachments),
        "params": dict(base.params),
    }
    if site == "content":
        fields["attachments"]["note"] = [value, _Opaque()]
    elif site == "parameter":
        fields["params"]["odd"] = value
    elif site == "attachment name":
        fields["attachments"][value if type(value) is str else BIG] = "fine"
    elif site == "parameter name":
        fields["params"][value if type(value) is str else BIG] = 1
    elif site in ("action", "actor", "role"):
        fields[site] = value
    else:
        return Request(**fields, guidance_version=value)
    return Request(**fields)


HOSTILE_FOR_SITES = {
    "ten-million str": BIG,
    "ten-million str subclass": _S(BIG),
    "huge int": 1 << 20000,
    "a million items": None,
    "deep": None,
}


def _site_value(label):
    if label == "a million items":
        return [BIG] * 3
    if label == "deep":
        return _deep("list", 10_000)
    return HOSTILE_FOR_SITES[label]


@pytest.mark.parametrize("label", list(HOSTILE_FOR_SITES))
@pytest.mark.parametrize("site", SITES)
def test_no_string_anywhere_in_a_refusal_exceeds_the_bound_at_any_site(tmp_path, site, label):
    request = _site_request(site, _site_value(label))
    for kind, port in _ports(tmp_path).items():
        step, _ = make(port=port)
        for how in ("land", "trial"):
            got = _never_raises(getattr(step, how), request)
            if isinstance(
                got, Refusal
            ):  # a request that lands or trials has no refusal text to bound
                _all_bounded(got, (kind, how, site, label))


WAIVER_SITES = ["rule", "record", "expiry", "justification", "rule and record"]


@pytest.mark.parametrize("label", list(HOSTILE_FOR_SITES))
@pytest.mark.parametrize("site", WAIVER_SITES)
def test_no_string_anywhere_in_a_waiver_refusal_exceeds_the_bound(tmp_path, site, label):
    kit = _waiver_kit()
    value = _site_value(label)
    rule, record = kit.rule_of("flag"), "b1"
    if site in ("rule", "rule and record"):
        rule = value
    if site in ("record", "rule and record"):
        record = value
    expiry = value if site == "expiry" else "not a time"
    justification = value if site == "justification" else "known"
    request = kit.waive(rule, record, justification=justification, expiry=expiry)
    for kind, port in _waiver_ports(tmp_path).items():
        step = _waiver_world(port)
        for how in ("land", "trial"):
            got = _never_raises(getattr(step, how), request)
            _all_bounded(got, (kind, how, site, label))


def test_a_long_action_is_shown_bounded_where_the_boundary_names_it(tmp_path):
    action = "a" * sizes.HUGE_TEXT
    request = Request(action, "Kim", "keeper", {"note": _Opaque()}, {})
    for port in _ports(tmp_path).values():
        step, _ = make(port=port)
        got = step.land(request)
        assert got.where == f"attachment `note` of action `{_shown_name(action)}`"
        request2 = Request(action, "Kim", "keeper", {}, {"odd": _Opaque()})
        assert step.land(request2).where == f"parameter `odd` of action `{_shown_name(action)}`"
        request3 = Request(action, "Kim", "keeper", _types.MappingProxyType({}), {})
        assert step.land(request3).where.endswith(f"of action `{_shown_name(action)}`")


def test_a_waiver_names_a_long_rule_and_record_bounded(tmp_path):
    kit = _waiver_kit()
    rule = "r" * sizes.HUGE_TEXT
    record = "d" * sizes.HUGE_TEXT
    got = _waiver_refusals(tmp_path / "rule", kit.waive(rule, "b1"))
    (one,) = {(r.found, r.where, r.cause) for r in got.values()}
    assert one == (
        f"rule `{_shown_name(rule)}`, which the domain does not declare and which has no finding on `b1`",
        f"action `waive`: rule `{_shown_name(rule)}` on `b1`",
        "waiver-names-no-rule",
    )
    got = _waiver_refusals(
        tmp_path / "record", kit.waive(kit.rule_of("flag"), record, expiry="soon")
    )
    (one,) = {(r.where, r.cause) for r in got.values()}
    assert one == (
        f"action `waive`: rule `{kit.rule_of('flag')}` on `{_shown_name(record)}`",
        "waiver-expiry-malformed",
    )


def test_an_undeclared_long_attachment_name_is_shown_bounded(tmp_path):
    name = "u" * sizes.HUGE_TEXT
    for port in _ports(tmp_path).values():
        step, _ = make(port=port)
        got = step.land(put({"b3": book("Three")}, attachments={name: "fine"}))
        assert got.found == f"attachment `{_shown_name(name)}`, which `put` does not declare"
        assert got.detail == _clamped(name)
        _all_bounded(got)


@pytest.mark.parametrize("field", ["action", "actor", "role", "guidance_version"])
def test_a_str_subclass_in_the_requests_own_texts_is_refused_naming_the_field(tmp_path, field):
    base = put({"b3": book("Three")})
    given = {
        "action": base.action,
        "actor": base.actor,
        "role": base.role,
        "attachments": base.attachments,
        "params": base.params,
        "guidance_version": None,
    }
    given[field] = _S(given[field] or "v1")
    shown = {"guidance_version": "the guidance version"}.get(field, f"the {field}")
    assert _refusal_on_both(tmp_path, Request(**given)) == (
        RefusalKind.DECLARATION_UNMET,
        subclass_wording(shown, "str", "_S"),
        "the request",
    )


class _ActionName(enum.StrEnum):
    PUT = "put"


def test_a_str_enum_action_and_plain_texts_land_as_plain_texts(tmp_path):
    for kind, port in _ports(tmp_path).items():
        step, _ = make(port=port)
        base = put({"b3": book("Three")})
        got = step.land(Request(_ActionName.PUT, base.actor, base.role, {}, base.params))
        assert isinstance(got, Landing), kind
        assert type(port.trajectory()[-1].action) is str


class _TwinEnum(enum.StrEnum):
    NOTE = "note"

    def __hash__(self):
        return 7

    def __eq__(self, other):
        return self is other


def test_names_equal_once_copied_from_a_str_enum_member_are_refused(tmp_path):
    request = Request(
        "put", "Kim", "keeper", {_TwinEnum.NOTE: "first", "note": "second"}, {"books": {}}
    )
    assert _refusal_on_both(tmp_path, request) == (
        RefusalKind.DECLARATION_UNMET,
        "a mapping whose keys are equal once copied",
        "the attachments of action `put`",
    )


# ---- round 10: the whole refusal bounded, not only each string (the ACE's probe) ----------------

REFUSAL_BYTES = 64 * 1024
DETAIL_ENTRIES = 1000


def _serialised_size(x) -> int:
    """The size of `x` written as JSON would write it (strings quoted, containers bracketed, a
    dataclass as the mapping of its fields), without building the text."""
    t = type(x)
    if issubclass(t, str):
        return len(x) + 2
    if x is None or issubclass(t, (bool, int, float)):
        return len(repr(x)) if not issubclass(t, int) or x.bit_length() < 64 else 40
    if issubclass(t, dict):
        return 2 + sum(_serialised_size(k) + _serialised_size(v) + 2 for k, v in x.items())
    if issubclass(t, (list, tuple, set, frozenset)):
        return 2 + sum(_serialised_size(v) + 1 for v in x)
    if _dataclasses.is_dataclass(x) and not isinstance(x, type):
        fields = _dataclasses.fields(x)
        return 2 + sum(len(f.name) + 3 + _serialised_size(getattr(x, f.name)) for f in fields)
    return 40


def _refusal_size(refusal) -> int:
    parts = ("kind", "found", "where", "required", "cause", "detail")
    return sum(_serialised_size(getattr(refusal, p)) for p in parts)


HUGE_DETAILS = {
    "a million short keys": lambda: {f"k{i}": i for i in range(1_000_000)},
    "a million-element list": lambda: [f"s{i}" for i in range(1_000_000)],
    "a hundred-thousand-deep nest": lambda: _deep("list", 100_000),
    "a set of a million strings": lambda: {f"e{i}" for i in range(1_000_000)},
    "a thousand lists of a thousand": lambda: [
        [f"a{i}.{j}" for j in range(1000)] for i in range(1000)
    ],
    "a thousand long strings": lambda: ["z" * 3999] * 1000,
    "a million empty lists": lambda: [[[] for _ in range(1000)] for _ in range(1000)],
    "mixed": lambda: {
        "keys": {f"k{i}": [f"v{i}"] * 3 for i in range(100_000)},
        "rows": tuple(_Evidence(f"r{i}", (f"x{i}",)) for i in range(100_000)),
        "long": ["z" * 3999] * 1000,
        "deep": _deep("mapping", 100_000),
    },
}


@pytest.mark.parametrize("label", list(HUGE_DETAILS))
def test_a_refusal_whose_detail_holds_many_strings_is_bounded_as_a_whole(label):
    detail = HUGE_DETAILS[label]()
    start = time.perf_counter()
    got = Refusal(RefusalKind.DECLARATION_UNMET, BIG, BIG, BIG, cause=BIG, detail=detail)
    assert time.perf_counter() - start < budgets.seconds(2), label
    assert _refusal_size(got) < REFUSAL_BYTES, (label, _refusal_size(got))
    _all_bounded(got, label)


def test_a_long_container_keeps_its_first_entries_and_counts_the_rest():
    got = Refusal(RefusalKind.NOT_PERMITTED, "f", "w", "r", detail=[f"s{i}" for i in range(5000)])
    assert got.detail[:DETAIL_ENTRIES] == [f"s{i}" for i in range(DETAIL_ENTRIES)]
    assert got.detail[DETAIL_ENTRIES:] == ["and 4000 more"]
    got = Refusal(
        RefusalKind.NOT_PERMITTED, "f", "w", "r", detail={f"k{i}": i for i in range(1500)}
    )
    assert list(got.detail)[:DETAIL_ENTRIES] == [f"k{i}" for i in range(DETAIL_ENTRIES)]
    assert len(got.detail) == DETAIL_ENTRIES + 1 and got.detail["and 500 more"] is None
    nested = Refusal(RefusalKind.NOT_PERMITTED, "f", "w", "r", detail={"rows": tuple(range(3000))})
    assert nested.detail["rows"] == (*range(DETAIL_ENTRIES), "and 2000 more")


def test_the_strings_of_a_detail_are_bounded_together_not_only_each():
    got = Refusal(RefusalKind.NOT_PERMITTED, "f", "w", "r", detail=["z" * 3999] * 500)
    assert (
        sum(len(s) for s in _strings(got.detail)) < bounded.REFUSAL_BYTES
    )  # round 11: one budget of 52000 bytes
    assert got.detail[0] == "z" * 3999
    assert got.detail[-1].startswith("and ") and got.detail[-1].endswith(" more")


def test_real_details_pass_through_the_whole_refusal_bound_unchanged():
    for real in (_ant_pairing.ONTOLOGY, _ant_pairing.DOMAIN, _ant_pairing.TIERS):
        got = Refusal(RefusalKind.NOT_ADMISSIBLE, "f", "w", "r", detail=real)
        assert got.detail is real
    names = tuple(sorted(set(_strings(_ant_pairing.ONTOLOGY)) | set(_strings(_ant_pairing.DOMAIN))))
    got = Refusal(RefusalKind.NOT_ADMISSIBLE, "f", "w", "r", detail={"names": names})
    assert got.detail["names"] is names


def _nodes(x) -> int:
    """Strings, other values and containers in `x`, a dataclass counted as a container of its fields."""
    t = type(x)
    if issubclass(t, dict):
        return 1 + sum(_nodes(k) + _nodes(v) for k, v in x.items())
    if issubclass(t, (list, tuple, set, frozenset)):
        return 1 + sum(_nodes(v) for v in x)
    if _dataclasses.is_dataclass(x) and not isinstance(x, type):
        return 1 + sum(_nodes(getattr(x, f.name)) for f in _dataclasses.fields(x))
    return 1


def test_a_detail_of_many_small_values_is_bounded_by_its_count_of_nodes():
    detail = [[[] for _ in range(1000)] for _ in range(1000)]
    got = Refusal(RefusalKind.NOT_PERMITTED, "f", "w", "r", detail=detail)
    assert _nodes(got.detail) <= NODES + 100


# ---- round 11: the records port never raises a store refusal; the whole refusal in UTF-8 bytes ---------

HOSTILE_TEXTS = {
    "nul": "Kim\x00",
    "U+FFFE": "Kim\ufffe",
    "lone surrogate": "Kim\ud800",
    "a million control characters": "\x01" * sizes.FAR_OVER_TEXT,
}


@pytest.mark.parametrize("label", list(HOSTILE_TEXTS))
@pytest.mark.parametrize("field", ["actor", "role"])
def test_an_actor_or_role_the_records_cannot_hold_is_a_refusal_on_both_ports(
    tmp_path, field, label
):
    base = put({"b3": book("Three")})
    given = {"actor": base.actor, "role": base.role, field: HOSTILE_TEXTS[label]}
    request = Request(base.action, given["actor"], given["role"], {}, base.params)
    got = set()
    for kind, port in _ports(tmp_path).items():
        step, _ = make(port=port)
        # round 13: a trial never refuses it (the store raised only at a landing that writes it)
        assert isinstance(_never_raises(step.trial, request), Trial), kind
        refusal = _never_raises(step.land, request)
        assert isinstance(refusal, Refusal), (kind, refusal)
        _all_bounded(refusal, kind)
        got.add((refusal.kind, refusal.where, refusal.found[: len(field) + 6]))
        assert port.trajectory() == ()
    assert got == {(RefusalKind.DECLARATION_UNMET, "the request", f"the {field}: ")}


@pytest.mark.parametrize("with_kind", [False, True])
def test_every_store_refusal_raised_at_landing_becomes_a_bounded_refusal(
    tmp_path, monkeypatch, with_kind
):
    def raising(*args, **kwargs):
        kind = RefusalKind.DECLARATION_UNMET if with_kind else None
        raise Refused("x" * sizes.FAR_OVER_TEXT, "Landed field `by`", "a text", kind)

    got = set()
    for name, port in _ports(tmp_path).items():
        monkeypatch.setattr(port, "replace", raising)
        step, _ = make(port=port)
        refusal = _never_raises(step.land, put({"b3": book("Three")}))
        assert isinstance(refusal, Refusal), name
        _all_bounded(refusal, name)
        got.add((refusal.kind, refusal.where, refusal.found[:10]))
    assert got == {(RefusalKind.DECLARATION_UNMET, "Landed field `by`", "x" * 10)}


def _plain_copy(x):
    t = type(x)
    if issubclass(t, dict):
        return {k: _plain_copy(v) for k, v in x.items()}
    if issubclass(t, (list, tuple, set, frozenset)):
        return [_plain_copy(v) for v in x]
    if _dataclasses.is_dataclass(x) and not isinstance(x, type):
        return {f.name: _plain_copy(getattr(x, f.name)) for f in _dataclasses.fields(x)}
    return x


def _utf8_size(refusal) -> int:
    parts = ("kind", "found", "where", "required", "cause", "detail")
    body = {p: _plain_copy(getattr(refusal, p)) for p in parts}
    text = json.dumps(body, ensure_ascii=False, default=repr)
    return len(text.encode("utf-8", "surrogatepass"))


WIDE = {
    "nul": "\x00",
    "CJK": "\u4e2d",
    "U+1F600": "\U0001f600",
    "mixed": 'a\x00\u4e2d\U0001f600"\\\n',
}


@pytest.mark.parametrize("label", list(WIDE))
def test_a_refusal_written_as_json_in_utf8_stays_under_64_kib(label):
    big = WIDE[label] * sizes.FAR_OVER_TEXT
    detail = [big] * 20 + [{big: big}, (big,), _Evidence(big, (big,))]
    got = Refusal(RefusalKind.DECLARATION_UNMET, big, big, big, cause=big, detail=detail)
    assert _utf8_size(got) < REFUSAL_BYTES, (label, _utf8_size(got))
    alone = Refusal(RefusalKind.DECLARATION_UNMET, big, big, big, cause=big)
    assert _utf8_size(alone) < REFUSAL_BYTES, (label, _utf8_size(alone))


def test_the_huge_details_are_under_64_kib_in_utf8_too():
    for label, build in HUGE_DETAILS.items():
        got = Refusal(RefusalKind.DECLARATION_UNMET, BIG, BIG, BIG, cause=BIG, detail=build())
        assert _utf8_size(got) < REFUSAL_BYTES, (label, _utf8_size(got))


NESTED_TOO_DEEPLY = "a value nested too deeply, or holding itself, not shown"


def test_a_detail_nested_100_deep_is_whole_and_101_deep_is_cut_at_the_bottom():
    whole = _deep("list", 100)
    assert Refusal(RefusalKind.NOT_PERMITTED, "f", "w", "r", detail=whole).detail is whole
    got = Refusal(RefusalKind.NOT_PERMITTED, "f", "w", "r", detail=_deep("list", 101)).detail
    for _ in range(100):
        got = got[0]
    assert got == [NESTED_TOO_DEEPLY]


def test_a_huge_integer_in_a_detail_is_named_by_its_bits_and_the_refusal_writes_as_json():
    got = Refusal(RefusalKind.NOT_PERMITTED, "f", "w", "r", detail=1 << 100_000)
    assert got.detail == "an int of 100001 bits"
    assert _utf8_size(got) < REFUSAL_BYTES


# ---- the reviewer's round-11 probes (rv-a7b probe5, probe3d), committed as tests -------------------------

PROBE_UNHELD = {
    "escape": "Kim\x1b",
    **HOSTILE_TEXTS,
}


@pytest.mark.parametrize("label", list(PROBE_UNHELD))
def test_probe5_a_guidance_version_the_records_cannot_hold_is_a_refusal_on_both_ports(
    tmp_path, label
):
    # round 13: refused where the landing writes the version (an attestation); `put` writes none, and lands
    request = _signed(guidance_version=PROBE_UNHELD[label])
    got = set()
    for kind, port in _ports(tmp_path).items():
        step, _ = make(port=port)
        refusal = _never_raises(step.land, request)
        assert isinstance(refusal, Refusal), (kind, refusal)
        got.add((refusal.kind, refusal.where, refusal.found[:22]))
    assert got == {(RefusalKind.DECLARATION_UNMET, "the request", "the guidance version: ")}


@pytest.mark.parametrize("label", ["escape"])
@pytest.mark.parametrize("field", ["actor", "role"])
def test_probe5_an_escape_in_the_actor_or_role_is_a_refusal_on_both_ports(tmp_path, field, label):
    base = put({"b3": book("Three")})
    given = {"actor": base.actor, "role": base.role, field: PROBE_UNHELD[label]}
    request = Request(base.action, given["actor"], given["role"], {}, base.params)
    for kind, port in _ports(tmp_path).items():
        step, _ = make(port=port)
        refusal = _never_raises(step.land, request)
        assert isinstance(refusal, Refusal), (kind, refusal)
        assert refusal.found.startswith(f"the {field}: "), kind


@pytest.mark.parametrize(
    "actor",
    ["Kim\n", "\u202eKim", "K" * sizes.FAR_OVER_TEXT],
    ids=["newline", "bidi", "a million characters"],
)
def test_probe5_a_held_but_unusual_actor_lands_alike_on_both_ports(tmp_path, actor):
    base = put({"b3": book("Three")})
    request = Request(base.action, actor, base.role, {}, base.params)
    got = []
    for port in _ports(tmp_path).values():
        step, _ = make(port=port)
        got.append(type(_never_raises(step.land, request)))
    assert got[0] is got[1], got


@pytest.mark.parametrize(
    "char",
    ["a", "\x00", "\U0001f600", "\u4e16", '"'],
    ids=["ascii", "NUL", "astral", "CJK", "quote"],
)
def test_probe3d_a_refusal_with_a_million_entries_of_wide_text_is_under_64_kib_in_utf8(char):
    big = char * sizes.FAR_OVER_TEXT
    wide = char * 2000
    detail = [big] * 20 + [wide] * 1_000_000
    start = time.perf_counter()
    got = Refusal(RefusalKind.DECLARATION_UNMET, big, big, big, cause=big, detail=detail)
    assert time.perf_counter() - start < budgets.seconds(2)
    assert _utf8_size(got) < REFUSAL_BYTES, (repr(char), _utf8_size(got))


@pytest.mark.parametrize(
    "char",
    ["a", "\x00", "\U0001f600", "\u4e16", '"'],
    ids=["ascii", "NUL", "astral", "CJK", "quote"],
)
def test_probe3d_a_refusal_with_a_thousand_distinct_wide_texts_is_under_64_kib_in_utf8(char):
    big = char * sizes.FAR_OVER_TEXT
    detail = [big] * 20 + [char * 2000 + str(i) for i in range(1000)]
    start = time.perf_counter()
    got = Refusal(RefusalKind.DECLARATION_UNMET, big, big, big, cause=big, detail=detail)
    assert time.perf_counter() - start < budgets.seconds(2)
    assert _utf8_size(got) < REFUSAL_BYTES, (repr(char), _utf8_size(got))


# ---- round 12: a blank actor, role or guidance version keeps the kind the step gave before round 11 --------
# The ACE's rule: an input that was already refused keeps its kind (PC-23: an act that must carry its actor is
# refused without one, and a blank actor is none); only a value that used to raise at the records port (it
# reached the write) becomes DECLARATION_UNMET, the same on both ports. A value the records cannot hold for
# another reason (a control character, U+FFFE, U+FFFF, a lone surrogate) stays DECLARATION_UNMET at the request.

from step_kit import ONTOLOGY, OPERATIONS, fixed_clock, shelf_findings

from byoo.process import Action, AdmissibilityEntry, Attribution, Effect
from byoo.step import Step, Trial, WholeJudge

BLANKS = {"empty": "", "space": " ", "tab": "\t", "nbsp": "\xa0", "em space": "\u2003"}
UNHELD_NOT_BLANK = {
    "nul": "Kim\x00",
    "unit separator alone": "\x1f",
    "U+FFFE": "Kim\ufffe",
    "lone surrogate": "Kim\ud800",
}
NO_IDENTITY = "attestation `stamp` supplied with no acting identity"


def _signed(**given):
    fields = {"actor": "Kim", "role": "keeper", "guidance_version": None, **given}
    return Request(
        "signed",
        fields["actor"],
        fields["role"],
        {"stamp": "signed by hand"},
        {"books": {"b3": book("Three")}},
        guidance_version=fields["guidance_version"],
    )


def _named_step(port):
    named = Action(
        "named",
        Effect.RECORD,
        attribution=Attribution.REQUIRED,
        writes=("book",),
        supports_trial=True,
    )
    ontology = _dataclasses.replace(
        ONTOLOGY,
        actions=(*ONTOLOGY.actions, named),
        admissibility=(*ONTOLOGY.admissibility, AdmissibilityEntry("named")),
    )
    operations = {**OPERATIONS, "named": OPERATIONS["put"]}
    return Step(
        ontology, port, operations=operations, judge=WholeJudge(shelf_findings), clock=fixed_clock
    )


def _on_both(tmp_path, request, how="land", step_of=None):
    got = set()
    for kind, port in _ports(tmp_path).items():
        step = step_of(port) if step_of else make(port=port)[0]
        out = _never_raises(getattr(step, how), request)
        if isinstance(out, Refusal):
            _all_bounded(out, (kind, how))
            got.add((out.kind, out.where, out.found))
        else:
            got.add(type(out))
        if isinstance(out, Refusal) or how == "trial":
            assert port.trajectory() == (), kind
    return got


@pytest.mark.parametrize("label", list(BLANKS))
def test_a_blank_actor_on_an_attested_landing_is_actor_missing_on_both_ports(tmp_path, label):
    got = _on_both(tmp_path, _signed(actor=BLANKS[label]))
    assert got == {(RefusalKind.ACTOR_MISSING, "action `signed`", NO_IDENTITY)}


@pytest.mark.parametrize("how", ["land", "trial"])
@pytest.mark.parametrize("label", list(BLANKS))
def test_a_blank_actor_on_an_action_that_must_carry_one_is_actor_missing_on_both_ports(
    tmp_path, label, how
):
    request = Request("named", BLANKS[label], "keeper", {}, {"books": {"b3": book("Three")}})
    got = _on_both(tmp_path, request, how, step_of=_named_step)
    assert got == {(RefusalKind.ACTOR_MISSING, "action `named`", "action `named` has no actor")}


@pytest.mark.parametrize("label", list(BLANKS))
def test_a_blank_role_on_an_attested_landing_keeps_its_attachment_refusal_on_both_ports(
    tmp_path, label
):
    got = _on_both(tmp_path, _signed(role=BLANKS[label]))
    ((kind, where, found),) = got
    assert (kind, where) == (RefusalKind.DECLARATION_UNMET, "action `signed`")
    assert found.startswith("attachment `stamp` supplied by role "), found


@pytest.mark.parametrize("label", list(BLANKS))
@pytest.mark.parametrize("field", ["actor", "role"])
def test_a_blank_actor_or_role_that_would_reach_the_records_is_declaration_unmet_on_both_ports(
    tmp_path, field, label
):
    base = put({"b3": book("Three")})
    request = _dataclasses.replace(base, **{field: BLANKS[label]})
    ((kind, where, found),) = _on_both(tmp_path, request)
    assert (kind, where) == (RefusalKind.DECLARATION_UNMET, "the request")
    assert found.startswith(f"the {field}: a text the records cannot hold"), found


@pytest.mark.parametrize("label", list(BLANKS))
@pytest.mark.parametrize("field", ["actor", "role", "guidance_version"])
def test_a_blank_text_in_a_trial_is_no_refusal_as_before_on_both_ports(tmp_path, field, label):
    request = _dataclasses.replace(put({"b3": book("Three")}), **{field: BLANKS[label]})
    assert _on_both(tmp_path, request, "trial") == {Trial}


@pytest.mark.parametrize("label", list(BLANKS))
def test_a_blank_guidance_version_lands_where_nothing_attests_on_both_ports(tmp_path, label):
    request = _dataclasses.replace(put({"b3": book("Three")}), guidance_version=BLANKS[label])
    assert _on_both(tmp_path, request) == {Landing}


@pytest.mark.parametrize("label", list(BLANKS))
def test_a_blank_guidance_version_on_an_attestation_is_declaration_unmet_on_both_ports(
    tmp_path, label
):
    ((kind, where, found),) = _on_both(tmp_path, _signed(guidance_version=BLANKS[label]))
    assert (kind, where) == (RefusalKind.DECLARATION_UNMET, "the request")
    assert found.startswith("the guidance version: a text the records cannot hold"), found


@pytest.mark.parametrize("label", list(UNHELD_NOT_BLANK))
@pytest.mark.parametrize("field", ["actor", "role", "guidance_version"])
def test_a_text_the_records_cannot_hold_and_not_blank_stays_declaration_unmet_at_the_request(
    tmp_path, field, label
):
    shown = field.replace("_", " ")
    request = _signed(**{field: UNHELD_NOT_BLANK[label]})
    (tmp_path / "land").mkdir()
    ((kind, where, found),) = _on_both(tmp_path / "land", request)
    if field == "role":
        # round 13: the check that refused it before (a role that is no person attests) keeps its kind
        assert (kind, where) == (RefusalKind.DECLARATION_UNMET, "action `signed`")
        assert found.startswith("attachment `stamp` supplied by role "), found
    else:
        assert (kind, where) == (RefusalKind.DECLARATION_UNMET, "the request")
        assert found.startswith(f"the {shown}: a text the records cannot hold"), found
    # round 13: a trial never refuses it
    (tmp_path / "trial").mkdir()
    assert _on_both(tmp_path / "trial", request, "trial") == {Trial}
    request = Request(
        "named", UNHELD_NOT_BLANK[label], "keeper", {}, {"books": {"b3": book("Three")}}
    )
    if field == "actor":
        at = tmp_path / "named"
        at.mkdir()
        ((kind, _, _),) = _on_both(at, request, step_of=_named_step)
        assert kind is RefusalKind.DECLARATION_UNMET


# ---- round 13: the boundary refusal exists exactly where the store would have raised (the ACE, literal) ------
# At a landing, for a text the landing writes (the entry's actor and role; an attestation's guidance version),
# and nowhere else: a trial never refuses such a text, a check that refused the input before (PLAN_WITHOUT_PERSON,
# PC-23's ACTOR_MISSING, a role that is no person attesting) keeps its kind, and a guidance version nothing writes
# lands. The reviewer's probes (rv-a7c p_table, p_matrix, p_actor, p_blank2) as tests.

TABLE_VALUES = {
    "None": None,
    "empty": "",
    "space": " ",
    "nl": "\n",
    "tab": "\t",
    "nul": "a\x00",
    "x1f": "a\x1f",
    "x1b": "a\x1b",
    "fffe": "a\ufffe",
    "lone": "a\ud800",
    "del": "a\x7f",
    "ok": "Kim",
    "a-nl-b": "a\nb",
    "bidi": "\u202eKim",
    "nel": "a\x85",
    "blank+nul": " \x00",
}
ATTESTED = ("signed", "bulk")


def _table_one(directory, port_kind, action, how, **given):
    seed = json.loads(json.dumps(SEED))
    if port_kind == "memory":
        port = InMemoryTrialPort(stage="", records=seed)
    else:
        port = RecordsTrialPort(store_at(directory / "r"), stage="", records=seed)
    step = _named_step(port)
    attachments = {"stamp": "signed by hand"} if action in ATTESTED else {}
    fields = {"actor": "Kim", "role": "keeper", "guidance_version": None, **given}
    request = Request(
        action,
        fields["actor"],
        fields["role"],
        attachments,
        {"books": {"b3": book("Three")}},
        guidance_version=fields["guidance_version"],
    )
    got = _never_raises(getattr(step, how), request)
    if isinstance(got, Refusal):
        return got.kind.value, got.where
    return type(got).__name__, None


def _stand_in(value):
    """A held value the step before round 11 treated alike: none for a blank text (PC-23 reads a blank actor as
    none), a held name for any other text the records cannot hold (the step reads only whether a text is empty,
    and a role by its name)."""
    if value is None or takes_text(value):
        return value
    if not str.strip(value) and takes_text("x" + value):
        return None
    return "Zed"


def _writes(action, field):
    return field in ("actor", "role") or action in ATTESTED


@pytest.mark.parametrize("action", ["put", "named", "signed", "bulk"])
@pytest.mark.parametrize("field", ["actor", "role", "guidance_version"])
def test_rv_a7c_p_table_a_text_the_records_cannot_hold_is_refused_only_where_a_landing_writes_it(
    tmp_path, action, field
):
    mismatches = []
    for label, value in TABLE_VALUES.items():
        stand_in = _stand_in(value)
        for how in ("trial", "land"):
            seen = set()
            for port_kind in ("memory", "records"):
                at = tmp_path / f"{label}-{how}-{port_kind}"
                at.mkdir()
                got = _table_one(at / "v", port_kind, action, how, **{field: value})
                before = _table_one(at / "s", port_kind, action, how, **{field: stand_in})
                expected = before
                unheld = value is not None and not takes_text(value)
                if how == "land" and before[0] == "Landing" and unheld and _writes(action, field):
                    expected = (RefusalKind.DECLARATION_UNMET.value, "the request")
                if got != expected:
                    mismatches.append((label, how, port_kind, got, expected))
                seen.add(got)
            if len(seen) != 1:
                mismatches.append((label, how, "ports differ", seen))
    assert mismatches == []


@pytest.mark.parametrize("label", ["nul", "x1b", "x1f", "fffe", "lone", "del"])
@pytest.mark.parametrize("field", ["actor", "role", "guidance_version"])
def test_round_13a_a_trial_of_a_text_the_records_cannot_hold_is_a_trial_on_both_ports(
    tmp_path, field, label
):
    request = _dataclasses.replace(put({"b3": book("Three")}), **{field: TABLE_VALUES[label]})
    assert _on_both(tmp_path, request, "trial") == {Trial}


@pytest.mark.parametrize("label", ["nul", "x1b", "fffe", "lone", "del"])
@pytest.mark.parametrize("field", ["actor", "role", "guidance_version"])
def test_round_13b_a_trial_default_landing_without_a_trial_keeps_plan_without_person(
    tmp_path, field, label
):
    request = Request(
        "bulk",
        "Kim",
        "keeper",
        {"stamp": "signed by hand"},
        {"books": {"b3": book("Three")}},
        guidance_version=None,
    )
    request = _dataclasses.replace(request, **{field: TABLE_VALUES[label]})
    kinds = {k for k, _, _ in _on_both(tmp_path, request)}
    assert kinds == {RefusalKind.PLAN_WITHOUT_PERSON}


@pytest.mark.parametrize("label", ["nul", "x1b", "x1f", "fffe", "lone", "del", "blank+nul"])
def test_round_13c_a_guidance_version_nothing_writes_lands_on_both_ports(tmp_path, label):
    request = _dataclasses.replace(put({"b3": book("Three")}), guidance_version=TABLE_VALUES[label])
    assert _on_both(tmp_path, request) == {Landing}


@pytest.mark.parametrize("action", ["look", "put", "named", "bulk"])
@pytest.mark.parametrize("field", ["actor", "role", "guidance_version"])
@pytest.mark.parametrize("value", ["", " ", "\n"], ids=["empty", "space", "nl"])
def test_rv_a7c_p_blank2_a_trial_then_its_landing_alike_on_both_ports(
    tmp_path, action, field, value
):
    outcomes = []
    for port in _ports(tmp_path).values():
        step = _named_step(port)
        attachments = {"stamp": "signed by hand"} if action == "bulk" else {}
        params = {} if action == "look" else {"books": {"b3": book("Three")}}
        request = _dataclasses.replace(
            Request(action, "Kim", "keeper", attachments, params), **{field: value}
        )
        trial = _never_raises(step.trial, request)
        landing = _never_raises(step.land, request, None if isinstance(trial, Refusal) else trial)
        outcomes.append(
            tuple(
                (type(x).__name__, x.kind if isinstance(x, Refusal) else None)
                for x in (trial, landing)
            )
        )
    assert outcomes[0] == outcomes[1], outcomes


MATRIX_VALUES = {
    "nul": "a\x00b",
    "esc": "a\x1bb",
    "nel": "a\x85b",
    "fffe": "a\ufffeb",
    "ffff": "a\uffffb",
    "lone": "a\ud800b",
    "del": "a\x7fb",
    "nl": "a\nb",
    "bidi": "\u202ea",
    "tab": "a\tb",
    "ok": "Kim",
    "blank": "",
    "sp": " ",
    "nlonly": "\n",
}
MATRIX_VALUES.update(
    {
        f"10^6 {k}": (v + "x") * (10**6 // 4)
        for k, v in list(MATRIX_VALUES.items())
        if k not in ("blank", "sp", "nlonly")
    }
)


@pytest.mark.parametrize("label", list(MATRIX_VALUES))
@pytest.mark.parametrize("field", ["actor", "role", "guidance_version"])
def test_rv_a7c_p_matrix_a_landing_alike_on_both_ports_and_bounded(tmp_path, field, label):
    request = _dataclasses.replace(put({"b3": book("Three")}), **{field: MATRIX_VALUES[label]})
    got = []
    for port_kind, port in _ports(tmp_path).items():
        step = _named_step(port)
        out = _never_raises(step.land, request)
        if isinstance(out, Refusal):
            _all_bounded(out, port_kind)
            got.append((out.kind, out.where))
        else:
            got.append(type(out))
    assert got[0] == got[1], got


@pytest.mark.parametrize("action", ["put", "named"])
@pytest.mark.parametrize(
    "field, value",
    [
        ("actor", None),
        ("actor", ""),
        ("actor", " "),
        ("actor", "Kim"),
        ("role", None),
        ("role", ""),
        ("role", " "),
        ("role", "keeper"),
        ("guidance_version", None),
        ("guidance_version", ""),
        ("guidance_version", " "),
    ],
)
def test_rv_a7c_p_actor_a_landing_alike_on_both_ports(tmp_path, action, field, value):
    request = _dataclasses.replace(
        Request(action, "Kim", "keeper", {}, {"books": {"b3": book("Three")}}), **{field: value}
    )
    got = []
    for port in _ports(tmp_path).values():
        out = _never_raises(_named_step(port).land, request)
        got.append((type(out).__name__, getattr(out, "kind", None)))
    assert got[0] == got[1], got


def test_a_lone_surrogate_costs_its_six_byte_escape_in_the_budget():
    got = Refusal(RefusalKind.NOT_PERMITTED, "f", "w", "r", detail=["\ud800" * 3900] * 20)
    fields = {
        p: _plain_copy(getattr(got, p))
        for p in ("kind", "found", "where", "required", "cause", "detail")
    }
    assert len(json.dumps(fields, default=repr).encode()) < 65536
