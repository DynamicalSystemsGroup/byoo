"""WP6b R-11 (base part), need N-15: the region route runs the rules that have a base checker, not only the rules a
shape states.

A rule that no shape states and whose kind has a checker of the base (DC-10's four, and DC-11's three
completeness families: `byoo.domain.registry.CHECKERS`) is run by the base's runner (`run`) over the records of
a graph. The whole check of a state runs it over every record. `judge_region`, handed the domain and the
pairing's reader of records from a graph, runs it over its region in the way `conform` runs a shape: over the
records within the rule's reach of the region, keeping the findings about the region; a global one over the
whole state. So the region equals the whole on the same input (DC-15's equivalence statement).

The domain here is made up (the shelf fixture's ontology, `data/shelf.ttl`), with one rule a shape states and
one rule of each kind that has a base checker, each declared at the reach it needs: 0 (record), 1, 2 and
global. For each rule a seed breaks it on a record that the edit leaves untouched, standing exactly the
declared hops from what the edit touched (0 for a record rule: the edited record itself). The region of the
declared reach finds it as the whole check does (the findings compared as sets with multiplicity), in both
directions of the change; the same seed judged with the reach declared one hop short differs, naming the
rule: the equivalence test catches a demoted reach.

The last tests run the same comparison on ANT's real shapes and worked cases (read only; counts and rule ids
only), and print the times of the region route and the whole check, with no target.
"""

from __future__ import annotations

import collections
import dataclasses
import time
from collections.abc import Callable
from pathlib import Path

import pytest
from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import RDF, SH

from byoo.domain import Record, Registry, Rule, conform, load_domain, run
from byoo.domain.conform import CONFORM
from byoo.domain.neighbourhood import widen
from byoo.domain.region import checked_region, judge_region, reach_of
from byoo.domain.registry import CHECKERS

DATA = Path(__file__).resolve().parent / "data"
DOMAIN = load_domain(DATA / "shelf.ttl", Namespace("https://example.org/shelf#"))
EX = Namespace("https://example.org/region-checkers#")
TYPES = ("book", "shelf", "reader", "stands-on", "likes")
FIELDS = ("title", "genre", "shelf", "reviewer", "from", "to")


def records(graph: Graph) -> tuple[Record, ...]:
    """The made-up pairing's reader: a subject with exactly one of the types is a record of it, holding the
    values of the fields it states (an IRI as its text)."""
    out = []
    for s in sorted({s for s in graph.subjects(RDF.type, None) if isinstance(s, URIRef)}):
        keys = {str(c)[len(str(EX)) :] for c in graph.objects(s, RDF.type)} & set(TYPES)
        if len(keys) != 1:
            continue
        values: dict[str, object] = {}
        for f in FIELDS:
            found = sorted(str(o) for o in graph.objects(s, EX[f]))
            if found:
                values[f] = found[0] if len(found) == 1 else tuple(found)
        out.append(Record(str(s), keys.pop(), values))
    return tuple(out)


def rule(rid, kind, locality, reach=None, **kw) -> Rule:
    return Rule(
        rid,
        kind,
        "violation",
        "hard",
        locality=locality,
        reach=reach,
        locality_reason="the rule compares records anywhere in the state"
        if locality == "global"
        else None,
        locality_declared=True,
        **kw,
    )


RULES = (
    rule(
        "R-SHAPE", "field-presence", "record", types=("shelf",), fields=("title",)
    ),  # stated by a shape
    rule("R-PRESENCE", "field-presence", "record", types=("book",), fields=("title",)),
    rule("R-VALUE", "value-in-set", "record", types=("book",), fields=("genre",)),
    rule(
        "R-RESOLVES", "reference-resolves", "neighbourhood", 1, types=("book",), fields=("shelf",)
    ),
    rule(
        "R-REFRES",
        "completeness-reference-resolution",
        "neighbourhood",
        1,
        types=("book",),
        fields=("reviewer",),
    ),
    rule(
        "R-CONNECT",
        "completeness-connectivity",
        "neighbourhood",
        1,
        types=("shelf",),
        edge_types=("stands-on",),
        count=1,
    ),
    rule(
        "R-COVER",
        "completeness-coverage",
        "neighbourhood",
        2,
        types=("reader", "book"),
        edge_types=("likes",),
        count=1,
    ),
    rule("R-UNIQUE", "identity-unique", "global", types=("book",), fields=("title",)),
)
REGISTRY = Registry({r.id: r for r in RULES}, {})
SHAPED = frozenset({"R-SHAPE"})
RUN_RULES = Registry({r.id: r for r in RULES if r.id not in SHAPED}, {})

