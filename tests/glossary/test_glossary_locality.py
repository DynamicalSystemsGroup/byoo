"""WP6b-2 R-7 (B3): locality on the glossary's rules. The region equals the whole, and both routes are timed.

- **Region equals whole** (DC-15; the entry's route `glossary_entry.locality` over the base's
  `byoo.domain.region`): a change judged over its checked region, the findings of the state before carried
  outside it, gives the findings of the whole state after, as sets with multiplicity, both ways. On the worked
  data, each record is taken as just written (the state before lacks its statements and its membership of the
  complex), and the complex as read from nothing. Each neighbourhood rule has a neighbour seed: an edit to a
  neighbour only breaks the rule on an untouched record within the declared reach. The hops, and whether the
  reach lowered by one hop still equals the whole on the seed, are recorded.
- **The times** (default 9): both routes of one change (a term added) on the worked data and on the synthetic
  graph of `worked.MEASURED_RECORDS`; `kcs:FaceShape` alone; the coupling judged whole (the sign-off constraints
  over the whole state, graded by the base's evaluator under a stand-in law: the pairing's coupling is B4's).
  No time is a pass condition. The synthetic graph is timed under `BYOO_FULL=1` or when the record is written.
- **The record** `docs/glossary/locality.md` is what `render` gives, byte for byte, apart from the seconds and
  the bound's verdict (compared by form); `BYOO_WRITE_LOCALITY=1` writes it.
"""

from __future__ import annotations

import collections
import dataclasses
import os
import re
import statistics
import time
from pathlib import Path

import pytest
import rdflib.namespace as ns
from glossary_entry import domain as entry
from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import RDF
from test_glossary_guides import part
from test_glossary_worked import ledger

from byoo.coupling import Coupling, Evaluator, Facts, OwnConstraint, StatusSet, TierSet
from byoo.coupling import Finding as Held
from byoo.domain import Registry
from byoo.domain.neighbourhood import widen
from byoo.domain.region import checked_region, judge_region, reach_of, restrict_shapes

RECORD = Path(__file__).resolve().parents[2] / "docs" / "glossary" / "locality.md"
WRITE = os.environ.get("BYOO_WRITE_LOCALITY") == "1"
FULL = os.environ.get("BYOO_FULL") == "1"
REGISTRY = entry.REGISTRY
GLOSSARY = Namespace("https://example.org/glossary#")
KC = Namespace("https://w3id.org/kc#")
COMPLEX = GLOSSARY["_complex"]
COUPLED = ("GLO-PROVENANCE", "GLO-SIGNOFF")
"""The constraints the sign-off coupling reads: which faces are explicit, and their sign-off."""


@pytest.fixture(scope="module")
def pool():
    """tests/support/pool_support.py, the tests' one way to fork workers, with sys.path given back."""
    with pytest.MonkeyPatch.context() as mp:
        mp.syspath_prepend(str(Path(__file__).resolve().parents[1] / "support"))
        import pool_support
    return pool_support


def locality():
    return part("locality")


def whole(graph: Graph, registry: Registry = REGISTRY):
    return entry.findings(graph, registry=registry)


def difference(a, b) -> dict[str, int]:
    """The findings one side has and the other has not, counted by rule (sets with multiplicity)."""
    ca, cb = collections.Counter(a), collections.Counter(b)
    out: collections.Counter = collections.Counter()
    for f, n in ((ca - cb) + (cb - ca)).items():
        out[f.rule] += n
    return dict(out)


def check_change(before, after, f_before, f_after, registry=REGISTRY) -> dict:
    region, got = locality().judge_region(before, after, f_before, registry=registry)
    return {
        "differs": difference(got, f_after),
        "touched": len(region.touched),
        "region": {n: len(r) for n, r in sorted(region.around.items())},
    }


def copy_of(graph: Graph, drop=()) -> Graph:
    """A copy of `graph` without the triples matching the patterns `drop`."""
    out = Graph()
    for t in graph:
        out.add(t)
    for pattern in drop:
        out.remove(pattern)
    return out


