"""Every text of the domain package that echoes a name or a value is shown through `byoo.shown`: whatever name a
declaration, a record or a graph holds, the refusal, finding or message is at most the documented bound
(`TEXT_BOUND` characters in each part), is one printable line (no newline, escape, bidirectional control or lone
surrogate is written raw), and holds the name as the formatter shows it (`shown_name`, or `shown_repr` where a text
was shown with `!r`: escaped, its first 1000 characters and its length when longer).

One case for each echo site of the package: the registry's refusals (the loader of rules, the locality statement,
the key `existence`, RR-86 to RR-88, a section written twice, the completeness refusals of RR-45), the findings of
every checker of the runner (field presence, value in a set, reference resolution, identity, the three
completeness families), the runner's own refusal, the loader's refusals of a target list, the conformance
adapter's refusals and findings, and the guidance store. Each case builds the instance with one hostile name at
one place and asserts the texts of that site. The names at each site: one text holding a newline, an escape, a
NUL, a right-to-left override, bidirectional controls, a C1 control, a line separator, a lone surrogate and an
astral character, then 10^6 characters (`combined`; the full set runs once at the formatter); and an astral
character alone, printable and shown unchanged. Where a text is accepted, or a site shows it unchanged (a locality
statement shows a line break as a space), every text runs. Each site is also checked to hand the name to the
formatter.
"""

from __future__ import annotations

import re
import subprocess
import sys
import types
import unicodedata
from typing import ClassVar

import pytest
from rdflib import RDF, BNode, Graph, Literal, Namespace, URIRef
from rdflib.namespace import SH
from support import budgets, sizes
from support.hostile import (
    HOSTILE_TEXTS,
    TAG,
    bypassed,
    combined,
    formatter_spy,
    shown_through_formatter,
)

from byoo.domain import (
    DeclarationError,
    Domain,
    FieldDecl,
    Finding,
    Record,
    RecordTypeDecl,
    Refusal,
    conform,
    load_domain,
    load_registry,
    parse_declarations,
    run,
)
from byoo.domain.guidance import Guidance
from byoo.shown import TEXT_BOUND, shown_name, shown_repr

NAMES = {
    k: HOSTILE_TEXTS[k]
    for k in (
        "long",
        "newline",
        "esc",
        "astral",
        "rtl",
        "c1",
        "nul",
        "surrogate",
        "bidi",
        "line-separator",
    )
}
KEPT = {"combined": combined(), "astral": HOSTILE_TEXTS["astral"]}
# a section's name and the first word of a locality statement hold no line break
UNBROKEN = combined("newline", "c1", "line-separator")
# a locality statement writes a line break as a space: it shows each of these as "a b", unchanged
BROKEN = {k: NAMES[k] for k in ("newline", "c1", "line-separator")}


def kept(sites, own=None):
    """Each site with the kept texts, or with those `own` gives it; the ids are `<text>-<site>`, as before."""
    own = own or {}
    return [
        pytest.param(s, t, id=f"{k}-{s}")
        for s in sorted(sites)
        for k, t in own.get(s, KEPT).items()
    ]


def routed(parts, text, given=None, also=()) -> bool:
    """Each part on its own holds `text` (or a short id the site built from it, `also`) only as the formatter
    returned it; and the first characters of the text as the caller gave it (`given`, by default `text`) stand in
    it only where the formatter returned them (the tag, a short id or prefix between), never raw or as `ascii` writes
    them. One part shows it. Call it while `formatter_spy` is on."""
    parts, forms = list(parts), (text, *also)
    short = (text if given is None else given)[:8]
    written = "".join(c if c.isprintable() else ascii(c)[1:-1] for c in short)
    traces = {short, ascii(short)[1:-1]} - {written}
    returned = re.compile(re.escape(TAG) + r"[\w:-]{0,12}" + re.escape(written))
    return all(
        any(not bypassed(p, f) for f in forms)
        and not any(t in p for t in traces)
        and p.count(written) == len(returned.findall(p))
        for p in parts
    ) and any(shown_through_formatter(p, f) for p in parts for f in forms)


BIDI = set("\u200e\u200f\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069")


def printable_line(text: str) -> bool:
    """No character that would break a line or drive a terminal: a control, a surrogate, a line or paragraph
    separator, a bidirectional control."""
    return not any(
        unicodedata.category(ch) in ("Cc", "Cs", "Zl", "Zp") or ch in BIDI for ch in text
    )


def hold(texts, name, *, shown: bool = True) -> None:
    """Each text is at most the bound and one printable line; unless `shown` is off, one of them holds the name
    as the formatter shows it."""
    texts = list(texts)
    assert texts
    for t in texts:
        assert isinstance(t, str)
        assert len(t) <= TEXT_BOUND, len(t)
        assert printable_line(t), repr(t[:80])
    if shown:
        forms = (shown_name(name), shown_repr(name))
        assert any(form in t for t in texts for form in forms), [t[:200] for t in texts]


# ---- a small domain, built as the loader would

LIB = Namespace("https://example.org/shelf#")


def text(key):
    return FieldDecl(key, None, None, None)


def ref(key, target=("shelf", "cart")):
    return FieldDecl(key, None, None, target)


def vset(key, values=("a", "b")):
    return FieldDecl(key, None, tuple(values), None)