SHAPES = Graph().parse(
    data=f"""
@prefix sh: <{SH}> . @prefix conform: <{CONFORM}> . @prefix ex: <{EX}> .
ex:ShelfTitled a sh:NodeShape ; sh:targetClass ex:shelf ; conform:rule "R-SHAPE" ;
    sh:property [ sh:path ex:title ; sh:minCount 1 ] .
""",
    format="turtle",
)


def base_state() -> Graph:
    g = Graph()

    def add(node, type_, **values):
        g.add((EX[node], RDF.type, EX[type_]))
        for k, v in values.items():
            k = k.rstrip("_")
            g.add((EX[node], EX[k], EX[v[1:]] if v.startswith("@") else Literal(v)))

    add("s1", "shelf", title="Wall")
    add("s2", "shelf", title="Door")
    add("s3", "shelf", title="Attic")
    add("b1", "book", title="Dune", genre="novel", shelf="@s1", reviewer="@r1")
    add("b2", "book", title="Emma", genre="essay", shelf="@s2")
    add("b3", "book", title="Odes", genre="poetry", shelf="@s3", reviewer="@r3")
    add("r1", "reader", title="Ann")
    add("r2", "reader", title="Bo")
    add("r3", "reader", title="Cy")
    add("e1", "stands-on", from_="@b1", to="@s1")
    add("e2", "stands-on", from_="@b2", to="@s2")
    add("e3", "stands-on", from_="@b3", to="@s3")
    add("l1", "likes", from_="@r2", to="@b2")
    return g


def whole(graph: Graph, registry: Registry = REGISTRY):
    """The whole check: the shape through `conform`, the rules no shape states through the base's runner."""
    unshaped = Registry({i: r for i, r in registry.rules.items() if i not in SHAPED}, {})
    return conform(graph, SHAPES, registry=registry) + run(unshaped, DOMAIN, records(graph))


def by_region(registry: Registry, before: Graph, after: Graph, before_findings, shapes=SHAPES):
    region = checked_region(registry, before, after)
    got = judge_region(
        registry, shapes, after, region, before_findings, domain=DOMAIN, records_of=records
    )
    return region, got


def difference(a, b) -> dict[str, int]:
    """The findings one side has and the other has not, counted by rule: sets with multiplicity."""
    ca, cb = collections.Counter(a), collections.Counter(b)
    out: dict[str, int] = {}
    for f, n in ((ca - cb) + (cb - ca)).items():
        out[f.rule] = out.get(f.rule, 0) + n
    return out


def lowered(rule_id: str, registry: Registry = REGISTRY) -> Registry:
    """The registry with the rule declared one hop short of what it declares (a deliberately wrong one)."""
    r = registry.rules[rule_id]
    reach = reach_of(r)
    assert reach is not None and reach >= 1
    short = (
        dataclasses.replace(r, locality="record", reach=None)
        if reach == 1
        else dataclasses.replace(r, reach=reach - 1)
    )
    return dataclasses.replace(registry, rules={**registry.rules, rule_id: short})


# ---- the seeds: (rule, edit, the record broken, its distance from what the edit touched)


def drop(*nodes) -> Callable[[Graph], None]:
    def edit(g: Graph) -> None:
        for n in nodes:
            g.remove((EX[n], None, None))

    return edit


