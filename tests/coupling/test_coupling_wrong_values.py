"""A wrong value handed to a coupling call is one bounded reason, and a collaborator is simply called (WP6b-A14f-1).

The method of the A14f re-cut: where the parent raised on a value of the wrong kind, the raise is now one bounded
printable line (the value shown by `byoo.shown`, never by its own `repr`) of an error of the class the parent raised
(a subclass of it, so that each old `except` still catches it); nothing is judged by looking first, so a duck
collaborator (a mock, a namespace, a callable class) works as it always worked, and a collaborator's OWN raise passes by
untouched. The data stays whole: a list of reasons or of findings keeps every item and only the text of an error is cut.

The second review's findings: the data cut (`check([5] * 5000, FACTS)` has 5000 reasons), the bounded joined text of
`CouplingError`, the text of `Reason(SStr("RR-3"))`, and the cost of `Evaluator.evaluate`.
"""

from __future__ import annotations

import dataclasses
import operator
import time
import types
import unicodedata
import unittest.mock as um

import pytest

from byoo.coupling import (
    CouplingError,
    Evaluator,
    Finding,
    HypotheticalRefused,
    Reason,
    StatusSet,
    TierSet,
    check,
    derive_status,
    evaluate_as_if,
    overlay,
)
from byoo.shown import TEXT_BOUND, shown_name

from .shelf import FACTS, ladder, threshold

BIDI = set("\u200e\u200f\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069")
CPL = (threshold("c1", "bud"), ladder("c3", [("sprout", "note")]))
EV = Evaluator(CPL, FACTS)
RECORDED_ALL = {"r1": "bud", "r2": "sprout"}
RECORDED = RECORDED_ALL.get
ORDER = StatusSet(("seed", "sprout", "bud", "bloom"))


def printable_line(text: str) -> bool:
    return not any(unicodedata.category(c) in ("Cc", "Cs", "Zl", "Zp") or c in BIDI for c in text)


class NoNames:
    """An order that finds nothing and has no names to say so with."""

    def __contains__(self, status):
        return False


class RankNone:
    """An order whose `rank` is no callable."""

    rank = None

    def __contains__(self, status):
        return True


def long_type():
    return type("N" * 10**6, (), {})()


def odd_type():
    return type("T\nU\x1b[31m", (), {})()


class SStr(str):
    def __str__(self):
        return "other"


# ---- the data stays whole, the text of an error is bounded -----------------------------------------------------------


@pytest.mark.parametrize("n", [999, 1000, 1001, 5000])
@pytest.mark.parametrize(
    "entry", [lambda k: 5, lambda k: {"a": k}, lambda k: "x"], ids=["ints", "dicts", "strings"]
)
def test_check_keeps_every_reason_of_a_long_list_and_bounds_only_the_text(n, entry):
    couplings = [entry(k) for k in range(n)]
    with pytest.raises(CouplingError) as caught:
        check(couplings, FACTS)
    error = caught.value
    assert len(error.reasons) == n
    assert all(isinstance(r, Reason) for r in error.reasons)
    text = str(error)
    assert len(text) <= TEXT_BOUND
    assert printable_line(text.replace("\n", ""))
    *lines, last = text.split("\n")
    assert lines == [str(r) for r in error.reasons[: len(lines)]]  # the reasons come one to a line
    assert last == f"... ({n - len(lines)} more reasons)"


@pytest.mark.parametrize("n", [1, 2, 20])
def test_the_text_of_a_few_reasons_is_all_of_them_one_to_a_line(n):
    reasons = [Reason("RR-1", f"found {k}", "somewhere", "something") for k in range(n)]
    error = CouplingError(reasons)
    assert error.reasons == tuple(reasons)
    assert str(error).split("\n") == [str(r) for r in reasons]


@pytest.mark.parametrize("n", [999, 1000, 1001, 5000])
def test_a_coupling_error_keeps_every_reason_it_is_handed_whatever_it_is(n):
    made = [Reason("RR-1", f"found {k}", "somewhere", "something") for k in range(n)]
    assert CouplingError(made).reasons == tuple(made)
    assert len(CouplingError([5] * n).reasons) == n
    assert len(CouplingError(iter(made)).reasons) == n
    assert len(str(CouplingError(made))) <= TEXT_BOUND


