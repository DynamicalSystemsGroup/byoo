"""R-12: locality on ANT's rules. Every rule states how far it looks, and the region equals the whole.

Requirement R-12 holds three parts, each tested here under its own id:

- **R-12.1 (DC-15) every rule states its locality**, explicitly in `rules.ini`, and each global one its reason. ANT
  declares 11 record rules and 12 rules of a neighbourhood of one hop (two shape rules, the five cross-reference rules and the five reference-type rules of WP6b-1 A11), and no global rule. A shape rule is a
  record rule exactly when its shape reads only the record's own statements, and a neighbourhood rule when it
  reads a statement another record makes (an inverse path); a cross-reference rule reads whether what a value
  names is a record, one hop away.
- **R-12.2 the equivalence of DC-15** (WP5f's harness: `byoo.domain.region`), on the worked cases and on states
  seeded to break each rule: the findings of the rules over the checked region of a change, with the findings
  the state before had on records outside the region carried, equal the findings of the whole state after, as
  sets with multiplicity, in both directions of the change.
  - *worked cases*: in each case, each record is taken as the record just written (the state before is the case
    without its statements), and each file as the file just read (the state before is the case without it);
  - *seeded breaks*: one seed for each of the 23 rules, on hotel-keys, each first shown found by the whole run;
  - *neighbour seeds* (ACE 10:01 of WP5f): for each of the 12 neighbourhood rules, a break of the rule on a record
    A made by an edit to a neighbour B only. A is untouched and stands exactly the declared hops from what the
    edit touched; the region of the declared reach finds it; the same seed judged with the rule's reach lowered
    by one hop differs from the whole run, the difference being that rule's alone (so the reach is not
    over-declared).
- **R-12.3 the times are recorded with no target ratio**: `docs/ant/cases.md`, section `## Locality`, which lists
  each rule with its locality as declared here. `BYOO_LOCALITY_REPORT=<path>` writes the counts and times of a
  run as JSON.

The region route. `judge_region` of the base runs the rules a shape states, by reach, over the sub-graph of the
records within reach of the region (`byoo.domain.conform`), and carries the findings of the state before. ANT's
five cross-reference rules are stated by no shape and run by the base's checker of their kind (`byoo.domain.run`),
and are declared a neighbourhood of one hop. Handed the entry's domain and its reader of records, `judge_region`
runs them over their region in the same way as a shape (the base's `run` over the records of the sub-graph within
reach of the region, keeping the findings on the region) and carries their findings outside it. Before WP6b the
base had no such step and this test ran them itself: need N-15 (`docs/ant/needs.md`), retired by WP6b-A9.

Nothing of koi's own text is restated: records are chosen by their type and their structure, seeds add records
with invented IRIs in an example namespace, and only counts and rule ids are reported.
"""

from __future__ import annotations

import collections
import dataclasses
import json
import os
import re
import statistics
import sys
import time
from pathlib import Path

import pytest
from ant_entry import domain
from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import RDF, SH

from byoo.domain import Registry
from byoo.domain.neighbourhood import widen
from byoo.domain.region import CheckedRegion, checked_region, judge_region, reach_of, touched_set

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "support"))  # tests/ is not a package

from pool_support import map_in_workers

ROOT = Path(__file__).resolve().parents[2]
CASES_DOC = ROOT / "docs" / "ant" / "cases.md"
REGISTRY = domain.REGISTRY
SHAPES = domain.SHAPES
TIERS = domain.SEVERITY_TIERS
SEED = Namespace("https://example.org/byoo-locality-seed#")
BASE_CASE = "hotel-keys"  # the seeds' base: it holds programs of action, which koi has none of
RECORDS_OF_CASE = {
    "hotel-keys": 30,
    "koi": 54,
}  # as `docs/ant/cases.md` (Worked cases) records them


def worker_cap() -> int:
    """The cap on test worker processes: BYOO_TEST_WORKERS, a positive integer; default 4, at most 64."""
    text = os.environ.get("BYOO_TEST_WORKERS", "")
    try:
        n = int(text)
    except (
        ValueError
    ):  # not an integer, or digits beyond int()'s length limit: a huge number clamps
        text = text.strip()
        return 64 if text.isascii() and text.isdigit() and text.strip("0") else 4
    return min(n, 64) if n > 0 else 4


def pmap(fn, items):
    """`fn` over `items`, in worker processes where there are several CPUs (the changes are independent)."""
    items = list(items)
    workers = max(1, min(worker_cap(), os.cpu_count() or 1, len(items)))
    if workers == 1:
        return [fn(i) for i in items]
    return map_in_workers(fn, items, workers=workers, recycle=2)


# ---- the whole run and the region run


def whole(graph: Graph, registry: Registry = REGISTRY):
    """The entry's findings on the whole state: its shapes through `conform`, its cross-references by `run`."""
    return domain.findings(graph, registry=registry)