def drop_triple(node, field) -> Callable[[Graph], None]:
    def edit(g: Graph) -> None:
        g.remove((EX[node], RDF.type if field == "type" else EX[field], None))

    return edit


def set_value(node, field, value) -> Callable[[Graph], None]:
    def edit(g: Graph) -> None:
        g.set((EX[node], EX[field], Literal(value)))

    return edit


def add_book(node, title) -> Callable[[Graph], None]:
    def edit(g: Graph) -> None:
        g.add((EX[node], RDF.type, EX.book))
        g.add((EX[node], EX.title, Literal(title)))
        g.add((EX[node], EX.genre, Literal("novel")))

    return edit


SEEDS = (
    ("R-SHAPE", drop_triple("s2", "title"), "s2", 0),
    ("R-PRESENCE", drop_triple("b2", "title"), "b2", 0),
    ("R-VALUE", set_value("b2", "genre", "comic"), "b2", 0),
    ("R-RESOLVES", drop("s1"), "b1", 1),  # the shelf b1 names is removed: b1 is untouched
    ("R-RESOLVES", set_value("b2", "shelf", "nowhere"), "b2", 0),
    ("R-REFRES", drop("r1"), "b1", 1),  # the reader b1 names is removed
    ("R-REFRES", set_value("b3", "reviewer", "nobody"), "b3", 0),
    ("R-CONNECT", drop("e2"), "s2", 1),  # the edge that ends at s2 is removed
    ("R-COVER", drop_triple("b2", "type"), "r2", 2),  # r2 likes b2 (through l1): b2 is no book now
    ("R-COVER", drop("l1"), "r2", 1),
    ("R-UNIQUE", add_book("b9", "Dune"), "b1", None),  # b1 is far from b9: the rule is global
)
SEED_IDS = [f"{s[0]}-{s[2]}-{s[3]}" for s in SEEDS]


def seed_states(i: int) -> tuple[Graph, Graph]:
    before = base_state()
    after = base_state()
    SEEDS[i][1](after)
    return before, after


def test_the_made_up_domain_has_one_shaped_rule_and_one_rule_of_each_kind_with_a_base_checker():
    assert {r.kind for r in RUN_RULES.rules.values()} == set(CHECKERS)
    assert len(RUN_RULES.rules) == len(CHECKERS)
    assert {str(o) for o in SHAPES.objects(None, CONFORM.rule)} == SHAPED
    assert {reach_of(r) for r in RULES} == {0, 1, 2, None}


def test_the_base_state_is_clean_and_every_rule_has_a_seed():
    assert whole(base_state()) == ()
    assert {s[0] for s in SEEDS} == set(REGISTRY.rules)
    for rid, r in REGISTRY.rules.items():  # a seed at each rule's declared reach
        reach = reach_of(r)
        assert any(s[0] == rid and s[3] == reach for s in SEEDS), rid


@pytest.mark.parametrize("i", range(len(SEEDS)), ids=SEED_IDS)
def test_a_seed_breaks_its_rule_on_a_record_standing_at_the_stated_distance(i):
    rid, _, broken, distance = SEEDS[i]
    before, after = seed_states(i)
    new = collections.Counter(whole(after)) - collections.Counter(whole(before))
    hit = {f.record for f in new if f.rule == rid}
    assert str(EX[broken]) in hit, f"{rid}: the seed is not found by the whole check"
    if distance is not None:
        touched = checked_region(REGISTRY, before, after).touched
        assert EX[broken] in widen((before, after), touched, distance)
        if distance:
            assert EX[broken] not in widen((before, after), touched, distance - 1)


@pytest.mark.parametrize("i", range(len(SEEDS)), ids=SEED_IDS)
def test_the_region_route_finds_each_seed_exactly_as_the_whole_check_both_ways(i):
    before, after = seed_states(i)
    f_before, f_after = whole(before), whole(after)
    _, went = by_region(REGISTRY, before, after, f_before)
    assert difference(went, f_after) == {}, "before -> after"
    _, back = by_region(REGISTRY, after, before, f_after)
    assert difference(back, f_before) == {}, "after -> before"


