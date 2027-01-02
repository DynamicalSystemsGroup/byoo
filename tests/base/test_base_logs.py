"""The call's one line and its sink, in the core (WP43-L1b; S11's pick, the scope's R-6).

The line is the grammar S11 writes down, at most :data:`byoo.logs.LINE_BOUND` characters, ASCII, with the case cut at
:data:`byoo.logs.CASE_CUT` and its digest, on the logical time :func:`byoo.logs.instant`. The sink is a callable the
caller gives, none by default, behind one guard that answers ``emitted`` or ``cannot be determined`` and catches
``Exception``, never ``BaseException``. These tests serve C-B3.16, C-B3.17, C-B3.13 and C-B5.18, whose registry
entries close in WP45 with the five operations; they stand outside the registry. The emulated sink,
``support.sink.Sink``, is test support.
"""

from __future__ import annotations

import gc
import inspect
import re
import sys
import weakref
from datetime import datetime
from pathlib import Path

import pytest
from functional import base as ex
from support.sink import Sink

from byoo import logs

T = "2026-01-01T00:00:03+00:00"
"""The logical time of index 3."""
H = "ab" * 32
GRAMMAR = re.compile(
    r"time=(?P<time>\S{1,40}) op=(?P<op>declarations|listing|act|case|state)"
    r" case=(?P<case>-|[A-Za-z0-9._:/-]{0,64}|[A-Za-z0-9._:/?-]{0,64}~[0-9a-f]{8})"
    r" kinds=(?P<kinds>[a-z ]+(,[a-z ]+)*(,\+[0-9]+)?|\+[0-9]+)?"
    r"( hash=(?P<hash>[0-9a-f]{64}))?"
)
"""S11's grammar: ``time=<ISO 8601 with offset> op=<operation> case=<token> kinds=<kind>{,<kind>}[,+n] [hash=<64 hex>]``."""


def line(case="c1", kinds=("refused",), h=None, op="act") -> str:
    return logs.call_line(T, op, case, kinds, h)


FIXTURE = [
    (T, "act", "c1", ("admitted", "applied"), H),
    (T, "listing", None, ("refused", "credential not verified"), None),
    ("2026-01-01T00:00:00+00:00", "declarations", None, ("admitted",), None),
    (
        "2026-01-01T00:01:39+00:00",
        "case",
        "c" * 200,
        ("refused", "tok-secret says no", "x" * 900),
        "zz",
    ),
    (T, "state", "a b\nc=d\x00\ud800", tuple(sorted(ex.KINDS)), H),
    (T, "act", "c" * 64 + "-one", ("not admissible",) * 500, H),
    (T, "act", "", (), H.upper()),
]
"""Calls of every operation: short and long cases, unsafe and surrogate characters, every kind, unknown kinds, too
many kinds, and good and bad hashes."""


# The line's form (C-B3.16; S11's byte form).


def test_the_line_takes_no_field_that_can_carry_a_value():
    assert list(inspect.signature(logs.call_line).parameters) == [
        "time",
        "operation",
        "case",
        "kinds",
        "entry_hash",
    ]


def test_the_line_holds_the_time_operation_case_kinds_and_hash():
    assert line("c1", ("admitted", "applied"), H) == (
        f"time={T} op=act case=c1 kinds=admitted,applied hash={H}"
    )
    assert line(None, ()) == f"time={T} op=act case=- kinds="


@pytest.mark.parametrize("call", FIXTURE)
def test_every_line_is_one_ascii_line_of_s11s_grammar_within_the_bound(call):
    out = logs.call_line(*call)
    assert GRAMMAR.fullmatch(out), out
    assert out.isascii() and out.isprintable() and len(out.splitlines()) == 1
    assert len(out.encode("ascii")) == len(out) <= logs.LINE_BOUND


def test_the_bound_is_480_and_the_case_cut_64():
    assert (logs.LINE_BOUND, logs.CASE_CUT) == (480, 64)
    assert logs.OPERATIONS == ("declarations", "listing", "act", "case", "state")


