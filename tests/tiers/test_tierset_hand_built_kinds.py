"""`Tier` and `TierSet` are exported and are handed what they hold by hand: a value that is not what a field says is
refused with a bounded reason at its place (a `ValueError` of one printable line, as the constructors already
refuse an advisory tier that blocks and a tier declared twice), never a `TypeError` or an `AttributeError`, and no
method of the value runs.

The fields are found by `dataclasses.fields`. A tier's own flags are judged when it is made (exactly a `bool`: the
text `false` is truthy and the number 0 is no flag), and its name by the tier set that holds it (a tier made with a
name that is no text is still made, which the set then refuses), as the names of the set are compared there.
"""

from __future__ import annotations

import dataclasses
import unicodedata
from typing import Any

import pytest
from support.hostile import CALLS, impostor

from byoo.shown import TEXT_BOUND
from byoo.tiers import Tier, TierSet


class Probe:
    """A value of no kind a field holds, that records every method of it that runs."""

    def _ran(name):
        def method(self, *a):
            CALLS.append(name)
            return {"__bool__": True, "__len__": 1, "__hash__": 1}.get(name, name)

        return method

    __repr__ = _ran("__repr__")
    __str__ = _ran("__str__")
    __format__ = _ran("__format__")
    __hash__ = _ran("__hash__")
    __eq__ = _ran("__eq__")
    __bool__ = _ran("__bool__")
    __len__ = _ran("__len__")
    del _ran


LOCAL: dict[str, Any] = {  # values of this file's own (see the catalogue's docstring)
    "one": 1,
    "bytes": b"x",
    "a probe": Probe(),
    "a dict": {"a": 1},
    "a set": {"a"},
    "a text": "plant",
}
HOSTILE: dict[str, Any] = {
    k: LOCAL[k] if k in LOCAL else impostor(k)
    for k in (
        "none",
        "an int",
        "zero",
        "one",
        "a float",
        "bytes",
        "a type",
        "an unrelated object",
        "a probe",
        "a subclass of str",
        "a subclass of str that raises",
        "the text false",
        "an empty list",
        "a list of ints",
        "an empty tuple",
        "a dict",
        "a set",
        "a text",
    )
}
A = Tier("a", blocks=True, waivable=False, advisory=False)
B = Tier("b", blocks=False, waivable=True, advisory=False)


def printable_line(text: str) -> bool:
    return not any(unicodedata.category(c) in ("Cc", "Cs", "Zl", "Zp") for c in text)


def refusal_of(call) -> tuple[Any, BaseException | None]:
    CALLS.clear()
    try:
        return call(), None
    except Exception as e:  # noqa: BLE001
        return None, e


def one_reason(call, place: str, phrase: str) -> None:
    got, exc = refusal_of(call)
    assert isinstance(exc, ValueError), (
        f"{type(exc).__name__}: {str(exc)[:160]}; returned a {type(got).__name__}"
    )
    text = str(exc)
    assert len(text) <= TEXT_BOUND + 200 and printable_line(text), text[:200]
    assert place in text and phrase in text and "which is not" in text, text[:300]
    assert not CALLS, f"a method of the value ran: {CALLS}"


FLAGS = ("blocks", "waivable", "advisory")
FULL_FLAG, KEPT = "blocks", "one"
"""The three flags are judged by one check (the test below shows it): every value is tried at `FULL_FLAG`, and the
other flags keep `KEPT`, the number 1, which equals `True` and hashes as it does."""
FLAG_CASES = [
    pytest.param(flag, label, id=f"{label}-{flag}")
    for label in HOSTILE
    for flag in FLAGS
    if flag == FULL_FLAG or label == KEPT
]


@pytest.mark.parametrize(("flag", "label"), FLAG_CASES)
def test_a_flag_of_a_tier_that_is_not_exactly_a_bool_is_a_reason_at_its_place(flag, label):
    kw = {"blocks": False, "waivable": False, "advisory": False, flag: HOSTILE[label]}
    one_reason(lambda: Tier("a", **kw), f"tier 'a', {flag}", "exactly a bool")


def test_the_three_flags_of_a_tier_are_refused_by_its_one_check_of_a_flag():
    def raised_at(flag):
        kw = {"blocks": False, "waivable": False, "advisory": False, flag: HOSTILE[KEPT]}
        _got, exc = refusal_of(lambda: Tier("a", **kw))
        assert isinstance(exc, ValueError), f"{flag}: {type(exc).__name__}"
        tb = exc.__traceback__
        while tb.tb_next is not None:
            tb = tb.tb_next
        return tb.tb_frame.f_code, tb.tb_lineno

    assert len({raised_at(flag) for flag in FLAGS}) == 1, "a flag is judged by a check of its own"


