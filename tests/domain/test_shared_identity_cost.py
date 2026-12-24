"""A group of records sharing an identity is one text for the group: it is bounded once, before it is attached to
each finding, so each finding costs the bound and not the length of the group's text. 8000 records with ids of
900 characters (a group text of about 900 KB before it is bounded: the text shows at most 1000 ids) are checked in under two seconds, inside a
subprocess that is killed on a time limit; the message of each finding is the group text as the formatter bounds
it, and the message of an ordinary group is as it was."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

from byoo.domain import Domain, FieldDecl, Record, RecordTypeDecl, load_registry, run
from byoo.shown import TEXT_BOUND, bounded_text, joined

SUPPORT = str(Path(__file__).resolve().parent.parent / "support")

SETUP = """
import sys, time
from own_peak import own_peak_bytes
from byoo.domain import Domain, FieldDecl, RecordTypeDecl, Record, load_registry, run

book = RecordTypeDecl("book", "book", None, None, (FieldDecl("title", None, None, None),), ())
domain = Domain({"book": book}, {})
rule = {"kind": "identity-unique", "tier": "t", "sense": "hard", "types": ["book"], "fields": ["title"]}
reg = load_registry({"rules": {"R": rule}}, domain, ("t",))
"""
RUN = (
    SETUP
    + """
records = [Record(str(i).zfill(8) + "x" * 892, "book", {"title": "same"}) for i in range(8000)]
start = time.perf_counter()
got = run(reg, domain, records)
took = time.perf_counter() - start
rss = own_peak_bytes()
print(len(got), max(len(f.message) for f in got), len({f.message for f in got}), round(took, 2), rss)
"""
)


def test_8000_records_sharing_an_identity_with_900_character_ids_are_checked_in_under_two_seconds():
    try:
        out = subprocess.run(
            [sys.executable, "-c", RUN],
            capture_output=True,
            text=True,
            timeout=10,
            check=True,
            env={**os.environ, "PYTHONPATH": SUPPORT},
        )
    except subprocess.TimeoutExpired:
        raise AssertionError("the check did not finish within 10 seconds") from None
    count, longest, distinct, took, rss = out.stdout.split()
    assert int(count) == 8000
    assert int(longest) <= TEXT_BOUND
    assert int(distinct) == 1  # one text for the group
    assert float(took) < 2, took
    assert int(rss) < 10**9, rss


def group(ids):
    book = RecordTypeDecl("book", "book", None, None, (FieldDecl("title", None, None, None),), ())
    domain = Domain({"book": book}, {})
    rule = {
        "kind": "identity-unique",
        "tier": "t",
        "sense": "hard",
        "types": ["book"],
        "fields": ["title"],
    }
    reg = load_registry({"rules": {"R": rule}}, domain, ("t",))
    return run(reg, domain, [Record(i, "book", {"title": "same"}) for i in ids])


def test_the_message_of_each_finding_of_a_group_is_the_group_text_as_the_formatter_bounds_it():
    for ids in (
        ["b1", "b2", "b3"],
        [f"{i:03}" + "y" * 900 for i in range(50)],  # 45 KB: over the bound
        [f"{i:03}" + "y" * 900 for i in range(2000)],  # about 1.8 MB: over the bound by far
    ):
        want = bounded_text(f"identity (title) is shared by {joined(ids)}")
        got = group(ids)
        assert len(got) == len(ids)
        assert {f.message for f in got} == {want}
        assert all(len(f.message) <= TEXT_BOUND for f in got)


def test_the_message_of_an_ordinary_group_is_as_it_was():
    assert {f.message for f in group(["b1", "b2", "b3"])} == {
        "identity (title) is shared by b1, b2, b3"
    }
