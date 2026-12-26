"""R-19: each named codec keeps X_D exactly. What an entry can hold is written and read back EQUAL (of the same
kinds, floats to the bit, NaN as NaN), with no refusal: YAML's special words, numeric-looking texts, floats,
control characters, unicode, empty and long texts, links, and for RDF Turtle the lexical form of a typed literal
(`"042"^^xsd:integer` stays `042`), language tags as written, IRIs, plain JSON values beside value objects, nested
objects, the order of a field's values and the shape of a scope. The read-back check is only a guard: it refuses,
before anything is written and naming the record, only what the form cannot represent at all (a record name
that is no IRI, a value object that is no RDF term, a kind of value no reader gives back). A refusal never
leaves the instance unreadable.

The corpus runs through each entry's own reader: SCAT's vault reader for `markdown-front-matter`, ANT's case
reader for `rdf-turtle`; and through the git store by the surface's own operations.
"""

from __future__ import annotations

import copy
import math

import pytest
from byoo_surface.layer import operations as ops
from byoo_surface.layer.bundle import installed_of
from byoo_surface.stores.git import GitStore
from forms_kit import ANT_BUNDLE, ANT_FORM, SCAT_BUNDLE, SCAT_FORM
from rdflib import Graph, Literal, URIRef
from support.hostile import impostor
from surface_kit import ANA, BOT, SEED, bindings_for, surface

XSD = "http://www.w3.org/2001/XMLSchema#"
CASE = "https://w3id.org/ant/cases/hotel-keys/"
TRANSLATION = CASE + "translation/main"


def forms():
    try:
        from byoo_surface import forms as module
    except ImportError as exc:  # pragma: no cover
        raise AssertionError(f"the surface has no named codecs: {exc}") from None
    return module


def same(a, b) -> bool:
    """Equal and of the same kinds all through; a float equal to the bit (so NaN is NaN, -0.0 is -0.0)."""
    if type(a) is not type(b):
        return False
    if type(a) is float:
        return repr(a) == repr(b)
    if type(a) is dict:
        return a.keys() == b.keys() and all(
            type(k) is type(next(j for j in b if j == k)) and same(a[k], b[k]) for k in a
        )
    if type(a) in (list, tuple):
        return len(a) == len(b) and all(same(x, y) for x, y in zip(a, b, strict=True))
    return a == b


# ---- the corpus ----------------------------------------------------------------------------------------

WORDS = [
    "yes", "no", "on", "off", "y", "n", "Y", "N", "true", "false", "True", "FALSE", "TRUE", "null",
    "Null", "NULL", "~", "", " ", "  two  ", "042", "0x1f", "0o17", "1e3", "1e300", "1_000", "1:30",
    ".inf", "-.inf", ".nan", "nan", "inf", "-", "---", "...", "- a", ": x", "a: b", "#c", "a #c", "[x]",
    "{x}", "&a", "*a", "!t", "!!str", "%", "@", "`", "'", '"', "\\", "\\n", "<<", "=", "?", "|", ">",
    "2026-12-22", "2026-12-22T10:00:00Z", "12:30:00", "0", "-0", "+1", "1.", ".5",
]  # fmt: skip
CONTROLS = [chr(c) for c in range(0x20)] + ["\x7f", "\x85", "\u2028", "\u2029", "\ufeff", "\ufffe"]
UNICODE = [
    "é", "日本語", "😀", "e\u0301", "\u05e9\u05dc\u05d5\u05dd", "a\u200bb", "\U0010fffd", "\ud800", "x\udfffy",
]  # fmt: skip
LONG = ["x" * 5000, "word " * 2000, "ä" * 3000]
TEXTS = WORDS + CONTROLS + UNICODE + LONG + [f"a{c}b" for c in CONTROLS]
FLOATS = [
    1.5, 0.1, 1 / 3, 1e300, 1e-07, -0.0, 0.0, 5e-324, 1.7976931348623157e308, 1e16, 123456789.0, -2.5,
    math.inf, -math.inf, math.nan,
]  # fmt: skip
NUMBERS = [0, -1, 7, 2**64, -(2**70), 10**100, True, False, None, *FLOATS]
LINKS = ["a-b", "-lead", "trail-", "café", "two words", "x--y", "日本", "a'b", "a(b)", "Concern 9"]


