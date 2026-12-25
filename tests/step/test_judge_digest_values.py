"""The region judge keeps the state it judged by a digest, and writes it without running a method of any value in it.

`RegionJudge` judges the state before whole once and keeps the result under a digest of the stage and the records
(`_digest`, asked at every judged trial). The digest was written as JSON with the value's own `repr` for a value JSON
cannot hold: a record that held an object whose `repr` raises made every judged trial raise, one whose `repr` is a
million characters was written out whole, and a key JSON cannot write, keys of kinds that cannot be ordered together
or a whole number of over 4300 digits raised as well. The pairing's reader of a graph reads the fields it knows, and
the state is plain data by this port's convention yet takes whatever the author puts in it, so the judge, the step
over it (a trial and a landing) and a landing that writes such a value are driven here with those values. The digest
of ordinary records is the same text as ever (pinned: the expected values are those of the version, made by the code
before the change).
"""

from __future__ import annotations

import hashlib
import json

import pytest
from shelf_rdf import ONTOLOGY, OPERATIONS, REGISTRY, SEED, SHAPES, graph_of, name_of
from support import sizes
from test_step_version_values import EXPECTED_FIXED, EXPECTED_SEEDED, FIXED, seeded_states

from byoo.process import Refusal
from byoo.step import (
    InMemoryTrialPort,
    Judgement,
    Landing,
    RegionJudge,
    Request,
    Step,
    Trial,
    TrialCopy,
)
from byoo.step.judge import _digest

CALLS: list[str] = []


class Raising:
    def __repr__(self):
        CALLS.append("repr")
        raise RuntimeError("the repr of a value ran")


class Million:
    def __repr__(self):
        CALLS.append("repr")
        return "x" * sizes.FAR_OVER_TEXT


def cycle():
    out: list = [1]
    out.append(out)
    return out


VALUES = {
    "a repr that raises": Raising,
    "a repr of a million characters": Million,
    "a tuple key": lambda: {("a", "b"): 1},
    "keys of a text and a number": lambda: {1: "one", "a": "two"},
    "a whole number of 5000 digits": lambda: sizes.PAST_INT_DIGITS,
    "a list that holds itself": cycle,
}
EDIT = Request(
    "edit",
    "Kim",
    "keeper",
    {},
    {"set": {"e": {"type": "book", "on": "s2", "title": "E", "status": "open"}}},
)


@pytest.fixture(autouse=True)
def clean():
    del CALLS[:]
    yield
    del CALLS[:]


def caught(fn, *args):
    try:
        return fn(*args)
    except Exception as err:  # noqa: BLE001 (the test says what was raised)
        return err


def reads_no_note(copy):
    """The pairing's reader of a graph: it knows the fields of a book and a shelf, not a note."""
    plain = {n: {k: v for k, v in r.items() if k != "note"} for n, r in copy.records.items()}
    return graph_of(TrialCopy(copy.stage, plain))


def judge():
    return RegionJudge(REGISTRY, SHAPES, reads_no_note, name_of=name_of)


def held(value, place="a"):
    records = json.loads(json.dumps(SEED))
    records[place]["note"] = value
    return records


@pytest.mark.parametrize("value", VALUES.values(), ids=VALUES)
def test_the_judge_judges_a_state_before_that_holds_such_a_value(value):
    before = TrialCopy("", held(value()))
    after = TrialCopy("", json.loads(json.dumps(SEED)))
    got = caught(judge(), before, after)
    assert isinstance(got, Judgement), repr(got)[:200]
    assert CALLS == []


@pytest.mark.parametrize("value", VALUES.values(), ids=VALUES)
def test_the_judge_keeps_the_state_before_it_judged_whole_once(value):
    j = judge()
    before = TrialCopy("", held(value()))
    after = TrialCopy("", json.loads(json.dumps(SEED)))
    assert isinstance(caught(j, before, after), Judgement)
    assert isinstance(caught(j, before, after), Judgement)
    assert j.whole_runs == 1
    assert CALLS == []


def of_the_author(name):
    """The values that are of the author's own kind: the port that holds the state refuses them (the judge, given one
    directly, still writes its digest: the tests above)."""
    return "repr" in name


@pytest.mark.parametrize("name", VALUES)
@pytest.mark.parametrize("entry", ("trial", "land"))
@pytest.mark.parametrize("place", ("a", "d", "s1"))
def test_the_step_judged_over_the_region_answers_over_a_state_that_holds_such_a_value(
    place, entry, name
):
    port = InMemoryTrialPort(stage="", records=held(VALUES[name](), place))
    step = Step(ONTOLOGY, port, operations=OPERATIONS, judge=judge())
    got = caught(getattr(step, entry), EDIT)
    if of_the_author(name):
        assert isinstance(got, Refusal), repr(got)[:200]
    else:
        assert isinstance(got, Trial if entry == "trial" else Landing), repr(got)[:200]
    assert CALLS == []


@pytest.mark.parametrize("name", VALUES)
def test_a_landing_that_writes_such_a_value_is_followed_by_a_trial_and_a_landing(name):
    def write(copy, params):
        copy.records["a"]["note"] = VALUES[name]()

    port = InMemoryTrialPort(stage="", records=json.loads(json.dumps(SEED)))
    step = Step(ONTOLOGY, port, operations={"edit": write}, judge=judge())
    first = caught(step.land, EDIT)
    assert isinstance(first, Refusal if of_the_author(name) else Landing), repr(first)[:200]
    del CALLS[:]
    step.operations["edit"] = OPERATIONS["edit"]
    assert isinstance(caught(step.trial, EDIT), Trial)
    assert isinstance(caught(step.land, EDIT), Landing)
    assert CALLS == []


# ---- the digest of ordinary records is the text it always was


@pytest.mark.parametrize("name", FIXED)
def test_the_digest_of_ordinary_records_is_the_text_it_always_was(name):
    stage, records = FIXED[name]
    assert _digest(TrialCopy(stage, records)) == EXPECTED_FIXED[name]


def test_the_digest_of_sixty_seeded_ordinary_states_is_as_it_was():
    h = hashlib.sha256()
    for stage, records in seeded_states():
        h.update(_digest(TrialCopy(stage, records)).encode())
    assert h.hexdigest() == EXPECTED_SEEDED


def test_the_digest_of_a_state_is_the_version_the_port_writes_of_it():
    for stage, records in seeded_states(seed=5, n=20):
        assert _digest(TrialCopy(stage, records)) == InMemoryTrialPort(stage, records).version()