def by_region(
    registry: Registry, before: Graph, after: Graph, before_findings, shapes=SHAPES, region=None
):
    """The findings of `after` judged over the checked region of the change from `before` (or over `region`)."""
    region = checked_region(registry, before, after) if region is None else region
    found = list(
        judge_region(
            registry,
            shapes,
            after,
            region,
            before_findings,
            tiers=TIERS,
            domain=domain.DOMAIN,
            records_of=domain.records,
        )
    )
    return region, found


def difference(a, b) -> dict[str, int]:
    """The findings one side has and the other has not, counted by rule: sets with multiplicity."""
    ca, cb = collections.Counter(a), collections.Counter(b)
    out: dict[str, int] = {}
    for f, n in ((ca - cb) + (cb - ca)).items():
        out[f.rule] = out.get(f.rule, 0) + n
    return out


def check_change(registry, before, after, before_findings, after_findings) -> dict:
    """Judge the change before -> after over its region and compare it with the whole state after."""
    t = time.perf_counter()
    region, got = by_region(registry, before, after, before_findings)
    seconds = time.perf_counter() - t
    return {
        "differs": difference(got, after_findings),
        "touched": len(region.touched),
        "region": {n: len(r) for n, r in sorted(region.around.items())},
        "seconds_region": seconds,
    }


def explain(differs: dict[str, int], registry: Registry = REGISTRY) -> str:
    return "; ".join(
        f"{rule} (declared {registry.rules[rule].locality}"
        f"{' ' + str(registry.rules[rule].reach) if registry.rules[rule].reach else ''}): "
        f"{n} finding(s) differ between the region run and the whole run"
        for rule, n in sorted(differs.items())
    )


def with_locality(rule_id: str, locality: str, reach: int | None = None, registry=REGISTRY):
    """The registry with one rule declared otherwise (a scratch copy: the entry's own is not changed)."""
    rule = dataclasses.replace(
        registry.rules[rule_id],
        locality=locality,
        reach=reach,
        locality_reason="a reason" if locality == "global" else None,
    )
    return dataclasses.replace(registry, rules={**registry.rules, rule_id: rule})


def lowered(rule_id: str, registry=REGISTRY):
    """The registry with the rule's reach one hop short of what it declares."""
    reach = reach_of(registry.rules[rule_id])
    if reach == 1:
        return with_locality(rule_id, "record", registry=registry)
    return with_locality(rule_id, "neighbourhood", reach - 1, registry=registry)


def copy_of(graph: Graph) -> Graph:
    out = Graph()
    for t in graph:
        out.add(t)
    return out


# ---- R-12.1: every rule states its locality, each global one its reason


def test_r12_1_every_rule_of_ants_domain_states_its_locality_in_rules_ini():
    assert len(REGISTRY.rules) == 23  # 18, and the five ANT-REF rules of WP6b-1 A11
    undeclared = [rid for rid, r in REGISTRY.rules.items() if not r.locality_declared]
    assert not undeclared, f"rules with no locality in rules.ini (read as global): {undeclared}"
    text = domain.RULES.read_text(encoding="utf-8")
    sections = re.split(r"^\[", text, flags=re.MULTILINE)[1:]
    assert len(sections) == 23
    for section in sections:
        assert re.search(r"^locality = ", section, flags=re.MULTILINE), section.split("]")[0]


def test_r12_1_each_global_rule_states_its_reason():
    globals_ = {rid: r for rid, r in REGISTRY.rules.items() if reach_of(r) is None}
    assert not [rid for rid, r in globals_.items() if not (r.locality_reason or "").strip()]
    assert globals_ == {}, "ANT declares no global rule; a new one needs its reason and a seed"


def test_r12_1_the_localities_are_11_record_rules_and_12_of_one_hop():
    counts = collections.Counter((r.locality, r.reach) for r in REGISTRY.rules.values())
    assert counts == {
        ("record", None): 11,
        ("neighbourhood", 1): 12,
    }  # 7, and the five ANT-REF rules
    assert {rid for rid, r in REGISTRY.rules.items() if r.locality == "neighbourhood"} == {
        "ANT-TRANSLATION-ANCHORED",
        "ANT-PROGRAM-CARRIED",
        *domain.RUN_RULES,
    }


def shape_reads_another_record(rule_id: str) -> bool:
    """Whether the shape of a rule reads a statement whose subject is not the judged record: an inverse path,
    a nested shape, a class or a node reached through a value."""
    top = next(s for s, o in SHAPES.subject_objects(domain.CONFORM.rule) if str(o) == rule_id)
    todo, seen = [top], set()
    while todo:
        n = todo.pop()
        if n in seen:
            continue
        seen.add(n)
        for p, o in SHAPES.predicate_objects(n):
            if p in (SH.inversePath, SH["class"], SH.node, SH.qualifiedValueShape, SH.sparql):
                if p == SH.node and n == top:
                    continue
                return True
            if p in (
                SH.property,
                SH["or"],
                SH["and"],
                SH["not"],
                SH.xone,
                SH.path,
                RDF.first,
                RDF.rest,
            ):
                todo.append(o)
    return False


