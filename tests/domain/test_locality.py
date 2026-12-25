"""WP5f R-13, R-14: local equals global, shown on SCAT's rules (the chief engineer's direction of 21 Dec 08:43).

A rule states how far it looks (`Rule.locality`). The claim is that judging a changed state over the checked region
(`byoo.domain.region`: the touched records, widened by each rule's reach; global rules run whole), and carrying the
findings of the records outside it from the state before, gives exactly the findings of judging the whole state:

    findings(region of the change) + carried findings  ==  findings(whole state)      as sets with multiplicity

The test is what makes the declared localities true (WP5f OD2 (a)): a locality is declared on the rule, and a rule
that fails here is declared global with its reason, never exempted and never loosened.

What is judged is the shapes route (`byoo.domain.conform` over the graph of a vault's records), the one that
WP5b and WP5e proved equal to SCAT's check functions. A state is the records graph of a vault; a change is the
difference between two states.

- The seeded breaks (`data/locality_seeds.json.gz`, made by `test_locality_seeds.py`): for each rule id a vault
  that differs from the clean base by ONE file and breaks that rule. The break is first shown FOUND by the whole
  validation; then the change base -> broken and the change broken -> base are judged over their regions.
- The recorded corpus (`data/scat_corpus.json.gz`, every vault that SCAT's suite checks): for each state, one
  page of it is taken as the record just written (the state before is the vault without that page), and the
  change is judged both ways. The fast tier runs a few states; `--full` (BYOO_FULL=1) runs every state.

Tiers: a test over about 20 s skips unless BYOO_FULL=1. The seeds run in the fast tier, a second or two each.

`BYOO_LOCALITY_REPORT=<path>` writes the counts and times of the run (R-14) as JSON.
"""

import collections
import dataclasses
import gzip
import hashlib
import json
import os
import sys
import tempfile
import time
from pathlib import Path

import pytest
import scat_records
import test_locality_seeds as seeds
from rdflib import Graph
from rdflib.namespace import SH
from scat_tools.checks.problem import REGISTRY
from scat_tools.vault import read_vault

from byoo.domain import conform
from byoo.domain.region import checked_region, judge_region

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "support"))  # tests/ is not a package

from pool_support import map_in_workers

ROOT = Path(__file__).resolve().parents[2]
CORPUS = ROOT / "tests" / "domain" / "data" / "scat_corpus.json.gz"
SHAPES_FILE = ROOT / "packages" / "scat-tools" / "ontology" / "rules.shacl"
TIERS = {SH.Violation: "error", SH.Warning: "warning"}
FULL_TIER = os.environ.get("BYOO_FULL") == "1"
needs_full = pytest.mark.skipif(
    not FULL_TIER,
    reason="slow (every state of the recorded corpus, minutes): runs under scripts/check.sh --full, BYOO_FULL=1",
)
NS = "g0:"
FAST_STATES = 6  # states of the recorded corpus the fast tier judges
FAST_LARGEST = 40  # ... none with more files than this

SHAPES = Graph().parse(SHAPES_FILE, format="turtle")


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


def pmap(fn, items, chunksize=1):
    """`fn` over `items`, in worker processes where there are several CPUs (the states are independent)."""
    items = list(items)
    workers = max(1, min(worker_cap(), os.cpu_count() or 1, len(items)))
    if workers == 1:
        return [fn(i) for i in items]
    return map_in_workers(fn, items, workers=workers, recycle=2, chunksize=chunksize)


# ---- states


def graph_of(files: dict[str, str], as_done: str | None = None) -> Graph:
    """The records graph of a vault whose files are given (the page `as_done` is judged as it would stand at done)."""
    with tempfile.TemporaryDirectory() as d:
        for rel, text in files.items():
            path = Path(d) / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(text.encode("utf-8", "surrogateescape"))
        vault = read_vault(Path(d))
        page = next((p for p in vault.pages if p.path == as_done), None)
        return scat_records.records_with_facts(vault, page, NS)


def whole(graph: Graph, registry=REGISTRY):
    return conform(graph, SHAPES, registry=registry, tiers=TIERS)


def difference(a, b) -> dict[str, int]:
    """The findings that one side has and the other has not, as a count by rule: sets with multiplicity."""
    ca, cb = collections.Counter(a), collections.Counter(b)
    out: dict[str, int] = {}
    for f, n in ((ca - cb) + (cb - ca)).items():
        out[f.rule] = out.get(f.rule, 0) + n
    return out


def judged_by_region(registry, before: Graph, after: Graph, before_findings):
    region = checked_region(registry, before, after)
    return region, judge_region(registry, SHAPES, after, region, before_findings, tiers=TIERS)


def check_change(registry, before: Graph, after: Graph, before_findings, after_findings) -> dict:
    """Judge the change before -> after over its region and compare with the whole state after.

    Returns the rules whose findings differ (rule -> count), the size of the region and the two times.
    """
    t = time.perf_counter()
    region, got = judged_by_region(registry, before, after, before_findings)
    t_region = time.perf_counter() - t
    return {
        "differs": difference(got, after_findings),
        "touched": len(region.touched),
        "records": len(set(after.subjects())),
        "region": {n: len(r) for n, r in sorted(region.around.items())},
        "seconds_region": t_region,
    }