def rtype(key, required=(), optional=()):
    return RecordTypeDecl(key, key, None, None, tuple(required), tuple(optional))


def build(*types, edges=()):
    return Domain({t.key: t for t in types}, {e.slug: e for e in edges})


def shelf(book_extra=(), others=()):
    """book (a title; optional place, kind and what `book_extra` adds), a shelf and a cart, and `others`."""
    book = rtype("book", [text("title")], [ref("place"), vset("kind"), *book_extra])
    return build(book, rtype("shelf", [text("title")]), rtype("cart", [text("title")]), *others)


DOMAIN = shelf()
RULE = {
    "kind": "field-presence",
    "tier": "t",
    "sense": "hard",
    "types": ["book"],
    "fields": ["title"],
}


def refused(rules=None, *, exceptions=None, tiers=("t",), domain=DOMAIN, declarations=None):
    """The refusals the registry raises for the declaration."""
    decl = declarations or {"rules": rules or {"R": RULE}, "exceptions": exceptions or {}}
    with pytest.raises(DeclarationError) as e:
        load_registry(decl, domain, tiers)
    return e.value.refusals


def parts(refusals, key=None):
    out = []
    for r in refusals:
        if key is None or r.place.endswith(f"key `{key}`"):
            out += [r.place, r.reason, r.required]
    assert out, [(r.place, r.reason) for r in refusals]
    return out


REGISTRY = {}


def registry_site(label):
    def register(fn):
        REGISTRY[label] = fn
        return fn

    return register


def ws(n: str) -> str:
    """What the locality statement makes of a name: its white space runs written as one space."""
    return " ".join(n.split())


@registry_site("exceptions, key")
def _(n):
    return parts(refused(exceptions={n: ""}), None), n


@registry_site("rule id")
def _(n):
    return parts(refused({n: {**RULE, "tier": ""}}), "tier"), n


@registry_site("a key no rule declaration has")
def _(n):
    return parts(refused({"R": {**RULE, n: 1}})), n


@registry_site("tier not declared")
def _(n):
    return parts(refused({"R": {**RULE, "tier": n}}), "tier"), n


@registry_site("tiers declared")
def _(n):
    return parts(refused({"R": {**RULE, "tier": "zz9"}}, tiers=(n, "u")), "tier"), n


@registry_site("sense")
def _(n):
    return parts(refused({"R": {**RULE, "sense": n}}), "sense"), n


@registry_site("kind outside DC-10 and DC-11")
def _(n):
    return parts(refused({"R": {**RULE, "kind": n}}), "kind"), n


@registry_site("kinds recorded")
def _(n):
    return parts(refused({"R": {**RULE, "kind": "zz9"}}, exceptions={n: "why"}), "kind"), n


@registry_site("type not declared")
def _(n):
    return parts(refused({"R": {**RULE, "types": [n]}}), "types"), n


@registry_site("field not declared")
def _(n):
    return parts(refused({"R": {**RULE, "fields": [n]}}), "fields"), n


@registry_site("field not declared by a type")
def _(n):
    domain = shelf(others=(rtype(n, [text("title")]),))
    rule = {**RULE, "types": [n, "book"], "fields": ["zz9"]}
    return parts(refused({"R": rule}, domain=domain), "fields"), n


@registry_site("edge type not declared")
def _(n):
    return parts(refused({"R": {**RULE, "edge_types": [n]}}), "edge_types"), n


@registry_site("count not a positive integer")
def _(n):
    rule = {**RULE, "kind": "completeness-connectivity", "count": n}
    return parts(refused({"R": rule}), "count"), n


@registry_site("a field that is no reference")
def _(n):
    domain = shelf(book_extra=(text(n),))
    rule = {**RULE, "kind": "completeness-reference-resolution", "fields": [n]}
    return parts(refused({"R": rule}, domain=domain), "fields"), n


@registry_site("a field that is no reference, of a type")
def _(n):
    domain = shelf(others=(rtype(n, [text("title")]),))
    rule = {**RULE, "kind": "completeness-reference-resolution", "types": [n], "fields": ["title"]}
    return parts(refused({"R": rule}, domain=domain), "fields"), n


@registry_site("locality: a record rule given a reach")
def _(n):
    return parts(refused({"R": {**RULE, "locality": f"record {n}"}}), "locality"), ws(n)


@registry_site("locality: a reach that is no number")
def _(n):
    return parts(refused({"R": {**RULE, "locality": f"neighbourhood {n}"}}), "locality"), ws(n)


@registry_site("locality: none of the three")
def _(n):
    word = ws(n).partition(" ")[0]
    return parts(refused({"R": {**RULE, "locality": f"{n} x"}}), "locality"), word


@registry_site("RR-86 a value of existence")
def _(n):
    rule = {**RULE, "kind": "reference-resolves", "fields": ["place"], "existence": n}
    return parts(refused({"R": rule}), "existence"), n


@registry_site("RR-87 a kind that takes no existence")
def _(n):
    rule = {**RULE, "kind": n, "existence": "elsewhere"}
    return parts(refused({"R": rule}, exceptions={n: "why"}), "existence"), n


def rr88(rule_id="R", types=("book",), fields=("place",), domain=DOMAIN):
    rule = {**RULE, "kind": "reference-resolves", "types": list(types), "fields": list(fields)}
    return refused({rule_id: {**rule, "existence": "elsewhere"}}, domain=domain)