@pytest.mark.parametrize("rule_id", sorted(domain.SHAPE_RULES))
def test_r12_1_a_shape_rule_is_local_to_the_record_exactly_when_its_shape_reads_only_the_record(
    rule_id,
):
    rule = REGISTRY.rules[rule_id]
    expected = ("neighbourhood", 1) if shape_reads_another_record(rule_id) else ("record", None)
    assert (rule.locality, rule.reach) == expected


@pytest.mark.parametrize("rule_id", sorted(domain.RUN_RULES))
def test_r12_1_a_cross_reference_rule_looks_one_hop_to_what_its_values_name(rule_id):
    rule = REGISTRY.rules[rule_id]
    # WP6b-1 A11: the cross-reference rules (existence) and the reference-type rules (DC-4) over the same fields
    expected = (
        "reference-resolves"
        if rule_id.startswith("ANT-REF-")
        else "completeness-reference-resolution"
    )
    assert rule_id.startswith(("ANT-XREF-", "ANT-REF-")) and rule.kind == expected
    assert (rule.locality, rule.reach) == ("neighbourhood", 1)


# ---- R-12.2: the worked cases


def case_changes(name: str) -> list[dict]:
    """Every change of a worked case judged here: each record just written, and each file just read."""
    out = [{"case": name, "by": "record", "n": i} for i in range(RECORDS_OF_CASE[name])]
    files = (*domain.SHARED, *domain.CASES[name])
    out += [{"case": name, "by": "file", "n": i} for i in range(len(files))]
    return out


def states_of(change: dict) -> tuple[Graph, Graph]:
    """(before, after) of a change of a worked case: the after state is the case whole."""
    name = change["case"]
    after = domain.case_graph(name)
    if change["by"] == "record":
        subject = URIRef(domain.records(after)[change["n"]].id)
        before = copy_of(after)
        before.remove((subject, None, None))
        return before, after
    files = (*domain.SHARED, *domain.CASES[name])
    before = Graph()
    for i, f in enumerate(files):
        if i != change["n"]:
            before.parse(f, format="turtle")
    return before, after


def judge_case_change(change: dict) -> dict:
    """In a worker: the whole runs of both states (timed) and both directions of the change over its region."""
    before, after = states_of(change)
    t = time.perf_counter()
    f_after = whole(after)
    seconds_whole = time.perf_counter() - t
    f_before = whole(before)
    went = check_change(REGISTRY, before, after, f_before, f_after)
    back = check_change(REGISTRY, after, before, f_after, f_before)
    return {
        **change,
        "records": len(domain.records(after)),
        "findings": len(f_after),
        "went": went["differs"],
        "back": back["differs"],
        "back_touched": back["touched"],
        "touched": went["touched"],
        "region": went["region"],
        "seconds_whole": seconds_whole,
        "seconds_region": went["seconds_region"],
    }


@pytest.fixture(scope="module")
def case_results():
    changes = [c for name in sorted(domain.CASES) for c in case_changes(name)]
    return pmap(judge_case_change, changes)


def test_r12_2_both_worked_cases_are_judged_whole_each_record_and_each_file(case_results):
    assert sorted(domain.CASES) == ["hotel-keys", "koi"]
    for name, n in RECORDS_OF_CASE.items():
        rows = [r for r in case_results if r["case"] == name]
        assert len(domain.records(domain.case_graph(name))) == n
        assert {r["records"] for r in rows} == {n}
        assert len([r for r in rows if r["by"] == "record"]) == n
        assert len([r for r in rows if r["by"] == "file"]) == len(domain.SHARED) + len(
            domain.CASES[name]
        )
        assert all(r["touched"] >= 1 for r in rows)


def test_r12_2_on_the_worked_cases_the_region_equals_the_whole_both_ways(case_results):
    bad = [
        (r["case"], r["by"], r["n"], way, r[way])
        for r in case_results
        for way in ("went", "back")
        if r[way]
    ]
    assert not bad, "; ".join(f"{c} {by} {n} ({way}): {explain(d)}" for c, by, n, way, d in bad[:5])


# ---- R-12.2: the seeded breaks, one for each rule, and the neighbour seeds


def records_of(g: Graph, key: str) -> list[URIRef]:
    """The case's own records of a type (a record a seed adds is never picked as one of the case's)."""
    cls = domain.CLASS_OF[key]
    return sorted(s for s in g.subjects(RDF.type, cls) if isinstance(s, URIRef) and s not in SEED)


def P(field: str) -> URIRef:
    return domain.FIELD_PREDICATES[field]


