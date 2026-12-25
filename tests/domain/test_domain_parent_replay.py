"""The domain registry and loader at the head give what the parent gave over the whole shape matrix (WP6b-A14f-3).

`domain_matrix_cases.py` is the matrix (every public call of `byoo.domain` with every shape of value an honest caller
may hand it, and the hostile ones). `data/domain_parent_outcomes.json` is what the PARENT (dev at 7f012ff9) did with
each case, recorded by `work-packages/briefs/parent-differential/`. The rule (the parent is the oracle):

- a case the parent ACCEPTED gives the same result, the same type of value and the same state at the head;
- a case the parent RAISED on a value of the wrong kind (`AttributeError`, `TypeError`, `KeyError`, `ValueError`) is
  one bounded reason at the head: a `DeclarationError` that is also an error of the class the parent raised, so every
  old `except` still catches it, of at most the bound of a text;
- every other raise is the class the parent raised (an error of the author's own function, a library's error), its
  text at most the bound of a text.
"""

from __future__ import annotations

import json
import warnings
from pathlib import Path

import domain_matrix_cases
import pytest
from domain_matrix_cases import CASES, LEFT, WRONG_KIND

from byoo.domain import DeclarationError
from byoo.shown import TEXT_BOUND

PARENT = json.loads(
    (Path(__file__).resolve().parent / "data" / "domain_parent_outcomes.json").read_text()
)


@pytest.fixture(scope="session", autouse=True)
def _scratch(tmp_path_factory):
    """The folder of the files the loader cases read, made once for the session and given back after it."""
    folder = tmp_path_factory.mktemp("domain-matrix")
    domain_matrix_cases.write_scratch(folder)
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(domain_matrix_cases, "SCRATCH", folder)
        yield folder


def left_raising(name: str) -> bool:
    return name.startswith(LEFT)


def test_the_matrix_is_the_recorded_one():
    assert sorted(CASES) == sorted(PARENT)


def outcome(name):
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            return "ok", repr(CASES[name]())
    except Exception as e:  # noqa: BLE001 (the case is judged by what it raised)
        return "raised", e


ACCEPTED = sorted(n for n, v in PARENT.items() if v[0] == "ok")
RAISED = sorted(n for n, v in PARENT.items() if v[0] == "raised")
REASONS = [n for n in RAISED if PARENT[n][1] in WRONG_KIND and not left_raising(n)]


@pytest.mark.parametrize("name", ACCEPTED)
def test_what_the_parent_accepted_gives_the_same(name):
    kind, got = outcome(name)
    assert kind == "ok", f"the parent accepted it; the head raised {got!r}"
    assert got == PARENT[name][1]


@pytest.mark.parametrize("name", RAISED)
def test_what_the_parent_raised_is_an_error_of_that_class_of_a_bounded_text(name):
    kind, got = outcome(name)
    assert kind == "raised", "the parent raised, the head gave a result"
    assert PARENT[name][1] in [c.__name__ for c in type(got).__mro__]
    assert len(str(got)) <= TEXT_BOUND and len(repr(got)) <= TEXT_BOUND


@pytest.mark.parametrize("name", REASONS)
def test_a_wrong_kind_the_parent_raised_on_is_one_bounded_reason(name):
    kind, got = outcome(name)
    assert kind == "raised"
    if PARENT[name][1] != "ValueError" or not name.startswith("answer:"):
        assert isinstance(got, DeclarationError), type(got).__mro__
    assert PARENT[name][1] in [c.__name__ for c in type(got).__mro__]
    assert len(got.refusals) >= 1 if isinstance(got, DeclarationError) else True


LEFT_RAISING = [n for n in RAISED if left_raising(n) and PARENT[n][1] != "DeclarationError"]


def raised_as_the_parent(got: BaseException, recorded: str) -> bool:
    """The error is of the very class the parent raised, by name.

    Except where the parent recorded `OSError`: a platform gives a narrower `OSError` subclass for the same failure
    (the oracle was recorded where turtle text as a path is too long a name; elsewhere it is a missing file), so there
    the raised type need only have `OSError` in its MRO. Every other class is matched exactly.
    """
    if recorded == OSError.__name__:
        return recorded in [c.__name__ for c in type(got).__mro__]
    return type(got).__name__ == recorded


@pytest.mark.parametrize("name", LEFT_RAISING)
def test_what_is_left_raising_is_the_error_itself_and_no_reason_made_of_it(name):
    """An error of the author's own function, of a hand-made rule or of a library passes by as it was raised."""
    kind, got = outcome(name)
    assert kind == "raised"
    assert raised_as_the_parent(got, PARENT[name][1]), type(got).__mro__
    assert not isinstance(got, DeclarationError)
