"""The answer to "read why each change was made" (`trajectory`) pairs each process record with its landing.

The answer holds `entries` (the trajectory, in order) and `process_records` (X_P, in landing order). Each
record names the entry that carries it in `entry`, an index into `entries`, so that a reader can tell two
landings apart that share an action, an actor and a time. The expected indices here come from the entries
themselves: the landing whose words a record holds, found among the entries by the order the landings were made.
"""

from __future__ import annotations

import re

from byoo_surface.layer import catalogue
from byoo_surface.layer import operations as ops
from byoo_surface.layer.refusals import data
from entries_kit import waiver_params
from surface_kit import ANA, started

WORDS = ("the first reason", "the second reason")


def _two_excuses_in_one_second():
    """Two landings of `excuse` by Ana at the kit's frozen time, each with its own words: the answer as a
    reader receives it (plain data)."""
    s, instance = started("crates")
    session = s.session(ANA, instance)
    soft = next(r.finding for r in ops.findings(session).findings if r.finding.sense == "soft")
    for words in WORDS:
        got = ops.act(
            session, "excuse", "land", None, {"words": words}, waiver_params(soft.id, soft.record)
        )
        assert isinstance(got, ops.Landed), got
    return data(ops.trajectory(session))


def test_each_record_of_two_like_landings_in_one_second_names_its_own_landing():
    answer = _two_excuses_in_one_second()
    entries, records = answer["entries"], answer["process_records"]
    excuses = [i for i, e in enumerate(entries) if e["action"] == "excuse"]
    assert len(excuses) == 2
    first, second = (entries[i] for i in excuses)
    # the same action, actor and second: nothing but the index tells them apart
    assert (first["action"], first["actor"], first["at"]) == (
        second["action"],
        second["actor"],
        second["at"],
    )
    for words, landing in zip(WORDS, excuses, strict=True):
        (mine,) = [r for r in records if r["content"] == words]
        assert mine.get("entry") == landing, (words, mine)
        assert mine["name"] in entries[landing]["attachments"]


def test_every_record_names_an_entry_in_range_and_each_entry_has_as_many_as_it_attaches():
    answer = _two_excuses_in_one_second()
    entries, records = answer["entries"], answer["process_records"]
    assert records
    assert all("entry" in r for r in records), records
    assert all(type(r["entry"]) is int and 0 <= r["entry"] < len(entries) for r in records)
    for i, e in enumerate(entries):
        carried = [r for r in records if r["entry"] == i]
        assert len(carried) == len(e["attachments"]), (i, e, carried)
        assert sorted(r["name"] for r in carried) == sorted(e["attachments"])


def test_the_operation_s_description_names_the_records_and_the_entry_each_names():
    (spec,) = [s for s in catalogue.GENERIC_SPECS if s.source == ("generic", "trajectory")]
    told = f"{spec.description} {spec.returns}"
    assert "process_records" in told and re.search(r"\bentry\b", told), told