def explain(differs: dict[str, int], registry=REGISTRY) -> str:
    return "; ".join(
        f"{rule} (declared {registry.rules[rule].locality}"
        f"{' ' + str(registry.rules[rule].reach) if registry.rules[rule].reach else ''}): "
        f"{n} finding(s) differ between the region run and the whole run"
        for rule, n in sorted(differs.items())
    )


def with_locality(rule_id: str, locality: str, reach: int | None = None, registry=REGISTRY):
    """The registry with one rule declared otherwise (to show that the test notices a wrong declaration)."""
    rule = dataclasses.replace(
        registry.rules[rule_id],
        locality=locality,
        reach=reach,
        locality_reason="a reason" if locality == "global" else None,
    )
    return dataclasses.replace(registry, rules={**registry.rules, rule_id: rule})


# ---- the seeded breaks

DOC = seeds.recorded()
BASE = DOC["base"]
BROKEN = [pytest.param(s, id=f"{s['rule']}-{s['variant']}") for s in DOC["seeds"]]


@pytest.fixture(scope="module")
def base():
    graph = graph_of(BASE)
    return graph, whole(graph)


def broken_files(seed):
    return {**BASE, seed["path"]: seed["text"]}


def judge_seed(seed: dict) -> dict:
    """In a worker: the whole run of a broken vault, whether it finds the break, and both changes over their regions."""
    base_graph, base_findings = BASE_STATE
    after = graph_of(broken_files(seed))
    after_findings = whole(after)
    new = collections.Counter(after_findings) - collections.Counter(base_findings)
    went = check_change(REGISTRY, base_graph, after, base_findings, after_findings)
    back = check_change(REGISTRY, after, base_graph, after_findings, base_findings)
    return {
        "found": any(f.rule == seed["rule"] for f in new),
        "went": went["differs"],
        "back": back["differs"],
        "touched": went["touched"],
        "records": went["records"],
        "seconds_region": went["seconds_region"],
    }


BASE_STATE: tuple = ()  # (graph, findings) of the base, set by the fixture before the workers are forked


@pytest.fixture(scope="module")
def seed_results(base):
    global BASE_STATE
    BASE_STATE = base
    results = pmap(judge_seed, DOC["seeds"])
    return {(s["rule"], s["variant"]): r for s, r in zip(DOC["seeds"], results, strict=True)}


@pytest.mark.parametrize("seed", BROKEN)
def test_a_seeded_break_is_found_and_local_equals_global(seed, seed_results):
    got = seed_results[(seed["rule"], seed["variant"])]
    # first: the full validation finds the break (a finding of the rule that the base does not have)
    assert got["found"], f"the break seeded for {seed['rule']} is not found by the whole run"
    # then: the checked region plus the carried findings equal the whole run, both ways
    assert not got["went"], "base -> broken: " + explain(got["went"])
    assert not got["back"], "broken -> base: " + explain(got["back"])
    assert got["touched"] >= 1


def test_a_rule_declared_local_whose_break_is_missed_fails_naming_the_rule(base):
    """The test has teeth: SCAT-BROADER declared a neighbourhood of 1 hop misses most of a cycle of eight, and says
    so. (A reach of 2 would not miss it here: the vault is next to every page, so every page is two hops from every
    other. The cycle is no shorter for that, which is why the rule is declared global.)"""
    base_graph, base_findings = base
    seed = next(s for s in DOC["seeds"] if s["variant"] == "cycle-of-eight")
    after = graph_of(broken_files(seed))
    after_findings = whole(after)
    wrong = with_locality("SCAT-BROADER", "neighbourhood", 1)
    went = check_change(wrong, base_graph, after, base_findings, after_findings)
    assert list(went["differs"]) == ["SCAT-BROADER"]
    assert "SCAT-BROADER (declared neighbourhood 1)" in explain(went["differs"], wrong)


def test_a_duplicate_name_is_missed_by_a_record_rule_and_found_by_the_declared_one(base):
    base_graph, base_findings = base
    seed = next(s for s in DOC["seeds"] if s["variant"] == "duplicate")
    after = graph_of(broken_files(seed))
    after_findings = whole(after)
    wrong = with_locality("SCAT-NAME", "record")
    went = check_change(wrong, base_graph, after, base_findings, after_findings)
    assert list(went["differs"]) == ["SCAT-NAME"]
    assert not check_change(REGISTRY, base_graph, after, base_findings, after_findings)["differs"]


def test_scat_records_has_no_shape_and_is_global_so_it_is_never_judged_over_a_region():
    """SCAT-RECORDS judges the pages against the record store, which is no part of the records graph: no shape
    states it, so no seeded break is found by this route. It is declared global, and a region run never carries
    or skips its findings."""
    stated = {str(o) for o in SHAPES.objects(None, conform_rule())}
    assert seeds.RECORDS not in stated
    rule = REGISTRY.rules[seeds.RECORDS]
    assert rule.locality == "global" and rule.locality_reason


