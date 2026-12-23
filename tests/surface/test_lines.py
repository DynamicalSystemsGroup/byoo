"""The line-writing module on its own (`mcp/lines.py`): the word clamp, the redaction text and the record
factory's log detail, each pinned by a test of its own, so that no other test file has to carry them."""

import io
import logging

import pytest
from byoo_surface.mcp import lines

TOKEN = "eyJhbGciOiJSUzI1NiJ9.eyJzdWIiOiJhbmEifQ.c2lnbmF0dXJlMDEyMzQ1"


def test_a_long_word_is_shown_by_its_head_and_its_length():
    shown = lines.one_line("before " + "x" * 1000 + " after")
    assert shown.startswith("before xxxx") and shown.endswith("[1000 characters] after"), shown
    assert len(shown) < 200


def test_a_word_of_the_clamp_s_length_is_shown_whole():
    word = "y" * lines.SHOWN_WORD
    assert lines.one_line(f"a {word} b") == f"a {word} b"


def test_a_token_is_shown_as_the_fixed_redaction_text():
    assert lines.redacted(f"saw {TOKEN} here") == "saw [redacted] here"
    assert lines.REDACTED == "[redacted]"


def test_the_record_factory_takes_a_new_log_detail_and_keeps_the_one_it_has_when_none_is_given():
    lines.install()
    assert lines.current_detail() == lines.FIXED
    lines.install(lines.FULL)
    assert lines.current_detail() == lines.FULL
    lines.install()
    assert lines.current_detail() == lines.FULL
    lines.install(lines.FIXED)
    assert lines.current_detail() == lines.FIXED


def test_installing_twice_puts_one_factory_in_not_two():
    before = logging.getLogRecordFactory()
    lines.install(lines.FIXED)
    once = logging.getLogRecordFactory()
    lines.install(lines.FIXED)
    lines.install(lines.FULL)
    assert logging.getLogRecordFactory().base is before and once.base is before


# ---- a record that is hostile in its name, its level or its arguments never makes the writing raise --------


class _Unreadable:
    """A logger name that raises when it is read as text."""

    def __str__(self) -> str:
        raise RuntimeError("the name cannot be read")


def _written(record: logging.LogRecord) -> str:
    out = io.StringIO()
    lines.handler(out).handle(record)
    return out.getvalue()


@pytest.mark.parametrize("detail", [lines.FIXED, lines.FULL])
def test_a_record_whose_name_raises_when_read_is_one_fixed_line_and_the_writing_does_not_raise(
    detail,
):
    lines.install(detail)
    raised = None
    try:
        record = logging.getLogRecordFactory()(_Unreadable(), 30, "p", 1, "m", (), None)
        written = _written(record)
    except RuntimeError as exc:
        raised, written = exc, ""
    assert raised is None, f"the writing raised: {raised!r}"
    assert len(written.splitlines()) == 1, written
    if (
        detail == lines.FIXED
    ):  # the name decides which rule applies, so nothing but the fixed line is shown
        assert "could not be shown" in written, written


@pytest.mark.parametrize("detail", [lines.FIXED, lines.FULL])
def test_a_logger_name_with_a_line_break_is_written_as_one_line(detail):
    lines.install(detail)
    record = logging.getLogRecordFactory()("a\nb\x1b[31m", 30, "p", 1, "m", (), None)
    written = _written(record)
    assert len(written.splitlines()) == 1 and "\x1b" not in written, written


@pytest.mark.parametrize("detail", [lines.FIXED, lines.FULL])
def test_a_very_long_logger_name_is_written_as_a_bounded_line(detail):
    lines.install(detail)
    record = logging.getLogRecordFactory()("n" * 10**6, 30, "p", 1, "m", (), None)
    written = _written(record)
    assert len(written.splitlines()) == 1 and len(written.encode()) < 1024, len(written)


def test_a_level_name_with_a_line_break_is_written_as_one_line():
    lines.install(lines.FIXED)
    record = logging.getLogRecordFactory()("some.lib", 30, "p", 1, "m", (), None)
    record.levelname = "WARN\nING"
    written = _written(record)
    assert len(written.splitlines()) == 1, written


class _Flips:
    """An argument whose text is different each time it is read."""

    def __init__(self) -> None:
        self.reads = 0

    def __str__(self) -> str:
        self.reads += 1
        return "first" if self.reads == 1 else "second\nline"


def test_the_full_detail_formats_a_record_once():
    lines.install(lines.FULL)
    flips = _Flips()
    record = logging.getLogger("some.lib").makeRecord(
        "some.lib", 30, "p", 1, "saw %s", (flips,), None
    )
    written = _written(record)
    assert written == "WARNING some.lib: saw first\n", written
    assert flips.reads == 1, flips.reads


class _Cause(Exception):
    def __bool__(self) -> bool:
        raise RuntimeError("the cause was asked whether it is true")


def test_the_cause_of_an_exception_is_never_asked_whether_it_is_true():
    try:
        raise ValueError("outer") from _Cause("inner")
    except ValueError as exc:
        try:
            got = lines.classes((ValueError, exc, None))
        except RuntimeError as raised:
            got = f"raised {type(raised).__name__}"
    assert got == "ValueError<-_Cause", got
