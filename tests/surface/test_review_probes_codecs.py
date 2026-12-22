"""A review's reproducing probes of the two codecs, as tests (R-17, R-19).

A file changed by hand is legitimate input to an admission: whatever it holds, the codec reads it or refuses
it with one line naming the file, never a raise; the outside state is then admitted, or refused with the
state as it was. A file that is not a record of the form (a Markdown file with no front matter, a text file)
is read as no record, as SCAT's vault reader reads such a file, and is kept as found. A Turtle file's
relative IRI would be read against the service's working folder, so it is refused, naming the file (an IRI
made absolute by the file's own `@base` is read). A page whose YAML aliases expand past a bound, or nests
past the step's depth, is refused naming the file, at once. A language tag Turtle takes is read and written
back. The round trips of the real SCAT vaults and ANT cases, and of seeded random records, are exact; and
the probes of the survivors of the last mutation run are here: a nested object is written as its JSON, the
read-back guard refuses a record read back that was not written, a hidden name part is refused, and a set is
written in the same order in every process.
"""

from __future__ import annotations

import json
import math
import os
import random
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import pytest
from ant_entry import cases, domain
from byoo_surface import forms
from byoo_surface.layer.refusals import SurfaceError
from byoo_surface.stores import outside
from forms_kit import ANT_FORM, SCAT_FORM
from probes_kit import (
    CASE,
    XSD,
    change_first,
    form_files,
    found_of,
    one_line,
    outsider,
    started,
    write_file,
)
from rdflib import Graph, URIRef
from scat_tools import vault
from scat_tools.pairing import read_pages
from surface_kit import ANA, ROOT

PAGES = forms.resolve(SCAT_FORM)
TURTLE = forms.resolve(ANT_FORM)
NAME = CASE + "actant/a"
HEADER = (
    "@prefix dcterms: <http://purl.org/dc/terms/> .\n"
    "@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .\n"
    "@prefix ant: <https://w3id.org/ant#> .\n"
)


def _with_copy():
    rec = {
        NAME: {
            "type": "Actant",
            "fields": {
                "label": ["a"],
                "description": [
                    {"@value": "042", "@type": XSD + "integer"},
                    "zz",
                    {"@value": "x", "@language": "en-US"},
                ],
                "unknownkey": [1, 2],
            },
            "scope": {"case": "hotel-keys"},
        }
    }
    ((path, blob),) = TURTLE.write(rec).items()
    return rec, path, blob.decode()


_COPY = re.compile(
    r'((?:\S+:exact)|<urn:x-byoo-surface:exact>) "(?:[^"\\]|\\.)*"\^\^\S+', re.DOTALL
)


def _copy_as(text: str, new: str) -> str:
    out, n = _COPY.subn(lambda m: m.group(1) + " " + new, text)
    assert n == 1
    return out


DAMAGED = {
    "not-json": '"not json"',
    "a-list": '"[1]"',
    "a-number": '"5"',
    "no-record": '"{\\"read\\":\\"x\\"}"',
    "record-not-a-mapping": '"{\\"read\\":\\"x\\",\\"record\\":1}"',
    "an-iri": "<urn:x:y>",
    "an-integer": "5",
    "empty": '""',
    "nan": '"NaN"',
    "deep": '"' + "[" * 100000 + '"',
}


@pytest.mark.parametrize("case", sorted(DAMAGED))
def test_R19_a_damaged_exact_copy_is_refused_naming_the_file_never_raised(case):
    _, path, text = _with_copy()
    with pytest.raises(ValueError) as refused:
        TURTLE.read({path: _copy_as(text, DAMAGED[case]).encode()})
    one_line(str(refused.value))
    assert path in str(refused.value)


