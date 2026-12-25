"""WP5f R-13 (neighbour seeds): the reach of each neighbourhood rule is tested, not only its locality.

For each of the 18 neighbourhood rules (`test_locality_neighbour_seeds.py`: one seed each, recorded in
`data/locality_neighbour_seeds.json.gz`), a break of the rule on a record A that an edit to a neighbour B causes:

1. the whole state after finds the break; for a `neighbour` seed, A is a record the edit does not touch and it
   stands exactly as many hops from what the edit touched as the rule declares;
2. the region of the rule's declared reach, with the findings carried from the state before, equals the whole state
   after, in both directions of the change;
3. the same seed with the rule's reach lowered by one hop (a scratch registry: a record rule for a reach of 1, a
   neighbourhood of n - 1 for a reach of n) gives a result that differs from the whole state, and the difference
   is the rule's alone: so the test tells reach n from n - 1, and names the rule.

A rule whose seeds a lowered reach still passed would be over-declared, and would be lowered here.
"""

import collections
import json
import os
import re
from pathlib import Path

import pytest
import test_locality_neighbour_seeds as nb
from rdflib import URIRef
from test_locality import (
    REGISTRY,
    check_change,
    explain,
    graph_of,
    pmap,
    whole,
    with_locality,
)

from byoo.domain.neighbourhood import widen
from byoo.domain.region import checked_region, reach_of

DOC = nb.recorded()
RULES_RECORD = Path(__file__).resolve().parents[2] / "docs" / "domain-rules.md"
BASE = DOC["base"]
SEEDS = [pytest.param(s, id=f"{s['rule']}-{s['variant']}") for s in DOC["seeds"]]


def neighbourhood_rules() -> list[str]:
    """The rules the record of SCAT's rules classes as neighbourhood rules (the rows of its table whose locality is
    `neighbourhood n`): the rules that have one seed each."""
    return re.findall(
        r"^\| `(SCAT-[A-Z0-9-]+)` .*\| neighbourhood \d+ \|$",
        RULES_RECORD.read_text(encoding="utf-8"),
        re.MULTILINE,
    )


def files_of(seed: dict) -> tuple[dict, dict]:
    before = {**BASE, **seed["prep"]}
    return before, {**before, seed["path"]: seed["text"]}


def lowered(rule_id: str, registry=REGISTRY):
    """The registry with the rule's reach one hop short of what it declares."""
    reach = reach_of(registry.rules[rule_id])
    return (
        with_locality(rule_id, "record")
        if reach == 1
        else with_locality(rule_id, "neighbourhood", reach - 1)
    )


def judge(seed: dict) -> dict:
    """In a worker: the whole runs of both states, the break, where it stands, and the region runs."""
    rule = seed["rule"]
    reach = reach_of(REGISTRY.rules[rule])
    files_before, files_after = files_of(seed)
    before, after = graph_of(files_before), graph_of(files_after)
    f_before, f_after = whole(before), whole(after)
    new = collections.Counter(f_after) - collections.Counter(f_before)
    region = checked_region(REGISTRY, before, after)
    touched = set(region.touched)
    introduced = [f for f in new if f.rule == rule]
    stands = sorted(
        {
            next(
                (
                    k
                    for k in range(reach + 2)
                    if URIRef(f.record) in widen([before, after], touched, k)
                ),
                None,
            )
            for f in introduced
            if URIRef(f.record) not in touched
        },
        key=lambda d: (d is None, d),
    )
    short = lowered(rule)
    return {
        "introduced": len(introduced),
        "untouched_at": stands,  # hops from the touched set of each introduced finding that is not itself touched
        "went": check_change(REGISTRY, before, after, f_before, f_after)["differs"],
        "back": check_change(REGISTRY, after, before, f_after, f_before)["differs"],
        "short_went": check_change(short, before, after, f_before, f_after)["differs"],
        "short_back": check_change(short, after, before, f_after, f_before)["differs"],
        "touched": len(touched),
    }


@pytest.fixture(scope="module")
def results():
    out = pmap(judge, DOC["seeds"])
    return {(s["rule"], s["variant"]): r for s, r in zip(DOC["seeds"], out, strict=True)}


@pytest.mark.parametrize("seed", SEEDS)
def test_the_break_is_found_at_the_declared_reach(seed, results):
    got = results[(seed["rule"], seed["variant"])]
    reach = reach_of(REGISTRY.rules[seed["rule"]])
    if seed["kind"] == "neighbour":
        assert got["introduced"] >= 1, f"the whole run does not find the break of {seed['rule']}"
        assert reach in got["untouched_at"], (
            f"{seed['rule']}: no introduced finding stands {reach} hop(s) from what the edit touched "
            f"without being touched itself (it stands at {got['untouched_at']})"
        )
    assert not got["went"], "before -> after: " + explain(got["went"])
    assert not got["back"], "after -> before: " + explain(got["back"])


@pytest.mark.parametrize("seed", SEEDS)
def test_the_same_seed_with_the_reach_lowered_by_one_hop_differs_and_names_the_rule(seed, results):
    got = results[(seed["rule"], seed["variant"])]
    reach = reach_of(REGISTRY.rules[seed["rule"]])
    differs = got["short_went"]
    assert list(differs) == [seed["rule"]], (
        f"{seed['rule']} declared {reach} but a reach of {reach - 1} passes the seed {seed['variant']}: "
        "over-declared"
        if not differs
        else f"differences in {sorted(differs)} where only {seed['rule']} was lowered"
    )
    assert "SCAT" in explain(differs, lowered(seed["rule"]))


def test_a_report_of_the_reach_of_each_rule(results):
    """The table of the record (`docs/mechanics/locality.md`): written to BYOO_LOCALITY_REPORT when it is set."""
    path = os.environ.get("BYOO_LOCALITY_REPORT")
    rows = [
        {
            "rule": s["rule"],
            "variant": s["variant"],
            "kind": s["kind"],
            "declared": reach_of(REGISTRY.rules[s["rule"]]),
            **{
                k: results[(s["rule"], s["variant"])][k]
                for k in ("introduced", "untouched_at", "touched")
            },
            "found_at_declared": not results[(s["rule"], s["variant"])]["went"],
            "missed_when_lowered": bool(results[(s["rule"], s["variant"])]["short_went"]),
        }
        for s in DOC["seeds"]
    ]
    assert len(rows) == len(neighbourhood_rules())
    if path:
        with open(path.replace(".json", "-neighbours.json"), "w") as f:
            json.dump(rows, f, indent=1)
