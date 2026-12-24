"""Telling whether a text has the shape of what the version writes for a kind costs a pass over the text.

A text that has the shape of what the version writes for itself (a marker `<...>`, the `repr` of a set, a byte string,
a decimal, a date and so on) gets one more `<` in front, so that no text has the version of a kind. The A18d review found
that a pattern that backtracks over a long run (a run of `<`) took seconds on a text of 300 thousand characters. Each case
runs in a child process stopped on a time limit and on its size (a hang is a failed assertion, never a hung test run), at
100 thousand characters always and at one million under BYOO_FULL=1.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest
from support import budgets

LIMIT_SECONDS = 10
SUPPORT = str(Path(__file__).resolve().parent.parent / "support")
CASE_SECONDS = 2.0
FULL = os.environ.get("BYOO_FULL") == "1"
SIZES = [100_000, *([1_000_000] if FULL else [])]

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
        "open set of digits": "{{" + "1" * n,
        "set of digits": "{{" + "1" * n + "}}",
        "set of texts": "{{" + "'a', " * (n // 5) + "}}",
        "an open quoted member": "{{'" + "a" * n,
        "an open quoted member with escapes": "{{'" + "\\\\" * (n // 2),
        "a double quoted member with escapes": '{{"' + '\\"' * (n // 2) + '"}}',
        "a quoted member then many commas": "{{'a'" + ", " * (n // 2) + "}}",
        "a mapping of texts": '{{' + '"a": 1, ' * (n // 8) + '}}',
        "braces": "{{" * n,
        "closing braces": "}}" * n,
        "decimal in parentheses": "Decimal(" + "(" * n,
        "decimal closed many times": "Decimal(" + ")" * n,
        "bytes with quotes": "b'" + "'" * n,
        "bytes": "b'" + "a" * n,
        "bytes alone": "b" * n,
        "complex in parentheses": "(" + "1+" * (n // 2) + "j)",
        "complex digits": "-" + "1" * n + "j",
        "complex dots": "-" + "1." * (n // 2) + "j",
        "many parentheses": "(" * n + "j)",
        "closing parentheses": ")" * n,
        "quotes": "'" * n,
        "a date": "datetime.date(" + "x" * n,
        "a date closed many times": "datetime.date(" + ")" * n,
        "dates": "datetime." * (n // 9),
        "a frozen set in parentheses": "frozenset(" + "(" * n,
        "an empty set closed many times": "set(" + ")" * n,
        "a range": "range(" + "1, " * (n // 3) + ")",
        "angle brackets then a decimal": "<" * n + "Decimal('1')",
        "angle brackets then a set": "<" * n + "{{1}}",
        "angle brackets then a tag": "<" * n + "tuple",
        "angle brackets then a closed tag": "<" * n + "tuple>",
        "a cycle with a long depth": "<a cycle " + "1" * n + ">",
        "a cycle with a long depth, open": "<a cycle " + "1" * n,
        "ellipses": "Ellipsis" * (n // 8),
        "addresses": "Pure" * (n // 4),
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


def in_child(where, size):
    code = HEAD.format(size=size, where=where, support=SUPPORT)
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


@pytest.mark.parametrize("size", SIZES)
@pytest.mark.parametrize("where", PLACES)
def test_a_text_of_many_characters_of_a_shape_is_written_in_linear_time(where, size):
    got = in_child(where, size)
    assert isinstance(got, dict), got
    bound = budgets.seconds(CASE_SECONDS)
    slow = {k: round(s, 2) for k, (s, _) in got["seen"].items() if s >= bound}
    assert not slow, (slow, bound)
    assert all(length == 64 for _, length in got["seen"].values())
    assert got["rss_mb"] < budgets.held_under(700 * 10**6) / 10**6
