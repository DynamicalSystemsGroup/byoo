"""The call's line (C-B3.16): one bounded line, no value, the kinds of a result and the last entry's hash.

The line is a pure function beside ``entry``. It never raises on what a result carries, because logging comes last
(C-B5.18); only a programming error does.
"""

from __future__ import annotations

import inspect
import re
from pathlib import Path

import pytest
from functional import base as ex

T = ex.instant(3)
H = "ab" * 32


def line(case="c1", kinds=("refused",), h=None, op="act") -> str:
    return ex.call_line(T, op, case, kinds, h)


def test_the_line_takes_no_field_that_can_carry_a_value():
    """The signature is the time, the operation, the case, the kinds and the hash: no params, no credential."""
    assert list(inspect.signature(ex.call_line).parameters) == [
        "time",
        "operation",
        "case",
        "kinds",
        "entry_hash",
    ]


def test_the_line_holds_the_time_operation_case_kinds_and_hash():
    out = line("c1", ("admitted", "applied"), H)
    assert out == f"time={T} op=act case=c1 kinds=admitted,applied hash={H}"
    assert line(None, ()) == f"time={T} op=act case=- kinds="


def test_many_kinds_are_cut_at_the_bound_and_never_overflow():
    out = line(kinds=("not admissible",) * 500, h=H)
    assert len(out) <= ex.LINE_BOUND
    assert len(out) > ex.LINE_BOUND - 40  # the cut is what holds it at the bound
    assert out.split(" hash=")[0].endswith(",+" + str(500 - out.count("not admissible")))


def test_a_long_case_id_is_cut_and_the_line_stays_within_the_bound():
    out = line("c" * 10_000, ("refused",) * 400, H)
    assert len(out) <= ex.LINE_BOUND
    assert "c" * (ex.CASE_CUT + 1) not in out


def test_an_unknown_kind_is_written_as_other_and_nothing_raises():
    out = line("c" * 5_000, ("refused", "tok-secret says no", "x" * 9_000))
    assert out.count(ex.OTHER) == 2 and "tok-secret" not in out and len(out) <= ex.LINE_BOUND
    assert len(out.splitlines()) == 1


def test_a_malformed_hash_is_left_out_without_raising():
    for bad in ("short", H.upper(), H + "0", "g" * 64, ""):
        assert "hash=" not in line(h=bad), bad
    assert f"hash={H}" in line(h=H)


def test_only_a_programming_error_raises():
    with pytest.raises(ValueError):
        ex.call_line(T, "listen", "c1", ())
    for bad in ("yesterday", "2026-01-01T00:00:00", "9" * 41):
        with pytest.raises(ValueError):
            ex.call_line(bad, "act", "c1", ())


@pytest.mark.parametrize(
    "bad", ["a\nb", "a\rb", "a\x00b", "a\x7fb", "a b", "a=b", "a\x1bb", "a\u2028b", "é"]
)
def test_a_case_id_cannot_break_the_line(bad):
    """A line break or control character in a case id gives one line, with no raw break."""
    out = line("c1" + bad + "time=2000 op=act")
    assert len(out.splitlines()) == 1 and out.count("\n") == out.count("\r") == 0
    assert out.isprintable()
    assert out.count("time=") == 1 and out.count(" op=") == 1


def test_a_planted_newline_gives_exactly_one_line_with_the_forged_one_absent():
    out = line("c1\n" + ex.call_line(T, "act", "forged", ("applied",), H))
    assert len(out.splitlines()) == 1 and "case=forged" not in out


def test_long_ids_that_share_a_prefix_past_the_cut_give_different_lines():
    a, b = "c" * ex.CASE_CUT + "-one", "c" * ex.CASE_CUT + "-two"
    assert line(a) != line(b)
    assert line(a) == line(a)


def test_two_ids_the_escape_makes_equal_stay_distinct():
    assert line("a b") != line("a=b")


def test_a_lone_surrogate_in_a_case_id_gives_one_bounded_line_without_raising():
    try:
        out = line("c\ud800")
    except Exception as e:  # noqa: BLE001
        out = e
    assert isinstance(out, str), f"raised {out!r}"
    assert len(out.splitlines()) == 1 and len(out) <= ex.LINE_BOUND


@pytest.mark.parametrize(
    "bad",
    ["2026-01-01T00:00:00+00:00\n", "2026-01-01 00:00:00+00:00", "2026-01-01\n00:00:00+00:00"],
)
def test_a_time_with_a_line_break_or_a_space_is_a_programming_error(bad):
    with pytest.raises(ValueError):
        ex.call_line(bad, "act", "c1", ())


def test_two_lone_surrogates_in_a_case_id_stay_distinct():
    assert line("c\ud800") != line("c\ud801")


def section_five() -> list[str]:
    """The refusal types the contracts' README names, from the first column of section 5's table."""
    root = Path(__file__).parents[2]
    text = (root / "notes/mission-2/architecture/contracts/README.md").read_text()
    table = text.split("## 5. Refusal types")[1].split("## 6.")[0]
    names = re.findall(r"^\| ([A-Z][^|]*?) \|", table, re.MULTILINE)
    return [re.sub(r" \(.*", "", n).lower() for n in names if n != "Type"]


def test_every_refusal_type_the_contracts_name_is_a_kind_of_the_line():
    named = [n for n in section_five() if n != "warning"]
    assert len(named) >= 10, named
    assert [n for n in named if n not in ex.KINDS] == []


def test_every_refusal_kind_the_spec_raises_is_a_kind_of_the_line():
    raised = ["improvement rule broken", "malformed measure output", "not a write action"]
    raised += ["cannot be determined", "not met", "undeclared action", "malformed draft"]
    raised += ["case not held", "not afforded", "not admissible", "not permissible to the role"]
    raised += ["credential not verified"]
    assert [k for k in raised if k not in ex.KINDS] == []
