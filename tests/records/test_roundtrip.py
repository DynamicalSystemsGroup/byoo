"""ACE merge-gate addition (PM): one record of each kind is written, read back, re-written and compared.

`test_each_kind_writes_reads_and_rewrites_byte_identical` is the named test: for every kind, the bytes of
the re-write equal the first write and the recomputed id equals the stored id, under the locked rdflib.
Instants (`at`, `expires`) are typed xsd:dateTime in the UTC `+00:00` form.
"""

from __future__ import annotations

import re
import tomllib
from pathlib import Path

import pytest
import rdflib

from byoo.records import CARRIES, RecordStore, from_turtle, record_id, to_turtle

LOCK = Path(__file__).resolve().parents[2] / "uv.lock"


def locked_rdflib() -> str:
    packages = tomllib.loads(LOCK.read_text())["package"]
    return next(p["version"] for p in packages if p["name"] == "rdflib")


def one_of_each(store: RecordStore):
    so = store.append(
        "SignOff", over="r-1", constraint="c-1", note='a note, with "quotes"\nand a line'
    )
    return [
        store.append(
            "StatusChange",
            subject="r-1",
            to="open",
            reason="first",
            by="alice",
            at="2026-03-04T05:06:07+00:00",
        ),
        so,
        store.append("Participation", signoff=so.id, who="bob", role="reviewer"),
        store.append(
            "Waiver",
            constraint="c-1",
            subject="r-1",
            justification="a reason with \u00e9, \u4e2d and a backslash \\",
            at="2026-03-04T05:06:07+00:00",
            expires="2027-01-01T00:00:00+00:00",
        ),
        store.append("Renaming", **{"from": "r-1"}, to="r-2", how=CARRIES, role="coordinator"),
    ]


def test_the_rdflib_under_test_is_the_locked_one():
    assert rdflib.__version__ == locked_rdflib()


def test_each_kind_writes_reads_and_rewrites_byte_identical(store):
    written = one_of_each(store)
    assert len({r.kind for r in written}) == 5
    for rec in written:
        first = (store.directory / f"{rec.id}.ttl").read_bytes()
        text = first.decode("utf-8")
        # the written text itself: `at` typed xsd:dateTime in +00:00 form, never Z
        assert re.search(r'T\d\d:\d\d:\d\d\+00:00"\^\^xsd:dateTime', text), rec.kind
        assert not re.search(r"T\d\d:\d\d:\d\dZ", text), rec.kind
        if rec.kind == "Waiver":
            assert '"2027-01-01T00:00:00+00:00"^^xsd:dateTime' in text  # `expires`
        back = from_turtle(first.decode("utf-8"))
        assert back == rec
        assert record_id(back) == rec.id == (store.directory / f"{rec.id}.ttl").stem
        again = to_turtle(back).encode("utf-8")
        assert again == first, rec.kind
        assert record_id(from_turtle(again.decode("utf-8"))) == rec.id


def test_instants_are_typed_utc_datetimes_in_the_plus_zero_form(store):
    waiver = next(r for r in one_of_each(store) if r.kind == "Waiver")
    text = (store.directory / f"{waiver.id}.ttl").read_text(encoding="utf-8")
    assert '"2026-03-04T05:06:07+00:00"^^xsd:dateTime' in text
    assert '"2027-01-01T00:00:00+00:00"^^xsd:dateTime' in text
    assert not re.search(r'T\d\d:\d\d:\d\dZ"', text)
    assert waiver["at"] == "2026-03-04T05:06:07+00:00"
    assert waiver["expires"] == "2027-01-01T00:00:00+00:00"


def test_a_z_form_is_written_in_the_plus_zero_form_and_the_value_read_back_equals_it(store):
    rec = store.append(
        "Waiver",
        constraint="c",
        subject="s",
        justification="j",
        at="2026-03-04T05:06:07Z",
        expires="2027-01-01T00:00:00Z",
    )
    assert rec["at"] == "2026-03-04T05:06:07+00:00"
    assert from_turtle(to_turtle(rec))["expires"] == "2027-01-01T00:00:00+00:00"


@pytest.mark.parametrize(
    "value",
    [
        " leading",
        "trailing ",
        "tab\there",
        "line\nbreak",
        "cr\r\nlf",
        'q"uote',
        "back\\slash",
        "\u00e9\u4e2d\U0001f600",
        "'single'",
        "<angle> & amp",
        "# hash",
        "ends with \\",
    ],
)
def test_awkward_text_survives_the_round_trip_byte_identical(store, value):
    rec = store.append("StatusChange", subject="s", to="t", note=value)
    first = (store.directory / f"{rec.id}.ttl").read_bytes()
    back = from_turtle(first.decode("utf-8"))
    assert back["note"] == value
    assert to_turtle(back).encode("utf-8") == first
    assert record_id(back) == rec.id