def test_a_reason_longer_than_the_bound_is_cut_in_the_text_and_whole_in_the_data():
    error = CouplingError(["x" * 10**6, "y"])
    assert error.reasons == ("x" * 10**6, "y")
    assert len(str(error)) <= TEXT_BOUND
    assert str(error).endswith("... (1 more reasons)")


def test_a_coupling_error_with_no_reason_says_so():
    assert str(CouplingError([])) == "declaration refused"
    assert str(CouplingError([""])) == "declaration refused"


def test_the_contract_sentence_of_the_coupling_error_stands():
    doc = " ".join(CouplingError.__doc__.split())
    assert "holds every reason. The text of the error is the reasons one to a line" in doc
    assert "those that do not fit are named by their count in a last line" in doc


def test_a_reason_of_a_str_kind_id_is_printed_as_the_parent_printed_it():
    # the id is not cut or rewritten by the reason: a str subclass is printed by its own `__str__`
    assert str(Reason(SStr("RR-3"), "f", "w", "r")) == "other: found f; where w; required r"
    assert (
        str(CouplingError([Reason(SStr("RR-3"), "f", "w", "r")]))
        == "other: found f; where w; required r"
    )


def test_a_hypothetical_refusal_keeps_the_reason_it_is_handed_whole_and_bounds_its_text():
    long = "x" * 10**6
    refused = HypotheticalRefused(long)
    assert refused.reason == long
    assert len(str(refused)) <= TEXT_BOUND
    reason = Reason("PC-19", "found", "where", "required")
    assert HypotheticalRefused(reason).reason is reason
    assert str(HypotheticalRefused(reason)) == str(reason)


# ---- the raise on a wrong value is one bounded reason, of the class the parent raised ---------------------------------


def evaluating(**kw):
    return lambda: EV.evaluate(kw.pop("findings", [Finding("c1", "r1")]), **kw)