# ---- the page codec, through SCAT's own reader -----------------------------------------------------------


def pages():
    return forms().resolve(SCAT_FORM)


def page(**fields):
    return {"type": "concern", **fields}


@pytest.mark.parametrize("text", TEXTS, ids=range(len(TEXTS)))
def test_R19_a_text_value_reads_back_equal_through_scat_s_reader(text):
    records = {"concerns/c.md": page(said=text, listed=[text, "x"])}
    assert same(pages().read(pages().write(records)), records)


@pytest.mark.parametrize("text", TEXTS, ids=range(len(TEXTS)))
def test_R19_a_text_key_reads_back_equal_through_scat_s_reader(text):
    records = {"concerns/c.md": {"type": "concern", text: "v"} if text != "type" else page()}
    assert same(pages().read(pages().write(records)), records)


@pytest.mark.parametrize("value", NUMBERS, ids=[repr(v) for v in NUMBERS])
def test_R19_a_number_truth_value_or_none_reads_back_equal_through_scat_s_reader(value):
    records = {"concerns/c.md": page(n=value, inner={"k": [value, {"v": value}]})}
    assert same(pages().read(pages().write(records)), records)


def test_R19_nested_values_bytes_and_sets_read_back_equal_through_scat_s_reader():
    records = {
        "concerns/c.md": page(
            nested={"a": {"b": [1, "x", None, [], {}]}, "": [[["deep"]]], "042": {"yes": "no"}},
            raw=b"\x00\x01\xff",
            group={"a", "b", "042"},
            empty="",
            weights=[1.5, 2.0],
            **{"null": None, "~": "~", "1": 1, "yes": "yes"},
        ),
        "narratives/n 1.md": page(type="narrative"),
        "deep/er/path/é.md": page(),
    }
    assert same(pages().read(pages().write(records)), records)


def test_R19_links_with_hyphens_non_ascii_and_spaces_read_back_as_links_in_order():
    records = {"narratives/n.md": page(links=LINKS)}
    files = pages().write(records)
    body = files["narratives/n.md"].decode()
    assert body.count("- [[") == len(LINKS)  # each a page link in the body, not in the front matter
    assert same(pages().read(files), records)


@pytest.mark.parametrize(
    "links",
    [[], ["a", "a"], ["has.dot"], ["has/slash"], ["x|alias"], [" pad"], ["a`b`c"], [3], "one"],
)
def test_R19_a_links_value_the_body_cannot_hold_is_kept_in_the_front_matter(links):
    records = {"narratives/n.md": page(links=links)}
    assert same(pages().read(pages().write(records)), records)


def test_R19_a_page_is_written_the_same_way_every_time():
    records = {"concerns/c.md": page(b=1, a=[1.5, "yes"], z={"k": None})}
    assert pages().write(records) == pages().write(copy.deepcopy(records))


@pytest.mark.parametrize(
    "name, record, named",
    [
        ("../up.md", page(), "../up.md"),
        ("c.txt", page(), "c.txt"),
        (".hidden/c.md", page(), ".hidden/c.md"),
        ("templates/c.md", page(), "templates/c.md"),
        ("concerns/c.md", {"no": "type"}, "type"),
        ("concerns/c.md", page(pair=(1, 2)), "tuple"),
        ("concerns/c.md", page(frozen=frozenset({1})), "frozenset"),
    ],
    ids=["outside", "not-md", "hidden", "templates", "no-type", "tuple", "frozenset"],
)
def test_R19_the_page_codec_refuses_only_what_a_page_cannot_hold_naming_the_record(
    name, record, named
):
    with pytest.raises(ValueError) as refused:
        pages().write({name: record})
    text = str(refused.value)
    assert "\n" not in text and named in text


# ---- the Turtle codec, through ANT's own reader -------------------------------------------------------------


def _copies(blob: bytes) -> list:
    """The exact copies a Turtle file holds."""
    graph = Graph().parse(data=blob.decode(), format="turtle")
    return list(graph.triples((None, URIRef(forms().EXACT), None)))