@registry_site("RR-88 the rule")
def _(n):
    return parts(rr88(rule_id=n), "existence"), n


@registry_site("RR-88 the type")
def _(n):
    domain = shelf(others=(rtype(n, [text("title")], [ref("place")]),))
    return parts(rr88(types=(n,), domain=domain), "existence"), n


@registry_site("RR-88 the field")
def _(n):
    domain = shelf(book_extra=(ref(n),))
    return parts(rr88(fields=(n,), domain=domain), "existence"), n


def twice_parts(n):
    try:
        parse_declarations(f"[{n}]\nkind = x\n[{n}]\nkind = y\n")
    except DeclarationError as e:
        return parts(e.refusals), n
    raise AssertionError("a section written twice was not refused")


REGISTRY = types.MappingProxyType(
    REGISTRY
)  # filled once, by the registrations above: a later one raises


LOCALITY = {
    "locality: a record rule given a reach": {**KEPT, **BROKEN},
    "locality: a reach that is no number": {**KEPT, **BROKEN},
    "locality: none of the three": {
        "combined without line breaks": UNBROKEN,
        **BROKEN,
        "astral": KEPT["astral"],
    },
}


@pytest.mark.parametrize(("label", "name"), kept(REGISTRY, LOCALITY))
def test_a_refusal_of_the_registry_shows_a_name_as_the_formatter_does(label, name):
    """R-10, RR-45 to RR-47, RR-86 to RR-88: each part of each refusal is at most the bound, one printable line,
    and holds the name as shown (escaped; a long name by its first 1000 characters and its length)."""
    texts, expected = REGISTRY[label](name)
    hold(texts, expected)


@pytest.mark.parametrize(
    "name", [pytest.param(UNBROKEN, id="combined without line breaks"), KEPT["astral"]]
)
def test_a_section_written_twice_shows_its_name_as_the_formatter_does(name):
    """The section is a rule id: the refusal of `parse_declarations` holds it as shown."""
    texts, expected = twice_parts(name)
    hold(texts, expected)


@pytest.mark.parametrize("name", KEPT.values(), ids=KEPT)
def test_a_declaration_error_is_one_printable_line_for_one_refusal(name):
    (r,) = refused({"R": {**RULE, "tier": name}}, tiers=("t",))[:1]
    err = DeclarationError([r])
    assert len(str(err)) <= 3 * TEXT_BOUND + 40 and printable_line(str(err))


# ---- the findings of the runner's checkers


def findings(rules, records, domain=DOMAIN, exceptions=None):
    full = {k: {"tier": "t", "sense": "hard", **v} for k, v in rules.items()}
    reg = load_registry({"rules": full, "exceptions": exceptions or {}}, domain, ("t",))
    return run(reg, domain, records)


def rec(id_, type_="book", **values):
    return Record(id_, type_, {"title": "x", **values})


FINDING = {}


def finding_site(label):
    def register(fn):
        FINDING[label] = fn
        return fn

    return register


def finding_texts(found):
    assert found
    return [f.message for f in found]


@finding_site("field presence")
def _(n):
    domain = shelf(book_extra=(text(n),))
    rules = {"R": {"kind": "field-presence", "types": ["book"], "fields": [n]}}
    return finding_texts(findings(rules, [rec("b1")], domain))


@finding_site("value in a set, the value")
def _(n):
    rules = {"R": {"kind": "value-in-set", "types": ["book"], "fields": ["kind"]}}
    return finding_texts(findings(rules, [rec("b1", kind=n)]))


@finding_site("value in a set, the field")
def _(n):
    domain = shelf(book_extra=(vset(n),))
    rules = {"R": {"kind": "value-in-set", "types": ["book"], "fields": [n]}}
    return finding_texts(findings(rules, [Record("b1", "book", {"title": "x", n: "zz9"})], domain))


@finding_site("reference resolves, the value")
def _(n):
    rules = {"R": {"kind": "reference-resolves", "types": ["book"], "fields": ["place"]}}
    return finding_texts(findings(rules, [rec("b1", place=n)]))


@finding_site("reference resolves, the target types")
def _(n):
    book = rtype("book", [text("title")], [ref("place", (n, "shelf", n + "2"))])
    domain = build(book, rtype("shelf", [text("title")]))
    rules = {"R": {"kind": "reference-resolves", "types": ["book"], "fields": ["place"]}}
    return finding_texts(findings(rules, [rec("b1", place="gone")], domain))


@finding_site("identity unique, the fields")
def _(n):
    domain = shelf(book_extra=(text(n),))
    rules = {"R": {"kind": "identity-unique", "types": ["book"], "fields": [n]}}
    records = [Record(i, "book", {"title": "x", n: "same"}) for i in ("b1", "b2")]
    return finding_texts(findings(rules, records, domain))


@finding_site("identity unique, the records")
def _(n):
    rules = {"R": {"kind": "identity-unique", "types": ["book"], "fields": ["title"]}}
    return finding_texts(findings(rules, [rec(n), rec("b2")]))


@finding_site("completeness of reference resolution, the value")
def _(n):
    rules = {
        "R": {"kind": "completeness-reference-resolution", "types": ["book"], "fields": ["place"]}
    }
    return finding_texts(findings(rules, [rec("b1", place=n)]))