ROWS = [
    ("derive: order none", lambda v: derive_status(v, ["bud"]), None, TypeError),
    ("derive: order a plain object", lambda v: derive_status(v, ["bud"]), object(), TypeError),
    (
        "derive: order with a long type name",
        lambda v: derive_status(v, ["bud"]),
        long_type(),
        TypeError,
    ),
    (
        "derive: order of an odd type name",
        lambda v: derive_status(v, ["bud"]),
        odd_type(),
        TypeError,
    ),
    ("derive: asserting none", lambda v: derive_status(ORDER, v), None, TypeError),
    ("derive: asserting a number", lambda v: derive_status(ORDER, v), 5, TypeError),
    (
        "derive: asserting of an odd type name",
        lambda v: derive_status(ORDER, v),
        odd_type(),
        TypeError,
    ),
    (
        "derive: order that has no rank",
        lambda v: derive_status(v, ["bud", "seed"]),
        types.SimpleNamespace(),
        TypeError,
    ),
    ("status set: names none, in", lambda v: "x" in StatusSet(v), None, TypeError),
    ("status set: names a number, in", lambda v: "x" in StatusSet(v), 5, TypeError),
    (
        "status set: names of an odd type name, in",
        lambda v: "x" in StatusSet(v),
        odd_type(),
        TypeError,
    ),
    ("status set: names none, rank", lambda v: StatusSet(v).rank("x"), None, AttributeError),
    ("status set: names a set, rank", lambda v: StatusSet(v).rank("x"), {"x"}, AttributeError),
    (
        "status set: names of a long type name, rank",
        lambda v: StatusSet(v).rank("x"),
        long_type(),
        AttributeError,
    ),
    (
        "status set: a status of an odd type name in a str",
        lambda v: v in StatusSet("abc"),
        odd_type(),
        TypeError,
    ),
    (
        "status set: a status of an odd type name, rank in a str",
        lambda v: StatusSet("abc").rank(v),
        odd_type(),
        TypeError,
    ),
    (
        "status set: a status that is not there, a long list",
        lambda v: StatusSet(["a"]).rank(v),
        "n" * 10**6,
        ValueError,
    ),
    (
        "status set: a status that is not there, a tuple",
        lambda v: StatusSet(("a",)).rank(v),
        "n" * 10**6,
        ValueError,
    ),
    ("tier set: names none, in", lambda v: "x" in TierSet(v), None, TypeError),
    (
        "tier set: names none, stricter",
        lambda v: TierSet(v).stricter("a", "b"),
        None,
        AttributeError,
    ),
    (
        "tier set: a tier that is not there, a list",
        lambda v: TierSet(["a"]).stricter(v, "a"),
        "n" * 10**6,
        ValueError,
    ),
    (
        "tier set: the second not there, a list",
        lambda v: TierSet(["a"]).stricter("a", v),
        "n" * 10**6,
        ValueError,
    ),
    ("coupling error: reasons none", lambda v: CouplingError(v), None, TypeError),
    ("coupling error: reasons a number", lambda v: CouplingError(v), 5, TypeError),
    (
        "coupling error: reasons of an odd type name",
        lambda v: CouplingError(v),
        odd_type(),
        TypeError,
    ),
    ("evaluate: findings none", lambda v: EV.evaluate(v), None, TypeError),
    ("evaluate: findings a number", lambda v: EV.evaluate(v, RECORDED), 5, TypeError),
    (
        "evaluate: findings of an odd type name",
        lambda v: EV.evaluate(v, RECORDED),
        odd_type(),
        TypeError,
    ),
    (
        "evaluate: a finding that has no constraint",
        lambda v: EV.evaluate([v], RECORDED),
        types.SimpleNamespace(),
        AttributeError,
    ),
    ("evaluate: a finding none", lambda v: EV.evaluate([v], RECORDED), None, AttributeError),
    (
        "evaluate: a finding of an odd type name",
        lambda v: EV.evaluate([v], RECORDED),
        odd_type(),
        AttributeError,
    ),
    (
        "evaluate: a finding that has no record",
        lambda v: EV.evaluate([v], RECORDED),
        types.SimpleNamespace(constraint="c1"),
        AttributeError,
    ),
    (
        "evaluate: a constraint that is not declared",
        lambda v: EV.evaluate([Finding(v, "r1")], RECORDED),
        "zz",
        KeyError,
    ),
    (
        "evaluate: a constraint that is not declared, long",
        lambda v: EV.evaluate([Finding(v, "r1")], RECORDED),
        "c" * 10**6,
        KeyError,
    ),
    (
        "evaluate: a constraint that is not declared, odd",
        lambda v: EV.evaluate([Finding(v, "r1")], RECORDED),
        "a\nb\x1b",
        KeyError,
    ),
    (
        "evaluate: a constraint that cannot be a key",
        lambda v: EV.evaluate([Finding(v, "r1")], RECORDED),
        ["c1"],
        TypeError,
    ),
    (
        "evaluate: a status source that is no callable",
        lambda v: EV.evaluate([Finding("c1", "r1")], v),
        5,
        TypeError,
    ),
    (
        "evaluate: a status source of an odd type name",
        lambda v: EV.evaluate([Finding("c1", "r1")], v),
        odd_type(),
        TypeError,
    ),
    (
        "evaluate: a status source of a long type name",
        lambda v: EV.evaluate([Finding("c1", "r1")], v),
        long_type(),
        TypeError,
    ),
    (
        "evaluate: an as_if that is no pair",
        lambda v: EV.evaluate([Finding("c1", "r1")], RECORDED, as_if=v),
        5,
        TypeError,
    ),
    (
        "evaluate: an as_if of one",
        lambda v: EV.evaluate([Finding("c1", "r1")], RECORDED, as_if=v),
        ("r1",),
        ValueError,
    ),
    (
        "evaluate: an as_if of three",
        lambda v: EV.evaluate([Finding("c1", "r1")], RECORDED, as_if=v),
        ("r1", "a", "b"),
        ValueError,
    ),
    (
        "evaluate: an as_if of an odd type name",
        lambda v: EV.evaluate([Finding("c1", "r1")], RECORDED, as_if=v),
        odd_type(),
        TypeError,
    ),
    (
        "evaluate: an as_if that cannot be indexed",
        lambda v: EV.evaluate([Finding("c1", "r1")], RECORDED, as_if=v),
        iter(["r1", "bloom"]),
        TypeError,
    ),
    (
        "derive: an order that has no names",
        lambda v: derive_status(v, ["x"]),
        NoNames(),
        AttributeError,
    ),
    (
        "derive: an order whose rank is no callable",
        lambda v: derive_status(v, ["a", "b"]),
        RankNone(),
        TypeError,
    ),
    (
        "overlay: a source that is no callable",
        lambda v: overlay(v, "r1", "bud")("r2"),
        5,
        TypeError,
    ),
    (
        "overlay: a source of an odd type name",
        lambda v: overlay(v, "r1", "bud")("r2"),
        odd_type(),
        TypeError,
    ),
    (
        "as if: an evaluator that has no evaluate",
        lambda v: evaluate_as_if(v, [], None, "r1", "bud"),
        None,
        AttributeError,
    ),
    (
        "as if: an evaluator of an odd type name",
        lambda v: evaluate_as_if(v, [], None, "r1", "bud"),
        odd_type(),
        AttributeError,
    ),
    (
        "as if: an evaluator of a long type name",
        lambda v: evaluate_as_if(v, [], None, "r1", "bud"),
        long_type(),
        AttributeError,
    ),
]


