"""A record's value that is a subclass of a list, a tuple, a dict, a set or a frozenset is not a plain value, and
the surface judges it by its exact kind before it iterates it or calls a method of it: a codec's `write` refuses it
(its own refusal for a value that is not storable, one printable line within the bound, naming the record and the
kind), `forms.same` reads it as unequal, and no method of the subclass runs (a class whose `__iter__`, `items`,
`__eq__`, `__hash__`, `__repr__` and the rest raise, or count, or never end, is answered as a class with none of
them is).

A value of an exact kind (dict, list, tuple, set, frozenset, str, bytes, int, float, bool, None) is written as it
was: the files of every other test of the codecs are the proof (none is edited).

A subclass whose iteration never ends is run in a child process that is given `SECONDS` and is stopped when it
holds `CEILING` bytes, so that a walk that follows it fails an assertion and neither holds the suite nor fills
the machine.
"""

from __future__ import annotations

import itertools
import pickle
import subprocess
import sys
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import pytest
from byoo_surface import forms
from byoo_surface.layer import bulk, flags, promote, session
from byoo_surface.layer import operations as ops
from byoo_surface.layer.refusals import BAD_ARGUMENTS, SurfaceError
from forms_kit import ANT_FORM, SCAT_FORM
from probes_kit import one_line
from sets_kit import held
from sets_kit import started as sets_started
from support import budgets
from surface_kit import ANA, BO
from test_shared_structure import _pack, _sess, dag

