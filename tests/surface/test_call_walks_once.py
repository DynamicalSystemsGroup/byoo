"""A value at the call limit through the layer's call (unit WP8-CI1-N): each part of a request is walked once for
each thing the layer judges of it, and a walk does no more for each value than its judging needs. A call at the
limit is walked a few times over by design (the count, the kinds, the nesting, the sharing, the terms, the step's
copy); what is measured here is that no walk is repeated and none does avoidable work per value. Counted, never
timed, so that the counts hold on any machine.

- One action call walks its parameters once for their sharing and once for their terms (the dispatcher's own
  walk of all the arguments for their kinds aside): the request it builds does not walk them again. A landing
  that takes up a kept trial's parameters still has them judged, once.
- The walk for terms makes the text of a place only for the problem it reports; the texts it reports are those
  it always made.
- The walk for sharing reads each container once, and opens no empty list, tuple or dict; what it finds is
  unchanged.
- The walk for nesting asks the abstract `Mapping` check of no exact container and no scalar.
- The public `Session.request` refuses whatever it refused before, whatever a caller passes: only the action's
  own private path skips what the action has judged, on the same objects.
"""

from __future__ import annotations

import collections
import collections.abc
from types import MappingProxyType
from typing import Any

import pytest
import surface_layer
import surface_producers  # noqa: F401 (registers the surface's drivers)

# isort: split

from byoo_surface import forms
from byoo_surface.layer import operations as ops
from byoo_surface.layer.refusals import Stop
from surface_kit import ANA


def _counting(monkeypatch: pytest.MonkeyPatch, name: str) -> list[Any]:
    """The values `forms.<name>` is called with, from now on, in order."""
    seen: list[Any] = []
    real = getattr(forms, name)

    def counted(value: Any, *args: Any, **kwargs: Any) -> Any:
        seen.append(value)
        return real(value, *args, **kwargs)

    monkeypatch.setattr(forms, name, counted)
    return seen


def _params() -> dict[str, Any]:
    crate = {**surface_layer.PACK["crate"], "weight": 3}
    return {"name": "c", "crate": crate}


# ---- one action call: each judging walks the parameters once ------------------------------------------------


@pytest.mark.parametrize("mode", ["trial", "land"])
def test_an_action_call_walks_its_parameters_once_for_sharing_and_once_for_terms(monkeypatch, mode):
    s = surface_layer.started_crates()
    params = _params()
    shared = _counting(monkeypatch, "sharing_problem")
    terms = _counting(monkeypatch, "terms_problem")
    out = ops.call(s, ANA, surface_layer.INSTANCE, "act.pack", {"mode": mode, "params": params})
    assert type(out).__name__ in {"Tried", "Landed"}, out  # the request was built and the step ran
    assert sum(v is params for v in shared) == 1, (
        f"walked {sum(v is params for v in shared)} times for sharing"
    )
    assert sum(v is params for v in terms) == 1, (
        f"walked {sum(v is params for v in terms)} times for terms"
    )


def test_a_landing_that_takes_up_a_kept_trial_still_judges_its_parameters_once(monkeypatch):
    s = surface_layer.started_crates()
    params = _params()
    tried = ops.call(
        s, ANA, surface_layer.INSTANCE, "act.pack", {"mode": "trial", "params": params}
    )
    assert type(tried).__name__ == "Tried", tried
    shared = _counting(monkeypatch, "sharing_problem")
    terms = _counting(monkeypatch, "terms_problem")
    out = ops.call(
        s, ANA, surface_layer.INSTANCE, "act.pack", {"mode": "land", "trial": tried.handle}
    )
    assert type(out).__name__ == "Landed", out
    assert sum(v == params for v in shared) == 1
    # the request's walk for kinds: the action did not judge them
    assert sum(v == params for v in terms) == 1


def test_parameters_that_share_parts_are_refused_for_it_as_before():
    s = surface_layer.started_crates()
    part = list(range(1000))
    params = {"name": "c", "crate": {**surface_layer.PACK["crate"], "weight": [part] * 200}}
    for mode in ("trial", "land"):
        out = ops.call(s, ANA, surface_layer.INSTANCE, "act.pack", {"mode": mode, "params": params})
        assert type(out).__name__ == "SurfaceError", out
        assert out.found.startswith("parameter holds parts in several places"), out.found


# ---- the walk for terms: no place text for a value it finds nothing in -----------------------------------------


def test_the_walk_for_terms_makes_no_place_text_for_a_value_it_finds_nothing_in(monkeypatch):
    made: list[Any] = []
    real = forms._segment
    monkeypatch.setattr(forms, "_segment", lambda key: made.append(key) or real(key))
    value = {"crate": {str(i): [{"@value": "v"}, [i]] for i in range(1000)}}
    assert forms.terms_problem(value) is None
    assert forms.terms_problem(value, kinds_only=True) is None
    assert len(made) == 0, f"{len(made)} place texts made for a value with no problem"


@pytest.mark.parametrize(
    ("value", "found"),
    [
        (
            {"a": {"": {"b": [0, {"@id": "not an iri"}]}}},
            "`@id` `not an iri` is not an IRI, at a..b[1]",
        ),
        ({"": {"b": [{"@id": "x y"}]}}, "`@id` `x y` is not an IRI, at b[0]"),
        ([{"@type": "no"}], "a value object with no `@value` (keys `@type`), at [0]"),
        ({"@id": "x y"}, "`@id` `x y` is not an IRI"),
        (
            {"a": [[], (), {}, [collections.OrderedDict()]]},
            "a value of kind OrderedDict, at a[3][0]",
        ),
        (collections.OrderedDict(), "a value of kind OrderedDict, at the top"),
    ],
)
def test_the_walk_for_terms_names_the_place_of_what_it_finds_as_it_always_did(value, found):
    assert forms.terms_problem(value) == found
    if "kind" in found:
        assert forms.terms_problem(value, kinds_only=True) == found


