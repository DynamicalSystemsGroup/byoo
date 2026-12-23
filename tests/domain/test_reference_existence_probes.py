"""WP6b-1 A11 round 5: the reviewer's probes of the key `existence`, committed as deterministic tests.

Taken from the review of 66ad01a4 (probe scripts `p_run.py` and `p_reg.py`), in the scope of round 5: the values
a reference field may hold judged with and without `existence = elsewhere` (a blank value, a value that is not a
name, a near-miss of a name), the values of the key itself, the key on other kinds, and the coverage RR-88 asks
for. The rule's findings are pinned in both modes: the key removes from the resolving rule exactly the values the
completeness rule reports (a value that reaches no record and is not blank), so every fault the default reports
is reported once with the key. The probes of unbounded texts went to unit A6c.
"""

from __future__ import annotations

import pytest
from rdflib import Graph, Namespace

from byoo.domain import DeclarationError, Record, load_domain, load_registry, run

LIB = Namespace("https://example.org/shelf#")
TTL = """
@prefix lib: <https://example.org/shelf#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
lib:Field a owl:Class .
lib:Book a owl:Class ; rdfs:label "Book" ; lib:key "book" ;
    lib:requiredField lib:f-title ; lib:optionalField lib:f-place, lib:f-shelf, lib:f-self .
lib:Shelf a owl:Class ; rdfs:label "Shelf" ; lib:key "shelf" ; lib:requiredField lib:f-title .
lib:Cart a owl:Class ; rdfs:label "Cart" ; lib:key "cart" ; lib:requiredField lib:f-title .
lib:f-title a lib:Field ; lib:key "title" .
lib:f-place a lib:Field ; lib:key "place" ; lib:targetType ( "shelf" "cart" ) .
lib:f-shelf a lib:Field ; lib:key "shelf" ; lib:targetType "shelf" .
lib:f-self a lib:Field ; lib:key "self" ; lib:targetType ( "book" ) .
"""
DOMAIN = load_domain(Graph().parse(data=TTL, format="turtle"), LIB)
TARGETS = [
    Record("s1", "shelf", {"title": "W"}),
    Record("c1", "cart", {"title": "T"}),
    Record("b0", "book", {"title": "B"}),
]


def ref(**extra):
    rule = {"kind": "reference-resolves", "tier": "t", "sense": "hard", "types": ["book"]}
    return {**rule, "fields": ["place"], **extra}


def xref(**extra):
    rule = {"kind": "completeness-reference-resolution", "tier": "t", "sense": "hard"}
    return {**rule, "types": ["book"], "fields": ["place"], **extra}


def load(**rules):
    """(registry, None) when accepted, (None, refusals as (place, reason, required)) when refused."""
    try:
        return load_registry({"rules": rules}, DOMAIN, ("t",)), None
    except DeclarationError as e:
        return None, [(r.place, r.reason, r.required) for r in e.refusals]


# The values of a reference field, in both modes (`p_run.py`).

R_MISS = "`{}` does not reach a `shelf` or `cart` record"
X_MISS = "`{}` in `place` reaches no record"


def both(text):
    """A value that reaches no record and is not blank: the resolving rule without the key, the completeness
    rule in both modes."""
    return (
        [("R", R_MISS.format(text)), ("X", X_MISS.format(text))],
        [("X", X_MISS.format(text))],
    )


def resolver_only(text):
    """A value the resolving rule alone reports, in both modes: a record of the wrong type, or a blank value."""
    return ([("R", R_MISS.format(text))], [("R", R_MISS.format(text))])


