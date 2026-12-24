"""A text of an author's that begins with many `<` is written in time linear in its length.

A text that has the shape of one of the texts the version writes for itself gets one more `<` in front (see
`test_step_version_markers.py`). Telling whether a text has such a shape must not cost more than a pass over the text:
a text of 300 thousand `<` once took more than ten seconds (the pattern backtracked over every length of the run of `<`),
where the version of 07bfeb32 took none. Each case runs in a child process stopped on a time limit and on its size
(a hang is a failed assertion, never a hung test run).
"""

from __future__ import annotations

import json
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest
from support import budgets

LIMIT_SECONDS = 10
SUPPORT = str(Path(__file__).resolve().parent.parent / "support")
CASE_SECONDS = 2.0
SIZE = 400_000

HEAD = textwrap.dedent(
    """
    import json, os, sys, threading, time
    sys.path.insert(0, {support!r})
    from budgets import held_under
    from own_peak import own_peak_bytes
    from byoo.step.state import state_version

    def rss_mb():
        return own_peak_bytes() / 1e6

    def watch():
        while True:  # the child stops itself above a gigabyte (a thread runs only while Python code does)
            if own_peak_bytes() > held_under(1000 * 10**6):
                os._exit(3)
            time.sleep(0.05)

    threading.Thread(target=watch, daemon=True).start()

    n = {size}
    TEXTS = {{
        "only angle brackets": "<" * n,
        "then a letter": "<" * n + "x",
        "then an address": "<" * n + " at 0x",
        "then an address and a close": "<" * n + " at 0xab>",
        "then shared": "<" * n + "shared",
        "then a fraction": "<" * n + "Fraction ",
        "then a range": "<" * n + "range ",
        "then a slice": "<" * n + "slice ",
        "then a deque": "<" * n + "deque ",
        "then a deque and a close": "<" * n + "deque [1]>",
        "then a cycle": "<" * n + "a cycle",
        "then pairs": "<" * n + "pairs",
        "then a number": "<" * n + "int 0x",
        "closed": "<" * n + ">",
        "closed with a letter": "<" * n + "x>",
        "a marker with a long body": "<deque " + "<" * n,
        "an address repeated": "<" + " at 0x" * (n // 6),
        "an address with a long run": "<x at 0x" + "a" * n,
        "addresses with long runs": "<" + (" at 0x" + "a" * 50) * (n // 56),
    }}

    def place(name, text):
        if name == "a value":
            return {{"b": {{"type": "book", "note": text}}}}
        if name == "a key":
            return {{"b": {{"type": "book", text: 1}}}}
        if name == "a set member":
            return {{"b": {{"type": "book", "note": {{text, "z"}}}}}}
        if name == "a part of a tuple key":
            return {{"b": {{"type": "book", "note": {{(text, 1): 0, (2, 3): 1}}}}}}
        if name == "a text held in two places":
            return {{"b": {{"type": "book", "note": [text, text]}}}}
        raise SystemExit(name)

    seen = {{}}
    for label, text in TEXTS.items():
        records = place({where!r}, text)
        t = time.perf_counter()
        v = state_version("s", records)
        seen[label] = [time.perf_counter() - t, len(v)]
    print(json.dumps({{"seen": seen, "rss_mb": rss_mb()}}))
    """
)
PLACES = ("a value", "a key", "a set member", "a part of a tuple key", "a text held in two places")


def in_child(where):
    code = HEAD.format(size=SIZE, where=where, support=SUPPORT)
    try:
        done = subprocess.run(
            [sys.executable, "-c", code],
            check=False,
            capture_output=True,
            text=True,
            timeout=LIMIT_SECONDS,
        )
    except subprocess.TimeoutExpired:
        return f"stopped after {LIMIT_SECONDS} s"
    if done.returncode != 0:
        return f"the child failed ({done.returncode}): {done.stderr[-300:]}"
    return json.loads(done.stdout.strip().splitlines()[-1])


@pytest.mark.parametrize("where", PLACES)
def test_a_text_of_many_angle_brackets_is_written_in_linear_time(where):
    got = in_child(where)
    assert isinstance(got, dict), got
    bound = budgets.seconds(CASE_SECONDS)
    slow = {k: round(s, 2) for k, (s, _) in got["seen"].items() if s >= bound}
    assert not slow, (slow, bound)
    assert all(length == 64 for _, length in got["seen"].values())
    assert got["rss_mb"] < budgets.held_under(500 * 10**6) / 10**6