@pytest.mark.parametrize("case", ["syntax-error", "copy-line-cut", "invalid-utf8"], ids=lambda c: c)
def test_R19_a_turtle_file_that_does_not_parse_is_refused_naming_the_file(case):
    _, path, text = _with_copy()
    blob = {
        "syntax-error": (text + " garbage <<<").encode(),
        "copy-line-cut": re.sub(r"\n[^\n]*:exact[^\n]*\n", "\n", text).encode(),
        "invalid-utf8": b"\xff\xfe",
    }[case]
    with pytest.raises(ValueError) as refused:
        TURTLE.read({path: blob})
    one_line(str(refused.value))
    assert path in str(refused.value)


def test_R19_an_edit_made_outside_wins_over_the_exact_copy_and_an_empty_file_holds_nothing():
    rec, path, text = _with_copy()
    assert forms.same(TURTLE.read({path: text.encode()}), rec)
    got = TURTLE.read({path: text.replace('"042"', '"043"').encode()})[NAME]
    assert {"@value": "43", "@type": XSD + "integer"} in got["fields"]["description"]
    got = TURTLE.read({path: text.replace('"a"', '"b"', 1).encode()})[NAME]
    assert got["fields"]["label"] == ["b"]
    assert TURTLE.read({path: b""}) == {}
    forged = _copy_as(
        text,
        '"{\\"read\\":\\"' + forms._digest(None) + '\\",\\"record\\":{\\"type\\":\\"Actant\\"}}"',
    )
    assert TURTLE.read({path: forged.encode()})[NAME] != {"type": "Actant"}


def test_R19_a_copy_for_a_subject_no_triple_reads_is_a_record_added_outside():
    _, path, text = _with_copy()
    ghost = (
        '\n<urn:x:ghost> <urn:x-byoo-surface:exact> "{\\"read\\":\\"'
        + forms._digest(None)
        + '\\",\\"record\\":{\\"type\\":'
        '\\"Actant\\",\\"fields\\":{\\"label\\":[\\"ghost\\"]}}}"^^<http://www.w3.org/1999/02/22-rdf-syntax-ns#JSON> .\n'
    )
    assert sorted(TURTLE.read({path: (text + ghost).encode()})) == [NAME, "urn:x:ghost"]


def _admit(tmp_path, kind, edit):
    s = started(tmp_path / "store", kind=kind, instance="ob")
    ana = s.session(ANA, "ob")
    outsider(s, "ob", tmp_path / "out", edit)
    return s, ana, outside.admit_outside(ana, "take it")


SCAT_REFUSED = {
    "garbage-front-matter": (
        change_first("c1.md", lambda b: b"---\n: : [\n---\n"),
        "concerns/c1.md",
    ),
}
SCAT_KEPT = {
    "markdown-with-no-front-matter": ("form/notes/readme.md", "just prose, no front matter\n"),
    "a-text-file": ("form/notes/readme.txt", "hello"),
    "binary-markdown": ("form/x/b.md", b"\xff\xfe\x00\x01"),
    "front-matter-with-no-type": ("form/x/c.md", "---\nfoo: 1\n---\nbody\n"),
    "a-hidden-folder": ("form/.obsidian/x.md", "---\ntype: c\n---\n"),
}


@pytest.mark.parametrize("case", sorted(SCAT_REFUSED))
def test_R17_a_page_scat_cannot_read_is_refused_at_admission_naming_the_file(tmp_path, case):
    edit, path = SCAT_REFUSED[case]
    s, ana, got = _admit(tmp_path, "scat", edit)
    assert isinstance(got, SurfaceError), got
    one_line(got.found)
    assert path in got.found, got.found
    still = s.store.head("ob")
    assert outside.admit_outside(ana, "again").kind == got.kind
    assert s.store.head("ob") == still
    assert type(outside.return_to_written(ana, "back")).__name__ == "Admitted"


@pytest.mark.parametrize("case", sorted(SCAT_KEPT))
def test_R17_a_file_that_is_no_page_is_read_as_no_record_and_kept_as_found(tmp_path, case):
    path, data = SCAT_KEPT[case]
    s, ana, got = _admit(tmp_path, "scat", write_file(path, data))
    assert type(got).__name__ == "Admitted", found_of(got)
    blob = data if isinstance(data, bytes) else data.encode()
    assert form_files(s, "ob")[path[5:]] == blob
    from byoo_surface.layer import operations as ops

    landed = ops.act(ana, "stub", "land", params={"name": "concerns/z.md", "type": "concern"})
    assert isinstance(landed, ops.Landed), landed
    assert form_files(s, "ob")[path[5:]] == blob