def lowered(rule_id: str) -> Registry:
    """The registry with the rule's reach one hop short (a copy: the entry's own is kept)."""
    reach = reach_of(REGISTRY.rules[rule_id]) - 1
    where = "record" if reach == 0 else "neighbourhood"
    rule = dataclasses.replace(REGISTRY.rules[rule_id], locality=where, reach=reach or None)
    return dataclasses.replace(REGISTRY, rules={**REGISTRY.rules, rule_id: rule})


# ---- region equals whole on the worked data


@pytest.fixture(scope="module")
def worked_results(pool):
    after = part("worked").graph()
    f_after = whole(after)

    def judge(name):
        node = URIRef(name or "")
        before = (
            Graph()
            if name is None
            else copy_of(after, [(node, None, None), (COMPLEX, KC.hasElement, node)])
        )
        f_before = whole(before)
        return {
            "name": name,
            "went": check_change(before, after, f_before, f_after),
            "back": check_change(after, before, f_after, f_before),
        }

    return pool.map_in_workers(judge, [r.id for r in entry.records(after)] + [None])


def test_on_the_worked_data_each_record_and_the_whole_complex_judged_by_region_equal_the_whole(
    worked_results,
):
    names = {r.id for r in entry.records(part("worked").graph())} | {None}
    assert {r["name"] for r in worked_results} == names and len(worked_results) == len(names)
    bad = [
        (r["name"], w, r[w]["differs"])
        for r in worked_results
        for w in ("went", "back")
        if r[w]["differs"] or not r[w]["touched"]
    ]
    assert not bad, bad[:5]


# ---- the neighbour seeds


def E(element: str) -> URIRef:
    return GLOSSARY[element]


def retype(element: str, key: str):
    return lambda g: (
        g.remove((E(element), RDF.type, None)),
        g.add((E(element), RDF.type, entry.CLASS_OF[key])),
    )


def repoint(element: str, *boundary: str):
    held = entry.FIELD_PREDICATES["boundedBy"]
    return lambda g: (
        g.remove((E(element), held, None)),
        [g.add((E(element), held, E(b))) for b in boundary],
    )


def drop(element: str, *what):
    return lambda g: g.remove((E(element), *what) if what else (E(element), None, None))


SEEDS = [  # (rule, variant, edit): the edit touches a neighbour; the break stands on an untouched record
    ("GLO-EDGE", "vertex-untyped", drop("t-mantle", RDF.type, None)),
    ("GLO-CLOSURE", "vertex-statements-removed", drop("src-primer")),
    ("GLO-EDGE-ENDS", "vertex-retyped", retype("t-mantle", "audience")),
    ("GLO-FACE-SIDES", "edge-retyped", retype("aud-buyers__trusts__src-market", "uses")),
    (
        "GLO-FACE",
        "triangle-opened",
        repoint("t-flue__defined_by__src-handbook", "t-flue", "src-primer"),
    ),
    (
        "GLO-EDGE-ONCE",
        "edge-moved-onto-another",
        repoint("aud-buyers__uses__t-wick", "aud-makers", "t-wick"),
    ),
    (
        "GLO-FACE-ONCE",
        "face-moved-onto-another",
        repoint(
            "aud-buyers__t-shade__src-market",
            "aud-makers__trusts__src-primer",
            "aud-makers__uses__t-shade",
            "t-shade__defined_by__src-primer",
        ),
    ),
    ("GLO-GAP", "face-statements-removed", drop("aud-makers__t-wick__src-handbook")),
]
SEED_PARAMS = [pytest.param(i, id=f"{s[0]}-{s[1]}") for i, s in enumerate(SEEDS)]


def seed_states(i: int) -> tuple[Graph, Graph]:
    before = part("worked").graph()
    after = copy_of(before)
    SEEDS[i][2](after)
    return before, after