AT_REACH = [i for i, s in enumerate(SEEDS) if s[3] and s[3] == reach_of(REGISTRY.rules[s[0]])]


def test_each_rule_of_a_neighbourhood_has_a_seed_at_its_declared_reach():
    local = {rid for rid, r in REGISTRY.rules.items() if r.locality == "neighbourhood"}
    assert {SEEDS[i][0] for i in AT_REACH} == local


@pytest.mark.parametrize("i", AT_REACH, ids=[SEED_IDS[i] for i in AT_REACH])
def test_a_reach_declared_one_hop_short_is_caught_by_the_equivalence(i):
    """The test of the test: the rule declared one hop short of the distance its seed breaks at, the region
    differs from the whole, by that rule alone."""
    rid = SEEDS[i][0]
    before, after = seed_states(i)
    f_before = whole(before)
    short = lowered(rid)
    _, got = by_region(short, before, after, f_before)
    assert difference(got, whole(after, short)) == {rid: 1}


def test_the_rules_with_a_base_checker_are_run_over_the_region_only():
    """For the neighbour seed of a rule of one hop, the base's runner is handed the records within reach of
    the region, fewer than the state has, for every reach but the global one."""
    import byoo.domain.region as region_module

    i = next(i for i, s in enumerate(SEEDS) if s[0] == "R-CONNECT")
    before, after = seed_states(i)
    handed = []
    real = region_module.run

    def spy(registry, dom, recs, *a, **kw):
        recs = list(recs)
        handed.append(({r.locality for r in registry.rules.values()}, recs))
        return real(registry, dom, recs, *a, **kw)

    mp = pytest.MonkeyPatch()
    mp.setattr(region_module, "run", spy)
    try:
        by_region(REGISTRY, before, after, whole(before))
    finally:
        mp.undo()
    assert handed
    everything = len(records(after))
    local = [recs for localities, recs in handed if "global" not in localities]
    assert local and all(len(recs) < everything for recs in local)


def test_a_rule_a_shape_states_is_run_once_even_when_its_kind_has_a_base_checker():
    """R-SHAPE is of a kind with a base checker and is stated by a shape: the shape runs it, the runner not."""
    before, after = seed_states(0)
    _, got = by_region(REGISTRY, before, after, whole(before))
    assert collections.Counter(f.rule for f in got)["R-SHAPE"] == 1


def test_without_the_reader_of_records_the_route_judges_by_shapes_alone():
    """The route as it was: with no domain and no reader handed to it, a rule no shape states is not run
    over the region (a caller that judges by shapes alone is unchanged)."""
    i = next(i for i, s in enumerate(SEEDS) if s[0] == "R-RESOLVES" and s[3] == 1)
    before, after = seed_states(i)
    f_before, f_after = whole(before), whole(after)
    region = checked_region(REGISTRY, before, after)
    alone = judge_region(REGISTRY, SHAPES, after, region, f_before)
    assert difference(alone, f_after) == {"R-RESOLVES": 1}


# ---- ANT's real shapes and worked cases (read only; counts and rule ids only)


@pytest.fixture(scope="module")
def ant():
    from ant_entry import domain as ant_domain

    return ant_domain


def _ant_changes(ant, name: str, every: int):
    after = ant.case_graph(name)
    ids = [r.id for r in ant.records(after)]
    for n in range(0, len(ids), every):
        before = Graph()
        for t in after:
            before.add(t)
        before.remove((URIRef(ids[n]), None, None))
        yield n, before, after