@pytest.mark.parametrize(
    ("call", "value", "parent_class"), [r[1:] for r in ROWS], ids=[r[0] for r in ROWS]
)
def test_a_wrong_value_is_one_bounded_reason_of_the_class_the_parent_raised(
    call, value, parent_class
):
    with pytest.raises(parent_class) as caught:
        call(value)
    text = str(caught.value)
    assert 0 < len(text) <= TEXT_BOUND
    assert printable_line(text), repr(text[:80])
    assert not text.startswith(" ")


NAMED = [
    ("derive: order a number", lambda v: derive_status(v, ["bud"]), 5),
    ("derive: asserting a number", lambda v: derive_status(ORDER, v), 5),
    ("coupling error: reasons a number", lambda v: CouplingError(v), 5),
    ("evaluate: findings a number", lambda v: EV.evaluate(v, RECORDED), 5),
    (
        "evaluate: a constraint that is not declared",
        lambda v: EV.evaluate([Finding(v, "r1")], RECORDED),
        "zz",
    ),
    (
        "evaluate: a status source that is no callable",
        lambda v: EV.evaluate([Finding("c1", "r1")], v),
        5,
    ),
    (
        "evaluate: an as_if that is no pair",
        lambda v: EV.evaluate([Finding("c1", "r1")], RECORDED, as_if=v),
        5,
    ),
    ("overlay: a source that is no callable", lambda v: overlay(v, "r1", "bud")("r2"), 5),
    (
        "as if: an evaluator that has no evaluate",
        lambda v: evaluate_as_if(v, [], None, "r1", "bud"),
        5,
    ),
    ("status set: a status that is not there", lambda v: StatusSet(["a"]).rank(v), "gone"),
    ("tier set: a tier that is not there", lambda v: TierSet(["a"]).stricter(v, "a"), "gone"),
    ("tier set: the second tier is not there", lambda v: TierSet(["a"]).stricter("a", v), "gone"),
    ("status set: names that cannot be searched", lambda v: "x" in StatusSet(v), 5),
    ("derive: an order that has no names", lambda v: derive_status(v, ["x"]), NoNames()),
    (
        "derive: an order whose rank is no callable",
        lambda v: derive_status(v, ["a", "b"]),
        RankNone(),
    ),
    (
        "evaluate: a finding that has no constraint",
        lambda v: EV.evaluate([v], RECORDED),
        types.SimpleNamespace(record="r"),
    ),
    (
        "evaluate: a finding with no record",
        lambda v: EV.evaluate([v], RECORDED),
        types.SimpleNamespace(constraint="c1"),
    ),
    (
        "evaluate: an as_if that cannot be indexed",
        lambda v: EV.evaluate([Finding("c1", "r1")], RECORDED, as_if=v),
        {"r1": 1, "bloom": 2},
    ),
    (
        "evaluate: a constraint that cannot be looked up",
        lambda v: EV.evaluate([Finding(v, "r1")], RECORDED),
        ["c1"],
    ),
    (
        "evaluate: an as_if of one",
        lambda v: EV.evaluate([Finding("c1", "r1")], RECORDED, as_if=v),
        ("r1",),
    ),
]