ANT_REFUSED = {
    "bad-turtle": (change_first("*.ttl", lambda b: b + b"\n garbage <<<"), ".ttl"),
    "invalid-utf8": (change_first("*.ttl", lambda b: b"\xff\xfe"), ".ttl"),
    "exact-copy-not-json": (
        write_file("form/shared/records.ttl", '<urn:x:a> <urn:x-byoo-surface:exact> "nope" .\n'),
        "shared/records.ttl",
    ),
    "exact-copy-an-integer": (
        write_file("form/shared/records.ttl", "<urn:x:a> <urn:x-byoo-surface:exact> 5 .\n"),
        "shared/records.ttl",
    ),
    "relative-iri": (
        write_file("form/shared/rel.ttl", "<a> a <https://w3id.org/ant#Actant> .\n"),
        "shared/rel.ttl",
    ),
    "relative-datatype": (
        write_file(
            "form/shared/dt.ttl",
            HEADER
            + f'<{CASE}actant/q> a ant:Actant ; rdfs:label "5"^^<dt> ; dcterms:description "d" .\n',
        ),
        "shared/dt.ttl",
    ),
}


@pytest.mark.parametrize("case", sorted(ANT_REFUSED))
def test_R17_a_turtle_file_the_codec_cannot_read_is_refused_at_admission_naming_the_file(
    tmp_path, case
):
    edit, named = ANT_REFUSED[case]
    _, ana, got = _admit(tmp_path, "ant", edit)
    assert isinstance(got, SurfaceError), got
    one_line(got.found)
    assert named in got.found, got.found
    assert type(outside.return_to_written(ana, "back")).__name__ == "Admitted"


def test_R17_a_text_file_beside_the_turtle_is_kept_as_found(tmp_path):
    s, _, got = _admit(tmp_path, "ant", write_file("form/cases/hotel-keys/notes.txt", "hi"))
    assert type(got).__name__ == "Admitted", found_of(got)
    assert form_files(s, "ob")["cases/hotel-keys/notes.txt"] == b"hi"


HAND = {
    "same-label": '<{q}> a ant:Actant ; rdfs:label "x" ; dcterms:description "d" .\n',
    "long-language-tag": '<{q}> a ant:Actant ; rdfs:label "x"@abcdefghijk ; dcterms:description "d" .\n',
    "subtag-of-nine": '<{q}> a ant:Actant ; rdfs:label "x"@en-123456789 ; dcterms:description "d" .\n',
    "blank-node-object": '<{q}> a ant:Actant ; rdfs:label [ a ant:Actant ] ; dcterms:description "d" .\n',
    "collection": '<{q}> a ant:Actant ; rdfs:label ("a" "b") ; dcterms:description "d" .\n',
    "upper-case-tag": '<{q}> a ant:Actant ; rdfs:label "x"@EN ; dcterms:description "d" .\n',
    "c1-in-iri": '<{q}\u0085z> a ant:Actant ; rdfs:label "x" ; dcterms:description "d" .\n',
}


@pytest.mark.parametrize("case", sorted(HAND))
def test_R17_a_hand_written_turtle_record_is_admitted_or_refused_on_one_line(tmp_path, case):
    text = HEADER + HAND[case].format(q=CASE + "actant/q")
    _, _, got = _admit(tmp_path, "ant", write_file("form/shared/x.ttl", text))
    assert type(got).__name__ in ("Admitted", "Refused", "SurfaceError"), got
    if type(got).__name__ != "Admitted":
        one_line(found_of(got))