def test_on_ants_shapes_and_cases_the_region_equals_the_whole_and_the_times_are_printed(ant):
    rows = []
    for name in sorted(ant.CASES):
        for n, before, after in _ant_changes(ant, name, every=3):
            f_before = ant.findings(before)
            t = time.perf_counter()
            f_after = ant.findings(after)
            seconds_whole = time.perf_counter() - t
            for a, b, fa, fb in (
                (before, after, f_before, f_after),
                (after, before, f_after, f_before),
            ):
                t = time.perf_counter()
                region = checked_region(ant.REGISTRY, a, b)
                got = judge_region(
                    ant.REGISTRY,
                    ant.SHAPES,
                    b,
                    region,
                    fa,
                    tiers=ant.SEVERITY_TIERS,
                    domain=ant.DOMAIN,
                    records_of=ant.records,
                )
                seconds_region = time.perf_counter() - t
                rows.append((name, n, difference(got, fb), seconds_whole, seconds_region))
    bad = [(name, n, d) for name, n, d, _, _ in rows if d]
    assert not bad, bad[:5]
    assert {name for name, *_ in rows} == {"hotel-keys", "koi"}
    for name in sorted({r[0] for r in rows}):
        mine = [r for r in rows if r[0] == name]
        w = sum(r[3] for r in mine) / len(mine)
        g = sum(r[4] for r in mine) / len(mine)
        print(
            f"\n[times] ANT {name}: {len(mine)} region runs; mean whole {w * 1000:.1f} ms, "
            f"mean region {g * 1000:.1f} ms (no target)"
        )


def test_on_ants_neighbour_seed_the_cross_reference_rule_is_found_by_the_region_route(ant):
    """A record that one of ANT's cross-reference rules names is removed; the record that names it is
    untouched, one hop away; the base's region route finds that finding as the whole does."""
    after_full = ant.case_graph("hotel-keys")
    xref = [rid for rid in ant.REGISTRY.rules if rid not in ant.SHAPE_RULES]
    assert xref and all(ant.REGISTRY.rules[r].kind in CHECKERS for r in xref)
    found = None
    for rec in ant.records(after_full):
        after = Graph()
        for t in after_full:
            after.add(t)
        after.remove((URIRef(rec.id), None, None))
        f_before, f_after = ant.findings(after_full), ant.findings(after)
        new = collections.Counter(f_after) - collections.Counter(f_before)
        if any(f.rule in xref and f.record != rec.id for f in new):
            found = (after, f_before, f_after)
            break
    assert found, "no removal in hotel-keys breaks a cross-reference rule on a neighbour"
    after, f_before, f_after = found
    region = checked_region(ant.REGISTRY, after_full, after)
    got = judge_region(
        ant.REGISTRY,
        ant.SHAPES,
        after,
        region,
        f_before,
        tiers=ant.SEVERITY_TIERS,
        domain=ant.DOMAIN,
        records_of=ant.records,
    )
    assert difference(got, f_after) == {}


def test_a_caller_that_omits_the_domain_and_reader_gets_the_shape_rules_alone_and_no_error():
    """A caller that omits `domain` and `records_of` (as the step's region judge does today) is not refused:
    the shape-stated rules are run over the region, the rules with a base checker are not, and only their
    findings from the state before, outside the region, are carried. Recorded so it cannot change silently."""
    i = next(i for i, s in enumerate(SEEDS) if s[0] == "R-SHAPE")
    before, after = seed_states(i)
    region = checked_region(REGISTRY, before, after)
    got = judge_region(REGISTRY, SHAPES, after, region, whole(before))
    assert sorted(got) == sorted(conform(after, SHAPES, registry=REGISTRY))


# ---- killing tests of the review round (each against a named mutant of the route)


def _add(g: Graph, node, type_, **values) -> None:
    g.add((EX[node], RDF.type, EX[type_]))
    for k, v in values.items():
        g.add((EX[node], EX[k.rstrip("_")], EX[v[1:]] if v.startswith("@") else Literal(v)))


def _equal_both_ways(before: Graph, after: Graph, registry: Registry = REGISTRY) -> None:
    f_before, f_after = whole(before, registry), whole(after, registry)
    _, went = by_region(registry, before, after, f_before)
    assert difference(went, f_after) == {}, "before -> after"
    _, back = by_region(registry, after, before, f_after)
    assert difference(back, f_before) == {}, "after -> before"