def turtle():
    return forms().resolve(ANT_FORM)


def actant(name: str, description, **more) -> dict:
    return {
        CASE + "actant/" + name: {
            "type": "Actant",
            "fields": {"label": [name], "description": [description], **more},
            "scope": {"case": "hotel-keys"},
        }
    }


VALUES = [
    {"@value": "042", "@type": XSD + "integer"},
    {"@value": "TRUE", "@type": XSD + "boolean"},
    {"@value": "1.50", "@type": XSD + "decimal"},
    {"@value": "abc", "@type": XSD + "integer"},
    {"@value": "x", "@language": "en-US"},
    {"@value": "x", "@language": "EN"},
    {"@value": "x"},
    {"@value": "", "@language": "de"},
    {"@id": CASE + "network"},
    {"@id": "urn:x-test:é"},
    42, 1.5, True, False, None, 10**30, math.nan, math.inf, -0.0,
    {"a": {"b": [1, "x", None]}},
    {"k": {"@value": "042", "@type": XSD + "integer"}},
    [1, [2, {"@id": CASE + "network"}]],
    {},
    [],
]  # fmt: skip


@pytest.mark.parametrize("value", VALUES, ids=range(len(VALUES)))
def test_R19_a_value_reads_back_equal_through_ant_s_reader(value):
    records = actant("p", value)
    assert same(turtle().read(turtle().write(records)), records)


@pytest.mark.parametrize("text", TEXTS, ids=range(len(TEXTS)))
def test_R19_a_text_reads_back_equal_through_ant_s_reader(text):
    records = actant("p", text)
    assert same(turtle().read(turtle().write(records)), records)


def test_R19_order_duplicates_and_scope_shapes_read_back_as_written():
    records = {
        **actant("a", "d", participatesIn=[{"@id": CASE + "z"}, {"@id": CASE + "a"}]),
        **actant("b", "d", participatesIn=[{"@id": CASE + "a"}, {"@id": CASE + "a"}]),
        CASE + "actant/c": {
            "type": "Actant",
            "fields": {"label": ["c"], "description": []},
            "scope": {"case": "hotel-keys", "perspective": ["_default", "other"]},
            "note": "a key ANT's reader does not read",
        },
        CASE + "actant/d": {"type": "Actant", "fields": {"label": ["d"]}, "scope": {}},
        CASE + "actant/e": {"type": "Unknown", "fields": {"label": ["e"], "nope": ["x"]}},
    }
    assert same(turtle().read(turtle().write(records)), records)


SCOPES = [
    ({}, "kept"),
    ({"case": "hotel-keys"}, "kept"),
    ({"case": "hotel-keys", "perspective": ["_default"]}, "kept"),
    ({"case": "hotel-keys", "perspective": ["_default", "other"]}, "kept"),
    ({"case": ["hotel-keys"]}, "refused"),
    ({"case": "a/b"}, "refused"),
    ({"perspective": ["_default"]}, "kept"),
    ({"perspective": ["_default", "other"]}, "kept"),
    ({"perspective": "_default"}, "refused"),
    ({"case": "hotel-keys", "perspective": "_default"}, "refused"),
    ({"case": "hotel-keys", "perspective": ["other", "_default"]}, "refused"),
    ({"case": "hotel-keys", "perspective": ["_default", "_default"]}, "refused"),
    ({"case": "hotel-keys", "perspective": []}, "refused"),
    ({"extra": 1}, "refused"),
    ({"case": ["hotel-keys"], "perspective": ["_default", "other"], "extra": 1}, "refused"),
]
"""Scope shapes, each read back as written by ANT's own reader from its files' place (kept) or not (refused)."""


def _oracle_scope(name: str, record: dict) -> tuple[list[str], object]:
    """The files the entry places a record in, and the scope ANT's own reader gives back from them alone."""
    from ant_entry.cases import places

    paths = sorted(set(places(name, record)))
    graph = Graph().parse(data=f"<{name}> a <https://w3id.org/ant#Actant> .", format="turtle")
    got = ANT_FORM["read"]({p: graph for p in paths})
    return paths, got[name].get("scope", {})