def test_R17_an_attachment_s_mark_damaged_outside_is_reported_and_admission_never_raises(tmp_path):
    from byoo_surface.layer import operations as ops

    s = started(tmp_path / "store", kind="scat", instance="ob")
    done = ops.act(s.session(ANA, "ob"), "set_status", "land", attachments={"signature": "=json:xyz"},
                   params={"record": "concerns/c1.md", "to": "draft"})  # fmt: skip
    assert isinstance(done, ops.Landed)

    def edit(work):
        for p in (work / "records").rglob("*"):
            if p.is_file() and b"=json:" in p.read_bytes():
                p.write_bytes(
                    re.sub(rb'=json:[^"\n]*(\\"[^"]*\\")?', b"=json:{bad", p.read_bytes(), count=1)
                )

    outsider(s, "ob", tmp_path / "out", edit)
    assert isinstance(ops.state(s.session(ANA, "ob")), SurfaceError)
    assert type(outside.admit_outside(s.session(ANA, "ob"), "take")).__name__ == "Admitted"
    assert not isinstance(ops.trajectory(s.session(ANA, "ob")), SurfaceError)


def test_R19_a_relative_iri_is_refused_naming_the_file_whatever_the_working_folder(
    tmp_path, monkeypatch
):
    text = HEADER + '<q> a ant:Actant ; rdfs:label "x" ; dcterms:description "d" .\n'
    messages = []
    for where in ("one", "two"):
        (tmp_path / where).mkdir()
        monkeypatch.chdir(tmp_path / where)
        with pytest.raises(ValueError) as refused:
            TURTLE.read({"shared/x.ttl": text.encode()})
        one_line(str(refused.value))
        assert "shared/x.ttl" in str(refused.value) and where not in str(refused.value)
        messages.append(str(refused.value))
    assert messages[0] == messages[1]
    based = "@base <https://example.org/> .\n" + text
    assert list(TURTLE.read({"shared/x.ttl": based.encode()})) == ["https://example.org/q"]


def _bomb(levels: int, fan: int = 9) -> bytes:
    lines = ["---", "type: c", "l0: &l0 [x]"]
    for i in range(1, levels + 1):
        lines.append(f"l{i}: &l{i} [" + ", ".join(f"*l{i - 1}" for _ in range(fan)) + "]")
    lines.append("---")
    return "\n".join(lines).encode()


@pytest.mark.parametrize("levels", [3, 4, 6, 7, 9])
def test_R19_a_page_whose_aliases_expand_past_the_bound_is_refused_at_once(levels):
    began = time.monotonic()
    if levels <= 4:
        assert PAGES.read({"a.md": _bomb(levels)})["a.md"]["type"] == "c"
    else:
        with pytest.raises(ValueError) as refused:
            PAGES.read({"a.md": _bomb(levels)})
        one_line(str(refused.value))
        assert "a.md" in str(refused.value)
    assert time.monotonic() - began < 5


@pytest.mark.parametrize("depth", [300, 3000])
def test_R19_a_page_nested_past_the_step_s_depth_is_refused_naming_the_file(depth):
    page = ("---\ntype: c\nv: " + "[" * depth + "]" * depth + "\n---\n").encode()
    with pytest.raises(ValueError) as refused:
        PAGES.read({"deep.md": page})
    one_line(str(refused.value))
    assert "deep.md" in str(refused.value)


def test_R19_a_file_past_the_size_bound_is_refused_naming_it():
    assert hasattr(forms, "FILE_BYTES")
    page = b"---\ntype: c\nv: '" + b"x" * (forms.FILE_BYTES + 1) + b"'\n---\n"
    with pytest.raises(ValueError) as refused:
        PAGES.read({"big.md": page})
    one_line(str(refused.value))
    assert "big.md" in str(refused.value)


