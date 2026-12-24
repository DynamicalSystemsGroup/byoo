"""The errors the INI reader and the domain loader raise are the class the library raised (WP6b-A14f-3): a caller's
`except configparser.Error`, `except OSError`, `except FileNotFoundError` or `except SyntaxError` keeps working, with
the fields the error carried (`errno`, `filename`, `lineno`).
"""

from __future__ import annotations

import configparser
import sys
from pathlib import Path

import pytest
from rdflib import Namespace

from byoo.domain import load_domain, parse_declarations

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "support"))  # tests/ is not a package

from platform_probes import PATH_MAX, os_error_for

NS = Namespace("https://example.org/shelf#")
SHELF = Path(__file__).resolve().parent / "data" / "shelf.ttl"


def same_error(got: OSError, path: str | Path) -> None:
    """`got` is the error the platform gives for opening `path`: of its class (an `except` of it catches `got`),
    with its `errno` and file name."""
    want = os_error_for(path)
    shown = (repr(got), repr(want))
    assert isinstance(got, type(want)), shown
    assert (got.errno, Path(got.filename)) == (want.errno, Path(want.filename)), shown


def test_a_text_that_is_no_ini_is_still_a_configparser_error():
    with pytest.raises(configparser.Error) as caught:
        parse_declarations("a line that is under no section\n")
    assert isinstance(caught.value, configparser.MissingSectionHeaderError)
    assert caught.value.lineno == 1


def test_a_text_with_a_line_that_is_no_option_is_still_a_parsing_error():
    with pytest.raises(configparser.ParsingError):
        parse_declarations("[a]\nk\n")


def test_an_option_given_twice_is_still_a_duplicate_option_error():
    with pytest.raises(configparser.DuplicateOptionError) as caught:
        parse_declarations("[a]\nk = 1\nk = 2\n")
    assert caught.value.option == "k" and caught.value.section == "a"


def test_a_missing_file_is_still_a_file_not_found_error_with_its_fields(tmp_path):
    missing = tmp_path / "no-such-file.ttl"
    with pytest.raises(FileNotFoundError) as caught:
        load_domain(missing, NS)
    assert isinstance(caught.value, OSError)
    same_error(caught.value, missing)
    assert Path(caught.value.filename) == missing


def test_a_directory_is_still_an_is_a_directory_error(tmp_path):
    with pytest.raises(IsADirectoryError) as caught:
        load_domain(tmp_path, NS)
    same_error(caught.value, tmp_path)


def test_a_path_too_long_for_the_system_is_still_an_os_error():
    too_long = "/" + "x" * (PATH_MAX + 1)
    with pytest.raises(OSError) as caught:
        load_domain(too_long, NS)
    assert caught.value.errno is not None
    same_error(caught.value, too_long)


def test_a_file_that_is_no_turtle_is_still_the_syntax_error_the_parser_raised(tmp_path):
    bad = tmp_path / "bad.ttl"
    bad.write_text("@prefix : <x .\n garbage ###")
    with pytest.raises(SyntaxError):
        load_domain(bad, NS)


def test_a_format_that_is_unknown_is_still_an_error_of_the_class_the_library_raised():
    from rdflib.plugin import PluginException

    with pytest.raises(PluginException):
        load_domain(SHELF, NS, "nonsense")