@pytest.mark.parametrize(("scope", "outcome"), SCOPES, ids=[repr(s) for s, _ in SCOPES])
def test_R19_a_scope_is_read_back_as_written_or_refused_naming_the_file(scope, outcome):
    name = CASE + "actant/s"
    records = {name: {"type": "Actant", "fields": {"label": ["s"]}, "scope": scope}}
    paths, oracle = _oracle_scope(name, records[name])
    assert (outcome == "kept") == (oracle == scope and type(oracle) is type(scope))
    try:
        files = turtle().write(records)
    except ValueError as refused:
        files = refused
    if outcome == "kept":
        assert isinstance(files, dict), files
        assert same(turtle().read(files), records)
    else:
        assert isinstance(files, ValueError), "a scope the entry does not read back was written"
        text = str(files)
        assert "\n" not in text and len(text) <= 4000 and text.isprintable()
        assert any(f"`{p}`" in text for p in paths) and "scope" in text, text


def test_R19_ant_s_worked_case_is_written_as_plain_turtle_with_no_exact_copy():
    from ant_entry import cases

    records = cases.read_case("hotel-keys")
    files = turtle().write(records)
    assert not any(_copies(blob) for blob in files.values())
    assert same(turtle().read(files), records)


def test_R19_a_change_made_to_the_turtle_outside_wins_over_the_exact_copy():
    records = actant("p", {"@value": "042", "@type": XSD + "integer"}, participatesIn=[])
    records[CASE + "actant/p"]["fields"]["participatesIn"] = [
        {"@id": CASE + "z"},
        {"@id": CASE + "a"},
    ]
    files = turtle().write(records)
    ((path, blob),) = [(p, b) for p, b in files.items() if _copies(b)]
    graph = Graph().parse(data=blob.decode(), format="turtle")
    subject, label = URIRef(CASE + "actant/p"), URIRef("http://www.w3.org/2000/01/rdf-schema#label")
    graph.set(
        (subject, label, Literal("renamed outside"))
    )  # an edit by hand, beside the exact copy
    changed = {**files, path: graph.serialize(format="turtle").encode()}
    got = turtle().read(changed)
    assert got[CASE + "actant/p"]["fields"]["label"] == ["renamed outside"]


@pytest.mark.parametrize(
    "records, named",
    [
        (actant("p", "d") | {"not an iri": {"type": "Actant"}}, "not an iri"),
        ({CASE + "a b": {"type": "Actant"}}, "a b"),
        ({CASE + "a<b": {"type": "Actant"}}, "a<b"),
        (actant("p", {"@value": "x", "@type": "a b"}), "@type"),
        (actant("p", {"@value": "x", "@type": XSD + "int<eger"}), "@type"),
        (actant("p", {"@id": "no iri"}), "@id"),
        (actant("p", {"@value": "x", "@language": "en US"}), "@language"),
        (actant("p", {"@value": "x", "@language": "en", "@type": XSD + "string"}), "@type"),
        (actant("p", {"@language": "en"}), "@value"),
        (actant("p", {"@value": "x", "extra": 1}), "extra"),
        (actant("p", {"@value": 3}), "@value"),
        (actant("p", {"@value": {"a": 1}}), "@value"),
        (actant("p", (1, 2)), "tuple"),
        (actant("p", {1, 2}), "set"),
        (actant("p", b"raw"), "bytes"),
        (actant("p", {1: "x"}), "key"),
    ],
    ids=[
        "name",
        "name-space",
        "name-angle",
        "type-space",
        "type-angle",
        "id",
        "lang",
        "lang-and-type",
        "no-value",
        "extra-key",
        "value-number",
        "value-object",
        "tuple",
        "set",
        "bytes",
        "int-key",
    ],
)
def test_R19_the_turtle_codec_refuses_only_what_turtle_cannot_hold_naming_the_record(
    records, named
):
    with pytest.raises(ValueError) as refused:
        turtle().write(records)
    text = str(refused.value)
    assert "\n" not in text and named in text and "record `" in text


# ---- through the git store, by the surface's operations ------------------------------------------------