@pytest.mark.parametrize(
    "tag",
    ["en", "en-US", "abcdefgh", "abcdefghi", "en-123456789", "x-abcdefghijk", "zh-Hans-CN-x-priv"],
)
def test_R19_a_language_tag_turtle_takes_is_read_and_written_back(tag):
    ttl = (
        HEADER
        + f'<{CASE}actant/q> a ant:Actant ; rdfs:label "x" ; dcterms:description "d"@{tag} .\n'
    ).encode()
    recs = TURTLE.read({"shared/x.ttl": ttl})
    assert recs[CASE + "actant/q"]["fields"]["description"] == [{"@value": "d", "@language": tag}]
    assert forms.same(TURTLE.read(TURTLE.write(recs)), recs)


def _deep(kind, depth):
    v = "x"
    for _ in range(depth):
        v = [v] if kind == "list" else {"k": v}
    return v


def test_R19_both_codecs_hold_values_to_the_step_s_depth_and_odd_keys_on_a_page():
    for depth in (50, 150, 199):
        for kind in ("list", "dict"):
            rec = {"c.md": {"type": "c", "v": _deep(kind, depth)}}
            assert forms.same(PAGES.read(PAGES.write(rec)), rec)
            ant = {NAME: {"type": "Actant", "fields": {"label": ["a"], "description": [_deep(kind, depth)]},
                          "scope": {"case": "hotel-keys"}}}  # fmt: skip
            assert forms.same(TURTLE.read(TURTLE.write(ant)), ant)
    for key in (1, True, None, 1.5, 2**70, b"x", -0.0, math.inf, "k" * 1100, "k" * 100000):
        rec = {"c.md": {"type": "c", key: "v"}}
        assert forms.same(PAGES.read(PAGES.write(rec)), rec), repr(key)[:40]
    for key in (frozenset({1}), (1, 2)):
        with pytest.raises(ValueError):
            PAGES.write({"c.md": {"type": "c", key: "v"}})
    for rec in ({"type": "c", 1: "a", "1": "b"}, {"type": "c", True: "a", 2: "b"},
                {"type": "c", "v": "x" * 5_000_000}, {"type": "c", **{f"k{i}": i for i in range(10000)}},
                {"type": 5}, {"type": None}, {"type": ["a"]}):  # fmt: skip
        assert forms.same(PAGES.read(PAGES.write({"c.md": rec})), {"c.md": rec})


def _vaults() -> list[Path]:
    base = ROOT / "packages" / "scat-tools"
    return sorted({p.parent for p in base.rglob("scat.toml")})


def _pages_of(root: Path) -> dict[str, bytes]:
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in sorted(root.rglob("*.md"))}


def test_R19_every_real_scat_vault_round_trips_through_the_page_codec_exactly():
    total = 0
    for root in _vaults():
        files = _pages_of(root)
        recs = PAGES.read(files)
        if not recs:
            continue
        written = PAGES.write(recs)
        assert forms.same(PAGES.read(written), recs), root.name
        with tempfile.TemporaryDirectory() as d:
            for n, b in written.items():
                p = Path(d, n)
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(b)
            assert {pg.path for pg in vault.read_vault(d).pages} == set(recs)
        total += len(recs)
    assert total > 250, total


def test_R19_every_ant_case_round_trips_through_the_turtle_codec_exactly_and_the_same_every_time():
    for case in domain.CASES:
        recs = cases.read_case(case)
        files = TURTLE.write(recs)
        assert forms.same(TURTLE.read(files), recs), "a case"
        assert TURTLE.write(TURTLE.read(files)) == files


_WORDS = ["yes", "no", "on", "off", "null", "~", "true", "y", "N", "0o17", "017", "0x1f", "1:30",
          "2001-12-14", "<<", "=", "*a", "&a", "!!str", "1e300", "-0.0", "1_000", "+1", ".5", "-", "?",
          ":", "a: b", "a #b", "#x", "---", "...", "%YAML 1.1", "@x", "`x", "'", '"', "\\", "", "  ",
          " lead", "trail ", "\tx", "a\nb", "\r\n", "\x85", "\u2028", "\ufeff", "\x00", "\x7f", "e\u0301",
          "\U0001f600", "\ud800", "\U0010ffff", "\uffff", "x" * 1500, "a" * 1030]  # fmt: skip