@pytest.mark.parametrize(
    "kw",
    [
        {"blocks": True, "waivable": False, "advisory": False},
        {"blocks": False, "waivable": True, "advisory": False},
        {"blocks": False, "waivable": False, "advisory": True},
    ],
)
def test_a_tier_of_three_bools_is_made(kw):
    assert Tier("a", **kw).name == "a"


def test_an_advisory_tier_that_blocks_is_still_refused_as_before():
    _got, exc = refusal_of(lambda: Tier("x", blocks=True, waivable=False, advisory=True))
    assert isinstance(exc, ValueError) and "advisory" in str(exc)


NOT_COLLECTIONS = (
    "none",
    "an int",
    "zero",
    "one",
    "a float",
    "bytes",
    "a type",
    "an unrelated object",
    "a probe",
    "a subclass of str",
    "a subclass of str that raises",
    "the text false",
    "a text",
)


@pytest.mark.parametrize("label", NOT_COLLECTIONS)
def test_a_value_that_is_no_iterable_of_tiers_is_a_reason(label):
    one_reason(lambda: TierSet(HOSTILE[label]), "tiers", "an iterable of tiers")


@pytest.mark.parametrize(
    "make",
    [
        lambda: (t for t in (A, B)),
        lambda: iter([A, B]),
        lambda: (t for t in [A, B]),
        lambda: {A: 1, B: 2},
        lambda: [A, B],
        lambda: (A, B),
    ],
    ids=["a generator", "an iterator", "a map", "a dict of tiers", "a list", "a tuple"],
)
def test_any_iterable_of_tiers_is_a_collection_of_tiers(make):
    got, exc = refusal_of(lambda: TierSet(make()))
    assert exc is None, f"{type(exc).__name__}: {str(exc)[:120]}"
    assert got.tiers == (A, B)


def test_an_iterable_is_read_once_and_each_entry_of_it_is_judged():
    reads = []

    def tiers():
        for t in (A, 5, B):
            reads.append(t)
            yield t

    _got, exc = refusal_of(lambda: TierSet(tiers()))
    assert isinstance(exc, ValueError) and "entry 1 of tiers" in str(exc), str(exc)[:200]
    assert reads == [A, 5, B]


@pytest.mark.parametrize("label", list(HOSTILE))
def test_an_entry_that_is_no_tier_is_a_reason_at_its_place(label):
    one_reason(lambda: TierSet((A, HOSTILE[label])), "entry 1 of tiers", "a tier")


@pytest.mark.parametrize("label", [k for k in HOSTILE if k not in ("a text", "the text false")])
def test_a_tier_whose_name_is_not_exactly_a_str_is_a_reason_at_its_place(label):
    tier = Tier(
        HOSTILE[label], blocks=True, waivable=False, advisory=False
    )  # the name is the set's to judge
    one_reason(lambda: TierSet((A, tier)), "entry 1 of tiers, name", "exactly a str")


def test_a_subclass_of_tier_is_a_tier():
    class Kind(Tier):
        pass

    assert TierSet((Kind("k", blocks=True, waivable=False, advisory=False),)).tier("k").blocks


def test_a_long_name_and_a_lone_surrogate_are_names():
    tiers = TierSet((Tier("n" * 10**6, True, False, False), Tier("a\ud800b", False, True, False)))
    assert len(tiers.tiers) == 2


def test_the_refusals_it_made_before_are_unchanged():
    _got, exc = refusal_of(lambda: TierSet(()))
    assert isinstance(exc, ValueError) and "at least one tier" in str(exc)
    _got, exc = refusal_of(lambda: TierSet((A, Tier("a", False, True, False))))
    assert isinstance(exc, ValueError) and "declared twice" in str(exc)


def test_every_field_of_a_tier_and_of_a_tier_set_has_a_position_here():
    held = {f.name for cls in (Tier, TierSet) for f in dataclasses.fields(cls)}
    assert held == {"name", "blocks", "waivable", "advisory", "tiers"}, held


def test_each_wrong_entry_is_one_reason_and_the_first_is_said():
    _got, exc = refusal_of(lambda: TierSet(tuple(range(300))))
    assert isinstance(exc, ValueError), f"{type(exc).__name__}: {str(exc)[:120]}"
    assert "entry 0 of tiers" in str(exc) and len(str(exc)) <= TEXT_BOUND


def test_an_iterable_that_can_be_read_again_is_read_once():
    class Counted:
        reads = 0

        def __iter__(self):
            Counted.reads += 1
            return iter((A, B))

    got, exc = refusal_of(lambda: TierSet(Counted()))
    assert exc is None and got.tiers == (A, B), f"{type(exc).__name__}: {str(exc)[:120]}"
    assert Counted.reads == 1