def _ant(tmp_path, instance="ant-faithful"):
    def opened():
        return surface(
            installed_of(ANT_BUNDLE),
            bindings=bindings_for("ant", instance),
            store=GitStore(tmp_path / "store"),
        )

    s = opened()
    begun = ops.start(s.session(ANA, instance), "ant", "the first state", SEED["ant"])
    assert type(begun).__name__ == "Admitted", begun
    return s, instance, opened


STORED = {
    "int": {"@value": "042", "@type": XSD + "integer"},
    "bool": {"@value": "TRUE", "@type": XSD + "boolean"},
    "lang": {"@value": "x", "@language": "en-US"},
    "n42": 42,
    "f": 1.5,
    "t": True,
    "vo": {"@value": "x"},
}


def test_R19_values_landed_on_the_git_store_read_back_equal_after_reopening(tmp_path):
    s, instance, opened = _ant(tmp_path)
    for key, value in STORED.items():
        rec = actant(key, value, participatesIn=[{"@id": CASE + "network"}])
        ((name, record),) = rec.items()
        done = ops.act(
            s.session(BOT, instance),
            "create_record",
            "land",
            params={"name": name, "record": record},
        )
        assert isinstance(done, ops.Landed), (key, done)
    moments = ops.state(s.session(ANA, instance)).records[TRANSLATION]["fields"]["hasMoment"]
    done = ops.act(
        s.session(BOT, instance), "edit_record", "land",
        params={"name": TRANSLATION, "fields": {"hasMoment": list(reversed(moments))}},
    )  # fmt: skip
    assert isinstance(done, ops.Landed), done
    landed = ops.state(s.session(ANA, instance))
    again = ops.state(opened().session(ANA, instance))
    assert same(again.records, landed.records)
    assert again.records[TRANSLATION]["fields"]["hasMoment"] == list(reversed(moments))
    for key, value in STORED.items():
        assert same(again.records[CASE + "actant/" + key]["fields"]["description"], [value])


def test_R19_a_page_landed_on_the_git_store_reads_back_equal_after_reopening(tmp_path):
    instance = "scat-faithful"

    def opened():
        return surface(
            installed_of(SCAT_BUNDLE),
            bindings=bindings_for("scat", instance),
            store=GitStore(tmp_path / "store"),
        )

    s = opened()
    begun = ops.start(s.session(ANA, instance), "scat", "the first state", SEED["scat"])
    assert type(begun).__name__ == "Admitted", begun
    for name in ("concerns/yes.md", "concerns/042.md", "concerns/null.md"):
        done = ops.act(
            s.session(ANA, instance), "stub", "land", params={"name": name, "type": "concern"}
        )
        assert isinstance(done, ops.Landed), (name, done)
    assert same(
        ops.state(opened().session(ANA, instance)).records,
        ops.state(s.session(ANA, instance)).records,
    )


def test_R19_a_state_the_form_cannot_hold_is_refused_and_the_instance_stays_readable(tmp_path):
    from byoo_surface.layer.refusals import SurfaceError

    s, instance, opened = _ant(tmp_path)
    before = ops.state(s.session(ANA, instance))
    name = CASE + "actant/a b"  # not an IRI: Turtle cannot name a subject so
    record = {"type": "Actant", "fields": {"label": ["x"], "description": ["y"]}, "scope": {}}
    got = ops.act(
        s.session(BOT, instance), "create_record", "land", params={"name": name, "record": record}
    )
    assert isinstance(got, SurfaceError | ops.Refused), got
    shown = got.found if isinstance(got, SurfaceError) else got.refusal.found
    assert "a b" in shown and "\n" not in shown
    after = ops.state(opened().session(ANA, instance))  # read back, never bricked
    assert same(after.records, before.records) and after.version == before.version


# ---- the guard itself, and the lexical form in the file ------------------------------------------------