_NAMES = ["a/b.md", "concerns/c.md", "n.md", "x y/\u00e9.md", "deep/a/b/c/d.md", "1.md", "null.md",
          "a b.md", " a.md", "A.md", "a.md.md", "a#b.md", "a|b.md", "a[b].md", "con.md", "a\u2028b.md",
          "a\x85b.md", "x" * 200 + ".md", "@a.md"]  # fmt: skip


def _scalar(rng):
    t = rng.random()
    if t < 0.4:
        return rng.choice(_WORDS)
    if t < 0.5:
        return rng.randint(-(10 ** rng.randint(1, 25)), 10 ** rng.randint(1, 25))
    if t < 0.65:
        return rng.choice([1e300, 1e-7, -0.0, math.nan, math.inf, -math.inf, 5e-324, 0.1])
    if t < 0.75:
        return rng.choice([True, False, None])
    if t < 0.8:
        return bytes(rng.randrange(256) for _ in range(rng.randint(0, 8)))
    if t < 0.85:
        return {rng.choice(["a", 1, "yes", None, 1.5]) for _ in range(rng.randint(0, 3))}
    return rng.choice(_WORDS)


def _value(rng, d=0):
    t = rng.random()
    if d > 3 or t < 0.55:
        return _scalar(rng)
    if t < 0.8:
        return [_value(rng, d + 1) for _ in range(rng.randint(0, 3))]
    return {rng.choice(_WORDS + ["k", "1"]): _value(rng, d + 1) for _ in range(rng.randint(0, 3))}


def test_R19_seeded_random_pages_round_trip_exactly_through_scat_s_readers():
    rng = random.Random(4)
    for _ in range(150):
        recs = {}
        for _ in range(rng.randint(1, 3)):
            rec = {"type": rng.choice(["concern", "narrative", rng.choice(_WORDS)])}
            for _ in range(rng.randint(0, 4)):
                k = rng.choice(_WORDS + ["links", "status"])
                rec[k] = (
                    [rng.choice(["a", "b-c", "x y", "\u00e9", "has.dot", "x|y", " p"]) for _ in range(3)]
                    if k == "links" else _value(rng)
                )  # fmt: skip
            recs[rng.choice(_NAMES)] = rec
        try:
            files = PAGES.write(recs)
        except ValueError as refused:
            one_line(str(refused))
            continue
        back = PAGES.read(files)
        assert forms.same(back, recs), repr(recs)[:300]
        assert PAGES.write(back) == files
        with tempfile.TemporaryDirectory() as d:
            for n, b in files.items():
                p = Path(d, n)
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(b)
            assert {pg.path for pg in vault.read_vault(d).pages} == set(recs)


_TEXTS = ["", "a", " a", "a\nb", "a\tb", "\\", '"', "'''", '"""', "<x>", "#x", "\u2028", "\u0085",
          "\x00x", "\x7f", "e\u0301", "\U0001f600", "\ud800", "a\ufeffb", "yes", "042", "x" * 3000]  # fmt: skip
_DT = [XSD + "integer", XSD + "decimal", XSD + "boolean", XSD + "date", XSD + "string",
       "http://example.org/dt", "http://www.w3.org/1999/02/22-rdf-syntax-ns#JSON"]  # fmt: skip
_LEX = ["042", "1.50", "TRUE", "+5", "1E3", "", "2001-12-14", "  7  ", "-0", "INF", "00"]
_TAGS = ["en", "en-US", "EN", "zh-Hans-CN", "x-private", "abcdefghij", "en-123456789"]
_IRIS = ["https://example.org/a", "urn:x-test:\u00e9", "mailto:a@b.c", "https://example.org/a#f",
         "tag:a,2001:b", "https://example.org/" + "a" * 500]  # fmt: skip


