"""The line-writing module on its own (`mcp/lines.py`): the word clamp, the redaction text and the record
factory's log detail, each pinned by a test of its own, so that no other test file has to carry them."""

import logging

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
