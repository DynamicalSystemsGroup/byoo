"""WP6b-1 unit A13, the review round (F3b, the ACE's pin): what the step admits, the codecs write.

A request whose values hold parts in several places is refused by the step's boundary (`SHARING_TOO_WIDE`)
before any codec could be asked to write it: the 30-by-50 mapping (30 levels, 50 places of one mapping at each)
never reaches one. A record just under the bound (a table of 200,000 rows that each hold the same tuple: 999,995
values beyond those it holds once) that the step does admit is written by BOTH real codecs of the surface (the
Turtle codec of the ANT entry, the front-matter codec of the SCAT entry) in the time a request can wait, each in
a child process with a limit; a codec that is slow there is a defect.
"""

from __future__ import annotations

import pytest
from support import budgets
from test_shared_parts import run_child

from byoo.step.canonical import SHARING_EXTRA, SHARING_TOO_WIDE

CHILD = r"""
import json, os, sys, time
from own_peak import own_peak_bytes
from byoo_surface import forms

spec = json.loads(sys.argv[1])
ran = []
def spied(cls):
    real = cls._write

    def spy(self, *a, **k):
        ran.append(cls.__name__)
        return real(self, *a, **k)

    cls._write = spy


for cls in (forms.MarkdownFrontMatter, forms.RdfTurtle):
    spied(cls)

tags = ["a", "b", "c", "d", "e"]  # a list: the codecs hold no tuple
table = [{"id": i, "tags": tags} for i in range(spec["rows"])]
NAME = "https://w3id.org/ant/cases/hotel-keys/actant/a"

if spec["codec"] == "step":
    from step_kit import book, fingerprint, make, req

    def dag(levels, width):
        cur = []
        for _ in range(levels):
            cur = [cur] * width
        return cur

    step, port = make()
    before = fingerprint(step, port)
    got = step.land(req("put", books={"b3": book("Three", shape=dag(30, 50))}))
    print(json.dumps({"refused": type(got).__name__ == "Refusal", "found": got.found,
                      "codecs_ran": ran, "kept": fingerprint(step, port) == before}))
    raise SystemExit(0)

began = time.perf_counter()
if spec["codec"] == "turtle":
    from ant_entry.cases import FORM
    codec = forms.resolve(FORM)
    record = {NAME: {"type": "Actant", "fields": {"label": ["a"], "unknownkey": [table]},
                     "scope": {"case": "hotel-keys"}}}
else:
    from scat_tools.pairing import FORM
    codec = forms.resolve(FORM)
    record = {"x.md": {"type": "concern", "notes": table}}
files = codec.write(record, limits=forms.Limits(expanded_values=spec.get("values", 100_000)))
out = {"written": len(files), "bytes": sum(len(b) for b in files.values()),
       "seconds": time.perf_counter() - began,
       "rss_mb": own_peak_bytes() // (1024 * 1024),
       "codecs_ran": ran}
print(json.dumps(out))
"""

ROWS = {"turtle": SHARING_EXTRA // 5, "markdown": 9_000}
"""Rows of the table each codec is given. The Turtle codec is given the largest table the step admits (200,000
rows, 5 values beyond those held once for each row after the first: 999,995). The front-matter codec holds a
read limit of its own, the store's `expanded_values` (100,000 values once its YAML aliases are expanded, the
default), which it enforces after it has read the page back: it is given the largest table under that."""


def test_the_thirty_by_fifty_record_is_refused_before_any_codec_runs():
    got = run_child(CHILD, {"codec": "step", "rows": 0})
    assert got["refused"] is True and got["found"] == SHARING_TOO_WIDE
    assert got["codecs_ran"] == [] and got["kept"] is True


WRITE = 10
"""The base in seconds of the time a codec may take to write the record (`budgets.seconds`); the child is killed at
twice it (a base too), so that the kill sits above the bound at every factor."""


@pytest.mark.parametrize("codec", ["turtle", "markdown"])
def test_a_record_just_under_the_bound_is_written_by_the_codec_in_time(codec):
    got = run_child(CHILD, {"codec": codec, "rows": ROWS[codec]}, seconds=2 * WRITE)
    assert got["written"] == 1 and got["bytes"] > 100_000
    assert got["seconds"] < budgets.seconds(WRITE)
    assert got["rss_mb"] < budgets.held_under(900 * 2**20) // 2**20