def conform_rule():
    from byoo.domain import CONFORM

    return CONFORM.rule


def test_the_region_of_a_change_to_one_page_is_a_small_part_of_the_state(base):
    """A page edit touches the page and what it owns; a record rule's region is that, a reach-1 region adds the
    records next to it (the vault, the pages it links), and a global rule runs whole."""
    base_graph, _ = base
    seed = next(s for s in DOC["seeds"] if s["variant"] == "no-title")
    after = graph_of(broken_files(seed))
    region = checked_region(REGISTRY, base_graph, after)
    records = len(set(after.subjects()))
    assert 1 <= len(region.touched) <= 3
    assert len(region.around[0]) < len(region.around[1]) <= records


# ---- the recorded corpus


def corpus_states() -> list[dict]:
    """Every distinct state of the corpus: a vault as its files stood, and the page judged as it would stand at done."""
    with gzip.open(CORPUS, "rt", encoding="utf-8") as f:
        corpus = json.load(f)
    blobs = corpus["blobs"]
    seen, out = set(), []
    for call in corpus["calls"]:
        key = (
            hashlib.sha1(json.dumps(call["files"], sort_keys=True).encode()).hexdigest(),
            call["as_done"],
        )
        if key in seen:
            continue
        seen.add(key)
        files = {p: blobs[h] for p, h in call["files"].items()}
        out.append(
            {
                "id": key[0][:10] + (f"@{key[1]}" if key[1] else ""),
                "files": files,
                "as_done": key[1],
            }
        )
    return out


def one_page_edit(state: dict, n: int) -> tuple[dict, str | None, str | None]:
    """The state before: the vault without one of its pages (the n-th, round the pages): the page just written.
    A vault with no page has no such edit: the state before is the state itself (an empty change)."""
    pages = sorted(p for p in state["files"] if p.endswith(".md"))
    if not pages:
        return state["files"], state["as_done"], None
    page = pages[n % len(pages)]
    files = {p: t for p, t in state["files"].items() if p != page}
    as_done = None if state["as_done"] == page else state["as_done"]
    return files, as_done, page


def judge_state(args) -> dict:
    """In a worker: judge one state; an error is returned, not raised, so that one state does not lose the run."""
    try:
        return judge_state_unguarded(args)
    except Exception as e:  # noqa: BLE001
        return {"state": args[1]["id"], "error": f"{type(e).__name__}: {e}", "differs": {}}


def judge_state_unguarded(args) -> dict:
    n, state = args
    out = {"state": state["id"], "files": len(state["files"])}
    after = graph_of(state["files"], state["as_done"])
    t = time.perf_counter()
    after_findings = whole(after)
    out["seconds_whole"] = (
        time.perf_counter() - t
    )  # the whole check, judging the state as it stands
    files, as_done, page = one_page_edit(state, n)
    before = graph_of(files, as_done)
    before_findings = whole(before)
    went = check_change(REGISTRY, before, after, before_findings, after_findings)
    back = check_change(REGISTRY, after, before, after_findings, before_findings)
    out |= {
        "page": page,
        "differs": {"written": went["differs"], "removed": back["differs"]},
        "touched": went["touched"],
        "records": went["records"],
        "region": went["region"],
        "seconds_region": went["seconds_region"],
        "findings": len(after_findings),
    }
    return out


def fast_states(states: list[dict]) -> list[tuple[int, dict]]:
    small = [(i, s) for i, s in enumerate(states) if len(s["files"]) <= FAST_LARGEST]
    step = max(1, len(small) // FAST_STATES)
    return small[::step][:FAST_STATES]


def report(results: list[dict], seconds: float) -> None:
    path = os.environ.get("BYOO_LOCALITY_REPORT")
    if not path:
        return
    Path(path).write_text(
        json.dumps(
            {"states": len(results), "seconds": round(seconds, 1), "results": results}, indent=1
        )
    )


def assert_equal(results: list[dict]) -> None:
    errors = [(r["state"], r["error"]) for r in results if "error" in r]
    assert not errors, f"{len(errors)} state(s) could not be judged: {errors[:3]}"
    bad = [(r["state"], way, d) for r in results for way, d in r["differs"].items() if d]
    assert not bad, "; ".join(f"state {s} ({way}): {explain(d)}" for s, way, d in bad[:5])


def test_local_equals_global_on_a_few_states_of_the_recorded_corpus():
    states = corpus_states()
    picked = fast_states(states)
    assert len(picked) == FAST_STATES
    assert_equal(pmap(judge_state, picked))


@needs_full
def test_local_equals_global_on_every_state_of_the_recorded_corpus():
    states = corpus_states()
    started = time.perf_counter()
    results = pmap(judge_state, enumerate(states), chunksize=4)
    report(results, time.perf_counter() - started)
    assert len(results) == len(states)
    assert_equal(results)
