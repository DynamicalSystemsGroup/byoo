"""What the net's own checks must see: that the hostile value ARRIVES at each registered producer and the producer
builds the kind of text it is registered for; that the literal bounds are the documented ones; that the hostile
values cover every kind of value; that a registry lookup runs no method of a text subclass; and that the text
helpers escape the short control characters."""

import collections
import collections.abc
import dataclasses
import datetime
import decimal
import enum
import fractions
import pathlib
import sys
import types
from typing import Any

import pytest
import shown_producers  # noqa: F401 (registers the producers)
import shown_sites  # registers the drivers; its SCRATCH is set below
from shown_drivers import DRIVERS, code_of
from shown_hostile import HOSTILE, TRIPWIRE, _ticking

from byoo import shown
from byoo.records import KINDS
from byoo.shown_registry import BOUND_BYTES, REGISTRY


class MarkStr(str):
    """A text of a subclass of `str`: what a declaration of a name that is not exactly a `str` reads."""


@dataclasses.dataclass
class MarkObj:
    """A value that is no text, with the marker inside: where a text was due."""

    inside: str = "ZQXMARKZ"


MARKER = "ZQXMARKZ\x01"
"""A text that is no valid name, so that the sites that check a name refuse it; its printable head is what is looked for."""
HEAD = MARKER[:-1]


@pytest.fixture(scope="module", autouse=True)
def _scratch(tmp_path_factory):
    """The folder the drivers make their stores under (`shown_sites.SCRATCH`), for this module; given back after it."""
    folder = tmp_path_factory.mktemp("shown-sites")
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(shown_sites, "SCRATCH", folder)
        yield folder


# ---- the literal bounds --------------------------------------------------------------------------------------


def test_the_bounds_are_the_documented_numbers_and_not_whatever_the_source_says():
    assert (shown.TEXT_BOUND, shown.TEXT_SHOWN, shown.NAME_SHOWN) == (4000, 3900, 1000)
    assert shown.ENTRIES == 1000 and shown.LISTED == 50
    assert BOUND_BYTES["refusal"] == 64 * 1024
    assert BOUND_BYTES["exception"] == 4 * 4000 + 2


# ---- the hostile values cover every kind of value ---------------------------------------------------------------

KINDS_OF_VALUE = (
    str, int, float, complex, bool, type(None), bytes, bytearray, memoryview, list, tuple, set, frozenset, dict,
    range, slice, type, types.FunctionType, enum.Enum, decimal.Decimal, fractions.Fraction, datetime.datetime,
    type({}.keys()), type({}.values()), type({}.items()),
    pathlib.PurePath, BaseException, types.GeneratorType, object, type(Ellipsis), type(NotImplemented),
)  # fmt: skip


def exact_or_family(value: Any, kind: type) -> bool:
    family = (enum.Enum, BaseException, pathlib.PurePath)
    return issubclass(type(value), kind) if kind in family else type(value) is kind


@pytest.mark.parametrize("kind", KINDS_OF_VALUE, ids=lambda k: getattr(k, "__name__", str(k)))
def test_the_hostile_values_hold_a_value_of_every_kind(kind):
    # the kinds are those the text helpers tell apart (`byoo.shown._items`: list, tuple, set, frozenset, dict, views,
    # range, generator; enum members; numbers; text) and the ones nobody handles but a producer may be given
    for build in HOSTILE.values():
        if exact_or_family(build(), kind):
            return
    pytest.fail(f"no hostile value is a {kind.__name__}")


# ---- a registry lookup of a text subclass runs no method of it ----------------------------------------------------


class HashEq(str):
    pass


_ticking(HashEq, "__hash__", "__eq__", "__ne__", "__lt__", "__str__", "__repr__", "__format__")


def test_a_kind_looked_up_by_a_text_subclass_runs_no_method_of_it():
    TRIPWIRE.reset()
    spec = KINDS[HashEq("Waiver")]
    assert spec is KINDS["Waiver"] and HashEq("Waiver") in KINDS
    with pytest.raises(KeyError):
        KINDS[HashEq("Nope")]
    with pytest.raises(KeyError):
        KINDS.field_types(HashEq("Nope"))
    assert TRIPWIRE.count == 0, TRIPWIRE.names


# ---- the text helpers escape the short control characters -------------------------------------------------------------


@pytest.mark.parametrize(
    "helper", [shown.shown_name, shown.quoted, shown.shown_repr, shown.bounded_text]
)
def test_a_text_helper_writes_newline_tab_and_carriage_return_as_escapes(helper):
    out = helper("a\nb\tc\rd")
    assert "\n" not in out and "\t" not in out and "\r" not in out, repr(out)
    assert "\\n" in out and "\\t" in out and "\\r" in out, repr(out)


def test_joined_names_are_one_line_too():
    out = shown.joined(["a\nb", "c\td"])
    assert "\n" not in out and "\t" not in out and "a\\nb" in out


# ---- the hostile value arrives at each producer, which builds the kind it is registered for --------------------------


def holds(obj: Any, depth: int = 0, budget: list[int] | None = None) -> bool:
    """Whether `obj` holds the marker: a text with it, or something that holds one, a few levels down."""
    budget = budget if budget is not None else [400]
    budget[0] -= 1
    if budget[0] < 0 or depth > 4:
        return False
    if isinstance(obj, str):
        return HEAD in obj
    if isinstance(obj, (list, tuple, set, frozenset)):
        return any(holds(x, depth + 1, budget) for x in list(obj)[:60])
    if isinstance(obj, dict):
        return any(
            holds(x, depth + 1, budget) for x in [*list(obj.keys())[:30], *list(obj.values())[:30]]
        )
    if isinstance(obj, BaseException):
        return holds(obj.args, depth + 1, budget) or holds(
            getattr(obj, "refusal", None), depth + 1, budget
        )
    if dataclasses.is_dataclass(obj) and not isinstance(obj, type):
        return any(
            holds(getattr(obj, f.name, None), depth + 1, budget) for f in dataclasses.fields(obj)
        )
    return False


