"""The cost of refusing a record that cannot fit a page is asserted by the values visited, not by the clock.

The front-matter codec counts a floor under the size of a page before it writes it, and stops once the floor
passes `file_bytes`. A test of that by the seconds a refusal takes fails on a loaded machine (a refusal that
took 1.005 s against a bound of 1.0 s); a codec that walked the whole record first would cost about 2 s at 10
million values. So the cases that grow are asserted by a count a child reports: how many items the floor pulls
from the lists and mappings it walks, which holds whatever the load. The seconds a child takes stay as a backstop
at the larger of three times the bound it had and four times the slowest time measured (20 runs, half under two
CPU burners), and the peak memory stays as the other guard.

How many items the floor pulls. The floor adds, for each item it meets, at least the bytes the page spends on it,
and stops at the first total past the limit, so it pulls about `limit / bytes` units and no more than one unit
past that (a unit is what a repeating part of the record costs: its items and their separators):

- a text `"ab"` or a null in a list: 4 bytes and a `, ` between items = 6 bytes, 1 pull;
- a mapping `{"k": 1}` in a list: 2 + `"k"` 3 + `: ` 2 + `1` 1 = 8 bytes and the `, ` = 10 bytes, 2 pulls (the
  list's item, the mapping's pair);
- an empty list `[]` in a list: 2 bytes and the `, ` = 4 bytes, 1 pull (it has no item of its own to pull: only
  the container's own stop can end the walk);
- a row `{"part": ["ab", "cd", "ef"]}`: 2 + `"part"` 6 + `: ` 2 + the list (2 + 3 * 4 + 2 * 2 = 18) = 28 bytes and
  the `, ` = 30 bytes, 5 pulls (the row, its pair, the list's 3 items).

The page's own first two pairs (the type and the field) add 2 pulls. So at most `pulls * (limit // bytes + 1) + 2`;
measured at the default limit of 16 MiB: 2796201 for texts and nulls, 3355441 for mappings, 2796200 for the shared
rows, 4194305 for the empty lists, the same for 5 and for 10 million.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import textwrap

import pytest
from test_codec_front_floor import BOUNDS, DEFAULT, refused_for

# seconds the slowest of 20 runs of each case took (10 with the machine as it was, 10 under two CPU burners)
MEASURED = {"items5M": 1.34, "none5M": 0.62, "none10M": 0.88, "shared1M": 1.40, "pairs5M": 4.60}
# the bounds the cases had before the backstops were set from these figures
HAD = {"items5M": 1.0, "none5M": 1.0, "none10M": 1.0, "shared1M": 2.0, "pairs5M": 5.0}


@pytest.mark.parametrize("case", sorted(MEASURED))
def test_the_backstop_of_each_case_is_three_times_its_old_bound_and_four_times_the_slowest_run(
    case,
):
    assert BOUNDS[case] >= max(3 * HAD[case], 4 * MEASURED[case]), (case, BOUNDS[case])


# bytes of a unit of the record, and the items pulled for it (see the note above)
UNIT = {"items": (6, 1), "none": (6, 1), "pairs": (10, 2), "shared": (30, 5), "empty": (4, 1)}


def at_most(kind: str, limit: int = DEFAULT) -> int:
    bytes_, pulls = UNIT[kind]
    return pulls * (limit // bytes_ + 1) + 2


# tests/ is not a package: the children reach the shared peak reading by this path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir, "support"))

CHILD = textwrap.dedent(
    """
    import json, os, sys, threading, time
    from budgets import CHILD_CEILING
    from own_peak import own_peak_bytes as peak

    def watch():
        while True:
            time.sleep(0.02)
            if peak() > CHILD_CEILING:
                sys.stdout.write(json.dumps({"outcome": "grew past 1 GB"}) + "\\n")
                sys.stdout.flush()
                os._exit(3)

    threading.Thread(target=watch, daemon=True).start()
    from byoo_surface import forms
    from forms_kit import SCAT_FORM

    pages = forms.resolve(SCAT_FORM)
    spec = json.loads(sys.argv[1])
    kind, size = spec["kind"], spec["size"]
    state = {"on": False, "pulled": 0}

    def counting(items):
        for item in items:
            if state["on"]:
                state["pulled"] += 1
            yield item

    forms.iter = counting  # what the codec's functions call `iter` finds first: the count
    floor = forms.MarkdownFrontMatter._floor

    def counted_floor(self, rec, limit):
        state["on"] = True
        try:
            if spec["standin"]:
                floor(self, rec, 10**18)  # a floor that walks the whole record before it stops
            return floor(self, rec, limit)
        finally:
            state["on"] = False

    forms.MarkdownFrontMatter._floor = counted_floor
    forms._expanded = lambda rec, limit: 0  # the count of expanded values is not the floor's walk
    if kind == "items":
        rec = {"type": "c", "v": ["ab"] * size}
    elif kind == "none":
        rec = {"type": "c", "v": [None] * size}
    elif kind == "pairs":
        rec = {"type": "c", "v": [{"k": 1}] * size}
    elif kind == "empty":
        rec = {"type": "c", "v": [[]] * size}
    else:
        rec = {"type": "c", "rows": [{"part": ["ab", "cd", "ef"]}] * size}
    limits = forms.Limits(file_bytes=spec["limit"])
    try:
        pages.write({"a.md": rec}, limits=limits)
        outcome, text = "written", ""
    except ValueError as refused:
        outcome, text = "refused", str(refused)
    sys.stdout.write(json.dumps({"outcome": outcome, "text": text, "pulled": state["pulled"],
                                 "peak": peak()}) + "\\n")
    """
)


def _child(kind: str, size: int, standin: bool = False, limit: int = DEFAULT) -> dict:
    env = {**os.environ, "PYTHONPATH": os.pathsep.join(sys.path)}
    spec = json.dumps({"kind": kind, "size": size, "limit": limit, "standin": standin})
    try:
        done = subprocess.run(
            [sys.executable, "-c", CHILD, spec],
            check=False,
            env=env,
            capture_output=True,
            text=True,
            timeout=60.0,
        )
    except subprocess.TimeoutExpired:
        pytest.fail(f"{kind} {size}: not finished in 60 s (the child was stopped)")
    assert done.returncode in (0, 3), done.stderr[-600:]
    return json.loads(done.stdout.strip().splitlines()[-1])


@pytest.mark.parametrize("size", [5_000_000, 10_000_000])
@pytest.mark.parametrize("kind", sorted(UNIT))
def test_the_floor_pulls_no_more_than_the_limit_and_one_unit_whatever_the_record_holds(kind, size):
    got = _child(kind, size)
    assert got["outcome"] == "refused", got["outcome"]
    assert got["text"] == refused_for(DEFAULT)
    assert 0 < got["pulled"] <= at_most(kind), got["pulled"]
    assert got["peak"] < 300 * 1024 * 1024, got["peak"]


@pytest.mark.parametrize(
    "kind,size",
    [
        ("items", 4_000_000),
        ("none", 4_000_000),
        ("pairs", 2_500_000),
        ("shared", 700_000),
        ("empty", 5_000_000),
    ],
)
def test_a_floor_that_walks_the_whole_record_first_pulls_more_than_that_and_the_count_catches_it(
    kind, size
):
    got = _child(kind, size, standin=True)
    assert got["outcome"] == "refused", got[
        "outcome"
    ]  # the stand-in still refuses: only its cost differs
    assert got["pulled"] > at_most(kind), got["pulled"]
    assert _child(kind, size)["pulled"] <= at_most(kind)  # and the codec's own floor stays under it


def test_the_count_of_a_record_that_fits_is_the_record_and_is_under_no_limit_of_one_unit():
    got = _child("items", 1000)
    assert got["outcome"] == "written" and got["pulled"] == 1002, got