@finding_site("completeness of reference resolution, the field")
def _(n):
    domain = shelf(book_extra=(ref(n),))
    rules = {"R": {"kind": "completeness-reference-resolution", "types": ["book"], "fields": [n]}}
    return finding_texts(findings(rules, [Record("b1", "book", {"title": "x", n: "gone"})], domain))


@finding_site("completeness of coverage, the covering types")
def _(n):
    domain = shelf(others=(rtype(n, [text("title")]), rtype(n + "2", [text("title")])))
    rules = {"R": {"kind": "completeness-coverage", "types": ["book", n, n + "2"]}}
    return finding_texts(findings(rules, [rec("b1")], domain))


@finding_site("the runner has no checker for a rule's kind")
def _(n):
    rules = {"R": {"kind": n}}
    with pytest.raises(LookupError) as e:
        findings(rules, [rec("b1")], exceptions={n: "why"})
    return [str(e.value)]


@finding_site("the runner has no checker for a rule")
def _(n):
    rules = {n: {"kind": "k1"}}
    with pytest.raises(LookupError) as e:
        findings(rules, [rec("b1")], exceptions={"k1": "why"})
    return [str(e.value)]


FINDING = types.MappingProxyType(
    FINDING
)  # filled once, by the registrations above: a later one raises


# a long name's message is plain ASCII: of the texts, only it reaches the byte count's own path (byoo/bounded.py:94)
ASCII_MESSAGE = {k: {**KEPT, "long": NAMES["long"]} for k in FINDING if "runner" not in k}


@pytest.mark.parametrize(("label", "name"), kept(FINDING, ASCII_MESSAGE))
def test_a_finding_shows_a_name_as_the_formatter_does(label, name):
    """DC-9 to DC-11: the message of a finding is at most the bound, one printable line, and holds the name as
    shown."""
    hold(FINDING[label](name), name)


@pytest.mark.parametrize("name", NAMES.values(), ids=NAMES)
def test_a_finding_bounds_its_message_and_a_refusal_its_parts_when_built_directly(name):
    """The finding is the choke point of its message (a pairing's own check function may build one) and the
    refusal of its three parts, whoever builds them. The identifiers of a finding (rule, tier, sense, record and
    place) are data and are kept byte for byte: a caller reads them back."""
    f = Finding(name, name, name, name, name, name)
    r = Refusal(name, name, name)
    hold([f.message, r.place, r.reason, r.required], name, shown=False)
    assert len(str(r)) <= 3 * TEXT_BOUND + 40 and printable_line(str(r))
    assert (f.rule, f.tier, f.sense, f.record, f.place) == (name,) * 5


def test_a_finding_within_the_bound_is_unchanged():
    f = Finding("R", "t", "hard", "b1", "field `title` is missing or blank", "title")
    assert (f.rule, f.tier, f.sense, f.record, f.message, f.place) == (
        "R",
        "t",
        "hard",
        "b1",
        "field `title` is missing or blank",
        "title",
    )
    assert Finding("R", "t", "hard", "b1", "m").place is None


# ---- several long names in one text


def test_several_long_names_in_one_refusal_are_each_shown_and_the_whole_is_bounded():
    """A mutant that bounds only the first name, or only the whole, is caught: distinct long names stand in one
    `reason` and `required`, and each shows by its own head and length."""
    a, b, c = "a" * 10**6, "b" * 10**6, "c" * 10**6
    domain = shelf(others=(rtype(a, [text("title")]), rtype(b, [text("title")])))
    rule = {**RULE, "types": [a, b, "book"], "fields": [c]}
    got = [r for r in refused({"R": rule}, domain=domain) if r.place.endswith("key `fields`")]
    assert len(got) == 3
    for r in got:
        for part in (r.place, r.reason, r.required):
            assert len(part) <= TEXT_BOUND and printable_line(part)
    assert shown_name(c) in got[0].reason and shown_name(a) in got[0].reason
    assert shown_name(a) in got[0].required and shown_name(b) in got[0].required
    assert shown_name(b) in got[1].reason and shown_name(c) in got[1].reason


def test_several_long_names_in_one_finding_are_each_shown_and_the_whole_is_bounded():
    a, b, v = "a" * 10**6, "b" * 10**6, "v" * 10**6
    book = rtype("book", [text("title")], [ref("place", (a, b))])
    rules = {"R": {"kind": "reference-resolves", "types": ["book"], "fields": ["place"]}}
    (f,) = findings(rules, [rec("b1", place=v)], build(book))
    assert len(f.message) <= TEXT_BOUND and printable_line(f.message)
    for name in (v, a, b):
        assert shown_name(name) in f.message