def first(g: Graph, key: str, where=lambda s: True) -> URIRef:
    return next(s for s in records_of(g, key) if where(s))


def drop(g: Graph, s, field: str) -> None:
    g.remove((s, P(field), None))


def remove_record(g: Graph, s) -> None:
    g.remove((s, None, None))


def add_record(g: Graph, s, key: str, **fields) -> None:
    g.add((s, RDF.type, domain.CLASS_OF[key]))
    for field, value in fields.items():
        g.add((s, P(field), value))


def translation(g):
    return first(g, "translation")


def characterization(g):
    return first(g, "characterization")


def actant(g):
    return first(g, "actant")


def program_that_opposes(g):
    return first(g, "program-of-action", lambda s: (s, P("opposes"), None) in g)


def _prep_anchor_by_inverse(g):
    t = translation(g)
    add_record(g, SEED.otherReading, "translation", label=Literal("a"), description=Literal("b"))
    for m in g.objects(t, P("hasMoment")):
        g.add((SEED.otherReading, P("hasMoment"), m))
    g.add((SEED.otherReading, P("authoredUnder"), g.value(t, P("authoredUnder"))))
    g.add((SEED.otherReading, P("readsSameProgramAs"), t))


def _prep_carrier(g):
    g.add((actant(g), P("hasProgram"), first(g, "program-of-action")))


def _prep_spoken_for(g):
    add_record(g, SEED.spokenFor, "actant", label=Literal("a"), description=Literal("b"))
    g.add((actant(g), P("speaksFor"), SEED.spokenFor))


def _prep_extra_moment(g):
    add_record(g, SEED.moment, "problematization", label=Literal("a"))
    g.add((translation(g), P("hasMoment"), SEED.moment))


def _prep_own_practice(g):
    c = characterization(g)
    add_record(g, SEED.practice, "practice", label=Literal("a"))
    drop(g, c, "perPractice")
    g.add((c, P("perPractice"), SEED.practice))


def _prep_black_box(g):
    add_record(g, SEED.punctualized, "actant", label=Literal("a"), description=Literal("b"))
    add_record(g, SEED.blackBox, "black-box", label=Literal("c"))
    g.add((SEED.blackBox, P("isPunctualizationOf"), SEED.punctualized))


def _no_prep(g):
    pass


def retype(g: Graph, s, key: str) -> None:
    """The record `s` given another carried type (its statements kept): what reaches it now reaches a `key`."""
    g.remove((s, RDF.type, None))
    g.add((s, RDF.type, domain.CLASS_OF[key]))


def _prep_black_box_of_network(g):
    add_record(g, SEED.network, "network", label=Literal("a"), description=Literal("b"))
    add_record(g, SEED.blackBox, "black-box", label=Literal("c"))
    g.add((SEED.blackBox, P("isPunctualizationOf"), SEED.network))


def _edit_anchor_removed(g):
    t = translation(g)
    g.remove((t, P("tracesToPassage"), None))


def _prep_anchor_by_passage(g):
    g.add((translation(g), P("tracesToPassage"), actant(g)))