def test_R19_the_guard_refuses_a_state_an_entry_s_reader_would_not_give_back():
    def losing(files):  # a reader that drops a field: what it reads is not what was written
        got = forms().resolve(SCAT_FORM).read(files)
        return {name: {k: v for k, v in rec.items() if k != "lost"} for name, rec in got.items()}

    form = forms().resolve({**SCAT_FORM, "read": losing})
    with pytest.raises(ValueError, match="record `concerns/c.md`"):
        form.write({"concerns/c.md": page(lost="x")})
    assert form.write({"concerns/c.md": page()})  # what it does give back is written

    def failing(parsed):
        raise RuntimeError("cannot read")

    turtle_form = forms().resolve({**ANT_FORM, "read": failing})
    with pytest.raises(ValueError, match="record `"):
        turtle_form.write(actant("p", "d"))


def test_R19_a_typed_literal_is_written_to_the_turtle_with_its_lexical_form():
    graph = ANT_FORM["graph"](actant("p", {"@value": "042", "@type": XSD + "integer"}))
    text = graph.serialize(format="turtle")
    assert "042" in text and " 42" not in text
    graph = ANT_FORM["graph"](actant("q", {"@value": "TRUE", "@type": XSD + "boolean"}))
    assert '"TRUE"' in graph.serialize(format="turtle") or "TRUE" in graph.serialize(
        format="turtle"
    )


SUGGESTED = [
    ({"case": ["hotel-keys"]}, {"case": "hotel-keys"}),
    (
        {"case": "hotel-keys", "perspective": "_default"},
        {"case": "hotel-keys", "perspective": ["_default"]},
    ),
    (
        {"case": "hotel-keys", "perspective": ["other", "_default"]},
        {"case": "hotel-keys", "perspective": ["_default", "other"]},
    ),
    (
        {"case": "hotel-keys", "perspective": ["_default", "_default"]},
        {"case": "hotel-keys", "perspective": ["_default"]},
    ),
    (
        {"case": ["hotel-keys"], "perspective": "_default"},
        {"case": "hotel-keys", "perspective": ["_default"]},
    ),
    ({"perspective": "_default"}, {"perspective": ["_default"]}),
    ({"case": "hotel-keys", "perspective": []}, None),
    ({"extra": 1}, None),
    ({"case": "hotel-keys", "extra": 1}, None),
    ({"case": "a/b"}, None),
    ("a text", None),
    (None, None),
]
"""Refused scope shapes, each with the form ANT's reader reads back that the refusal names (None: none)."""


@pytest.mark.parametrize(("scope", "instead"), SUGGESTED, ids=[repr(s) for s, _ in SUGGESTED])
def test_R19_a_refused_scope_names_the_form_to_write_instead_when_there_is_one(scope, instead):
    import json

    name = CASE + "actant/s"
    record = {"type": "Actant", "fields": {"label": ["s"]}, "scope": scope}
    paths, _ = _oracle_scope(name, record)
    try:
        turtle().write({name: record})
        text = None
    except ValueError as refused:
        text = str(refused)
    assert text is not None, "a scope the entry does not read back was written"
    assert "\n" not in text and len(text) <= 4000 and text.isprintable()
    assert any(f"`{p}`" in text for p in paths), text
    if instead is None:
        assert "instead" not in text, text
        return
    assert f"write {forms().shown(json.dumps(instead, ensure_ascii=True))} instead" in text, text
    fixed = {name: {**record, "scope": instead}}
    assert (
        _oracle_scope(name, fixed[name])[1] == instead
    )  # the suggested form is read back as written
    assert same(turtle().read(turtle().write(fixed)), fixed)


HOSTILE = [
    {"case": 10**5000},
    {"case": "x" * 10**6},
    {"case": "c", "perspective": ["x" * 10**6]},
    {"case": impostor("an object")},
    {"case": impostor("nan")},
    {"case": {"a": [10**5000]}},
]


@pytest.mark.parametrize("scope", HOSTILE, ids=range(len(HOSTILE)))
def test_R19_a_hostile_scope_is_a_bounded_one_line_refusal(scope):
    record = {"type": "Actant", "fields": {"label": ["s"]}, "scope": scope}
    try:
        turtle().write({CASE + "actant/s": record})
        text = None
    except ValueError as refused:
        text = str(refused)
    assert text is not None and "\n" not in text and len(text) <= 4000 and text.isprintable()
    assert "actant/s" in text, text
