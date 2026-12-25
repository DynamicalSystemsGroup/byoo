"""An echo's cost is O(bound), not O(input) (WP6b-1 A6c-4).

A hostile 4 MiB text of control characters (the hosted body limit) was escaped whole, per character, before it was
cut: about 1.1 s and 260 MB of transient memory per echo. Every echo (`shown_repr`, `shown_name`, `bounded_text`,
`shown_list`, `type_name`, an enumeration member, a refusal built from the text) must cost about what an echo of
10 000 characters costs: the text is cut before it is escaped, and only the length of the escaped rest is counted,
in C.

Each case is measured in a CHILD PROCESS killed on a time limit (`timeout=10`) that also stops itself above 1 GB
(a watchdog thread; `RLIMIT_AS` is not enforced on macOS), so a regression to O(n) cannot run away. The time of a
case is the best of 3 runs, the memory its peak growth. The bounds are from the mechanism: an input 420 times as
long must cost at most 3 times the short one (plus 0.05 s of noise), and at most 0.2 s, and grow the process by at
most 20 MB (the old code: 1.1 s, 260 MB).

A text beyond Latin-1 cannot be counted by its bytes: its escaped length is counted in C at about 0.1 us a
character (0.4 s for 4 MiB of one private-use character), so the cases of other escapes are 512 KiB.

`plain_text` is the one entry that returns the WHOLE escaped text by its contract (the escaped 4 MiB of controls
is 16 MiB of text, which the caller asked for): it is held to the cheapest way to write that text, not to O(bound).
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from byoo.bounded import NODES

SUPPORT = str(Path(__file__).resolve().parent.parent / "support")
SMALL = NODES
BIG = 4 * 1024 * 1024

CHILD = r"""
import json, os, sys, threading, time
from own_peak import own_peak_bytes
from byoo import shown
from byoo.process import Refusal, RefusalKind
import enum

def rss():
    return own_peak_bytes()

def watchdog():
    while True:
        if rss() > 10**9:
            os._exit(3)
        time.sleep(0.02)

threading.Thread(target=watchdog, daemon=True).start()
name, kind, small_n, big_n = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])

def make(n):
    text = {"ctrl": "\x01", "wide": "\u2028", "mixed": "a\x01\n\u2029", "nbsp": "\xa0", "private": "\ue000", "astral": "\U000e0001"}[kind]
    value = (text * (n // len(text) + 1))[:n]
    if name == "type_name":
        return type("T" + value[1:].replace("\x00", ""), (), {})()
    if name == "enum_member":
        return enum.StrEnum("Kind", {"A": value})["A"]
    return value

CASES = {
    "shown_repr": shown.shown_repr,
    "shown_name": shown.shown_name,
    "bounded_text": shown.bounded_text,
    "plain_text": shown.plain_text,
    "shown_list": lambda v: shown.shown_list([v]),
    "quoted": shown.quoted,
    "type_name": shown.type_name,
    "enum_member": shown.bounded_text,
    "refusal": lambda v: Refusal(RefusalKind.NOT_PERMITTED, v, v, "r"),
}
f = CASES[name]

def best(value):
    out = []
    for _ in range(3):
        start = time.perf_counter()
        f(value)
        out.append(time.perf_counter() - start)
    return min(out)

small, big = make(small_n), make(big_n)
f(small)
t_small = best(small)
before = rss()
t_big = best(big)
print(json.dumps({"small": t_small, "big": t_big, "mb": (rss() - before) / 1e6}))
"""


def measure(name: str, kind: str = "ctrl", small: int = SMALL, big: int = BIG) -> dict[str, float]:
    done = subprocess.run(
        [sys.executable, "-c", CHILD, name, kind, str(small), str(big)],
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
        env={**os.environ, "PYTHONPATH": SUPPORT},
    )
    assert done.returncode == 0, (done.returncode, done.stderr[-500:])
    return json.loads(done.stdout)


O_BOUND = ["shown_repr", "shown_name", "bounded_text", "shown_list", "quoted", "type_name"]
O_BOUND += ["enum_member", "refusal"]


@pytest.mark.parametrize("name", O_BOUND)
def test_an_echo_of_a_4_mib_control_text_costs_what_a_short_one_does(name):
    got = measure(name)
    assert got["big"] <= 3 * got["small"] + 0.05, got
    assert got["big"] < 0.2, got
    assert got["mb"] <= 20, got


@pytest.mark.parametrize("kind", ["wide", "mixed", "nbsp", "private", "astral"])
@pytest.mark.parametrize("name", ["shown_repr", "bounded_text", "refusal"])
def test_an_echo_of_a_512_kib_text_of_other_escapes_costs_little_time_and_memory(name, kind):
    got = measure(name, kind, big=BIG // 8)
    assert got["mb"] <= 20, got
    assert got["big"] < 0.2, got


def test_plain_text_of_a_4_mib_control_text_is_the_cheapest_whole_escape():
    got = measure("plain_text")
    assert got["big"] < 0.4, got
    assert got["mb"] <= 60, got