SEEDS = [
    # (rule, variant, kind, prep, edit): kind `direct` edits the record judged; `neighbour` edits a neighbour only
    (
        "ANT-NETWORK",
        "no-description",
        "direct",
        _no_prep,
        lambda g: drop(g, first(g, "network"), "description"),
    ),
    (
        "ANT-ACTANT-IDENTITY",
        "label-drift",
        "direct",
        _no_prep,
        lambda g: g.add((actant(g), P("label"), Literal("drifted"))),
    ),
    (
        "ANT-PERSPECTIVE",
        "no-holder",
        "direct",
        _no_prep,
        lambda g: drop(g, first(g, "perspective"), "perspectiveHeldBy"),
    ),
    (
        "ANT-TRANSLATION",
        "no-moment",
        "direct",
        _no_prep,
        lambda g: drop(g, translation(g), "hasMoment"),
    ),
    (
        "ANT-CHARACTERIZATION",
        "two-roles",
        "direct",
        _no_prep,
        lambda g: g.add((characterization(g), P("assignsRole"), SEED.anotherRole)),
    ),
    (
        "ANT-CHAR-PRACTICE",
        "no-practice",
        "direct",
        _no_prep,
        lambda g: drop(g, characterization(g), "perPractice"),
    ),
    (
        "ANT-CHAR-INVARIANCE",
        "no-criterion",
        "direct",
        _no_prep,
        lambda g: drop(g, characterization(g), "invarianceCriterion"),
    ),
    (
        "ANT-TRANSLATION-FRAME",
        "no-frame",
        "direct",
        _no_prep,
        lambda g: drop(g, translation(g), "authoredUnder"),
    ),
    (
        "ANT-ACTANT-LABEL",
        "no-description",
        "direct",
        _no_prep,
        lambda g: drop(g, actant(g), "description"),
    ),
    (
        "ANT-TRANSLATION-COMPLETENESS",
        "three-moments",
        "direct",
        _no_prep,
        lambda g: g.remove(
            (translation(g), P("hasMoment"), min(g.objects(translation(g), P("hasMoment"))))
        ),
    ),
    (
        "ANT-INSCRIPTION-SOURCE",
        "no-source",
        "direct",
        _no_prep,
        lambda g: add_record(g, SEED.inscription, "inscription", label=Literal("a")),
    ),
    (
        "ANT-TRANSLATION-ANCHORED",
        "passage-removed",
        "direct",
        _prep_anchor_by_passage,
        _edit_anchor_removed,
    ),
    (
        "ANT-TRANSLATION-ANCHORED",
        "inverse-reading-removed",
        "neighbour",
        _prep_anchor_by_inverse,
        lambda g: g.remove((SEED.otherReading, P("readsSameProgramAs"), None)),
    ),
    (
        "ANT-PROGRAM-CARRIED",
        "uncarried-program",
        "direct",
        _no_prep,
        lambda g: add_record(g, SEED.program, "program-of-action", label=Literal("a")),
    ),
    (
        "ANT-PROGRAM-CARRIED",
        "carrier-drops-it",
        "neighbour",
        _prep_carrier,
        lambda g: g.remove((actant(g), P("hasProgram"), None)),
    ),
    (
        "ANT-XREF-ACTANT",
        "dangling",
        "direct",
        _no_prep,
        lambda g: g.add((actant(g), P("participatesIn"), SEED.nowhere)),
    ),
    (
        "ANT-XREF-ACTANT",
        "spoken-for-removed",
        "neighbour",
        _prep_spoken_for,
        lambda g: remove_record(g, SEED.spokenFor),
    ),
    (
        "ANT-XREF-TRANSLATION",
        "dangling",
        "direct",
        _no_prep,
        lambda g: g.add((translation(g), P("hasMoment"), SEED.nowhere)),
    ),
    (
        "ANT-XREF-TRANSLATION",
        "moment-removed",
        "neighbour",
        _prep_extra_moment,
        lambda g: remove_record(g, SEED.moment),
    ),
    (
        "ANT-XREF-CHARACTERIZATION",
        "dangling",
        "direct",
        _no_prep,
        lambda g: g.add((characterization(g), P("withinNetwork"), SEED.nowhere)),
    ),
    (
        "ANT-XREF-CHARACTERIZATION",
        "practice-removed",
        "neighbour",
        _prep_own_practice,
        lambda g: remove_record(g, SEED.practice),
    ),
    (
        "ANT-XREF-BLACKBOX",
        "dangling",
        "direct",
        _no_prep,
        lambda g: add_record(
            g, SEED.blackBox, "black-box", label=Literal("a"), isPunctualizationOf=SEED.nowhere
        ),
    ),
    (
        "ANT-XREF-BLACKBOX",
        "punctualized-removed",
        "neighbour",
        _prep_black_box,
        lambda g: remove_record(g, SEED.punctualized),
    ),
    (
        "ANT-XREF-PROGRAM",
        "dangling",
        "direct",
        _no_prep,
        lambda g: g.add((program_that_opposes(g), P("opposes"), SEED.nowhere)),
    ),
    (
        "ANT-XREF-PROGRAM",
        "opposed-removed",
        "neighbour",
        _no_prep,
        lambda g: remove_record(g, g.value(program_that_opposes(g), P("opposes"))),
    ),
    # WP6b-1 A11 (DC-4): the reference-type rules, each broken by a value reaching a record of the wrong type;
    # the neighbour seed gives the record reached another type, leaving the referring record untouched
    (
        "ANT-REF-ACTANT",
        "wrong-type",
        "direct",
        _no_prep,
        lambda g: g.add((actant(g), P("participatesIn"), records_of(g, "actant")[1])),
    ),
    (
        "ANT-REF-ACTANT",
        "spoken-for-retyped",
        "neighbour",
        _prep_spoken_for,
        lambda g: retype(g, SEED.spokenFor, "network"),
    ),
    (
        "ANT-REF-TRANSLATION",
        "wrong-type",
        "direct",
        _no_prep,
        lambda g: g.add((translation(g), P("hasMoment"), actant(g))),
    ),
    (
        "ANT-REF-TRANSLATION",
        "moment-retyped",
        "neighbour",
        _prep_extra_moment,
        lambda g: retype(g, SEED.moment, "actant"),
    ),
    (
        "ANT-REF-CHARACTERIZATION",
        "wrong-type",
        "direct",
        _no_prep,
        lambda g: g.add((characterization(g), P("withinNetwork"), actant(g))),
    ),
    (
        "ANT-REF-CHARACTERIZATION",
        "practice-retyped",
        "neighbour",
        _prep_own_practice,
        lambda g: retype(g, SEED.practice, "network"),
    ),
    (
        "ANT-REF-BLACKBOX",
        "wrong-type",
        "direct",
        _no_prep,
        lambda g: add_record(
            g, SEED.blackBox, "black-box", label=Literal("a"), isPunctualizationOf=actant(g)
        ),
    ),
    (
        "ANT-REF-BLACKBOX",
        "network-retyped",
        "neighbour",
        _prep_black_box_of_network,
        lambda g: retype(g, SEED.network, "actant"),
    ),
    (
        "ANT-REF-PROGRAM",
        "wrong-type",
        "direct",
        _no_prep,
        lambda g: g.add((program_that_opposes(g), P("opposes"), actant(g))),
    ),
    (
        "ANT-REF-PROGRAM",
        "opposed-retyped",
        "neighbour",
        _no_prep,
        lambda g: retype(g, g.value(program_that_opposes(g), P("opposes")), "actant"),
    ),
]
SEED_PARAMS = [pytest.param(i, id=f"{s[0]}-{s[1]}") for i, s in enumerate(SEEDS)]