def judge_seed(i: int) -> dict:
    rule = SEEDS[i][0]
    reach = reach_of(REGISTRY.rules[rule])
    before, after = seed_states(i)
    f_before, f_after = whole(before), whole(after)
    touched = {s for s, _, _ in locality().judged(before) ^ locality().judged(after)}
    introduced = [
        f for f in collections.Counter(f_after) - collections.Counter(f_before) if f.rule == rule
    ]
    hops = (
        min(
            (k for k in range(reach + 2) if URIRef(f.record) in widen([before, after], touched, k)),
            default=-1,
        )
        for f in introduced
        if URIRef(f.record) not in touched
    )
    return {
        "introduced": len(introduced),
        "at": sorted(set(hops)),
        "went": check_change(before, after, f_before, f_after),
        "back": check_change(after, before, f_after, f_before),
        "short": check_change(before, after, f_before, f_after, lowered(rule))["differs"],
    }


@pytest.fixture(scope="module")
def seed_results(pool):
    return pool.map_in_workers(judge_seed, range(len(SEEDS)))


def test_every_neighbourhood_rule_has_a_neighbour_seed():
    near = sorted(rid for rid, r in REGISTRY.rules.items() if r.locality == "neighbourhood")
    assert near and sorted({s[0] for s in SEEDS}) == near
    assert len({(s[0], s[1]) for s in SEEDS}) == len(SEEDS)


@pytest.mark.parametrize("i", SEED_PARAMS)
def test_a_neighbour_seed_breaks_an_untouched_record_within_the_declared_reach(i, seed_results):
    rule, got = SEEDS[i][0], seed_results[i]
    assert got["introduced"] >= 1, f"the break seeded for {rule} is not found whole"
    assert got["at"] and 1 <= min(got["at"]) <= reach_of(REGISTRY.rules[rule]), got["at"]


@pytest.mark.parametrize("i", SEED_PARAMS)
def test_on_a_neighbour_seed_the_region_equals_the_whole_both_ways(i, seed_results):
    got = seed_results[i]
    assert got["went"]["touched"] >= 1 and got["back"]["touched"] >= 1
    assert not got["went"]["differs"] and not got["back"]["differs"], (got["went"], got["back"])


# ---- the test has teeth


def base_alone(i: int, judged: bool) -> dict[str, int]:
    """The neighbour seed `i` judged by the base's region route alone, over the entry's judged graphs or the
    complex as written: how it differs from the whole."""
    before, after = seed_states(i)
    if judged:
        before, after = locality().judged(before), locality().judged(after)
    f_before = whole(before)
    got = judge_region(
        REGISTRY,
        entry.RUN_SHAPES,
        after,
        checked_region(REGISTRY, before, after),
        f_before,
        tiers=entry.SEVERITY_TIERS,
        domain=entry.DOMAIN,
        records_of=entry.records,
    )
    return difference(got, whole(after))


def test_a_rule_whose_reach_is_lowered_misses_its_neighbour_seed():
    i = next(i for i, s in enumerate(SEEDS) if s[0] == "GLO-GAP")
    before, after = seed_states(i)
    f_before, f_after = whole(before), whole(after)
    assert list(check_change(before, after, f_before, f_after, lowered("GLO-GAP"))["differs"]) == [
        "GLO-GAP"
    ]
    assert not check_change(before, after, f_before, f_after)["differs"]


def test_the_region_route_runs_the_checks_the_entry_supplies():
    """The base's route alone does not run GLO-FACE-SIDES (an edge-ends rule the entry checks itself)."""
    i = next(i for i, s in enumerate(SEEDS) if s[0] == "GLO-FACE-SIDES")
    assert "GLO-FACE-SIDES" in base_alone(i, judged=True)
    before, after = seed_states(i)
    assert not check_change(before, after, whole(before), whole(after))["differs"]