def test_a_shelf_in_the_region_is_shown_the_edge_that_ends_at_it_from_outside():
    """Reach 1, connectivity: b5 is edited (distance 0); its shelf s5 is in the region one hop out, and the
    edge e5 that ends at s5 (an incoming triple) stands two hops from the edit. The route must widen along
    incoming triples too, or s5 reads as unconnected and a finding is made that the whole check has not."""
    before = base_state()
    _add(before, "s5", "shelf", title="Cellar")
    _add(before, "b5", "book", title="Iliad", genre="poetry", shelf="@s5")
    _add(before, "e5", "stands-on", from_="@b3", to="@s5")
    after = copy_graph(before)
    after.set((EX.b5, EX.genre, Literal("essay")))
    assert whole(before) == () and whole(after) == ()
    _equal_both_ways(before, after)


def test_a_reader_at_the_edge_of_a_reach_two_region_is_shown_its_book_two_hops_further_out():
    """Reach 2, coverage: the shelf s8 is edited; the reader r6 stands two hops from it (through the edge m8),
    and the book b6 that covers r6 stands two hops further out (through the edge l6). Run with one hop of
    sub-graph in place of two, r6 reads as uncovered."""
    before = base_state()
    _add(before, "s8", "shelf", title="Porch")
    _add(before, "r6", "reader", title="Di")
    _add(before, "b6", "book", title="Aeneid", genre="poetry")
    _add(before, "m8", "likes", from_="@r6", to="@s8")
    _add(before, "l6", "likes", from_="@r6", to="@b6")
    after = copy_graph(before)
    after.set((EX.s8, EX.title, Literal("Veranda")))
    region = checked_region(REGISTRY, before, after)
    assert EX.r6 in region.around[2] and EX.l6 not in region.around[2]
    assert [f.rule for f in whole(after)] == ["R-CONNECT"]  # s8 stands on nothing; r6 is covered
    _equal_both_ways(before, after)


def test_the_route_hands_the_runner_the_edge_records_the_reader_reads():
    """An edit that breaks nothing next to an edge record: the edge e2 must reach the runner, or s2 reads as
    unconnected over the region."""
    before = base_state()
    after = copy_graph(before)
    after.set((EX.b2, EX.genre, Literal("poetry")))
    assert whole(after) == ()
    _equal_both_ways(before, after)


def test_a_domain_without_a_reader_is_refused():
    g = base_state()
    with pytest.raises(ValueError, match="together"):
        judge_region(REGISTRY, SHAPES, g, checked_region(REGISTRY, g, g), (), domain=DOMAIN)


def test_a_reader_without_a_domain_is_refused():
    g = base_state()
    with pytest.raises(ValueError, match="together"):
        judge_region(REGISTRY, SHAPES, g, checked_region(REGISTRY, g, g), (), records_of=records)


def test_a_finding_made_twice_is_kept_twice_by_the_region_route():
    """Two identical constraints in the shape: the engine reports the missing title twice, the same finding
    twice. The region keeps both, as the whole check does (sets with multiplicity)."""
    twice = Graph().parse(
        data=f"""
@prefix sh: <{SH}> . @prefix conform: <{CONFORM}> . @prefix ex: <{EX}> .
ex:ShelfTitled a sh:NodeShape ; sh:targetClass ex:shelf ; conform:rule "R-SHAPE" ;
    sh:property [ sh:path ex:title ; sh:minCount 1 ] , [ sh:path ex:title ; sh:minCount 1 ] .
""",
        format="turtle",
    )
    before, after = seed_states(0)
    f_after = conform(after, twice, registry=REGISTRY) + run(RUN_RULES, DOMAIN, records(after))
    assert collections.Counter(f_after).most_common(1)[0][1] == 2
    region = checked_region(REGISTRY, before, after)
    got = judge_region(REGISTRY, twice, after, region, (), domain=DOMAIN, records_of=records)
    assert collections.Counter(got) == collections.Counter(f_after)


def copy_graph(g: Graph) -> Graph:
    out = Graph()
    for t in g:
        out.add(t)
    return out