def seed_states(i: int) -> tuple[Graph, Graph]:
    _, _, _, prep, edit = SEEDS[i]
    before = domain.case_graph(BASE_CASE)
    prep(before)
    after = copy_of(before)
    edit(after)
    return before, after


def judge_seed(i: int) -> dict:
    """In a worker: the whole runs, the break and where it stands, and the region runs (declared and lowered)."""
    rule, _, kind, _, _ = SEEDS[i]
    declared = REGISTRY.rules.get(
        rule
    )  # a seed of an undeclared rule finds nothing (its tests fail, never error)
    reach = reach_of(declared) if declared is not None else None
    before, after = seed_states(i)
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
                    for k in range((reach or 0) + 2)
                    if URIRef(f.record) in widen([before, after], touched, k)
                ),
                None,
            )
            for f in introduced
            if URIRef(f.record) not in touched
        },
        key=lambda d: (d is None, d),
    )
    out = {
        "introduced": len(introduced),
        "untouched_at": stands,
        "touched": len(touched),
        "went": check_change(REGISTRY, before, after, f_before, f_after)["differs"],
    }
    back = check_change(REGISTRY, after, before, f_after, f_before)
    out |= {"back": back["differs"], "back_touched": back["touched"]}
    if kind == "neighbour" and reach:  # a rule declared record or global has no hop to lower
        short = lowered(rule)
        out["short_went"] = check_change(short, before, after, f_before, f_after)["differs"]
    return out


@pytest.fixture(scope="module")
def seed_results():
    return pmap(judge_seed, range(len(SEEDS)))


def test_r12_2_every_rule_has_a_seed_and_every_neighbourhood_rule_a_neighbour_seed():
    assert {s[0] for s in SEEDS} == set(REGISTRY.rules)
    neighbourhood = {rid for rid, r in REGISTRY.rules.items() if r.locality == "neighbourhood"}
    assert {s[0] for s in SEEDS if s[2] == "neighbour"} == neighbourhood
    assert len({(s[0], s[1]) for s in SEEDS}) == len(SEEDS)


@pytest.mark.parametrize("i", SEED_PARAMS)
def test_r12_2_a_seeded_break_is_found_and_the_region_equals_the_whole(i, seed_results):
    rule, variant, _kind, _, _ = SEEDS[i]
    got = seed_results[i]
    assert got["introduced"] >= 1, f"the break seeded for {rule} ({variant}) is not found whole"
    assert got["touched"] >= 1
    assert not got["went"], "before -> after: " + explain(got["went"])
    assert not got["back"], "after -> before: " + explain(got["back"])


@pytest.mark.parametrize("i", [p for p in SEED_PARAMS if SEEDS[p.values[0]][2] == "neighbour"])
def test_r12_2_a_neighbour_seed_breaks_an_untouched_record_at_the_declared_reach(i, seed_results):
    rule = SEEDS[i][0]
    reach = reach_of(REGISTRY.rules[rule]) if rule in REGISTRY.rules else 1
    got = seed_results[i]
    assert reach in got["untouched_at"], (
        f"{rule}: no introduced finding stands {reach} hop(s) from what the edit touched without "
        f"being touched itself (it stands at {got['untouched_at']})"
    )


@pytest.mark.parametrize("i", [p for p in SEED_PARAMS if SEEDS[p.values[0]][2] == "neighbour"])
def test_r12_2_a_neighbour_seed_with_the_reach_lowered_by_one_hop_differs_naming_the_rule(
    i, seed_results
):
    rule = SEEDS[i][0]
    assert "short_went" in seed_results[i], (
        f"{rule} has a neighbour seed but declares no hop to lower"
    )
    differs = seed_results[i]["short_went"]
    assert list(differs) == [rule], (
        f"{rule}: a reach one hop short passes its neighbour seed: over-declared"
        if not differs
        else f"differences in {sorted(differs)} where only {rule} was lowered"
    )
    assert rule in explain(differs, lowered(rule))