NOTHING = ([], [])
VALUES = [
    ("a-shelf", "s1", NOTHING),
    ("dangling", "gone", both("gone")),
    ("two-reached", ("s1", "c1"), NOTHING),
    ("reached-and-dangling", ["s1", "gone"], both("gone")),
    ("wrong-type", "b0", resolver_only("b0")),
    ("empty", "", resolver_only("")),
    ("spaces", "  ", resolver_only("  ")),
    ("tab", "\t", resolver_only("\\t")),
    ("nbsp", "\u00a0", resolver_only("\\xa0")),
    ("blank-in-list", ["s1", " "], resolver_only(" ")),
    ("int", 5, both("5")),
    ("float", 5.0, both("5.0")),
    ("none", None, NOTHING),
    ("mapping", {"a": 1}, both("{'a': 1}")),
    ("nested-list", ["s1", ["c1"]], both("['c1']")),
    ("bytes", b"s1", both("b's1'")),
    ("twice-reached", ("s1", "s1"), NOTHING),
    ("case", "S1", both("S1")),
    ("leading-space", " s1", both(" s1")),
    ("trailing-space", "s1 ", both("s1 ")),
    ("unicode", "\u00e9", both("\u00e9")),
    ("frozenset", frozenset({"s1"}), both("frozenset")),
    ("set", {"s1"}, both("set")),
]


@pytest.mark.parametrize(("value", "expected"), [v[1:] for v in VALUES], ids=[v[0] for v in VALUES])
def test_each_value_is_judged_in_both_modes_and_never_raises(value, expected):
    def go(key: bool):
        reg, why = load(X=xref(), R=ref(**({"existence": "elsewhere"} if key else {})))
        assert why is None, why
        record = Record("bx", "book", {"title": "x", "place": value})
        try:
            got = run(reg, DOMAIN, [*TARGETS, record])
        except Exception as e:  # a raise is what is being tested against
            raise AssertionError(f"the run raised: {e!r}") from e
        return sorted((f.rule, f.message) for f in got if f.record == "bx")

    assert (go(False), go(True)) == expected


def test_a_wrong_type_and_a_dangling_value_together():
    reg_no, _ = load(X=xref(), R=ref())
    reg_key, _ = load(X=xref(), R=ref(existence="elsewhere"))
    record = Record("bx", "book", {"title": "x", "place": ["b0", "gone"]})

    def on(reg):
        return sorted((f.rule, f.message) for f in run(reg, DOMAIN, [*TARGETS, record]))

    assert on(reg_no) == [
        ("R", R_MISS.format("b0")),
        ("R", R_MISS.format("gone")),
        ("X", X_MISS.format("gone")),
    ]
    assert on(reg_key) == [("R", R_MISS.format("b0")), ("X", X_MISS.format("gone"))]


def test_a_self_reference_list_of_one_type_with_the_key():
    """`p_hang.py`, first part: a reference to the record's own type, with the key and without."""
    reg, why = load(
        X=xref(fields=["self"]),
        R=ref(fields=["self"], existence="elsewhere"),
        S=ref(fields=["self"]),
    )
    assert why is None, why
    recs = [
        Record("b1", "book", {"title": "a", "self": "b1"}),
        Record("b2", "book", {"title": "a", "self": ["b1", "b2", "zz"]}),
        Record("s", "shelf", {"title": "s"}),
    ]
    got = sorted((f.rule, f.record, f.message) for f in run(reg, DOMAIN, recs))
    assert got == [
        ("S", "b2", "`zz` does not reach a `book` record"),
        ("X", "b2", "`zz` in `self` reaches no record"),
    ]


# The values of the key (`p_reg.py`).

ACCEPTED = [
    ("elsewhere", "elsewhere"),
    ("spaces-and-newline", " elsewhere\n"),
    ("tabs", "\telsewhere\t"),
]
ACCEPTED += [("nbsp", "elsewhere\u00a0")]
REFUSED = [
    ("upper", "Elsewhere"),
    ("empty", ""),
    ("none", None),
    ("int", 1),
    ("list", ["elsewhere"]),
    ("bool", True),
    ("mapping", {"a": 1}),
    ("bytes", b"elsewhere"),
    ("zero-width-space", "elsewhere\u200b"),
    ("here", "here"),
]


@pytest.mark.parametrize("value", [v for _, v in ACCEPTED], ids=[i for i, _ in ACCEPTED])
def test_the_key_is_read_after_white_space_is_trimmed(value):
    reg, why = load(X=xref(), R=ref(existence=value))
    assert why is None and reg.rules["R"].existence_elsewhere, why