@pytest.mark.parametrize(("call", "value"), [r[1:] for r in NAMED], ids=[r[0] for r in NAMED])
def test_the_reason_names_the_value_it_refuses(call, value):
    with pytest.raises(Exception) as caught:
        call(value)
    text = str(caught.value)
    assert shown_name(value) in text
    assert (
        ", which " in text
    )  # `what: value, which is not ...`: the value and what is wrong with it


def test_an_as_if_status_that_cannot_be_held_in_a_set_is_a_refusal_of_a_hypothetical_status():
    with pytest.raises(TypeError) as caught:
        EV.evaluate([Finding("c1", "r1")], RECORDED, as_if=("r1", ["bloom"]))
    assert isinstance(caught.value, HypotheticalRefused)
    assert isinstance(caught.value.reason, Reason)
    assert len(str(caught.value)) <= TEXT_BOUND


# ---- a collaborator is simply called, and its own raise passes by ------------------------------------------------------


@pytest.mark.parametrize(
    "error",
    [TypeError("its own"), AttributeError("its own"), KeyError("its own"), ValueError("its own")],
)
def test_a_status_source_that_raises_is_not_caught_or_rewritten(error):
    source = um.Mock(side_effect=error)
    with pytest.raises(type(error)) as caught:
        EV.evaluate([Finding("c1", "r1")], source)
    assert caught.value is error
    with pytest.raises(type(error)) as again:
        overlay(source, "r1", "bud")("r2")
    assert again.value is error


def test_a_status_source_written_in_python_that_raises_a_type_error_of_its_own_passes_by():
    def source(record):
        return {}["x"].nothing  # a KeyError of the author's code

    with pytest.raises(KeyError, match="x"):
        EV.evaluate([Finding("c1", "r1")], source)

    def typed(record):
        return len(5)  # a TypeError raised below the author's frame

    with pytest.raises(TypeError, match="has no len"):
        EV.evaluate([Finding("c1", "r1")], typed)


def test_a_findings_generator_that_raises_passes_its_error_by():
    def findings():
        yield Finding("c2", "r1")
        raise TypeError("its own")

    with pytest.raises(TypeError, match="^its own$"):
        EV.evaluate(findings())


def test_a_property_of_a_finding_that_raises_passes_its_error_by():
    class Finds:
        @property
        def constraint(self):
            raise AttributeError("its own")

        record = "r1"

    with pytest.raises(AttributeError, match="^its own$"):
        EV.evaluate([Finds()])


def test_an_evaluator_whose_evaluate_raises_passes_its_error_by():
    error = TypeError("its own")

    def evaluate(findings, status_of, *, as_if):
        raise error

    with pytest.raises(TypeError) as caught:
        evaluate_as_if(types.SimpleNamespace(evaluate=evaluate), [], None, "r1", "bud")
    assert caught.value is error


def test_an_order_whose_contains_raises_passes_its_error_by():
    class Order:
        def __contains__(self, status):
            raise TypeError("its own")

    with pytest.raises(TypeError, match="^its own$"):
        derive_status(Order(), ["bud"])


def test_a_names_collection_whose_index_raises_passes_its_error_by():
    class Names:
        def index(self, status):
            raise ValueError("its own")

        def __contains__(self, status):
            raise ValueError("its own")

    with pytest.raises(ValueError, match="^its own$"):
        StatusSet(Names()).rank("x")
    with pytest.raises(ValueError, match="^its own$"):
        _ = "x" in TierSet(Names())


def test_a_mock_evaluator_and_a_mock_source_are_called():
    evaluator = um.MagicMock()
    evaluator.evaluate.return_value = ("graded",)
    assert evaluate_as_if(evaluator, ["f"], None, "r1", "bud") == ("graded",)
    evaluator.evaluate.assert_called_once_with(["f"], None, as_if=("r1", "bud"))
    source = um.Mock(return_value="bud")
    assert [g.status for g in EV.evaluate([Finding("c1", "r1")], source)] == ["bud"]
    source.assert_called_once_with("r1")


