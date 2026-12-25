"""The time of a waiver is read as the characters of a text, by exact type, and no method of a value a caller hands in
runs: the date read of `byoo.tiers.waiver` (`Waiver`, `Waiver.in_force`, the expiry and the landing's time of
`WaiverRoute.check`).

- A time that is a `str` subclass and is no time is refused with the message of an ordinary one, and its own `__repr__`
  never runs (the interpreter builds the `ValueError` of `datetime.fromisoformat` with the `repr` of the text it was
  given); a `str` subclass that is a time is read as its own characters.
- A field that must be a non-empty text is judged by `type`, never by `isinstance` (which asks the value for its
  `__class__`) and never by a method of the value (`strip`).

The hostile classes tick `TRIPWIRE` first in every method that could run. For ordinary values nothing changes:
`ORDINARY` pins, by digest, what a seeded set of ordinary times gives, as the code before this change gave it.
"""

from __future__ import annotations

import dataclasses
import hashlib
import random
import unicodedata
from datetime import UTC, datetime, timedelta, timezone

import pytest
from support.hostile import CALLS, impostor, quiet

from byoo.process import Refusal
from byoo.shown import TEXT_BOUND
from byoo.tiers import Tier, TierSet, Waiver, WaiverRoute, WaiverRule
from byoo.tiers import route as route_module
from byoo.tiers import waiver as waiver_module

AT = "2026-12-21T12:00:00+00:00"
LATER = "2026-12-22T12:00:00+00:00"
BIDI = set("\u200e\u200f\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069")


class Tripwire:
    def __init__(self) -> None:
        self.ran: list[str] = []


TRIPWIRE = Tripwire()


def ticking(cls: type, *names: str) -> type:
    for name in names:

        def method(self, *a, _name=name, **k):
            TRIPWIRE.ran.append(f"{cls.__name__}.{_name}")
            raise RuntimeError(f"a hostile {_name} ran")

        setattr(cls, name, method)
    return cls


class TickStr(str):
    pass


ticking(
    TickStr,
    "__str__",
    "__repr__",
    "__format__",
    "__getitem__",
    "__hash__",
    "__eq__",
    "__lt__",
    "__add__",
    "__iter__",
    "strip",
)


@dataclasses.dataclass(frozen=True)
class DcGetattr:
    a: object = "x" * 5000

    def __getattribute__(self, name):
        TRIPWIRE.ran.append("DcGetattr.__getattribute__")
        raise RuntimeError("getattribute")


def printable_line(text: str) -> bool:
    return not any(
        unicodedata.category(ch) in ("Cc", "Cs", "Zl", "Zp") or ch in BIDI for ch in text
    )


def run(fn, *args, **kwargs):
    try:
        return fn(*args, **kwargs)
    except Exception as err:  # noqa: BLE001 (the test reads what was raised)
        return err


@pytest.fixture(autouse=True)
def _reset():
    TRIPWIRE.ran.clear()
    quiet()
    yield
    TRIPWIRE.ran.clear()
    quiet()


def bounded(label: str, got) -> None:
    text = got.found + got.where + got.required if isinstance(got, Refusal) else str(got)
    assert len(text) <= TEXT_BOUND, (label, len(text))
    assert printable_line(text), (label, text[:80])


def route_check(expiry, at):
    """The route's check of a landing with this expiry attachment and this landing time."""
    tier = Tier("T", blocks=True, waivable=True, advisory=False)
    rule = WaiverRule("T", "waive", "j", "ex", "rule", "record")
    route = WaiverRoute(TierSet((tier,)), (rule,), {"r1": "T"})
    return route.check(
        "waive", {"rule": "r1", "record": "rec"}, {"j": "because", "ex": expiry}, "Kim", [], at
    )


NOT_TIMES = {k: (lambda k=k: impostor(k, "sub")) for k in ("a str subclass", "a long str subclass")}


KEPT = "a str subclass"
"""Each place a time is read keeps this one value; every value is tried at the one reading of a time below."""


@pytest.mark.parametrize("label", NOT_TIMES)
def test_the_one_reading_of_a_time_refuses_a_str_subclass_that_is_no_time_and_runs_none_of_it(
    label,
):
    v = NOT_TIMES[label]()
    got = run(waiver_module._moment, "at", v)
    assert not TRIPWIRE.ran and not CALLS, (TRIPWIRE.ran[:5], CALLS[:5])
    assert isinstance(got, ValueError), type(got).__name__
    bounded("at", got)


@pytest.mark.parametrize("label", [KEPT])
def test_a_str_subclass_that_is_no_time_is_refused_as_any_text_is_and_its_repr_never_runs(label):
    v = NOT_TIMES[label]()
    got = {
        "at": run(Waiver, "c", "s", "j", "by", v),
        "expires": run(Waiver, "c", "s", "j", "by", AT, v),
        "in_force": run(Waiver("c", "s", "j", "by", AT).in_force, v),
        "landing time": run(route_check, "2000-01-01T00:00:00+00:00", v),
    }
    assert not TRIPWIRE.ran and not CALLS, (TRIPWIRE.ran[:5], CALLS[:5])
    for site, outcome in got.items():
        assert isinstance(outcome, ValueError), (site, type(outcome).__name__)
        bounded(site, outcome)
    refused = run(route_check, v, AT)
    assert not TRIPWIRE.ran and not CALLS, (TRIPWIRE.ran[:5], CALLS[:5])
    assert isinstance(refused, Refusal), type(refused).__name__
    assert refused.cause == "waiver-expiry-malformed", refused.cause
    bounded("expiry", refused)


