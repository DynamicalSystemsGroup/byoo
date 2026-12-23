"""The errors of the INI reader and the domain loader are also the base's own and are one bounded text (WP6b-A14f,
round 2): a `DeclarationError` (with its refusal) for text that is no INI, a `ValueError` for a source that cannot be
read, each of the class the library raised (see `test_domain_errors_kept`) and none longer than the text bound.
"""

from __future__ import annotations

import configparser

import pytest
from rdflib import Namespace

from byoo.domain import DeclarationError, load_domain, parse_declarations
from byoo.shown import TEXT_BOUND

NS = Namespace("https://example.org/shelf#")


def test_a_text_that_is_no_ini_is_also_a_declaration_error_with_its_refusal():
    with pytest.raises(DeclarationError) as caught:
        parse_declarations("[a]\nk\n")
    assert isinstance(caught.value, (configparser.ParsingError, ValueError))
    assert len(caught.value.refusals) == 1 and "declarations text" in str(caught.value)


def test_a_text_of_a_long_line_that_is_no_ini_is_one_bounded_text():
    with pytest.raises(DeclarationError) as caught:
        parse_declarations("[a]\n" + "k" * 10**6 + "\n")
    assert len(str(caught.value)) <= TEXT_BOUND and len(caught.value.args[0]) <= TEXT_BOUND
    assert len(repr(caught.value)) <= TEXT_BOUND


@pytest.mark.parametrize(
    ("source", "fmt"),
    [("/no/such/file.ttl", "turtle"), ("/" + "x" * 5000, "turtle"), ("/no/file", "nonsense")],
    ids=["missing", "too long", "unknown format"],
)
def test_a_source_that_cannot_be_read_is_also_a_value_error_of_one_bounded_text(source, fmt):
    with pytest.raises(ValueError) as caught:
        load_domain(source, NS, fmt)
    assert isinstance(caught.value, OSError)
    assert len(str(caught.value)) <= TEXT_BOUND and len(caught.value.args[0]) <= TEXT_BOUND


def test_a_file_that_is_no_turtle_is_also_a_value_error_of_one_bounded_text(tmp_path):
    bad = tmp_path / "bad.ttl"
    bad.write_text("@prefix : <" + "x" * 10**5 + " .\n garbage ###")
    with pytest.raises(ValueError) as caught:
        load_domain(bad, NS)
    assert isinstance(caught.value, SyntaxError)
    assert len(str(caught.value)) <= TEXT_BOUND
