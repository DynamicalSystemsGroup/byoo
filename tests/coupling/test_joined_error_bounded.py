"""An error that holds many reasons is one bounded text, cut with a count (WP6b-A14f, round 2).

A `CouplingError` or a `DeclarationError` holds every reason, so the text of it joins them; with 400,000 or a million
reasons the join must not be 400,000 or a million lines. It is at most `TEXT_BOUND` characters, the reasons that do not
fit are named by their count in a last line (`... (N more reasons)`), and the holder keeps every reason. The declarations
that make many reasons (a million entries that are no coupling, a million record types a rule names that the domain
does not declare) are read in a bounded time and a bounded memory: a limit of 10 s and a self-kill above 1 GB, in a
child process.
"""

from __future__ import annotations

import json
import subprocess
import sys

import pytest

from byoo.shown import TEXT_BOUND

LIMIT_S = 10

_PRELUDE = """
import json, os, resource, sys, threading, time
def _guard():
    while True:
        rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        if sys.platform != "darwin":
            rss *= 1024
        if rss > 1 << 30:
            os._exit(97)
        time.sleep(0.05)
threading.Thread(target=_guard, daemon=True).start()
"""


def child(body: str) -> dict:
    """Run `body` in a child process (a limit of 10 s, a self-kill above 1 GB); its last printed line is JSON."""
    try:
        done = subprocess.run(
            [sys.executable, "-c", _PRELUDE + body],
            check=False,
            capture_output=True,
            text=True,
            timeout=LIMIT_S,
        )
    except subprocess.TimeoutExpired:
        raise AssertionError(
            f"the case did not finish in {LIMIT_S} s (the child was killed)"
        ) from None
    assert done.returncode != 97, "the case grew past 1 GB (the child stopped itself)"
    assert done.returncode == 0, done.stderr[-2000:]
    return json.loads(done.stdout.strip().splitlines()[-1])


def cut_with_a_count(text: str, held: int) -> None:
    lines = text.split("\n")
    assert len(text) <= TEXT_BOUND, len(text)
    assert all(line.isprintable() for line in lines)
    last = lines[-1]
    assert last.startswith("... (") and last.endswith(" more reasons)"), last[-80:]
    shown, more = len(lines) - 1, int(last.split("(")[1].split()[0])
    assert shown + more == held, (shown, more, held)


@pytest.mark.parametrize("n", [400_000, 1_000_000])
def test_a_coupling_error_of_many_reasons_is_one_bounded_text_cut_with_a_count(n):
    got = child(
        f"""
from byoo.coupling import CouplingError, Reason
r = Reason("RR-1", "found it", "where it is", "what is required")
e = CouplingError([r] * {n})
print(json.dumps({{"text": str(e), "held": len(e.reasons), "args": len(e.args[0])}}))
"""
    )
    assert got["held"] == n and got["args"] <= TEXT_BOUND
    cut_with_a_count(got["text"], n)


@pytest.mark.parametrize("n", [400_000, 1_000_000])
def test_a_declaration_of_many_entries_that_are_no_coupling_is_one_bounded_reason_text(n):
    got = child(
        f"""
from byoo.coupling import CouplingError, check
from tests.coupling.shelf import FACTS
try:
    check([5] * {n}, FACTS)
except CouplingError as e:
    print(json.dumps({{"text": str(e), "held": len(e.reasons)}}))
"""
    )
    assert len(got["text"]) <= TEXT_BOUND
    assert got["text"].split("\n")[-1].startswith("... (")
    assert (
        got["held"] <= 2000
    )  # the entries past the first thousand are one reason with their count


@pytest.mark.parametrize("n", [400_000, 1_000_000])
def test_a_declaration_error_of_many_refusals_is_one_bounded_text_cut_with_a_count(n):
    got = child(
        f"""
from byoo.domain import DeclarationError, Refusal
r = Refusal("rule R-1, key `types`", "type `x` is not declared", "a declared record type")
e = DeclarationError([r] * {n})
print(json.dumps({{"text": str(e), "args": e.args[0], "held": len(e.refusals)}}))
"""
    )
    assert got["held"] == n and len(got["args"]) <= TEXT_BOUND
    assert len(got["text"]) <= TEXT_BOUND
    assert got["text"].split("\n")[-1].startswith("... (")
    assert got["args"].split("; ")[-1].startswith("... (")


@pytest.mark.parametrize("key", ["types", "fields", "edge_types"])
@pytest.mark.parametrize("n", [400_000, 1_000_000])
def test_a_rule_that_names_many_things_the_domain_does_not_declare_is_one_bounded_refusal_text(
    n, key
):
    got = child(
        f"""
from pathlib import Path
from rdflib import Namespace
from byoo.domain import DeclarationError, load_domain, load_registry
dom = load_domain(Path("tests/domain/data/shelf.ttl"), Namespace("https://example.org/shelf#"))
rule = {{"kind": "field-presence", "tier": "strict", "sense": "hard", "types": ["book"], "fields": ["title"]}}
rule[{key!r}] = ["nowhere%d" % i for i in range({n})]
if {key!r} != "types":
    rule["types"] = ["book"]
t0 = time.perf_counter()
try:
    load_registry({{"rules": {{"R-1": rule}}}}, dom, ("strict",))
except DeclarationError as e:
    print(json.dumps({{"text": str(e), "args": e.args[0], "held": len(e.refusals), "last": str(e.refusals[-1]), "dt": time.perf_counter() - t0}}))
"""
    )
    assert len(got["text"]) <= TEXT_BOUND and len(got["args"]) <= TEXT_BOUND
    assert got["held"] <= 100, got["held"]  # the first ones told, the rest counted in one refusal
    assert "more refusals of this key" in got["last"]  # the last refusal counts the ones not told
    assert (
        got["text"].split("\n")[-1].startswith("... (")
    )  # and the text of the error is cut with its count