def test_real_texts_are_worded_as_before():
    """The words of ordinary declarations and records are byte for byte what they were."""
    got = parts(refused({"R": {**RULE, "tier": "u"}}), "tier")
    assert got == [
        "rule R, key `tier`",
        "tier `u` is not declared",
        "one of the declared tiers: t",
    ]
    got = parts(refused({"R": {**RULE, "types": ["gone"]}}), "types")
    assert got == [
        "rule R, key `types`",
        "type `gone` is not declared by the domain",
        "a declared record type",
    ]
    got = parts(refused({"R": {**RULE, "types": ["book"], "fields": ["zz"]}}), "fields")
    assert got == [
        "rule R, key `fields`",
        "field `zz` is not declared by type `book`",
        "a field declared by every type the rule names (book)",
    ]
    rules = {"R": {"kind": "value-in-set", "types": ["book"], "fields": ["kind"]}}
    (f,) = findings(rules, [rec("b1", kind="zz")])
    assert f.message == "`zz` is not in the value set of `kind`"
    rules = {"R": {"kind": "reference-resolves", "types": ["book"], "fields": ["place"]}}
    (f,) = findings(rules, [rec("b1", place="gone")])
    assert f.message == "`gone` does not reach a `shelf` or `cart` record"
    rules = {"R": {"kind": "identity-unique", "types": ["book"], "fields": ["title"]}}
    got = findings(rules, [rec("b1"), rec("b2"), rec("b3")])
    assert {f.message for f in got} == {"identity (title) is shared by b1, b2, b3"}
    rules = {"R": {"kind": "completeness-coverage", "types": ["book", "shelf", "cart"]}}
    (f,) = findings(rules, [rec("b1")])
    assert f.message == "it has 0 related cart/shelf records and needs 1"


# ---- a value that is not a name: its type or its plain text, never its methods


class Hostile:
    """A value a record holds: every method that would show it raises."""

    ran: ClassVar[list[str]] = []

    def __repr__(self):
        Hostile.ran.append("repr")
        raise RuntimeError("repr ran")

    def __str__(self):
        Hostile.ran.append("str")
        raise RuntimeError("str ran")

    def __format__(self, spec):
        Hostile.ran.append("format")
        raise RuntimeError("format ran")


def _deep(n):
    x = "s1"
    for _ in range(n):
        x = [x]
    return x


def _itself():
    x: list = []
    x.append(x)
    return x


VALUES = {
    "an object": (Hostile(), "`Hostile`"),
    "an int of 5001 digits": (
        sizes.PAST_INT_DIGITS,
        f"`an int of {sizes.PAST_INT_DIGITS_COUNT} digits`",
    ),
    "a negative int of 5001 digits": (
        -sizes.PAST_INT_DIGITS,
        f"`an int of {sizes.PAST_INT_DIGITS_COUNT} digits`",
    ),
    "a list nested 100000 deep": (_deep(100_000), "`list`"),
    "a list holding itself": (_itself(), "`list`"),
    "a dict": ({"a": 1}, "`{'a': 1}`"),
    "a float": (2.5, "`2.5`"),
}


@pytest.mark.parametrize("label", sorted(VALUES))
@pytest.mark.parametrize(
    "kind", ["reference-resolves", "completeness-reference-resolution", "value-in-set"]
)
def test_a_value_whose_text_cannot_be_built_is_shown_by_its_type_and_never_raises(label, kind):
    """The records of a run are data: a value that is no text shows as the formatter shows it, and none of its
    methods runs."""
    value, wording = VALUES[label]
    Hostile.ran.clear()
    field = "kind" if kind == "value-in-set" else "place"
    rules = {"R": {"kind": kind, "types": ["book"], "fields": [field]}}
    try:
        got = findings(rules, [rec("b1", **{field: value})])
    except Exception as e:
        raise AssertionError(f"the run raised {type(e).__name__}: {e}"[:300]) from e
    assert got
    assert all(len(f.message) <= TEXT_BOUND and printable_line(f.message) for f in got)
    assert any(wording in f.message for f in got), [f.message for f in got]
    assert Hostile.ran == []


# ---- the cost of a text: the words of a long list are built once, and a group's findings share one

RUN_LONG_LIST = """
import time
from byoo.domain import Domain, FieldDecl, RecordTypeDecl, Record, load_registry, run

def t(key, required=(), optional=()):
    return RecordTypeDecl(key, key, None, None, tuple(required), tuple(optional))

names = tuple(f"t{i}" for i in range(100_000))
book = t("book", [FieldDecl("title", None, None, None)], [FieldDecl("place", None, None, names)])
domain = Domain({"book": book}, {})
rule = {"kind": "reference-resolves", "tier": "t", "sense": "hard", "types": ["book"], "fields": ["place"]}
reg = load_registry({"rules": {"R": rule}}, domain, ("t",))
records = [Record(f"b{i}", "book", {"title": "x", "place": f"gone{i}"}) for i in range(300)]
start = time.perf_counter()
got = run(reg, domain, records)
print(len(got), max(len(f.message) for f in got), round(time.perf_counter() - start, 1))
"""

RUN_SHARED_IDENTITY = """
import time
from byoo.domain import Domain, FieldDecl, RecordTypeDecl, Record, load_registry, run

book = RecordTypeDecl("book", "book", None, None, (FieldDecl("title", None, None, None),), ())
domain = Domain({"book": book}, {})
rule = {"kind": "identity-unique", "tier": "t", "sense": "hard", "types": ["book"], "fields": ["title"]}
reg = load_registry({"rules": {"R": rule}}, domain, ("t",))
records = [Record(f"book-number-{i}", "book", {"title": "same"}) for i in range(5000)]
start = time.perf_counter()
got = run(reg, domain, records)
print(len(got), max(len(f.message) for f in got), round(time.perf_counter() - start, 1))
"""