# ---- the test has teeth


def test_the_comparison_is_of_findings_not_of_their_count():
    f = whole(domain.case_graph(BASE_CASE))
    assert f, "hotel-keys has findings"
    moved = [dataclasses.replace(f[0], record=str(SEED.elsewhere)), *f[1:]]
    assert len(moved) == len(f)
    assert difference(moved, f) == {f[0].rule: 2}
    assert difference(list(f) + [f[0]], f) == {f[0].rule: 1}


def test_a_region_judged_against_other_shapes_differs_from_the_whole():
    """Judged against the core shapes alone (the warnings dropped), the region of a change to the unanchored
    translation misses its finding, and the test says which rule."""
    before, after = seed_states(next(i for i, s in enumerate(SEEDS) if s[1] == "passage-removed"))
    core = Graph().parse(domain.SHAPE_FILES[0])
    f_before, f_after = whole(before), whole(after)
    _, got = by_region(REGISTRY, before, after, f_before, shapes=core)
    assert "ANT-TRANSLATION-ANCHORED" in difference(got, f_after)


def test_a_cross_reference_rule_declared_record_misses_a_removed_neighbour():
    i = next(i for i, s in enumerate(SEEDS) if s[1] == "spoken-for-removed")
    before, after = seed_states(i)
    f_before, f_after = whole(before), whole(after)
    wrong = with_locality("ANT-XREF-ACTANT", "record")
    assert list(check_change(wrong, before, after, f_before, f_after)["differs"]) == [
        "ANT-XREF-ACTANT"
    ]
    assert not check_change(REGISTRY, before, after, f_before, f_after)["differs"]


def test_a_rule_declared_global_is_judged_whole_and_still_equals():
    """A global rule is never wrong, only slower: declared global, the neighbour seed still passes."""
    i = next(i for i, s in enumerate(SEEDS) if s[1] == "carrier-drops-it")
    before, after = seed_states(i)
    f_before, f_after = whole(before), whole(after)
    wide = with_locality("ANT-PROGRAM-CARRIED", "global")
    assert not check_change(wide, before, after, f_before, f_after)["differs"]


def test_n15_the_base_region_route_alone_lacks_the_cross_reference_findings_on_the_region():
    """Need N-15 (`docs/ant/needs.md`), retired by WP6b-A9: judging by the shapes alone (no domain and no reader
    of records handed to it), `judge_region` misses the neighbour seed's cross-reference finding; handed them,
    the base's region route alone equals the whole, with no run of this test's own."""
    i = next(i for i, s in enumerate(SEEDS) if s[1] == "spoken-for-removed")
    before, after = seed_states(i)
    f_before, f_after = whole(before), whole(after)
    region = checked_region(REGISTRY, before, after)
    alone = judge_region(REGISTRY, SHAPES, after, region, f_before, tiers=TIERS)
    assert difference(alone, f_after) == {"ANT-XREF-ACTANT": 1}
    _, base = by_region(REGISTRY, before, after, f_before, region=region)
    assert not difference(base, f_after)


def test_r12_2_the_removed_direction_is_judged_on_every_worked_case_change(case_results):
    """The change after -> before (the record or file removed) is judged over its own region, and equals."""
    assert all(r["back_touched"] >= 1 for r in case_results)
    bad = [(r["case"], r["by"], r["n"], r["back"]) for r in case_results if r["back"]]
    assert not bad, "; ".join(f"{c} {by} {n}: {explain(d)}" for c, by, n, d in bad[:5])


def test_r12_2_the_removed_direction_is_judged_on_every_seed(seed_results):
    assert all(r["back_touched"] >= 1 for r in seed_results)
    bad = [(SEEDS[i][0], SEEDS[i][1], r["back"]) for i, r in enumerate(seed_results) if r["back"]]
    assert not bad, "; ".join(f"{rule} {v}: {explain(d)}" for rule, v, d in bad)


def one_state_region(registry: Registry, before: Graph, after: Graph, state: Graph):
    """The region of the change widened over one state only (the base widens over both)."""
    touched = touched_set(before, after)
    reaches = {0, *(r for r in map(reach_of, registry.rules.values()) if r is not None)}
    return CheckedRegion(touched, {k: widen((state,), touched, k) for k in sorted(reaches)})