def kinds_in(obj: Any, depth: int = 0) -> set[str]:
    """The kinds of text an object holds: a refusal, a finding, a reason."""
    if depth > 4:
        return set()
    out: set[str] = set()
    if isinstance(obj, (list, tuple, set, frozenset)):
        for x in list(obj)[:60]:
            out |= kinds_in(x, depth + 1)
    elif isinstance(obj, BaseException):
        out |= kinds_in(getattr(obj, "refusal", None), depth + 1) | kinds_in(
            getattr(obj, "refusals", None), depth + 1
        )
    elif dataclasses.is_dataclass(obj) and not isinstance(obj, type):
        names = {f.name for f in dataclasses.fields(obj)}
        cls = type(obj).__name__
        if cls.endswith("Refusal") or (
            {"found", "where", "required"} <= names and cls not in ("Rejection", "Reason")
        ):
            out.add("refusal")
        if cls == "Finding":
            out.add("finding")
        if cls in ("Reason", "Rejection"):
            out.add("reason")
        for f in dataclasses.fields(obj):
            out |= kinds_in(getattr(obj, f.name, None), depth + 1)
    return out


def with_nested(code: types.CodeType | None) -> list[types.CodeType]:
    """The code of a function and of every function defined inside it (a nested function is its enclosing one's)."""
    if code is None:
        return []
    out = [code]
    for const in code.co_consts:
        if isinstance(const, types.CodeType):
            out += with_nested(const)
    return out


def observe(name: str) -> tuple[dict[Any, bool], dict[Any, set[str]]]:
    """Run driver `name` with the marker as its value (as a text, as a subclass of `str`, and inside a value that is no
    text), under a trace: for each registered producer, whether the
    marker was among its arguments or in what it returned or raised, and the kinds of text it returned or raised."""
    driver = DRIVERS[name]
    codes = {}
    for p in REGISTRY.producers():
        if p.driver == name:
            for code in with_nested(code_of(p.module, p.name)):
                codes[code] = code_of(p.module, p.name)
    arrived: dict[Any, bool] = collections.defaultdict(bool)
    built: dict[Any, set[str]] = collections.defaultdict(set)

    def local(frame: types.FrameType, event: str, arg: Any) -> Any:
        code = codes[frame.f_code]
        if event == "return":
            built[code] |= kinds_in(arg)
            arrived[code] |= holds(arg)
        elif event == "exception":
            error = arg[1]
            built[code] |= {"exception"} | kinds_in(error)
            arrived[code] |= holds(error)
        return local

    def trace(frame: types.FrameType, event: str, arg: Any) -> Any:
        if frame.f_code not in codes:
            return None
        frame.f_trace_lines = False
        root = codes[frame.f_code]
        if not arrived[root] and any(holds(v) for v in frame.f_locals.values()):
            arrived[root] = True
        return local

    for value in (MARKER, HEAD, MarkStr(MARKER), MarkObj()):
        sys.settrace(trace)
        try:
            driver.run(value)
        except Exception:  # noqa: BLE001, S110 (a driver is not made for every kind of value; what it built is read)
            pass
        finally:
            sys.settrace(None)
    return arrived, built


# producers whose text holds no part of the value the driver hands in, by what they echo: a path or an id the site
# itself builds (the scratch folder, a file it wrote), a count, or a value read back from a file; the other
# producers must be reached with the hostile value itself
PATH = "echoes the path of the scratch store the driver builds, or what it read back from the files it wrote"
NOT_ECHOED: dict[tuple[str, str], str] = {
    ("byoo.records.command", "init_store"): PATH,
    ("byoo.records.ledger", "RecordLedger.append"): PATH,
    ("byoo.records.store", "RecordStore._attributed"): PATH,
    ("byoo.records.store", "RecordStore._check_against_store"): PATH,
    ("byoo.records.store", "RecordStore._load"): PATH,
    ("byoo.records.store", "RecordStore.append_record"): PATH,
    ("byoo.records.store", "RecordStore.records"): PATH,
    ("byoo.step.records_port", "RecordsTrialPort.__init__"): PATH,
    (
        "byoo.step.step",
        "_too_wide",
    ): "echoes where the running total passed a count, taken from the request's shape",
}


def test_every_producer_listed_as_not_echoing_is_registered_and_says_why():
    registered = {p.key for p in REGISTRY.producers()}
    assert set(NOT_ECHOED) <= registered
    assert all(len(why) > 20 for why in NOT_ECHOED.values())


@pytest.mark.parametrize("name", sorted(DRIVERS))
def test_the_hostile_value_arrives_at_every_producer_and_it_builds_its_registered_kind(name):
    arrived, built = observe(name)
    mine = [p for p in REGISTRY.producers() if p.driver == name]
    benign = [
        p.key for p in mine if not arrived[code_of(p.module, p.name)] and p.key not in NOT_ECHOED
    ]
    assert not benign, f"driver {name!r}: the hostile value never arrived at {benign}"
    wrong = []
    for p in mine:
        made = built[code_of(p.module, p.name)]
        want = {
            "refusal": "refusal",
            "finding": "finding",
            "reason": "reason",
            "exception": "exception",
        }.get(p.kind)
        if want and made and want not in made:
            wrong.append((p.key, p.kind, sorted(made)))
    assert not wrong, f"registered for a kind other than the one it built: {wrong}"
    assert all(p.bound == p.kind for p in mine), (
        "a bound that is not the kind's own needs a test that reads it"
    )