@pytest.mark.parametrize("value", [v for _, v in REFUSED], ids=[i for i, _ in REFUSED])
def test_any_other_value_of_the_key_is_refused_as_rr86(value):
    reg, why = load(X=xref(), R=ref(existence=value))
    assert reg is None
    shown = (
        "".join(c if c.isprintable() else ascii(c)[1:-1] for c in value)
        if isinstance(value, str)
        else value
    )
    assert why == [
        (
            "rule R, key `existence`",
            f"existence `{shown}` is not `elsewhere`",
            "elsewhere, or the key left out",
        )
    ]


RR87 = ("the key on a `reference-resolves` rule only",)


@pytest.mark.parametrize(
    "kind", ["field-presence", "value-in-set", "completeness-reference-resolution", "bogus-kind"]
)
def test_the_key_on_another_kind_is_refused_as_rr87(kind):
    rule = {"kind": kind, "tier": "t", "sense": "hard", "types": ["book"], "fields": ["place"]}
    _, why = load(R={**rule, "existence": "elsewhere"})
    on_key = [w for w in why if w[0] == "rule R, key `existence`"]
    assert on_key == [
        ("rule R, key `existence`", f"a rule of kind `{kind}` takes no `existence`", RR87[0])
    ]


def test_a_bad_value_on_another_kind_is_refused_once_as_rr87():
    rule = {"kind": "field-presence", "tier": "t", "sense": "hard", "types": ["book"]}
    _, why = load(R={**rule, "fields": ["title"], "existence": "nope"})
    assert why == [
        ("rule R, key `existence`", "a rule of kind `field-presence` takes no `existence`", RR87[0])
    ]


# The coverage RR-88 asks for (`p_reg.py`).


def uncovered(field: str) -> tuple[str, str, str]:
    return (
        "rule R, key `existence`",
        (
            "existence is left elsewhere, and no completeness rule of reference resolution "
            f"covers type `book`, field `{field}`"
        ),
        (
            "a `completeness-reference-resolution` rule over each of the rule's types and fields, "
            "or the key left out"
        ),
    )


COVERAGE = [
    ("no-completeness-rule", {"R": ref(existence="elsewhere")}, [uncovered("place")]),
    (
        "another-field",
        {"X": xref(fields=["shelf"]), "R": ref(existence="elsewhere")},
        [uncovered("place")],
    ),
    ("empty-fields-cover-all", {"X": xref(fields=[]), "R": ref(existence="elsewhere")}, None),
    (
        "no-fields-key-covers-all",
        {
            "X": {"kind": "completeness-reference-resolution", "tier": "t", "sense": "hard"}
            | {"types": ["book"]},
            "R": ref(existence="elsewhere"),
        },
        None,
    ),
    (
        "another-type",
        {"X": xref(types=["shelf"], fields=[]), "R": ref(existence="elsewhere")},
        [uncovered("place")],
    ),
    (
        "one-of-two-fields",
        {"X": xref(), "R": ref(existence="elsewhere", fields=["place", "shelf"])},
        [uncovered("shelf")],
    ),
    (
        "two-resolving-rules-cover-nothing",
        {"R": ref(existence="elsewhere"), "R2": ref(existence="elsewhere")},
        [
            uncovered("place"),
            ("rule R2, key `existence`", *uncovered("place")[1:]),
        ],
    ),
    (
        "no-types",
        {
            "X": xref(),
            "R": {
                "kind": "reference-resolves",
                "tier": "t",
                "sense": "hard",
                "existence": "elsewhere",
            },
        },
        None,
    ),
    (
        "no-fields",
        {
            "X": xref(),
            "R": {"kind": "reference-resolves", "tier": "t", "sense": "hard"}
            | {"types": ["book"], "existence": "elsewhere"},
        },
        None,
    ),
]


@pytest.mark.parametrize(
    ("rules", "expected"), [c[1:] for c in COVERAGE], ids=[c[0] for c in COVERAGE]
)
def test_rr88_coverage_cases(rules, expected):
    _, why = load(**rules)
    assert why == expected