def in_a_child(code: str) -> tuple[int, int, float]:
    out = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, timeout=10, check=True
    )
    count, longest, took = out.stdout.split()
    return int(count), int(longest), float(took)


def test_a_finding_on_a_100000_name_target_list_is_bounded_and_its_words_are_built_once():
    count, longest, took = in_a_child(RUN_LONG_LIST)
    assert count == 300 and longest <= TEXT_BOUND and took < budgets.seconds(5)


def test_the_findings_of_a_group_of_5000_records_sharing_an_identity_are_bounded():
    count, longest, took = in_a_child(RUN_SHARED_IDENTITY)
    assert count == 5000 and longest <= TEXT_BOUND and took < budgets.seconds(5)


def counting(monkeypatch, name):
    """Count the calls of a word-building function of the registry (a missing one counts none)."""
    from byoo.domain import registry

    calls = []
    real = getattr(registry, name, None)

    def wrapper(*a, **kw):
        calls.append(a)
        return real(*a, **kw)

    monkeypatch.setattr(registry, name, wrapper, raising=False)
    return calls


def run_counting(monkeypatch, name, rules, records):
    """The findings of a run, and how many times the registry called the word-building function `name` in it."""
    full = {k: {"tier": "t", "sense": "hard", **v} for k, v in rules.items()}
    reg = load_registry({"rules": full}, DOMAIN, ("t",))
    calls = counting(monkeypatch, name)
    return run(reg, DOMAIN, records), calls


def test_the_words_of_a_target_list_are_built_once_for_each_type_and_field(monkeypatch):
    rules = {"R": {"kind": "reference-resolves", "types": ["book"], "fields": ["place"]}}
    records = [rec(f"b{i}", place=f"gone{i}") for i in range(20)]
    got, calls = run_counting(monkeypatch, "shown_names", rules, records)
    assert len(got) == 20 and len(calls) == 1


def test_the_words_of_a_group_sharing_an_identity_are_built_once_for_the_group(monkeypatch):
    rules = {"R": {"kind": "identity-unique", "types": ["book"], "fields": ["title"]}}
    got, calls = run_counting(monkeypatch, "joined", rules, [rec(f"b{i}") for i in range(20)])
    assert len(got) == 20 and len({f.message for f in got}) == 1 and len(calls) == 2


# ---- the loader's refusals of a target list

HEAD = """
@prefix lib:  <https://example.org/shelf#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
lib:Field a owl:Class ; rdfs:label "Field" .
lib:Book a owl:Class ; rdfs:label "Book" ; lib:key "book" ;
    lib:requiredField lib:f-title ; lib:optionalField lib:f-place .
lib:Shelf a owl:Class ; rdfs:label "Shelf" ; lib:key "shelf" ; lib:requiredField lib:f-title .
lib:f-title a lib:Field ; lib:key "title" .
"""
PLACE = LIB["f-place"]


def loader_graph(key="place"):
    g = Graph().parse(data=HEAD, format="turtle")
    g.add((PLACE, RDF.type, LIB.Field))
    g.add((PLACE, LIB.key, Literal(key)))
    return g


def chain_of(g, terms):
    nodes = [BNode() for _ in terms]
    for i, (node, term) in enumerate(zip(nodes, terms, strict=True)):
        g.add((node, RDF.first, term))
        g.add((node, RDF.rest, nodes[i + 1] if i + 1 < len(nodes) else RDF.nil))
    g.add((PLACE, LIB.targetType, nodes[0]))


def load_refusal(g) -> str:
    with pytest.raises(ValueError) as e:
        load_domain(g, LIB)
    return str(e.value)


LOADER = {}


def loader_site(label):
    def register(fn):
        LOADER[label] = fn
        return fn

    return register


@loader_site("two values, the field key")
def _(n):
    g = loader_graph(n)
    for c in "ab":
        g.add((PLACE, LIB.targetType, Literal("x" + c)))
    return load_refusal(g)


@loader_site("an empty list, the field key")
def _(n):
    g = loader_graph(n)
    g.add((PLACE, LIB.targetType, RDF.nil))
    return load_refusal(g)


@loader_site("a member that is no type name, language tagged")
def _(n):
    g = loader_graph()
    chain_of(g, [Literal("shelf"), Literal(n, lang="en")])
    return load_refusal(g)


@loader_site("a member that is no type name, typed")
def _(n):
    g = loader_graph()
    chain_of(g, [Literal(n, datatype=URIRef("urn:datatype:odd"))])
    return load_refusal(g)


@loader_site("a type named twice")
def _(n):
    g = loader_graph()
    chain_of(g, [Literal(n), Literal(n)])
    return load_refusal(g)


@loader_site("a list node with no first")
def _(n):
    g = loader_graph()
    node = BNode(n)
    g.add((PLACE, LIB.targetType, node))
    g.add((node, RDF.rest, RDF.nil))
    return load_refusal(g)


@loader_site("a list node with two firsts")
def _(n):
    g = loader_graph()
    node = BNode(n)
    g.add((PLACE, LIB.targetType, node))
    g.add((node, RDF.first, Literal("a")))
    g.add((node, RDF.first, Literal("b")))
    g.add((node, RDF.rest, RDF.nil))
    return load_refusal(g)