def test_a_pair_is_unpacked_once_and_indexed_by_the_laws_as_the_parent_did():
    seen = []

    class Pair:
        def __iter__(self):
            seen.append("iter")
            return iter(("r1", "bloom"))

        def __getitem__(self, i):
            seen.append(i)
            return ("r1", "bloom")[i]

    got = EV.evaluate([Finding("c1", "r1"), Finding("c1", "r2")], RECORDED, as_if=Pair())
    assert [(g.record, g.status) for g in got] == [("r1", "bloom")]
    assert seen == ["iter", 0, 1, 0]


# ---- the cost: no entry point is slower than the parent beyond noise -----------------------------------------------------


def _best(fn, repeat=3):
    out = []
    for _ in range(repeat):
        t0 = time.perf_counter()
        fn()
        out.append(time.perf_counter() - t0)
    return min(out)


def test_evaluate_costs_what_it_cost_per_finding():
    n = 100_000
    findings = [Finding("c1", "r1")] * n
    deck = [Finding("c2", "r1")] * n
    graded = _best(lambda: EV.evaluate(findings, RECORDED))
    # the floor of the same work written inline: a tuple of one dataclass per finding, a lookup per finding
    from byoo.coupling import Graded

    own = FACTS.constraints

    def floor():
        return tuple(
            Graded(f.constraint, f.record, own[f.constraint].tier, "th-c1", RECORDED(f.record), "r")
            for f in findings
        )

    assert graded < 3.5 * _best(floor)  # the parent: 1.5; the check-first rewrite: 5.9
    assert _best(lambda: EV.evaluate(deck)) < 3.5 * _best(floor)


def test_the_status_set_calls_cost_what_they_cost():
    s = StatusSet(("seed", "sprout", "bud", "bloom"))
    t0 = time.perf_counter()
    for _ in range(200_000):
        s.rank("bud")
        "bud" in s  # noqa: B015
    spent = time.perf_counter() - t0
    floor = _best(lambda: [("seed", "sprout", "bud", "bloom").index("bud") for _ in range(200_000)])
    assert spent < 8 * floor  # the parent: 3.2; the check-first rewrite: 43


# ---- what a collaborator of C or of a class of ours raises passes by as it came --------------------------------------


@pytest.mark.parametrize(
    ("source", "record", "error"),
    [
        (operator.attrgetter("nope"), "r1", AttributeError),
        (dict(RECORDED_ALL).__getitem__, "zz", KeyError),
        (len, 5, TypeError),
        (int, "not a number", ValueError),
    ],
    ids=["attrgetter", "dict getitem", "len", "int"],
)
def test_a_status_source_of_c_that_raises_passes_its_error_by_as_the_interpreter_wrote_it(
    source, record, error
):
    try:
        source(record)
    except error as own:
        expected = own
    with pytest.raises(error) as caught:
        EV.evaluate([Finding("c1", record)], source)
    assert type(caught.value) is error
    assert str(caught.value) == str(expected)
    with pytest.raises(error) as again:
        overlay(source, "other", "bud")(record)
    assert type(again.value) is error
    assert str(again.value) == str(expected)


def test_a_mapping_of_constraints_whose_own_code_raises_a_key_error_passes_it_by():
    class Own(dict):
        def __missing__(self, key):
            raise KeyError("its own")

    facts = dataclasses.replace(FACTS, constraints=Own(FACTS.constraints))
    with pytest.raises(KeyError, match="its own") as caught:
        Evaluator(CPL, facts).evaluate([Finding("zz", "r1")])
    assert type(caught.value) is KeyError


def test_an_object_that_is_no_finding_reads_as_one_when_it_has_the_two_parts():
    got = EV.evaluate([types.SimpleNamespace(constraint="c1", record="r1")], RECORDED)
    assert [(g.constraint, g.record) for g in got] == [("c1", "r1")]


def test_a_status_source_that_no_finding_reads_is_never_judged():
    assert [g.tier for g in EV.evaluate([Finding("c2", "r1")], 5)] == ["block"]
    assert [g.tier for g in EV.evaluate([Finding("c2", "r1")], "not a function")] == ["block"]