def test_many_kinds_are_cut_at_the_bound_with_the_count_left_out():
    out = line(kinds=("not admissible",) * 500, h=H)
    assert len(out) <= logs.LINE_BOUND
    assert len(out) > logs.LINE_BOUND - 40  # the cut is what holds it at the bound
    assert out.split(" hash=")[0].endswith(",+" + str(500 - out.count("not admissible")))


def test_a_count_of_kinds_too_long_for_the_usual_room_still_keeps_the_bound():
    class Many(tuple):
        def __len__(self):
            return sys.maxsize

    out = line(case="c" * 300, kinds=Many(("not admissible",) * 40), h=H)
    assert len(out) <= logs.LINE_BOUND and out.split(" hash=")[0].endswith(f",+{sys.maxsize - 17}")


def test_the_room_for_the_count_is_spec_s_below_a_billion_kinds():
    class Many(tuple):
        def __len__(self):
            return 10**8

    for n in range(80):
        call = (T, "act", "c" * n, Many(("not admissible",) * 40), H)
        assert logs.call_line(*call) == ex.call_line(*call), n


def test_a_long_case_is_cut_at_64_with_the_first_8_hex_of_its_digest():
    out = line("c" * 10_000, ("refused",) * 400, H)
    assert len(out) <= logs.LINE_BOUND
    assert re.search(r" case=c{64}~[0-9a-f]{8} ", out)
    assert "c" * (logs.CASE_CUT + 1) not in out


def test_long_cases_that_share_a_prefix_past_the_cut_give_different_lines():
    a, b = "c" * logs.CASE_CUT + "-one", "c" * logs.CASE_CUT + "-two"
    assert line(a) != line(b) and line(a) == line(a)


def test_cases_the_escape_makes_equal_stay_distinct():
    assert line("a b") != line("a=b")
    assert line("c\ud800") != line("c\ud801")


@pytest.mark.parametrize(
    "bad", ["a\nb", "a\rb", "a\x00b", "a\x7fb", "a b", "a=b", "a\x1bb", "a\u2028b", "é", "\ud800"]
)
def test_a_case_cannot_break_the_line(bad):
    out = line("c1" + bad + "time=2000 op=act")
    assert len(out.splitlines()) == 1 and out.isascii() and out.isprintable()
    assert out.count("time=") == 1 and out.count(" op=") == 1


def test_a_planted_newline_gives_one_line_with_the_forged_one_absent():
    out = line("c1\n" + logs.call_line(T, "act", "forged", ("applied",), H))
    assert len(out.splitlines()) == 1 and "case=forged" not in out


def test_an_unknown_kind_is_other_and_a_planted_secret_or_credential_is_absent():
    out = line("c1", ("refused", "SECRET-value-7f3a", "tok-dov", "x" * 9_000, 7, None, []))
    assert out.endswith("kinds=refused" + ",other" * 6)
    assert "SECRET" not in out and "tok-" not in out


def test_a_malformed_hash_is_left_out():
    for bad in ("short", H.upper(), H + "0", "g" * 64, "", 64):
        assert "hash=" not in line(h=bad), bad
    assert line(h=H).endswith(f" hash={H}")


def test_only_a_programming_error_raises():
    with pytest.raises(ValueError):
        logs.call_line(T, "listen", "c1", ())
    accented = T.replace("T", "\u00e9")
    for bad in (
        "yesterday",
        "2026-01-01T00:00:00",
        "9" * 41,
        T + "\n",
        T.replace("T", " "),
        accented,
        3,
    ):
        with pytest.raises(ValueError):
            logs.call_line(bad, "act", "c1", ())


# The logical time (S11, answer 1).


def test_the_time_is_the_logical_instant_of_the_index():
    assert logs.instant(0) == "2026-01-01T00:00:00+00:00"
    assert logs.instant(86_400) == "2026-01-02T00:00:00+00:00"
    assert datetime.fromisoformat(logs.instant(5)) > datetime.fromisoformat(logs.instant(4))
    assert logs.instant(3) == T and line().startswith(f"time={T} ")