@loader_site("a list node with no rest")
def _(n):
    g = loader_graph()
    node = URIRef("urn:node:" + n)
    g.add((PLACE, LIB.targetType, node))
    g.add((node, RDF.first, Literal("a")))
    return load_refusal(g)


@loader_site("a cycle")
def _(n):
    g = loader_graph()
    node = BNode(n)
    g.add((PLACE, LIB.targetType, node))
    g.add((node, RDF.first, Literal("shelf")))
    g.add((node, RDF.rest, node))
    return load_refusal(g)


PREFIXED = {
    "a list node with no rest": "urn:node:"
}  # the node is shown by its whole name, the prefix too


LOADER = types.MappingProxyType(
    LOADER
)  # filled once, by the registrations above: a later one raises


@pytest.mark.parametrize(("label", "name"), kept(LOADER))
def test_a_refusal_of_the_loader_shows_a_name_as_the_formatter_does(label, name):
    """DC-4: a refusal of a target list is at most the bound, one printable line, and holds the name as shown."""
    hold([LOADER[label](name)], PREFIXED.get(label, "") + name)


def test_several_long_names_in_one_refusal_of_the_loader_are_each_shown():
    a, b = "a" * 10**6, "b" * 10**6
    g = loader_graph(a)
    chain_of(g, [Literal("shelf"), Literal(b, lang="en")])
    why = load_refusal(g)
    assert len(why) <= TEXT_BOUND and printable_line(why)
    assert shown_name(a) in why and shown_name(b) in why


def test_a_refusal_of_the_loader_within_the_bound_is_unchanged():
    g = loader_graph()
    chain_of(g, [Literal("shelf"), Literal("shelf")])
    assert load_refusal(g) == (
        "field `place`, key `targetType`: the type `shelf` is named more than once; "
        "required: each type once"
    )


# ---- the conformance adapter

EX = Namespace("urn:example:shelf:")
CONFORM = Namespace("https://w3id.org/byoo/conform#")


def violating(shape, focus):
    """A shape (a node shape that every book violates) and one book."""
    s = Graph()
    s.add((shape, RDF.type, SH.NodeShape))
    s.add((shape, SH.targetClass, EX.Book))
    s.add((shape, SH.nodeKind, SH.Literal))
    d = Graph()
    d.add((focus, RDF.type, EX.Book))
    return d, s


CONFORMANCE = {}


def conform_site(label):
    def register(fn):
        CONFORMANCE[label] = fn
        return fn

    return register


def conform_error(d, s, **kw):
    with pytest.raises((ValueError, LookupError)) as e:
        conform(d, s, **kw)
    return [str(e.value)]


@conform_site("a shape that states no rule")
def _(n):
    d, s = violating(BNode(n), BNode("x"))
    return conform_error(d, s)


@conform_site("a severity that maps to no tier")
def _(n):
    d, s = violating(EX.S, BNode("x"))
    s.add((EX.S, CONFORM.rule, Literal("R")))
    s.add((EX.S, SH.severity, URIRef(n)))
    return conform_error(d, s)


@conform_site("a severity that maps to no tier, the shape")
def _(n):
    d, s = violating(URIRef("urn:shape:" + n), BNode("x"))
    s.add((URIRef("urn:shape:" + n), CONFORM.rule, Literal("R")))
    s.add((URIRef("urn:shape:" + n), SH.severity, URIRef("urn:severity:none")))
    return conform_error(d, s)


@conform_site("a rule the registry does not declare")
def _(n):
    d, s = violating(EX.S, BNode("x"))
    s.add((EX.S, CONFORM.rule, Literal(n)))
    reg = load_registry({"rules": {"R": {**RULE}}}, DOMAIN, ("t",))
    return conform_error(d, s, registry=reg)


@conform_site("the finding's message")
def _(n):
    d, s = violating(EX.S, BNode(n))
    s.add((EX.S, CONFORM.rule, Literal(n)))
    s.add((EX.S, CONFORM.place, Literal(n)))
    s.add((EX.S, SH.message, Literal(n)))
    (f,) = conform(d, s)
    assert (f.rule, f.record, f.place) == (n, f"_:{n}", n)  # identifiers are kept as they are
    return [f.message]


CONFORMED = {"a severity that maps to no tier, the shape": "urn:shape:"}


CONFORMANCE = types.MappingProxyType(
    CONFORMANCE
)  # filled once, by the registrations above: a later one raises


# the finding's message: its rule, record and place are accepted and kept as written, for every text
@pytest.mark.parametrize(("label", "name"), kept(CONFORMANCE, {"the finding's message": NAMES}))
def test_the_conformance_adapter_shows_a_name_as_the_formatter_does(label, name):
    """R-8: a refusal or a finding of the adapter is at most the bound, one printable line, and holds the name
    as shown (a finding's own parts are bounded and escaped as a text; a refusal's names are shown as names)."""
    hold(CONFORMANCE[label](name), CONFORMED.get(label, "") + name, shown="message" not in label)


@pytest.mark.parametrize("name", NAMES.values(), ids=NAMES)
def test_a_finding_about_a_record_with_an_odd_name_is_kept_on_the_focus_route(name):
    """The focus route keeps the findings about the focus records by their identifiers, as written."""
    focus = URIRef("urn:book:" + name)
    d, s = violating(EX.S, focus)
    s.add((EX.S, CONFORM.rule, Literal("R")))
    (f,) = conform(d, s, focus=[focus], reach=0)
    assert f.record == str(focus)