def test_the_region_route_states_the_superclasses_the_published_shapes_target():
    """`kcs:EdgeShape` targets `kc:Edge`, which a record reaches through the published ontology. Over a region
    the engine sees only the records' own statements, so `judged` states each record's superclasses on it and
    changes nothing else; over the complex as written, the vertex-untyped seed's finding is missed."""
    i = next(i for i, s in enumerate(SEEDS) if s[0] == "GLO-EDGE")
    _, after = seed_states(i)
    judged = locality().judged(after)
    assert (E("aud-makers__uses__t-mantle"), RDF.type, KC.Edge) in judged
    assert {t for t in judged if t[1] != RDF.type} == {t for t in after if t[1] != RDF.type}
    assert "GLO-EDGE" in base_alone(i, judged=False)


# ---- the times


def term_added(graph: Graph) -> Graph:
    """The change timed: a term added as the complex's tool adds one (the record and its membership)."""
    after, node, field = copy_of(graph), GLOSSARY["t-timed"], entry.FIELD_PREDICATES
    after.add((node, RDF.type, entry.CLASS_OF["term"]))
    after.add((node, field["uri"], Literal("term.yaml#t-timed", datatype=ns.XSD.anyURI)))
    after.add((node, field["name"], Literal("timed")))
    after.add((COMPLEX, KC.hasElement, node))
    return after


def only(graph: Graph, rules) -> tuple:
    """The entry's findings on the whole state from the given rules alone, as the whole route runs them."""
    own = Registry({rid: REGISTRY.rules[rid] for rid in rules}, REGISTRY.exceptions)
    return entry.findings(graph, shapes=restrict_shapes(entry.SHAPES, set(rules)), registry=own)


STAND_IN = Coupling(
    "STAND-IN-SIGNOFF",
    "threshold",
    "GLO-SIGNOFF",
    "canonical-definition",
    "a stand-in law, to time a whole judgement",
    threshold="attested",
)
FACTS = Facts(
    statuses={"canonical-definition": StatusSet(("proposed", "attested"))},
    tiers=TierSet(entry.TIERS),
    constraints={rid: OwnConstraint(r.tier, r.sense) for rid, r in REGISTRY.rules.items()},
)


def coupling_whole(graph: Graph):
    """The coupling judged whole: its constraints over the whole state, graded by the base's evaluator."""
    held = [Held(f.rule, f.record) for f in only(graph, COUPLED)]
    return Evaluator([STAND_IN], FACTS).evaluate(held, lambda record: "proposed")


def timed(fn, *args):
    t = time.perf_counter()
    return fn(*args), time.perf_counter() - t


def measure(graph: Graph, pool=None) -> dict:
    """Seconds: both routes of the timed change, FaceShape alone, the coupling whole (the whole runs in
    workers side by side when a pool is given; the region route after them)."""
    after = term_added(graph)
    jobs = [(whole, graph), (whole, after), (only, graph, ("GLO-FACE",)), (coupling_whole, graph)]
    run = lambda job: timed(*job)
    done = [run(j) for j in jobs] if pool is None else pool.map_in_workers(run, jobs, recycle=1)
    (f_before, _), (f_after, s_whole), (_, s_face), (_, s_coupling) = done
    (_, got), s_region = timed(locality().judge_region, graph, after, f_before)
    return {
        "whole": s_whole,
        "region": s_region,
        "face": s_face,
        "coupling": s_coupling,
        "equal": not difference(got, f_after),
    }


@pytest.fixture(scope="module")
def times(pool):
    out = {"worked": measure(part("worked").graph())}
    if FULL or WRITE:
        out["synthetic"] = measure(part("worked").synthetic(), pool)
    return out


def test_the_timed_change_is_judged_the_same_by_both_routes(times):
    for name, t in times.items():
        assert t["equal"], f"{name}: the region route differs from the whole on the timed change"
        assert min(t[k] for k in ("whole", "region", "face", "coupling")) > 0, (name, t)


# ---- the record


def shape_of(graph: Graph) -> dict:
    """What does not change from run to run: the counts, and the region of the timed change."""
    loc = locality()
    region = checked_region(REGISTRY, loc.judged(graph), loc.judged(term_added(graph)))
    records = entry.records(graph)
    return {
        "records": len(records),
        "touched": len(region.touched),
        "faces": sum(r.type == "canonical-definition" for r in records),
        "region": ", ".join(f"{n} hops: {len(r)}" for n, r in sorted(region.around.items())),
    }


