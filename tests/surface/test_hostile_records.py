"""Records a hostile writer builds: a value that contains itself, or nests past what a read takes.

A write of one is refused on one bounded line naming the record, by each codec: it never hangs the check of the
record's values (the Turtle codec's) and never ends in the interpreter's recursion error (the Markdown codec's).
A value shared by two fields, which contains nothing of its own past, is no cycle and is written.
"""

from __future__ import annotations

import signal

import pytest
from byoo_surface import forms
from forms_kit import ANT_FORM, SCAT_FORM
from probes_kit import one_line

CODECS = {
    "markdown": (SCAT_FORM, "concerns/a.md"),
    "turtle": (ANT_FORM, "https://example.org/a"),
}


def _list():
    cycle = ["x"]
    cycle.append(cycle)
    return cycle


def _dict():
    cycle = {"k": 1}
    cycle["self"] = cycle
    return cycle


def _deep_in_list():
    inner = _list()
    return [{"a": [inner]}]


def _deep_in_dict():
    return {"a": [{"b": _dict()}]}


def _pair():
    one, two = ["x"], ["y"]
    one.append(two)
    two.append(one)
    return one


VALUES = {
    "list": _list,
    "dict": _dict,
    "nested-list": _deep_in_list,
    "nested-dict": _deep_in_dict,
    "two-lists": _pair,
}


def _write(codec: str, value):
    spec, name = CODECS[codec]
    form = forms.resolve(spec)
    # an alarm ends a hang as a failure of the test, never as a hung run
    signal.signal(
        signal.SIGALRM, lambda *a: (_ for _ in ()).throw(AssertionError("the write hangs"))
    )
    signal.alarm(10)
    try:
        form.write({name: {"type": "concern", "v": value}})
    except ValueError as refused:
        return name, str(refused)
    except RecursionError:
        raise AssertionError("the write ends in the interpreter's recursion error") from None
    finally:
        signal.alarm(0)
    raise AssertionError("the write was not refused")


@pytest.mark.parametrize("codec", CODECS)
@pytest.mark.parametrize("value", VALUES)
def test_a_value_that_contains_itself_is_refused_on_one_line_naming_the_record(codec, value):
    name, message = _write(codec, VALUES[value]())
    one_line(message)
    assert forms.shown(name) in message and "contains itself" in message, message


def test_a_markdown_value_nested_past_what_a_read_takes_is_refused_on_one_line_naming_the_record():
    deep = "x"
    for _ in range(3000):
        deep = [deep]
    name, message = _write("markdown", deep)
    one_line(message)
    assert forms.shown(name) in message and "nested more than" in message, message


@pytest.mark.parametrize("codec", CODECS)
def test_a_value_two_fields_share_is_no_cycle_and_is_written(codec):
    spec, name = CODECS[codec]
    shared = ["a", "b"]
    files = forms.resolve(spec).write({name: {"type": "concern", "v": shared, "w": shared}})
    assert files