def test_r12_2_a_neighbour_reached_in_one_state_only_is_judged_in_both_directions():
    """The carrier seed: the actant's `hasProgram` joins it to the program in one state only. Written (the
    carrier drops it), the program is reached only in the state before; removed (the carrier takes it back),
    only in the state after, where the program's finding is cleared. Both directions equal the whole run, and
    a region widened over the wrong single state differs in that direction, naming the rule."""
    i = next(i for i, s in enumerate(SEEDS) if s[1] == "carrier-drops-it")
    before, after = seed_states(i)
    f_before, f_after = whole(before), whole(after)
    assert not check_change(REGISTRY, before, after, f_before, f_after)["differs"]
    assert not check_change(REGISTRY, after, before, f_after, f_before)["differs"]
    # written: widened over the state after alone, the program goes unseen and its new finding is missed
    region = one_state_region(REGISTRY, before, after, after)
    _, got = by_region(REGISTRY, before, after, f_before, region=region)
    assert difference(got, f_after) == {"ANT-PROGRAM-CARRIED": 1}
    # removed: widened over the state the change starts from alone, the program's cleared finding is carried
    region = one_state_region(REGISTRY, after, before, after)
    _, got = by_region(REGISTRY, after, before, f_after, region=region)
    assert difference(got, f_before) == {"ANT-PROGRAM-CARRIED": 1}


def test_the_cross_reference_region_run_hands_the_base_only_the_records_within_reach(monkeypatch):
    """The base's `run` is handed the records within one hop of the region, not the whole state: for the
    neighbour seed of `ANT-XREF-ACTANT`, strictly fewer records than the case has."""
    import byoo.domain.region as region_route

    i = next(i for i, s in enumerate(SEEDS) if s[1] == "spoken-for-removed")
    before, after = seed_states(i)
    region = checked_region(REGISTRY, before, after)
    handed = []
    real = region_route.run

    def spy(registry, dom, records, *a, **kw):
        records = list(records)
        handed.append(records)
        return real(registry, dom, records, *a, **kw)

    monkeypatch.setattr(region_route, "run", spy)
    by_region(REGISTRY, before, after, whole(before), region=region)
    assert handed
    within = {str(n) for n in widen((after,), region.around[1], 1)}
    for records in handed:
        assert {r.id for r in records} <= within
        assert len(records) < len(domain.records(after))


# ---- R-12.3: the record of the counts and times


def locality_section() -> str:
    text = CASES_DOC.read_text(encoding="utf-8")
    assert "\n## Locality\n" in text, "docs/ant/cases.md has no section `## Locality`"
    return text.split("\n## Locality\n", 1)[1].split("\n## ", 1)[0]


def test_r12_3_the_record_lists_each_rule_with_its_locality_as_declared():
    section = locality_section()
    rows = dict(
        re.findall(r"^\| `(ANT-[A-Z-]+)` \| ([a-z]+(?: \d+)?) \|", section, flags=re.MULTILINE)
    )
    declared = {
        rid: r.locality + (f" {r.reach}" if r.reach else "") for rid, r in REGISTRY.rules.items()
    }
    assert rows == declared


def test_r12_3_the_record_states_the_times_with_no_target_ratio_and_the_hub():
    section = locality_section()
    for name in RECORDS_OF_CASE:
        assert f"| {name} |" in section
    assert "no target ratio" in section
    assert "hub" in section


def test_r12_3_a_report_of_the_counts_and_times(case_results, seed_results):
    """The numbers of the record: written to BYOO_LOCALITY_REPORT when it is set."""
    summary = {}
    for name in sorted(RECORDS_OF_CASE):
        for by in ("record", "file"):
            rows = [r for r in case_results if r["case"] == name and r["by"] == by]
            summary[f"{name}/{by}"] = {
                "changes": len(rows),
                "records": rows[0]["records"],
                "findings": rows[0]["findings"],
                "touched_median": statistics.median(r["touched"] for r in rows),
                "reach1_median": statistics.median(r["region"][1] for r in rows),
                "reach1_max": max(r["region"][1] for r in rows),
                "seconds_whole_total": round(sum(r["seconds_whole"] for r in rows), 3),
                "seconds_region_total": round(sum(r["seconds_region"] for r in rows), 3),
                "seconds_whole_median": round(
                    statistics.median(r["seconds_whole"] for r in rows), 4
                ),
                "seconds_region_median": round(
                    statistics.median(r["seconds_region"] for r in rows), 4
                ),
            }
    hubs = {}
    for name in sorted(RECORDS_OF_CASE):
        g = domain.case_graph(name)
        networks = records_of(g, "network")
        hubs[name] = {
            "networks": len(networks),
            "records_next_to_a_network": len(widen((g,), networks, 1) - set(networks)),
            "records": len(domain.records(g)),
        }
    seeds = [
        {"rule": s[0], "variant": s[1], "kind": s[2], **{k: v for k, v in r.items()}}
        for s, r in zip(SEEDS, seed_results, strict=True)
    ]
    assert len(summary) == 4 and len(seeds) == len(SEEDS)
    path = os.environ.get("BYOO_LOCALITY_REPORT")
    if path:
        Path(path).write_text(
            json.dumps({"cases": summary, "hubs": hubs, "seeds": seeds}, indent=1)
        )