SITES = {  # each place a time of a waiver is read, and a call that hands it the value
    "at": lambda v: Waiver("c", "s", "j", "by", v),
    "expires": lambda v: Waiver("c", "s", "j", "by", AT, v),
    "in_force": lambda v: Waiver("c", "s", "j", "by", AT).in_force(v),
    "landing time": lambda v: route_check("2000-01-01T00:00:00+00:00", v),
    "expiry": lambda v: route_check(v, AT),
}


def test_each_place_a_time_is_read_hands_it_to_the_one_reading_of_a_time(monkeypatch):
    moment, handed = waiver_module._moment, []

    def spy(field, value):
        handed.append(value)
        return moment(field, value)

    for module in (waiver_module, route_module):
        monkeypatch.setattr(module, "_moment", spy)
    for site, call in SITES.items():
        v = NOT_TIMES[KEPT]()
        handed.clear()
        run(call, v)
        assert any(h is v for h in handed), f"{site}: the time is not read by `_moment`"


def test_a_str_subclass_that_is_a_time_is_read_as_its_own_characters():
    at, ends = TickStr(AT), TickStr(LATER)
    w = run(Waiver, "c", "s", "j", "by", at, ends)
    assert not TRIPWIRE.ran, TRIPWIRE.ran[:5]
    assert isinstance(w, Waiver), repr(type(w))
    assert run(w.in_force, TickStr("2026-12-21T13:00:00+00:00")) is True
    assert run(w.in_force, TickStr("2026-12-23T00:00:00+00:00")) is False
    assert not TRIPWIRE.ran, TRIPWIRE.ran[:5]
    got = run(route_check, TickStr("2000-01-01T00:00:00+00:00"), TickStr(AT))
    assert not TRIPWIRE.ran, TRIPWIRE.ran[:5]
    assert isinstance(got, Refusal) and got.cause == "waiver-expired", repr(got)[:200]


def test_a_field_that_must_be_a_text_is_judged_by_its_type_and_none_of_the_value_runs():
    for field in range(4):
        args = ["c", "s", "j", "by"]
        args[field] = DcGetattr()
        got = run(Waiver, *args, AT)
        assert not TRIPWIRE.ran, (field, TRIPWIRE.ran[:5])
        assert isinstance(got, ValueError), (field, type(got).__name__)
        bounded(str(field), got)
        args[field] = TickStr("kim")
        got = run(Waiver, *args, AT)
        assert not TRIPWIRE.ran, (field, TRIPWIRE.ran[:5])
        assert isinstance(got, Waiver), (field, repr(got)[:120])


# ---- the ordinary times are as they were --------------------------------------------------------------------


def _instant(rng: random.Random):
    base = datetime(2026, 1, 1, tzinfo=UTC) + timedelta(seconds=rng.randrange(10**7))
    kind = rng.randrange(13)
    if kind == 0:
        return base.isoformat()
    if kind == 1:
        return base.strftime("%Y-%m-%dT%H:%M:%SZ")
    if kind == 2:
        return base.astimezone(timezone(timedelta(hours=rng.randrange(-11, 12)))).isoformat()
    if kind == 3:
        return base.replace(tzinfo=None).isoformat()
    if kind == 4:
        return base.replace(microsecond=rng.randrange(1, 10**6)).isoformat()
    if kind == 5:
        return base.date().isoformat()
    if kind == 6:
        bad = ["yesterday", "", "2026-13-01T00:00:00+00:00", "x" * 5000, "\x00", "a\nb"]
        return rng.choice(bad)
    if kind == 7:
        return rng.choice([None, 5, 1.5, b"2026", ["2026"], {"a": 1}, (1, 2), True])
    if kind == 8:
        return base.strftime("%Y%m%dT%H%M%S+0000")
    if kind == 9:
        return " " + base.isoformat()
    if kind == 10:
        return base.isoformat().replace("T", " ")
    if kind == 11:
        return base.isoformat(timespec="minutes")
    return base.isoformat(timespec="milliseconds")


def _outcome(label: str, fn, *args) -> str:
    try:
        got = fn(*args)
    except Exception as err:  # noqa: BLE001
        return f"{label} RAISED {type(err).__name__} {str(err)!r}"
    if isinstance(got, Refusal):
        return (
            f"{label} REFUSAL {got.kind} {got.found!r} {got.where!r} {got.required!r} {got.cause!r}"
        )
    if isinstance(got, Waiver):
        return f"{label} WAIVER {got.id}"
    return f"{label} OK {got!r}"


def ordinary_lines() -> list[str]:
    rng = random.Random(20261223)
    out: list[str] = []
    for i in range(300):
        at, ends, now = _instant(rng), _instant(rng), _instant(rng)
        out.append(_outcome(f"waiver {i}", Waiver, "c", "s", "j", "by", at))
        out.append(_outcome(f"expiry {i}", Waiver, "c", "s", "j", "by", at, ends))
        good = Waiver("c", "s", "j", "by", AT, rng.choice([None, LATER]))
        out.append(_outcome(f"in force {i}", good.in_force, now))
        out.append(_outcome(f"check {i}", route_check, ends, now))
    return out


ORDINARY = {
    "lines": 1200,
    "digest": "1cacaa4f330be539a57d78870945e54459fcd942722a23833deb0ed5f3099783",
}


def digest(lines: list[str]) -> str:
    return hashlib.sha256("\n".join(lines).encode("utf-8", "surrogatepass")).hexdigest()


def test_the_outcomes_for_ordinary_times_are_what_they_were():
    lines = ordinary_lines()
    assert (len(lines), digest(lines)) == (ORDINARY["lines"], ORDINARY["digest"])
