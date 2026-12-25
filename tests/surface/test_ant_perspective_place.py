"""R19 and DC-8: a shared item whose scope lists perspectives and no case has a place ANT's reader reads.

ANT's reader gives a record its scope from the place of the files that state it: a perspective's folder of a
case gives the case and the perspective, a case's folder the case, the shared folder none. A list of
perspectives with no case (a shared item between perspectives, DC-8) had no place, so the codec refused it. It
now has one: a folder for each perspective, beside the cases' folders, which the same reader reads back as the
list of perspectives and no case. What the reader still does not read back as written stays refused, naming the
file.

The fixture is ANT's own: the shared actants of the worked cases (each states several perspectives), with their
case taken off. The reader is the entry's own (`ANT_FORM["read"]`), as in `test_faithful_forms.py`.
"""

from __future__ import annotations

import copy

import pytest
from ant_entry import cases as ant_cases
from forms_kit import ANT_FORM
from rdflib import Graph

CASE = "https://w3id.org/ant/cases/koi/"


def turtle():
    from byoo_surface import forms

    return forms.resolve(ANT_FORM)


def written(records):
    """The files the codec writes, or the refusal (as a ValueError) it gives."""
    try:
        return turtle().write(records)
    except ValueError as refused:
        return refused


def read_back(files):
    return turtle().read(files)


def oracle(records):
    """What ANT's reader gives back of each record from the files' places alone (no exact copy)."""
    out = {}
    for name, record in records.items():
        paths = sorted(set(ant_cases.places(name, record)))
        graph = Graph().parse(data=f"<{name}> a <https://w3id.org/ant#Actant> .", format="turtle")
        out[name] = ANT_FORM["read"]({p: graph for p in paths})[name].get("scope", {})
    return out


def actant(name, scope, **fields):
    return {
        CASE + "actant/" + name: {
            "type": "Actant",
            "fields": {"label": [name], **fields},
            "scope": scope,
        }
    }


def shared_actants():
    """ANT's own shared actants (those stating several perspectives), with the case taken off."""
    records = ant_cases.read_case("koi")
    out = {}
    for name, record in records.items():
        perspectives = record["scope"].get("perspective")
        if isinstance(perspectives, list) and len(perspectives) > 1:
            out[name] = {**copy.deepcopy(record), "scope": {"perspective": list(perspectives)}}
    return out


def test_ants_worked_cases_hold_shared_actants_to_test_with():
    assert len(shared_actants()) >= 2


def test_a_file_in_a_perspectives_folder_beside_the_cases_gives_that_perspective_and_no_case():
    path = ant_cases.INSTANCES / "perspectives" / "ethnographic" / "actant.ttl"
    assert ant_cases.scope_of(path) == {"perspective": "ethnographic"}


def test_the_cases_own_places_are_unchanged():
    root = ant_cases.INSTANCES
    assert ant_cases.scope_of(root / "cases" / "koi" / "perspectives" / "p" / "a.ttl") == {
        "case": "koi",
        "perspective": "p",
    }
    assert ant_cases.scope_of(root / "cases" / "koi" / "networks.ttl") == {"case": "koi"}
    assert ant_cases.scope_of(root / "shared" / "practices.ttl") == {}


@pytest.mark.parametrize(
    ("scope", "paths"),
    [
        ({"perspective": ["a"]}, ["perspectives/a/actant.ttl"]),
        (
            {"perspective": ["a", "b"]},
            ["perspectives/a/actant.ttl", "perspectives/b/actant.ttl"],
        ),
        (
            {"case": "koi", "perspective": ["a", "b"]},
            ["cases/koi/perspectives/a/actant.ttl", "cases/koi/perspectives/b/actant.ttl"],
        ),
    ],
)
def test_a_record_is_placed_in_the_folder_of_each_perspective_it_states(scope, paths):
    record = next(iter(actant("x", scope).values()))
    assert sorted(ant_cases.places(CASE + "actant/x", record)) == paths


PERSPECTIVES = [
    ["_default"],
    ["a"],
    ["architectural", "ethnographic"],
    ["a", "b", "c"],
    ["x-1", "y_2"],
]


@pytest.mark.parametrize("perspectives", PERSPECTIVES, ids=[repr(p) for p in PERSPECTIVES])
def test_a_list_of_perspectives_with_no_case_is_written_and_read_back_as_written(perspectives):
    records = actant("s", {"perspective": perspectives})
    assert oracle(records) == {CASE + "actant/s": {"perspective": perspectives}}
    files = written(records)
    assert isinstance(files, dict), files
    assert sorted(files) == sorted(f"perspectives/{p}/actant.ttl" for p in perspectives)
    assert read_back(files) == records


def test_ants_own_shared_actants_without_their_case_are_read_back_as_written():
    records = shared_actants()
    assert oracle(records) == {name: record["scope"] for name, record in records.items()}
    files = written(records)
    assert isinstance(files, dict), files
    assert read_back(files) == records


def test_a_shared_actant_beside_a_worked_case_is_read_back_as_written():
    records = {**ant_cases.read_case("koi"), **{n + "-b": r for n, r in shared_actants().items()}}
    files = written(records)
    assert isinstance(files, dict), files
    assert read_back(files) == records


def test_a_record_of_a_case_and_one_of_no_case_in_one_perspective_keep_their_scopes():
    records = {
        **actant("in-case", {"case": "koi", "perspective": ["a"]}),
        **actant("no-case", {"perspective": ["a"]}),
    }
    files = written(records)
    assert isinstance(files, dict), files
    assert read_back(files) == records


REFUSED = [
    {"perspective": "a"},
    {"perspective": ["b", "a"]},
    {"perspective": ["a", "a"]},
    {"perspective": []},
    {"perspective": ["a/b"]},
    {"perspective": ["a"], "extra": 1},
    {"case": ["koi", "other"], "perspective": ["a"]},
]


@pytest.mark.parametrize("scope", REFUSED, ids=[repr(s) for s in REFUSED])
def test_what_the_reader_does_not_read_back_stays_refused_naming_the_file(scope):
    got = written(actant("s", scope))
    assert isinstance(got, ValueError), "a scope the entry does not read back was written"
    text = str(got)
    assert "scope" in text and "\n" not in text and len(text) <= 4000 and text.isprintable(), text
    assert "actant/s" in text


def test_a_perspective_the_type_does_not_use_is_refused_naming_the_file():
    record = {"type": "Practice", "fields": {"label": ["p"]}, "scope": {"perspective": ["a"]}}
    got = written({CASE + "practice/p": record})
    assert isinstance(got, ValueError), "a scope the entry does not read back was written"
    assert "scope" in str(got) and "practice/p" in str(got)


def test_a_text_perspective_with_no_case_is_refused_naming_the_list_to_write_instead():
    got = written(actant("s", {"perspective": "a"}))
    assert isinstance(got, ValueError), got
    assert 'write `{"perspective": ["a"]}` instead' in str(got), str(got)
    instead = actant("s", {"perspective": ["a"]})
    files = written(instead)
    assert isinstance(files, dict), files
    assert read_back(files) == instead