def s(value: float | None, places: int = 2) -> str:
    return "<s>" if value is None else f"{value:.{places}f} s"


def row(*cells) -> str:
    return "| " + " | ".join(str(c) for c in cells) + " |"


HEAD = """# The glossary's locality

The record of WP6b-2 R-7 (B3; OD5 (a), default 9), rendered by
`tests/glossary/test_glossary_locality.py`, which compares it byte for byte apart from the seconds and the
bound's verdict (`BYOO_WRITE_LOCALITY=1` writes it; `BYOO_FULL=1` times the synthetic graph). Counts, rule
ids and times only; all data are synthetic.

## The rules

Each locality is declared in `glossary_entry/domain/rules.ini`. Over a region a rule is run by its published
shape through `conform`, by the base's checker of its kind, or by the check the entry supplies, which the
entry's route (`glossary_entry.locality`) runs over the region the same way. GLO-FACE is run by both: its
property shape as published, its closed triangle in code (B3c).
"""
SEEDS_HEAD = """## The neighbour seeds

An edit to a neighbour only breaks the rule on an untouched record, the stated hops from what the edit touched.
Lower: the seed judged with the rule's reach one hop lower (it misses the break, or still equals).
"""
OVER = """Seen and not changed (the declarations are B2's): {} declares a reach its seed does not need;
lowered one hop, it still equals the whole there. A wider reach is never wrong, only slower.
"""
HUB = """## The hub

Every element is a member of the complex (`kc:hasElement`), so the complex is one hop from every record: a
rule of reach 2 reads the whole complex, and a change that adds a record touches the complex, so even reach 1
does. The timed change (a term added), with the records within each reach:
"""
TIMES = """## Times

The change timed is a term added. Whole: the state after it judged by `domain.findings`. Region: the change
judged by `locality.judge_region`. FaceShape: GLO-FACE alone over the whole state, its property shape through
`conform` and its closed triangle in code, as `kcg` checks it (B3c; as the published SPARQL it took about half a
second a face). Coupling: `GLO-PROVENANCE` and `GLO-SIGNOFF` judged whole and graded by the base's evaluator
under a stand-in threshold law (the pairing's coupling is B4's). The synthetic graph repeats the worked data; on
it the whole runs, FaceShape and the coupling run side by side in worker processes, and the region route alone
after.
"""
BOUND = """**The bound (default 9).** A whole judgement of the worked data took {}, {} the bound of {} s for a
command of the finish line. One of the synthetic graph took {}, {} the bound: the clause of 24 Dec 2026,
16:24, which `tests/glossary/test_glossary_faceshape.py` checks in its own run. The hub keeps the region route
from shortening a judgement, and with a fast whole judgement it is not needed for time. The outcome is OD5 (a)'s
default: no locality lever and no coupling locality is built, and couplings are judged whole (FW-22), with this
measurement as the evidence.
"""