# ---- the guidance store

GUIDANCE = {}


def guidance_site(label):
    def register(fn):
        GUIDANCE[label] = fn
        return fn

    return register


@guidance_site("a kind that is neither")
def _(n):
    with pytest.raises(ValueError) as e:
        Guidance().put("book", n, "content")
    return [str(e.value)]


@guidance_site("held twice, the record type")
def _(n):
    g = Guidance()
    g.put(n, "template", "content")
    with pytest.raises(ValueError) as e:
        g.put(n, "template", "content")
    return [str(e.value)]


@guidance_site("held twice, the topic")
def _(n):
    g = Guidance()
    g.put("book", "guidance", "content", topic=n)
    with pytest.raises(ValueError) as e:
        g.put("book", "guidance", "content", topic=n)
    return [str(e.value)]


@guidance_site("none held, the record type")
def _(n):
    with pytest.raises(KeyError) as e:
        Guidance().deliver(n, "template")
    return [e.value.args[0]]


@guidance_site("none held, the topic and the kind")
def _(n):
    with pytest.raises(KeyError) as e:
        Guidance().deliver("book", "guidance", topic=n)
    return [e.value.args[0]]


GUIDANCE = types.MappingProxyType(
    GUIDANCE
)  # filled once, by the registrations above: a later one raises


@pytest.mark.parametrize(("label", "name"), kept(GUIDANCE))
def test_a_message_of_the_guidance_store_shows_a_name_as_the_formatter_does(label, name):
    """DC-12: the message is at most the bound, one printable line, and holds the name as shown."""
    hold(GUIDANCE[label](name), name)


# ---- each site hands the name to the formatter

ROUTED = KEPT["combined"]
ROUTES = {  # each site: its texts, and the name as it holds it
    **{f"registry, {k}": f for k, f in REGISTRY.items()},
    "a section written twice": twice_parts,
    **{f"finding, {k}": (lambda n, f=f: (f(n), n)) for k, f in FINDING.items()},
    **{
        f"loader, {k}": (lambda n, f=f, k=k: ([f(n)], PREFIXED.get(k, "") + n))
        for k, f in LOADER.items()
    },
    **{
        f"conformance, {k}": (lambda n, f=f, k=k: (f(n), CONFORMED.get(k, "") + n))
        for k, f in CONFORMANCE.items()
    },
    **{f"guidance, {k}": (lambda n, f=f: (f(n), n)) for k, f in GUIDANCE.items()},
}
# a locality statement folds white space: its sites run a text with none, so the text as given is the name it holds
ROUTED_AS = {
    "registry, locality: a record rule given a reach": UNBROKEN,
    "registry, locality: a reach that is no number": UNBROKEN,
    "registry, locality: none of the three": UNBROKEN,
    "a section written twice": UNBROKEN,
}
_HERE, _PARTS = sys.modules[__name__], parts


@pytest.mark.parametrize("label", sorted(ROUTES))
def test_each_site_hands_the_name_to_the_formatter(label, monkeypatch):
    """A text of the site holds the name (as the site holds it) as the formatter returned it: a site that writes it
    by code of its own fails here."""
    text = ROUTED_AS.get(label, ROUTED)
    _, expected = ROUTES[label](text)  # the name as the site holds it (a prefix before it)
    # every part of every refusal, each read on its own (a tagged key no longer reads as the key a site asks for)
    monkeypatch.setattr(_HERE, "parts", lambda refusals, key=None: _PARTS(refusals))
    formatter_spy(monkeypatch)
    texts, _ = ROUTES[label](text)
    assert routed(texts, expected, given=text), label


def test_a_message_of_the_guidance_store_within_the_bound_is_unchanged():
    with pytest.raises(ValueError) as e:
        Guidance().put("book", "memo", "c")
    assert str(e.value) == "kind must be one of ('template', 'guidance'), not 'memo'"
    g = Guidance()
    g.put("book", "template", "c", topic="t1")
    with pytest.raises(ValueError) as e:
        g.put("book", "template", "c", topic="t1")
    assert str(e.value) == "template for 'book' (topic 't1') is already held"
    with pytest.raises(KeyError) as e:
        g.deliver("book", "guidance")
    assert e.value.args[0] == "no guidance for record type 'book' (topic '') is held"


# ---- real findings of the worked cases: byte for byte

ANT_FINDINGS = {
    "hotel-keys": (3, "985232f5a0dc7eb0c5ad661291c6c85075f0ae78cb6fa15033be1e51a9fa65fa"),
    "koi": (2, "3b4838eddb5b842c10afc01954f5b52747f4d2ece1a847a9497bc999e0bffd60"),
}


@pytest.mark.parametrize("case", sorted(ANT_FINDINGS))
def test_the_worked_cases_findings_are_unchanged_byte_for_byte(case):
    import hashlib

    from ant_entry import domain as entry

    found = sorted(
        (f.rule, f.record, f.place, f.tier, f.sense, f.message)
        for f in entry.findings(entry.case_graph(case))
    )
    digest = hashlib.sha256(repr(found).encode()).hexdigest()
    assert (len(found), digest) == ANT_FINDINGS[case]