# ---- the walk for sharing: each container read once, no empty one opened -------------------------------------


def test_the_walk_for_sharing_reads_each_container_once_and_opens_no_empty_one(monkeypatch):
    read: list[Any] = []
    real = forms._held
    monkeypatch.setattr(forms, "_held", lambda item: read.append(item) or real(item))
    full = [[i] for i in range(500)]
    value = {
        "full": full,
        "empty": [[] for _ in range(500)],
        "more": [{} for _ in range(10)],
        "t": [()] * 7,
    }
    assert forms.sharing_problem(value) is None
    # the value, `full` and its lists, the three lists of empty parts
    opened = 1 + 1 + 500 + 1 + 1 + 1
    assert len(read) == opened and len({id(x) for x in read}) == opened, (
        f"{len(read)} reads of {opened}"
    )


def test_what_the_walk_for_sharing_finds_is_unchanged():
    part = [[] for _ in range(1000)]
    # a part with empty lists, held in 200 places
    assert forms.sharing_problem([part] * 200) is not None
    assert forms.sharing_problem([[] for _ in range(300_000)]) is None
    empty: list[Any] = []
    # an empty part in many places is no shared part
    assert forms.sharing_problem([empty] * 300_000) is None
    assert forms.sharing_problem([list(range(1000))] * 200) is not None
    assert forms.sharing_problem([list(range(1000))] * 50) is None


# ---- the walk for nesting: no abstract check of an exact container or a scalar --------------------------------


class _Counting(type):
    asked = 0

    def __subclasscheck__(cls, sub: type) -> bool:
        _Counting.asked += 1
        return issubclass(sub, collections.abc.Mapping)

    def __instancecheck__(cls, obj: Any) -> bool:
        return cls.__subclasscheck__(type(obj))


class _Mapping(metaclass=_Counting):
    """`Mapping` as the nesting walk asks it, counting the questions."""


def test_the_walk_for_nesting_asks_no_abstract_check_of_an_exact_container_or_a_scalar(monkeypatch):
    monkeypatch.setattr(ops, "Mapping", _Mapping)
    _Counting.asked = 0
    value = {
        "a": [[0, "x", 1.5, None, True] for _ in range(100)],
        "b": ({"c": []},),
        "d": [[]] * 50,
    }
    assert ops._nested(value) is False
    assert _Counting.asked == 0, f"the abstract check was asked {_Counting.asked} times"


def test_the_walk_for_nesting_finds_what_it_found(monkeypatch):
    monkeypatch.setattr(ops, "Mapping", _Mapping)
    assert ops._nested([[[[]]]], limit=2) is True  # an empty list past the limit is past it
    assert ops._nested([[[]]], limit=2) is False
    assert ops._nested({"a": {"b": {"c": {}}}}, limit=2) is True
    # a mapping that is no dict
    assert ops._nested(MappingProxyType({"a": [[[]]]}), limit=2) is True
    assert ops._nested(MappingProxyType({"a": [[]]}), limit=2) is False
    held: list[Any] = []
    held.append(held)
    assert ops._nested(held, limit=5) is True  # a value that holds itself


# ---- the public request keeps every check, whatever a caller passes -------------------------------------------


def _shared() -> list[Any]:
    part: list[Any] = [0]
    for _ in range(20):
        part = [part, part]
    return part


class _Sub(list):
    """A list subclass: no plain value."""


SHARED_FOUND = (
    "{} holds parts in several places, so that its copy would hold more than 100000 values beyond the 44 "
    "it holds"
)
TERM_REQUIRED = (
    'an RDF term as one of {"@value": text}, {"@value": text, "@language": tag}, '
    '{"@value": text, "@type": IRI} or {"@id": IRI}'
)
REFUSED_BEFORE = [
    pytest.param(
        {},
        {"p": _shared},
        (SHARED_FOUND.format("parameter"), "a value that holds no part in so many places"),
        id="shared-parameter",
    ),
    pytest.param(
        {},
        {"p": lambda: _Sub([1])},
        ("parameter a value of kind _Sub, at p", TERM_REQUIRED),
        id="subclass-parameter",
    ),
    pytest.param(
        {"a": _shared},
        {},
        (SHARED_FOUND.format("attachment"), "a value that holds no part in so many places"),
        id="shared-attachment",
    ),
]
"""What the public `Session.request` refused at the parent (82307f98), and with which texts."""
TRUSTED = [
    {},
    {"judged": {"parameter"}},
    {"judged": {"attachment", "parameter"}},
    {"judged": ("parameter",)},
]


@pytest.mark.parametrize(("attachments", "params", "refusal"), REFUSED_BEFORE)
@pytest.mark.parametrize("extra", TRUSTED, ids=["none", "parameter", "both", "tuple"])
def test_the_public_request_refuses_what_it_refused_whatever_a_caller_passes(
    attachments, params, refusal, extra
):
    s = surface_layer.started_crates()
    session = s.session(ANA, surface_layer.INSTANCE)
    att = {k: make() for k, make in attachments.items()}
    par = {k: make() for k, make in params.items()}
    try:
        session.request("pack", att, par, **extra)
    except TypeError:
        assert extra, "a request with no extra keyword raised TypeError"
        return  # a keyword the public method does not take
    except Stop as stopped:
        error = stopped.error
        assert (error.kind, error.found, error.where, error.required) == (
            "surface:bad-arguments",
            refusal[0],
            "action `pack`",
            refusal[1],
        )
        return
    raise AssertionError(f"the public request accepted it, given {extra}")
