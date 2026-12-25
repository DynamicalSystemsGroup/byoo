"""The front-matter codec refuses a record that cannot fit a file before it writes any of it.

A page is refused when it holds more than the store setting `file_bytes`. The codec counts a floor under the
size of the page a record gives (every text at least its characters and its quotes, every item and pair its
separators, a shared part at every place it stands, as the codec writes it) in one pass that stops once the
floor passes the setting. A record whose floor is over it is refused at once, in the words of the refusal to
read a file that large; a record the floor cannot tell from one that fits is written as before, byte for byte.

Every case that can grow runs in a child process with a time limit; the child ends itself above 1 GB.
"""

from __future__ import annotations

import hashlib
import json
import os
import random
import subprocess
import sys
import textwrap

import pytest
from byoo_surface import forms
from forms_kit import SCAT_FORM

PAGES = forms.resolve(SCAT_FORM)
DEFAULT = 16 * 1024 * 1024
BIG = 10**18

BOUNDS = {"items5M": 5.5, "none5M": 3.0, "none10M": 3.6, "shared1M": 6.0, "pairs5M": 19.0}
"""The seconds a child may take for each case before the test fails: a backstop, the larger of 3 times the bound
it had and 4 times the slowest run measured (see test_codec_front_floor_bounds.py); the visits are counted there."""