def render(worked_results, seed_results, timing) -> str:
    w = part("worked")
    records = entry.records(w.graph())
    where = {
        rid: r.locality + (f" {r.reach}" if r.reach else "") for rid, r in REGISTRY.rules.items()
    }
    run_by = dict.fromkeys(entry.SHAPE_RULES.values(), "shape") | dict.fromkeys(
        entry.CHECKS, "entry"
    )
    for rid in set(entry.SHAPE_RULES.values()) & set(entry.CHECKS):
        run_by[rid] = "shape and entry"
    out = [HEAD, row("Rule", "Kind", "Locality", "Run by"), row("---", "---", "---", "---")]
    out += [
        row(f"`{i}`", r.kind, where[i], run_by.get(i, "base")) for i, r in REGISTRY.rules.items()
    ]
    counts = sorted(collections.Counter(where.values()).items())
    out += ["", "In all: " + ", ".join(f"{n} {k}" for k, n in counts) + "; no global rule.", ""]
    kinds = sorted(collections.Counter(r.type for r in records).items())
    out += [
        "## The worked data",
        "",
        f"`glossary_entry/worked/lanterns.ttl` (lantern making, invented): {len(records)} records:",
        ", ".join(f"{n} {k}" for k, n in kinds) + ".",
        "Judged whole, its findings are those its ledger plants (`worked/planted.tsv`), each soft:",
        "",
        row("Rule", "Record", "Tier"),
        row("---", "---", "---"),
    ]
    out += [row(f"`{r}`", f"`{rec.rsplit('#', 1)[-1]}`", t) for r, rec, t in sorted(ledger())]
    equal = sum(not r[x]["differs"] for r in worked_results for x in ("went", "back"))
    median = [
        (n, statistics.median(r["went"]["region"][n] for r in worked_results if r["name"]))
        for n in worked_results[0]["went"]["region"]
    ]
    judged = f"{equal} of {2 * len(worked_results)} judgements"
    near = ", ".join(f"{n} hops: {int(v)}" for n, v in median)
    out += [
        "",
        f"Region equals whole on {judged}: each record just written and the complex read from",
    ]
    out += [
        "nothing, both ways. Median region of a record just written, records within " + near + ".",
        "",
    ]
    out += [SEEDS_HEAD, row("Rule", "Declared", "Seed", "Hops", "Region equals whole", "Lower")]
    out += [row(*["---"] * 6)]
    over = []
    for (rule, variant, _), got in zip(SEEDS, seed_results, strict=True):
        both = "both ways" if not (got["went"]["differs"] or got["back"]["differs"]) else "no"
        lower = "misses it" if got["short"] else "equals"
        out.append(
            row(f"`{rule}`", where[rule], variant, ", ".join(map(str, got["at"])), both, lower)
        )
        if not got["short"] and max(got["at"]) < reach_of(REGISTRY.rules[rule]):
            over.append(f"`{rule}`")
    out += [""] + ([OVER.format(", ".join(over))] if over else [])
    graphs = {"worked data": shape_of(w.graph()), "synthetic": shape_of(w.synthetic())}
    out += [HUB, row("Graph", "Records", "Touched", "Region"), row(*["---"] * 4)]
    out += [row(n, g["records"], g["touched"], g["region"]) for n, g in graphs.items()]
    heads = ("Graph", "Records", "Faces", "Whole", "Region", "FaceShape", "per face", "Coupling")
    out += ["", TIMES, row(*heads), row(*["---"] * len(heads))]
    t = {k: (timing or {}).get(k) or {} for k in ("worked", "synthetic")}
    for (name, g), k in zip(graphs.items(), t, strict=True):
        per = t[k]["face"] / g["faces"] if t[k] else None
        cells = [s(t[k].get(x)) for x in ("whole", "region", "face")]
        out.append(row(name, g["records"], g["faces"], *cells, s(per, 3), s(t[k].get("coupling"))))
    bound = w.TIME_BOUND_SECONDS
    took = [t[k].get("whole") for k in ("worked", "synthetic")]
    verdict = ["<verdict>" if x is None else ("under" if x < bound else "over") for x in took]
    text = BOUND.format(s(took[0]), verdict[0], bound, s(took[1]), verdict[1])
    return "\n".join([*out, "", text])


def masked(text: str) -> str:
    text = re.sub(r"\d+\.\d+ s\b", "<s>", text)
    return re.sub(r"\b(under|over) the bound\b", "<verdict> the bound", text)


def test_the_record_is_what_the_test_renders(worked_results, seed_results, times):
    text = render(worked_results, seed_results, times)
    if WRITE:
        RECORD.write_text(text, encoding="utf-8")
    assert RECORD.is_file(), "docs/glossary/locality.md is missing: run with BYOO_WRITE_LOCALITY=1"
    assert masked(RECORD.read_text(encoding="utf-8")) == masked(text)
