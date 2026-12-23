"""The errors of the INI reader and the domain loader are the base's own and are one bounded text (WP6b-A14f-3): a
`DeclarationError` (with its refusal) for text that is no INI, and for a source that cannot be read the class the
library raised, each of at most the bound of a text. An OS error is never also a `ValueError`: a caller that catches
`ValueError` for a refused declaration does not newly catch a file that is not there.
"""

from __future__ import annotations

import configparser
from pathlib import Path

import pytest
from rdflib import Namespace

from byoo.domain import DeclarationError, load_domain, parse_declarations, read_locality
from byoo.shown import TEXT_BOUND

NS = Namespace("https://example.org/shelf#")
SHELF = Path(__file__).resolve().parent / "data" / "shelf.ttl"


def raised(call, *args) -> BaseException:
    """What `call` raised (the test then judges it), or an assertion that it raised nothing."""
    try:
        call(*args)
    except Exception as e:  # noqa: BLE001 (the test judges the class)
        return e
    raise AssertionError("it raised nothing")


def bounded(error: BaseException) -> bool:
    return (
        len(str(error)) <= TEXT_BOUND
        and all(len(str(a)) <= TEXT_BOUND for a in error.args)
        and len(repr(error)) <= TEXT_BOUND
    )


def test_a_text_that_is_no_ini_is_also_a_declaration_error_with_its_refusal():
    error = raised(parse_declarations, "[a]\nk\n")
    assert isinstance(error, DeclarationError) and isinstance(error, configparser.ParsingError)
    assert len(error.refusals) == 1 and "declarations text" in str(error)


@pytest.mark.parametrize(
    "text",
    ["[a]\n" + "k" * 10**6 + "\n", "k" * 10**6 + " = 1\n", "[a]\nk = 1\nk = 2\n"],
    ids=["a long line that is no option", "a long line under no section", "an option twice"],
)
def test_a_text_that_is_no_ini_is_one_bounded_text(text):
    error = raised(parse_declarations, text)
    assert isinstance(error, DeclarationError) and isinstance(error, configparser.Error)
    assert bounded(error)


@pytest.mark.parametrize(
    ("source", "fmt"),
    [("/no/such/file.ttl", "turtle"), ("/" + "x" * 5000, "turtle"), (SHELF, "n" * 5000)],
    ids=["missing", "too long", "unknown format"],
)
def test_a_source_that_cannot_be_read_is_one_bounded_text_and_no_value_error(source, fmt):
    error = raised(load_domain, source, NS, fmt)
    assert not isinstance(error, ValueError)
    assert bounded(error)


def test_a_file_that_is_no_turtle_is_one_bounded_text(tmp_path):
    bad = tmp_path / "bad.ttl"
    bad.write_text("@prefix : <" + "x" * 10**5 + " .\n garbage ###")
    error = raised(load_domain, bad, NS)
    assert isinstance(error, SyntaxError)
    assert bounded(error)


def test_a_reach_that_is_a_number_of_thousands_of_digits_is_read_as_it_was():
    assert read_locality("neighbourhood " + "9" * 4000)[0] == (
        "neighbourhood",
        int("9" * 4000),
        None,
    )


def test_a_reach_of_more_digits_than_a_number_may_have_is_a_refusal_and_no_error():
    try:
        read, why = read_locality("neighbourhood " + "9" * 10000)
    except ValueError as e:
        raise AssertionError(f"it raised {type(e).__name__}") from None
    assert read is None and why is not None
    assert "9" * 100 not in " ".join(why) and len(" ".join(why)) <= TEXT_BOUND