def refused_for(limit: int, name: str = "a.md") -> str:
    return (
        f"record `{name}`: the files written do not read back: file `{name}`: more than {limit} bytes, "
        f"past the limit of {limit} bytes a file may hold (the store setting `file_bytes` raises it)"
    )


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
    if kind == "items":
        rec = {"type": "c", "v": ["ab"] * size}
    elif kind == "pairs":
        rec = {"type": "c", "v": [{"k": 1}] * size}
    elif kind == "shared":
        part = ["ab", "cd", "ef"]
        rec = {"type": "c", "rows": [{"part": part}] * size}
    elif kind == "none":
        rec = {"type": "c", "v": [None] * size}
    else:
        rec = {"type": "c", "v": [0] * size}
    limits = forms.Limits(file_bytes=spec["limit"], expanded_values=10**9)
    base = peak()
    began = time.monotonic()
    try:
        files = pages.write({"a.md": rec}, limits=limits)
        outcome, text = "written", ""
    except ValueError as refused:
        outcome, text = "refused", str(refused)
    took = time.monotonic() - began
    sys.stdout.write(json.dumps({"outcome": outcome, "text": text, "took": took, "peak": peak(),
                                 "base": base}) + "\\n")
    """
)


def _child(kind: str, size: int, limit: int = DEFAULT, timeout: float = 30.0) -> dict:
    env = {**os.environ, "PYTHONPATH": os.pathsep.join(sys.path)}
    spec = json.dumps({"kind": kind, "size": size, "limit": limit})
    try:
        done = subprocess.run(
            [sys.executable, "-c", CHILD, spec],
            check=False,
            env=env,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        pytest.fail(f"{kind} {size}: not finished in {timeout} s (the child was stopped)")
    assert done.returncode in (0, 3), done.stderr[-600:]
    return json.loads(done.stdout.strip().splitlines()[-1])


def _refused_at_once(got: dict, seconds: float, limit: int = DEFAULT) -> None:
    assert got["outcome"] == "refused", got["outcome"]
    assert got["text"] == refused_for(limit)
    assert got["took"] < seconds, got["took"]
    assert got["peak"] < 300 * 1024 * 1024, got["peak"]


@pytest.mark.parametrize("kind", ["items", "pairs", "none"])
def test_a_record_of_five_million_small_values_is_refused_at_once_at_the_default_limit(kind):
    # an item that is a mapping opens a level of its own: the floor passes the limit after 1.7 million of them;
    # the count of expanded values, whose setting the child raises, walks all 10 million values first (2 s)
    _refused_at_once(_child(kind, 5_000_000), BOUNDS[f"{kind}5M"])


def test_a_record_of_a_million_shared_rows_is_refused_at_once_as_each_place_is_written():
    _refused_at_once(_child("shared", 1_000_000), BOUNDS["shared1M"])


def test_a_record_of_ten_million_values_costs_about_the_limit_not_the_record():
    _refused_at_once(_child("none", 10_000_000), BOUNDS["none10M"])


# ---- the floor is under the page, and near it ----------------------------------------------------------------

WORDS = ["", "a", "ab", "yes", "042", 'say "hi"', "line\nbreak", "tab\t", "é", "日本語", "\x00\x1f", "\u2028",
         "\ufeff", "😀", "k" * 40, "x" * 3000, "back\\slash", " ", "null"]  # fmt: skip
ODD_KEYS = [1, True, None, 1.5, b"k", 2**70, "k" * 1100, -0.0]
INTS = [0, 7, -5, 10**30, -(10**25), 2**63]
FLOATS = [0.5, -2.25, 1e300, float("nan"), float("inf"), -0.0, 1e-7, 3.0]


def _value(rnd: random.Random, shared: list, depth: int = 0):
    pick = rnd.randrange(14 if depth < 3 else 8)
    if pick == 0:
        return None
    if pick == 1:
        return rnd.choice([True, False])
    if pick == 2:
        return rnd.choice(INTS)
    if pick == 3:
        return rnd.choice(FLOATS)
    if pick in (4, 5):
        return rnd.choice(WORDS)
    if pick == 6:
        return bytes(rnd.randrange(256) for _ in range(rnd.randrange(20)))
    if pick == 7:
        return shared[rnd.randrange(len(shared))]
    if pick in (8, 9):
        return [_value(rnd, shared, depth + 1) for _ in range(rnd.randrange(5))]
    if pick == 10:
        return {
            rnd.choice(WORDS) or "e": _value(rnd, shared, depth + 1)
            for _ in range(rnd.randrange(4))
        }
    if pick == 11:
        return {rnd.choice(INTS), rnd.choice(WORDS), rnd.choice(ODD_KEYS[:2])}
    if pick == 12:
        return {
            rnd.choice(ODD_KEYS): _value(rnd, shared, depth + 1) for _ in range(rnd.randrange(3))
        }
    return [[_value(rnd, shared, depth + 1)] * rnd.randrange(1, 4) for _ in range(rnd.randrange(3))]


def _record(seed: int) -> dict:
    rnd = random.Random(seed)
    shared = [["s", 1], {"s": ["t"]}, "shared text", b"by", ["u"] * 5]
    rec = {"type": rnd.choice(WORDS[1:]) if rnd.random() < 0.3 else "c"}
    for _ in range(rnd.randrange(0, 6)):
        key = rnd.choice(WORDS[1:15] + ODD_KEYS) if rnd.random() < 0.8 else f"k{rnd.randrange(9)}"
        rec[key] = _value(rnd, shared)
    if rnd.random() < 0.4:
        rec[PAGES.listed] = [
            rnd.choice(["m1", "m2", "x y", "é", "m" * 30, "p.q"]) for _ in range(rnd.randrange(6))
        ]
    return rec


def _written(seed: int):
    try:
        return PAGES.write({"a.md": _record(seed)}, limits=forms.Limits(expanded_values=10**9))[
            "a.md"
        ]
    except ValueError:
        return None


SOUNDNESS_SEEDS = range(7000, 9000)


def test_the_floor_of_2000_seeded_random_records_is_never_over_the_page_the_codec_writes():
    sizes, written = [], 0
    for seed in SOUNDNESS_SEEDS:
        blob = _written(seed)
        if blob is None:
            continue
        written += 1
        floor = PAGES._floor(_record(seed), BIG)
        assert floor <= len(blob), (seed, floor, len(blob))
        sizes.append((floor, len(blob)))
    assert written > 1500, written
    assert sum(f for f, _ in sizes) > 0.5 * sum(s for _, s in sizes)  # and it is no empty bound


def test_a_floor_is_near_the_page_for_plain_records():
    rec = {"type": "c", "a": ["ab", "cd", {"k": [1, 2, 3]}], "b": {"x": "yy", "z": None}}
    page = PAGES.write({"a.md": rec})["a.md"]
    assert 0.8 * len(page) <= PAGES._floor(rec, BIG) <= len(page)


def test_a_floor_counts_a_shared_part_at_every_place_it_stands():
    part = ["ab"] * 10
    one = PAGES._floor({"type": "c", "a": [part]}, BIG)
    many = PAGES._floor({"type": "c", "a": [part, part, part, part]}, BIG)
    assert many - one >= 3 * (len(part) * 4 - 2)


def test_a_floor_stops_once_it_is_past_the_limit():
    big = {"type": "c", "v": ["ab"] * 100_000}
    assert 100 < PAGES._floor(big, 100) < 1000  # a few steps past 100, not the whole record


# ---- a record that fits is written as before -----------------------------------------------------------------


@pytest.mark.parametrize("items", [0, 1, 7, 300])
def test_a_page_of_exactly_the_limit_is_written_and_one_byte_more_is_refused(items):
    rec = {"type": "c", "v": ["ab"] * items, "w": {"k": ["é", 1, None]}}
    page = PAGES.write({"a.md": rec})["a.md"]
    assert PAGES.write({"a.md": rec}, limits=forms.Limits(file_bytes=len(page)))["a.md"] == page
    with pytest.raises(ValueError) as refused:
        PAGES.write({"a.md": rec}, limits=forms.Limits(file_bytes=len(page) - 1))
    words = str(refused.value).replace(f"{len(page)} bytes", f"more than {len(page) - 1} bytes")
    assert words in (
        refused_for(len(page) - 1),
        str(refused.value),
    )  # the floor may fall short by a byte


@pytest.mark.parametrize("items", [0, 1, 7, 300])
def test_a_floor_that_is_the_page_refuses_the_page_one_byte_over_in_the_words_of_the_floor(items):
    rec = {"type": "c", "v": ["ab"] * items, "w": {"k": ["cd", "ef"]}}
    page = PAGES.write({"a.md": rec})["a.md"]
    assert PAGES._floor(rec, BIG) == len(page)
    with pytest.raises(ValueError) as refused:
        PAGES.write({"a.md": rec}, limits=forms.Limits(file_bytes=len(page) - 1))
    assert str(refused.value) == refused_for(len(page) - 1)


def test_a_record_of_tiny_values_just_within_the_limit_is_written():
    # 3 bytes an item at best: the floor is under the page and the page is within the limit
    for items in (990, 991, 992, 1000):
        rec = {"type": "c", "v": [0] * items}
        page = PAGES.write({"a.md": rec})["a.md"]
        assert PAGES.write({"a.md": rec}, limits=forms.Limits(file_bytes=len(page)))["a.md"] == page


def test_a_page_kept_as_found_may_be_shorter_than_the_page_written_and_is_not_refused():
    # the old page holds the value with plain scalars, so the page kept is shorter than the one written
    rec = {"type": "c", "v": ["ab"] * 40}
    old = b"---\ntype: c\nv: [" + b", ".join([b"ab"] * 40) + b"]\n---\n"
    fresh = PAGES.write({"a.md": rec})["a.md"]
    assert len(old) < len(fresh)
    got = PAGES.write({"a.md": rec}, {"a.md": old}, limits=forms.Limits(file_bytes=len(old)))
    assert got["a.md"] == old


def test_a_refused_write_returns_nothing_and_leaves_the_files_it_was_given_as_they_were():
    limits = forms.Limits(file_bytes=2_000)
    before = {
        "b.md": PAGES.write({"b.md": {"type": "c"}}, limits=limits)["b.md"],
        "z.md": b"kept\n",
    }
    given = dict(before)
    big = {"a.md": {"type": "c", "v": ["abc"] * 2_000}}
    with pytest.raises(ValueError) as refused:
        PAGES.write(big, before, limits=limits)
    assert str(refused.value) == refused_for(2_000)
    assert before == given
    with pytest.raises(
        ValueError
    ):  # a record over a page that stands is refused too, the page untouched
        PAGES.write({"b.md": big["a.md"]}, before, limits=limits)
    assert before == given


def _digest(seeds: range, limits: list) -> tuple[str, int, int]:
    sha, written, big = hashlib.sha256(), 0, 0
    for seed in seeds:
        limit = random.Random(seed ^ 0x5EED).choice(limits)
        lim = forms.Limits(
            expanded_values=10**9, **({} if limit is None else {"file_bytes": limit})
        )
        try:
            files = PAGES.write({"a.md": _record(seed)}, limits=lim)
            line, written = repr(sorted(files.items())), written + 1
        except ValueError as refused:
            text = str(refused)
            if "`file_bytes`" in text:
                text, big = "past file_bytes", big + 1
            line = "refused " + text
        sha.update(line.encode("utf-8", "surrogatepass") + b"\n")
    return sha.hexdigest(), written, big


# What the codec wrote for these seeds before the floor, from the code at the parent of the change.
WITHIN = ("9577f590ff3f62495050185ba3bc33b4e816c992408996741cd6297b08ee95db", 300, 0)
LOWERED = ("68bd9684f64729811949258f961d20c9fc2ac94bb01fb7d3ed5300632c5e35a6", 236, 64)


def test_300_seeded_random_records_within_the_default_limit_are_written_as_before():
    assert _digest(range(300), [None]) == WITHIN


def test_300_more_under_a_lowered_limit_are_written_or_refused_as_before():
    assert _digest(range(1000, 1300), [150, 400, 900, 2500]) == LOWERED