def _term(rng):
    t = rng.random()
    if t < 0.3:
        return {"@value": rng.choice(_TEXTS + _LEX), "@type": rng.choice(_DT)}
    if t < 0.5:
        return {"@value": rng.choice(_TEXTS), "@language": rng.choice(_TAGS)}
    if t < 0.6:
        return {"@value": rng.choice(_TEXTS)}
    if t < 0.75:
        return {"@id": rng.choice(_IRIS)}
    if t < 0.9:
        return rng.choice(_TEXTS)
    return rng.choice([1, 2**70, 1.5, -0.0, math.nan, True, None, [1, {"k": [None]}], {"a b": 1}])


def test_R19_seeded_random_ant_records_round_trip_exactly_through_ant_s_reader():
    rng = random.Random(5)
    keys = list(domain.FIELD_PREDICATES) + ["unknownkey"]
    types = list(cases.TYPE_NAME.values())
    for _ in range(150):
        recs = {}
        for j in range(rng.randint(1, 3)):
            fields = {
                rng.choice(keys): [_term(rng) for _ in range(rng.randint(0, 3))] for _ in range(3)
            }
            rec = {"type": rng.choice(types), "fields": fields}
            rec["scope"] = rng.choice([{"case": "hotel-keys"}, {"case": "c", "perspective": "p1"}, {},
                                       {"case": ["c1", "c2"]}, {"case": "a b"}])  # fmt: skip
            recs[rng.choice(_IRIS[:-1] + [CASE + f"actant/{j}"])] = rec
        try:
            files = TURTLE.write(recs)
        except ValueError as refused:
            one_line(str(refused))
            continue
        assert forms.same(TURTLE.read(files), recs), repr(recs)[:300]
        assert TURTLE.write(TURTLE.read(files)) == files


def test_R19_a_nested_object_is_written_to_the_turtle_as_its_json():
    nested = {"a": [1, {"b": None}], "c": "d"}
    rec = {NAME: {"type": "Actant", "fields": {"label": ["a"], "description": [nested]},
                  "scope": {"case": "hotel-keys"}}}  # fmt: skip
    ((_, blob),) = TURTLE.write(rec).items()
    g = Graph().parse(data=blob.decode(), format="turtle")
    rdf_json = URIRef("http://www.w3.org/1999/02/22-rdf-syntax-ns#JSON")
    values = [
        json.loads(str(o))
        for _, p, o in g
        if getattr(o, "datatype", None) == rdf_json and str(p) != forms.EXACT
    ]
    assert nested in values, values


def test_R19_the_guard_refuses_a_record_read_back_that_was_not_written():
    def reader(files):
        got = read_pages(files)
        got["ghost.md"] = {"type": "concern"}
        return got

    c = forms.MarkdownFrontMatter(read=reader)
    with pytest.raises(ValueError) as refused:
        c.write({"real.md": {"type": "concern"}})
    assert "ghost.md" in str(refused.value)


def test_R19_a_page_name_with_a_hidden_folder_is_refused_naming_it():
    with pytest.raises(ValueError) as refused:
        PAGES.write({".h/x.md": {"type": "concern"}})
    assert ".h/x.md" in str(refused.value)


def test_R19_a_set_is_written_in_the_same_order_in_every_process():
    program = (
        "import hashlib, sys\n"
        "from byoo_surface import forms\n"
        "from scat_tools.pairing import FORM\n"
        "c = forms.resolve(FORM)\n"
        "rec = {'s.md': {'type': 'c', 'v': {'pear', 'apple', 'fig', 'kiwi', 'plum', 'lime', 1, 2.5, None}}}\n"
        "sys.stdout.write(hashlib.sha256(c.write(rec)['s.md']).hexdigest())\n"
    )
    outs = set()
    for seed in ("1", "2", "3"):
        env = {**os.environ, "PYTHONHASHSEED": seed, "PYTHONPATH": os.pathsep.join(sys.path)}
        done = subprocess.run(
            [sys.executable, "-c", program], check=False, env=env, capture_output=True, text=True
        )
        assert done.returncode == 0, done.stderr[-500:]
        outs.add(done.stdout)
    assert len(outs) == 1, outs