# S11's pick is spec/'s merged line, byte for byte.


@pytest.mark.parametrize("call", FIXTURE)
def test_the_line_is_spec_s_byte_for_byte(call):
    assert logs.call_line(*call) == ex.call_line(*call)


def test_the_time_and_the_kinds_are_spec_s():
    assert all(logs.instant(n) == ex.instant(n) for n in (0, 1, 3_600, 10**9))
    assert logs.KINDS == ex.KINDS and logs.OTHER == ex.OTHER


def section_five() -> list[str]:
    """The refusal types the contracts' README names in section 5's table, less a guard's warning."""
    text = (
        Path(__file__).parents[2] / "notes/mission-2/architecture/contracts/README.md"
    ).read_text()
    table = text.split("## 5. Refusal types")[1].split("## 6.")[0]
    names = re.findall(r"^\| ([A-Z][^|]*?) \|", table, re.MULTILINE)
    types = [re.sub(r" \(.*", "", n).lower() for n in names if n != "Type"]
    return [n for n in types if n != "warning"]


def test_every_refusal_type_the_contracts_name_is_a_kind_of_the_line():
    named = section_five()
    assert len(named) >= 10, named
    assert [n for n in named if n not in logs.KINDS] == []


# The sink and its one guard (C-B3.17, C-B3.13, C-B5.18; S11, answer 4).


def test_the_sink_is_handed_exactly_the_one_line_and_the_guard_says_emitted():
    sink = Sink()
    said = logs.emit(T, "act", "c1", ("admitted", "applied"), H, sink=sink)
    assert said == logs.EMITTED == "emitted"
    assert sink.lines == [logs.call_line(T, "act", "c1", ("admitted", "applied"), H)]


def test_with_no_sink_bound_no_line_is_made_and_the_guard_says_nothing(monkeypatch):
    made = []
    monkeypatch.setattr(logs, "call_line", lambda *a, **k: made.append(a) or "")
    assert inspect.signature(logs.emit).parameters["sink"].default is None
    assert logs.emit(T, "act", "c1", ("admitted",)) is None
    assert made == []


@pytest.mark.parametrize("error", [OSError("down"), RuntimeError, ValueError, Exception])
def test_a_failing_sink_gives_cannot_be_determined_and_nothing_raises(error):
    def down(_line):
        raise error

    assert logs.emit(T, "act", "c1", ("applied",), H, sink=down) == logs.CANNOT_BE_DETERMINED
    assert logs.CANNOT_BE_DETERMINED == "cannot be determined"


@pytest.mark.parametrize("stop", [KeyboardInterrupt, SystemExit, GeneratorExit])
def test_an_interrupt_in_the_sink_is_not_swallowed(stop):
    def halt(_line):
        raise stop

    with pytest.raises(stop):
        logs.emit(T, "act", "c1", ("applied",), sink=halt)


def test_a_programming_error_raises_before_any_sink_is_called():
    sink = Sink()
    for bound in (sink, None):
        with pytest.raises(ValueError):
            logs.emit(T, "listen", "c1", (), sink=bound)
        with pytest.raises(ValueError):
            logs.emit("yesterday", "act", "c1", (), sink=bound)
    assert sink.lines == []


def test_what_a_sink_returns_is_ignored():
    assert logs.emit(T, "state", None, ("admitted",), sink=lambda _line: "kept?") == "emitted"


def test_the_base_holds_neither_the_sink_nor_the_line_afterward():
    sink = Sink()
    ref = weakref.ref(sink)
    for op in logs.OPERATIONS:
        logs.emit(T, op, "c1", ("refused", "not afforded"), sink=sink)
    assert len(sink.lines) == 5
    del sink
    gc.collect()
    assert ref() is None  # nothing in the base keeps the sink
    assert not [
        k for k, v in vars(logs).items() if k[:2] != "__" and isinstance(v, list | dict | set)
    ]