SECONDS = 10
CEILING = budgets.held_under(budgets.CHILD_CEILING // 2)
HERE = str(Path(__file__).resolve().parent)
NAMES = {"markdown": "concerns/a.md", "turtle": "https://example.org/a"}
FORMS = {"markdown": SCAT_FORM, "turtle": ANT_FORM}
BASES = {
    "list": (list, [1, 2]),
    "tuple": (tuple, (1, 2)),
    "dict": (dict, {"a": 1}),
    "set": (set, {1, 2}),
    "frozenset": (frozenset, frozenset({1, 2})),
    "mapping": (Mapping, {"a": 1}),
}
METHODS = (
    "__iter__",
    "__len__",
    "__getitem__",
    "__contains__",
    "__eq__",
    "__ne__",
    "__hash__",
    "__repr__",
    "__str__",
    "__bool__",
    "__reversed__",
    "items",
    "keys",
    "values",
    "get",
)
PLACES = ("direct", "nested")
CHILD = """
import os, pickle, sys, threading, time
sys.path.insert(0, sys.argv[1])
sys.path.insert(0, os.path.join(sys.argv[1], os.pardir, "support"))
sys.path.append(os.path.join(sys.argv[1], os.pardir))  # tests/, for `support`
from own_peak import own_peak_bytes
ceiling = int(sys.argv[2])

def watch():
    while True:
        if own_peak_bytes() > ceiling:
            os._exit(97)
        time.sleep(0.02)

threading.Thread(target=watch, daemon=True).start()
import test_exact_kinds as m
sys.stdout.buffer.write(pickle.dumps(m.outcome(*sys.argv[3:])))
"""


def subclass(base: type, mode: str, ran: list[str]) -> type:
    """A subclass of `base` whose methods each note in `ran` that they ran, then raise (`raising`) or do what
    the kind's own method does (`counting`); `endless` never ends iterating."""
    if (
        mode == "meta"
    ):  # the class's own metaclass compares, shows and hashes it by code that notes it ran
        return _with_meta(base, ran)
    body: dict[str, Any] = {}
    for name in METHODS:
        inherited = getattr(base, name, None)
        if not hasattr(base, name) or (inherited is None and mode == "counting"):
            continue

        def method(self, *a: Any, _name: str = name, **k: Any) -> Any:
            ran.append(_name)
            if mode == "raising":
                raise RuntimeError(_name)
            return getattr(base, _name)(self, *a, **k)

        body[name] = method
    if mode == "endless":
        body = {"__iter__": lambda self: itertools.count()} if base is not dict else {}
        if base is dict:
            body["items"] = lambda self: ((str(i), i) for i in itertools.count())
    return type("Odd" + base.__name__.title(), (base,), body)


def _with_meta(base: type, ran: list[str]) -> type:
    def trap(name: str) -> Any:
        def method(self: Any, *a: Any) -> Any:
            ran.append(name)
            raise RuntimeError(name)

        return method

    meta = type(
        "Meta",
        (type,),
        {n: trap(n) for n in ("__eq__", "__ne__", "__repr__", "__str__")}
        | {"__hash__": type.__hash__},
    )
    return meta("Odd" + base.__name__.title(), (base,), {})


def kind_of(kind: str, ran: list[str]) -> type:
    base = kind.split("-")[0]
    if base == "mapping":
        return _mapping(kind.split("-")[1], ran)
    return subclass(BASES[base][0], kind.split("-")[1], ran)


def value_of(cls: type, kind: str, place: str, ran: list[str]) -> Any:
    held = cls(BASES[kind.split("-")[0]][1])
    ran.clear()
    if place == "shared":  # the one value held in many places of a value with shared parts
        return dag(4, 3, held)
    return held if place == "direct" else {"x": [held]}


def outcome(route: str, kind: str, place: str) -> tuple[str, str, list[str]]:
    """What `route` came to for a value of `kind` put `place`: how it ended ("refused" for a `ValueError`, the
    codec's own refusal; "returned"; "raised" with the kind of what it raised), its text, and which methods of
    the subclass ran."""
    if route in LAYER_ROUTES:
        return layer_outcome(route, kind, place)
    if route in SET_ROUTES or route in ARGUMENT_ROUTES:
        return set_outcome(route, kind, place)
    ran: list[str] = []
    cls = kind_of(kind, ran)
    value = value_of(cls, kind, place, ran)
    try:
        if route == "same":
            got = forms.same(value, value_of(cls, kind, place, ran))
            status, text = ("returned", repr(got))
        else:
            files = forms.resolve(FORMS[route]).write(
                {NAMES[route]: {"type": "concern", "v": value}}
            )
            status, text = "returned", repr(sorted(files))
    except ValueError as refused:
        status, text = "refused", str(refused)
    except Exception as exc:  # noqa: BLE001
        status, text = "raised", f"{type(exc).__name__}: {str(exc)[:80]}"
    return status, text, sorted(set(ran))


def in_child(route: str, kind: str, place: str) -> tuple[str, str, list[str]]:
    try:
        done = subprocess.run(
            [sys.executable, "-c", CHILD, HERE, str(CEILING), route, kind, place],
            capture_output=True,
            check=False,
            timeout=SECONDS,
        )
    except subprocess.TimeoutExpired:
        pytest.fail(f"{route} {kind} {place}: still running after {SECONDS} s")
    if done.returncode == 97:
        pytest.fail(f"{route} {kind} {place}: held more than {CEILING} bytes")
    assert done.returncode == 0, done.stderr.decode(errors="replace")[-600:]
    return pickle.loads(done.stdout)


KINDS = [
    f"{base}-{mode}"
    for base in ("list", "tuple", "dict", "set", "frozenset")
    for mode in ("raising", "counting", "meta")
]
ENDLESS = ["list-endless", "tuple-endless", "dict-endless"]


@pytest.mark.parametrize("place", PLACES)
@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize("route", NAMES)
def test_a_subclass_of_a_container_in_a_record_is_refused_by_the_codec_and_none_of_its_methods_runs(
    route, kind, place
):
    status, text, ran = outcome(route, kind, place)
    assert status == "refused", (status, text)
    one_line(text)
    assert forms.shown(NAMES[route]) in text, text
    assert "Odd" + kind.split("-")[0].title() in text, text
    assert ran == [], ran


@pytest.mark.parametrize("kind", ENDLESS)
@pytest.mark.parametrize("route", NAMES)
def test_a_subclass_that_never_ends_in_a_record_is_refused_by_the_codec_in_time(route, kind):
    status, text, ran = in_child(route, kind, "direct")
    assert status == "refused", (status, text)
    one_line(text)
    assert ran == [], ran


@pytest.mark.parametrize("kind", KINDS)
def test_two_values_of_a_subclass_of_a_container_are_not_the_same_and_none_of_its_methods_runs(
    kind,
):
    status, text, ran = outcome("same", kind, "nested")
    assert (status, text) == ("returned", "False"), (status, text)
    assert ran == [], ran


@pytest.mark.parametrize("name", ["x\ny\x1b[31m", "L" * 20000])
@pytest.mark.parametrize("route", NAMES)
def test_a_subclass_with_a_long_or_unprintable_name_is_refused_on_one_printable_line(route, name):
    odd = type(name, (list,), {})
    with pytest.raises(ValueError) as refused:
        forms.resolve(FORMS[route]).write({NAMES[route]: {"type": "concern", "v": odd([1])}})
    one_line(str(refused.value))


@pytest.mark.parametrize("route", NAMES)
def test_a_subclass_as_a_mapping_key_is_refused_by_the_codec_and_none_of_its_methods_runs(route):
    ran: list[str] = []

    class Key(tuple):
        def __repr__(self) -> str:
            ran.append("__repr__")
            raise RuntimeError("repr")

        __str__ = __iter__ = __len__ = __getitem__ = __repr__

    with pytest.raises(ValueError) as refused:
        forms.resolve(FORMS[route]).write({NAMES[route]: {"type": "concern", "v": {Key((1,)): 1}}})
    one_line(str(refused.value))
    assert ran == [], ran


@pytest.mark.parametrize("route", NAMES)
def test_a_value_of_exact_kinds_is_written(route):
    value = {"a": [1, 2.5, "t", None, True, {}, []], "b": {"c": "d", "e": {"f": [0.0]}}}
    files = forms.resolve(FORMS[route]).write({NAMES[route]: {"type": "concern", "v": value}})
    assert list(files) and all(isinstance(blob, bytes) for blob in files.values())


# ---- the layer's walks of a request's values: terms, plain data, the operations ------------------------------

LAYER_ROUTES = ("act_trial", "act_land", "plain", "terms")
LAYER_KINDS = [
    f"{base}-{mode}"
    for base in ("list", "tuple", "dict")
    for mode in ("raising", "counting", "meta")
] + ["mapping-raising", "mapping-counting"]
LAYER_PLACES = ("direct", "shared")


def _mapping(mode: str, ran: list[str]) -> type:
    """A mapping that is no dict (a subclass of the `Mapping` ABC) whose every method notes in `ran` that it
    ran, then raises (`raising`) or answers as a mapping of its content does (`counting`)."""
    real: dict[str, Any] = {
        "__getitem__": lambda self, key: self.held[key],
        "__iter__": lambda self: iter(self.held),
        "__len__": lambda self: len(self.held),
    }
    body: dict[str, Any] = {"__init__": lambda self, content: setattr(self, "held", dict(content))}
    for name in ("__contains__", "__eq__", "__repr__", "__str__", "items", "keys", "values", "get"):
        real[name] = getattr(Mapping, name, None) or getattr(object, name)
    for name, function in real.items():

        def method(self: Any, *a: Any, _name: str = name, _real: Any = function, **k: Any) -> Any:
            ran.append(_name)
            if mode == "raising":
                raise RuntimeError(_name)
            return _real(self, *a, **k)

        body[name] = method
    return type("OddMapping", (Mapping,), body)


def layer_outcome(route: str, kind: str, place: str) -> tuple[str, str, list[str]]:
    """What `route` came to for a value of `kind` put `place`: "refused" with the refusal's line (the
    operations' `bad-arguments` error, or the problem `forms.terms_problem` finds), "returned", or "raised" with
    the kind of what it raised; and which methods of the subclass ran."""
    ran: list[str] = []
    cls = kind_of(kind, ran)
    value = value_of(cls, kind, place, ran)
    try:
        if route == "terms":
            found = forms.terms_problem(value)
            status, text = ("returned", "") if found is None else ("refused", found)
        elif route == "plain":
            forms.plain(value)
            status, text = "returned", ""
        else:
            got = ops.act(_sess(), "pack", route.split("_")[1], params=_pack(value))
            if isinstance(got, SurfaceError) and got.kind == BAD_ARGUMENTS:
                status, text = "refused", got.found
            else:
                status, text = "returned", type(got).__name__
    except Exception as exc:  # noqa: BLE001
        status, text = "raised", f"{type(exc).__name__}: {str(exc)[:80]}"
    return status, text, sorted(set(ran))


@pytest.mark.parametrize("place", LAYER_PLACES)
@pytest.mark.parametrize("kind", LAYER_KINDS)
@pytest.mark.parametrize("route", ["act_trial", "act_land", "terms"])
def test_a_subclass_of_a_container_in_a_request_is_refused_by_its_kind_and_none_of_its_methods_runs(
    route, kind, place
):
    status, text, ran = outcome(route, kind, place)
    assert status == "refused", (status, text)
    one_line(text)
    assert kind.split("-")[0].title() in text, text
    assert ran == [], ran


@pytest.mark.parametrize("place", LAYER_PLACES)
@pytest.mark.parametrize("kind", LAYER_KINDS)
def test_a_subclass_of_a_container_is_made_plain_by_no_method_of_its_own(kind, place):
    status, text, ran = outcome("plain", kind, place)
    assert status == "returned", (status, text)
    assert ran == [], ran


@pytest.mark.parametrize("route", ["act_trial", "act_land", "terms", "plain"])
@pytest.mark.parametrize("kind", ["list-endless", "tuple-endless", "dict-endless"])
def test_a_subclass_that_never_ends_in_a_request_is_answered_in_time(route, kind):
    status, text, ran = in_child(route, kind, "direct")
    assert status in ("refused", "returned"), (status, text)
    assert ran == [], ran


# ---- the other entries that hand a caller's value to the step: sets, promotion, sign-off, the dispatcher ------

SET_ROUTES = (  # a value the caller's mapping holds
    "bulk_params",
    "bulk_attach",
    "bulk_land",
    "promote_attach",
    "promote_land",
    "signoff_attach",
    "call_bulk",
    "call_act",
)
ARGUMENT_ROUTES = (  # the list or mapping the caller hands in is itself the subclass
    "bulk_candidates",
    "bulk_handles",
    "bulk_attachments",
    "promote_records",
    "signoff_batch",
)
SET_KINDS = LAYER_KINDS
NAMED = {"list": ["s1"], "tuple": ("s1",), "dict": {"s1": 1}, "mapping": {"s1": 1}}


def _sets_value(route: str, kind: str, place: str, ran: list[str]) -> Any:
    cls = kind_of(kind, ran)
    if route in ARGUMENT_ROUTES:
        held_value = cls(NAMED[kind.split("-")[0]])
        ran.clear()
        return held_value
    return value_of(cls, kind, place, ran)


def set_outcome(route: str, kind: str, place: str) -> tuple[str, str, list[str]]:
    """What `route`, an entry that takes values for the step on the pairing with sets, came to for a value of
    `kind` put `place`: "refused" (the `bad-arguments` error), "changed" when the state moved, "returned", or
    "raised"; its text; and which methods of the subclass ran."""
    ran: list[str] = []
    s, instance = sets_started()
    value = _sets_value(route, kind, place, ran)
    ana, bo = s.session(ANA, instance), s.session(BO, instance)
    lift = {"records": ["s1"]}
    try:
        before = held(s, instance)[:2]
        if route == "bulk_params":
            got = bulk.trial(ana, [bulk.Candidate("lift", {**lift, "x": value})])
        elif route == "bulk_attach":
            got = bulk.trial(ana, [bulk.Candidate("lift", lift, {"x": value})])
        elif route == "bulk_candidates":
            got = bulk.trial(ana, value)
        elif route in ("bulk_land", "bulk_handles", "bulk_attachments"):
            tried = bulk.trial(ana, [bulk.Candidate("lift", lift, {"stamp": "Ana"})])
            assert isinstance(tried, bulk.SetTrial) and tried.handles, tried
            handles, att = tried.handles, [{"stamp": "Ana"}]
            if route == "bulk_land":
                att = [{"stamp": "Ana", "x": value}]
            elif route == "bulk_handles":
                handles = value
            else:
                att = value
            got = bulk.land(bo, handles, att)
        elif route == "promote_attach":
            got = promote.trial(ana, "lift", ["s1"], {"x": value})
        elif route == "promote_records":
            got = promote.trial(ana, "lift", value)
        elif route == "promote_land":
            tried = promote.trial(ana, "lift", ["s1"])
            assert tried.handle, tried
            got = promote.land(bo, tried.handle, {"stamp": "Bo", "x": value})
        elif route == "signoff_attach":
            got = flags.signoff(ana, "lift", {"x": value}, ["s1"])
        elif route == "signoff_batch":
            got = flags.signoff(ana, "lift", {}, value)
        elif route == "call_bulk":
            args = {"candidates": [{"action": "lift", "params": {**lift, "x": value}}]}
            got = ops.call(s, ANA, instance, "surface.bulk-trial", args)
        else:
            args = {"mode": "trial", "params": {**lift, "x": value}}
            got = ops.call(s, ANA, instance, "act.lift", args)
        if isinstance(got, SurfaceError) and got.kind == BAD_ARGUMENTS:
            status, text = "refused", got.found
        else:
            status, text = "returned", type(got).__name__
        if held(s, instance)[:2] != before:
            status = "changed"
    except Exception as exc:  # noqa: BLE001
        status, text = "raised", f"{type(exc).__name__}: {str(exc)[:80]}"
    return status, text, sorted(set(ran))


@pytest.mark.parametrize("place", LAYER_PLACES)
@pytest.mark.parametrize("kind", SET_KINDS)
@pytest.mark.parametrize("route", SET_ROUTES)
def test_a_subclass_of_a_container_in_a_value_an_entry_hands_the_step_is_refused_by_its_kind(
    route, kind, place
):
    status, text, ran = outcome(route, kind, place)
    assert status == "refused", (status, text)
    one_line(text)
    assert kind.split("-")[0].title() in text, text
    assert ran == [], ran


@pytest.mark.parametrize("kind", SET_KINDS)
@pytest.mark.parametrize("route", ARGUMENT_ROUTES)
def test_a_subclass_of_a_container_that_is_an_entry_s_own_argument_is_refused_by_its_kind(
    route, kind
):
    status, text, ran = outcome(route, kind, "direct")
    assert status == "refused", (status, text)
    one_line(text)
    assert kind.split("-")[0].title() in text, text
    assert ran == [], ran


@pytest.mark.parametrize("route", ["bulk_params", "promote_attach", "call_bulk", "bulk_handles"])
@pytest.mark.parametrize("kind", ["list-endless", "tuple-endless", "dict-endless"])
def test_a_subclass_that_never_ends_in_an_entry_s_value_is_answered_in_time(route, kind):
    status, text, ran = in_child(route, kind, "direct")
    assert status in ("refused", "returned"), (status, text)
    assert ran == [], ran


# ---- each entry hands a caller's value to the one walk that refuses a kind -----------------------------------

ROUTED = {  # each route that reaches the walk through the layer, and the function that hands the walk its value
    "act_trial": "operations.act",
    "act_land": "operations.act",
    "bulk_params": "session._request",
    "bulk_attach": "session._request",
    "bulk_land": "bulk.land",
    "promote_attach": "session._request",
    "promote_land": "operations.act",
    "signoff_attach": "operations.act",
    "call_bulk": "operations.call",
    "call_act": "operations.call",
    "bulk_candidates": "bulk.trial",
    "bulk_handles": "bulk.land",
    "bulk_attachments": "bulk.land",
    "promote_records": "promote.trial",
    "signoff_batch": "flags.signoff",
}


def refusals(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """Make `forms.terms_problem` note, for each problem it finds, the function of the layer that handed it the
    value (`module.function`, past `refuse_kinds`); the notes are the list returned."""
    walk, found = forms.terms_problem, []

    def spy(*a: Any, **k: Any) -> str | None:
        problem = walk(*a, **k)
        if problem is not None:
            up = sys._getframe(1)
            while up.f_code is session.refuse_kinds.__code__:
                up = up.f_back
            found.append(f"{Path(up.f_code.co_filename).stem}.{up.f_code.co_name}")
        return problem

    monkeypatch.setattr(forms, "terms_problem", spy)
    return found


@pytest.mark.parametrize("route", ROUTED)
def test_each_entry_hands_its_value_to_the_walk_that_refuses_a_kind(monkeypatch, route):
    found = refusals(monkeypatch)
    status, text, _ran = outcome(route, "list-raising", "direct")
    assert ROUTED[route] in found, (route, found, status, text[:120])


# ---- the dispatcher refuses a kind before it looks for the operation ---------------------------------------

HOSTILE_NAMES = ("no-such-operation", "x\ny\x1b[31m", "N" * 10**6)
UNKNOWN_TEXT = "is offered"  # the text of the refusal for a name no operation has


def call_outcome(name: str, kind: str, place: str) -> tuple[str, str, list[str]]:
    """What `ops.call` of the operation `name` came to with `kind` put `place` in an argument: "refused" with the
    `bad-arguments` line, or "returned" with the kind of the answer and its first line, and which methods of
    the subclass ran."""
    ran: list[str] = []
    s, instance = sets_started()
    value = value_of(kind_of(kind, ran), kind, place, ran)
    got = ops.call(s, ANA, instance, name, {"params": {"x": value}})
    if isinstance(got, SurfaceError):
        return ("refused" if got.kind == BAD_ARGUMENTS else "error"), got.found, sorted(set(ran))
    return "returned", type(got).__name__, sorted(set(ran))


@pytest.mark.parametrize("place", LAYER_PLACES)
@pytest.mark.parametrize(
    "kind", ["list-raising", "tuple-raising", "dict-raising", "mapping-raising"]
)
@pytest.mark.parametrize("name", [*HOSTILE_NAMES, "act.lift"])
def test_a_subclass_in_an_argument_is_refused_by_its_kind_before_the_operation_is_looked_for(
    name, kind, place
):
    status, text, ran = call_outcome(name, kind, place)
    assert status == "refused", (status, text[:200])
    one_line(text)
    assert text.startswith("argument a value of kind Odd"), text
    assert UNKNOWN_TEXT not in text, text
    assert ran == [], ran


@pytest.mark.parametrize("name", HOSTILE_NAMES)
def test_an_unknown_operation_with_exact_arguments_is_still_refused_as_unknown(name):
    s, instance = sets_started()
    got = ops.call(s, ANA, instance, name, {"params": {"x": [1, {"a": (2,)}]}})
    assert isinstance(got, SurfaceError) and got.kind == "surface:unknown-operation", got
    one_line(got.found)
    assert UNKNOWN_TEXT in got.found, got.found
