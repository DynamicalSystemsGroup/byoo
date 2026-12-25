"""WP5e R-14, R-18 (G4): the differential, replayed over SCAT's real loader, and not over the oracle's own input.

WP5b's differential (`test_differential.py`) proves that the shapes return what SCAT's check functions return.
Its input graph, though, is built by the stand-in (`scat_records.py`), which asks SCAT's check context (`Ctx`)
what a page's type, status, table and row ends are: the oracle helps to build the input it is then judged on.
Here the corpus is replayed a second time with the input built by the adapter (`scat_vault_adapter.py`), which
reaches a vault only through SCAT's `read_vault` and imports nothing from `scat_tools.checks`.

Three results are compared for each call and rule, as the set of distinct findings (rule id, file, location,
severity, as in `scat_differential.py`): SCAT's check functions (the oracle), the shapes over the stand-in's
graph, and the shapes over the adapter's graph. Every disagreement is classified, never papered over:

    a loader fact missing     the adapter's input differs from the stand-in's, the stand-in's answer is the
                              oracle's: the real loader does not state a fact the shapes need (its id, L1 to
                              L13, is named from the predicate that differs)
    a defect in a shape       the stand-in and the adapter agree and the oracle does not
    a defect in the stand-in  the adapter agrees with the oracle and the stand-in does not

The test passes iff every mismatch is classified and its (class, rule, fact) is in `EXPECTED_MISMATCHES`, and
`EXPECTED_MISMATCHES` lists nothing that did not happen. The graphs themselves are compared too: a difference
of input that changes no finding is classified the same way (`EXPECTED_INPUT_DIFFERENCES`). Both tables start
as small as the evidence allows.

`-k no_oracle_input` is R-18: a scan of the adapter and of the input builders of this file for any use of the
check context, and the input graph of every vault of the corpus built with `Ctx` replaced by a stub that raises
on construction (the oracle's findings having been recorded before the stub is installed).

Coverage (WP5e-U6b): all 31 rules, over the loader facts L1 to L13, in both tiers. The adapter states L7 to L13
(`docs/rule-form/loader-facts.md`) from SCAT's loading layer, and the stand-in's graph is `records_with_facts`.

Two tiers. Fast (ungated): a quick subset of the probe corpus (`QUICK`: each variant of the eight broken one at a
time, and narratives that tell statements), replayed by the same code, with the empty tables, the seeded loader
facts L7 to L13 and the stub of `Ctx` over the same vaults; no test takes 20 s. Slow (gated: runs only with
BYOO_FULL=1, as `scripts/check.sh --full` sets it): the whole recorded corpus and the whole probe corpus (the
recorded corpus is what SCAT's authors thought of, and leaves some of the eight silent; the probes make each fire).
The replay runs the checks, the engine over the stand-in's graphs and the engine over the adapter's graphs for every
vault. It runs in this environment (`--all-packages`).
"""

import ast
import gzip
import hashlib
import json
import os
import re
import sys
import time
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path

import pytest
import scat_differential as differential
import scat_records
import scat_vault_adapter
from rdflib import Graph, Literal
from rdflib.namespace import RDF, SKOS
from scat_tools.checks import run as checks_run
from scat_tools.checks.ctx import NODE_TYPES, Ctx
from scat_tools.vault import read_vault

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "support"))  # tests/ is not a package

from pool_support import map_in_workers
from support.records import declared_ids

ROOT = Path(__file__).resolve().parents[2]
DOMAIN = ROOT / "tests" / "domain"
CORPUS = DOMAIN / "data" / "scat_corpus.json.gz"
PROBES = DOMAIN / "data" / "scat_corpus_probes.json.gz"
SHAPES = ROOT / "packages" / "scat-tools" / "ontology" / "rules.shacl"
SCAT_SRC = ROOT / "packages" / "scat-tools" / "src" / "scat_tools"
ADAPTER = DOMAIN / "scat_vault_adapter.py"
THIS = Path(__file__)
REC = scat_records.REC

LOADER_FACT = "a loader fact missing"
SHAPE_DEFECT = "a defect in a shape"
STANDIN_DEFECT = "a defect in the stand-in"
UNCLASSIFIED = "unclassified"

# The expected mismatches of findings: (class, rule id, fact id) -> why. Empty: over the whole corpus the
# adapter's input gives the shapes the same findings as the stand-in's, and both equal the oracle's. A row is
# added only for evidence, with the fact the real loader does not state (L1 to L13 of `loader-facts.md`).
EXPECTED_MISMATCHES: dict[tuple[str, str, str], str] = {}

# The expected differences of input (a triple one graph has and the other does not), whatever they do to the
# findings: (class, fact id) -> why. Empty for the same reason.
EXPECTED_INPUT_DIFFERENCES: dict[tuple[str, str], str] = {}

FULL_TIER = os.environ.get("BYOO_FULL") == "1"
slow = pytest.mark.skipif(
    not FULL_TIER,
    reason="slow (about 300 s in all): runs under scripts/check.sh --full, BYOO_FULL=1",
)

# What the oracle side of this file imports, and the input builders must not touch (R-18).
INPUT_BUILDERS = ("materialise", "adapter_graphs")


# ---------------------------------------------------------------------------------------------------------
# R-18: the scan. A source is clean when it imports nothing of the checks and names no check context.
# ---------------------------------------------------------------------------------------------------------

STAND_IN_MODULES = {"scat_records", "scat_differential"}
FORBIDDEN_NAMES = {"Ctx", "ctx", "checks_run", "checks", *STAND_IN_MODULES}


def oracle_module(name: str) -> bool:
    return (
        name == "scat_tools.checks"
        or name.startswith("scat_tools.checks.")
        or name in STAND_IN_MODULES
    )


def violations(source: str) -> list[str]:
    """Every import of SCAT's check logic (or of the stand-in that calls it), every use of the check context
    and every dynamic reference to the checks found in `source`."""
    found = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            found += [f"import {a.name}" for a in node.names if oracle_module(a.name)]
        elif isinstance(node, ast.ImportFrom):
            mod = node.module or ""
            if oracle_module(mod):
                found.append(f"from {mod} import ...")
            found += [
                f"from {mod} import {a.name}"
                for a in node.names
                if oracle_module(f"{mod}.{a.name}")
            ]
        elif isinstance(node, ast.Name) and node.id in FORBIDDEN_NAMES:
            found.append(f"name {node.id} (line {node.lineno})")
        elif isinstance(node, ast.Attribute) and node.attr in FORBIDDEN_NAMES:
            found.append(f"attribute .{node.attr} (line {node.lineno})")
        elif (
            isinstance(node, ast.Constant)
            and isinstance(node.value, str)
            and oracle_module(node.value)  # a module path as a string: a dynamic import
        ):
            found.append(f"string {node.value!r} (line {node.lineno})")
    return found


def functions_source(path: Path, names) -> str:
    tree = ast.parse(path.read_text())
    wanted = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names]
    assert {n.name for n in wanted} == set(names), "an input builder is missing from the file"
    return "\n\n".join(ast.unparse(n) for n in wanted)


def scat_imports(source: str) -> set[str]:
    """The modules of `scat_tools` a source imports (each candidate of `from scat_tools import x` is a module)."""
    mods = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            mods |= {a.name for a in node.names if a.name.split(".")[0] == "scat_tools"}
        elif isinstance(node, ast.ImportFrom) and (node.module or "").split(".")[0] == "scat_tools":
            mods.add(node.module)
            mods |= {f"{node.module}.{a.name}" for a in node.names}
    return mods


def module_file(mod: str) -> Path | None:
    base = SCAT_SRC.joinpath(*mod.split(".")[1:])
    for candidate in (base.with_suffix(".py"), base / "__init__.py"):
        if candidate.is_file():
            return candidate
    return None


def reaches_checks(source: str) -> list[str]:
    """The path of imports, through the modules of `scat_tools` the source imports, to `scat_tools.checks`
    (none expected). The package's own `__init__` is not followed: it imports the checks, and every
    `scat_tools.<module>` import runs it; that it constructs no check context is what the stub test shows."""
    seen, paths, queue = set(), [], [("adapter", scat_imports(source))]
    while queue:
        trail, mods = queue.pop()
        for mod in sorted(mods - seen):
            seen.add(mod)
            if mod == "scat_tools":
                continue
            if oracle_module(mod):
                paths.append(f"{trail} -> {mod}")
                continue
            file = module_file(mod)
            if file is not None:
                queue.append((f"{trail} -> {mod}", scat_imports(file.read_text())))
    return paths


def test_no_oracle_input_the_scan_finds_what_it_is_to_find():
    """The scanner is itself tested: each way to reach the oracle's input is found in a planted source."""
    for planted in (
        "from scat_tools.checks import ctx",
        "from scat_tools.checks.ctx import Ctx",
        "import scat_tools.checks.run as r",
        "from scat_tools import checks",
        "import scat_records",
        "from scat_differential import records",
        "x = Ctx(vault)",
        "y = scat_tools.checks.ctx",
        "importlib.import_module('scat_tools.checks.ctx')",
    ):
        assert violations(planted), planted
    assert violations("from scat_tools.vault import read_vault\nread_vault('x')") == []
    assert reaches_checks("from scat_tools.checks import ctx") != []


READS_FILES = {
    "open",
    "read_text",
    "read_bytes",
    "iterdir",
    "rglob",
    "glob",
    "walk",
    "scandir",
    "listdir",
}


def test_no_oracle_input_static_scan_of_the_adapter_and_the_input_builders():
    adapter = ADAPTER.read_text()
    assert violations(adapter) == [], "the adapter uses the oracle"
    assert reaches_checks(adapter) == [], "the adapter's modules import the checks"
    tree = ast.parse(adapter)
    called = {
        n.func.id
        for n in ast.walk(tree)
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
    }
    assert "read_vault" in called, "the adapter does not call read_vault"
    assert not file_reads(ADAPTER.read_text()), (
        f"the adapter reaches files outside `{FILE_READER}`: {file_reads(ADAPTER.read_text())}"
    )
    builders = functions_source(THIS, INPUT_BUILDERS)
    assert violations(builders) == [], "an input builder uses the oracle"


# What no reader of SCAT states is the vault's own files: the entries of its folder (L8) and the text of `scat.toml`
# (L9, L13). The adapter reads them in ONE function, which takes the vault's root and nothing else, and no other
# function of the adapter touches a file. (WP5e-U6b; `circularity.md` says why: `read_vault` keeps the markdown pages
# and an interpretation of `scat.toml`, and drops the rest of what the loader facts are about.)
FILE_READER = "vault_files"


def file_reads(source: str, allowed=(FILE_READER,)) -> set[str]:
    """The names of a source that read files, outside the functions `allowed`."""
    tree = ast.parse(source)
    named = set()
    for top in tree.body:
        if isinstance(top, ast.FunctionDef) and top.name in allowed:
            continue
        named |= {n.id for n in ast.walk(top) if isinstance(n, ast.Name)}
        named |= {n.attr for n in ast.walk(top) if isinstance(n, ast.Attribute)}
    return named & READS_FILES


def test_no_oracle_input_the_scan_of_file_reads_finds_what_it_is_to_find():
    assert file_reads("def f(root):\n    return root.read_text()") == {"read_text"}
    assert file_reads("def f(root):\n    return sorted(root.rglob('*'))") == {"rglob"}
    assert file_reads("X = open('f')") == {"open"}
    assert file_reads(f"def {FILE_READER}(root):\n    return root.read_bytes()") == set()
    assert file_reads(
        f"def {FILE_READER}(root):\n    return root.read_bytes()\ndef g(r):\n    return r.iterdir()"
    ) == {"iterdir"}


def test_no_oracle_input_the_adapter_reads_files_in_one_function_of_the_root_only():
    tree = ast.parse(ADAPTER.read_text())
    (reader,) = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == FILE_READER]
    assert [a.arg for a in reader.args.args] == ["root"], (
        "the reader sees the vault's root, not its pages"
    )
    assert violations(ast.unparse(reader)) == [], "the reader uses the oracle"


# ---------------------------------------------------------------------------------------------------------
# The replay
# ---------------------------------------------------------------------------------------------------------


@dataclass
class Prepared:
    calls: list
    roots: dict  # vault key -> the vault's directory
    gkeys: list  # per call: (vault key, the page judged as done)
    ns: dict  # graph key -> its namespace
    vaults: dict = field(default_factory=dict)  # vault key -> the vault read (the oracle side's)


def materialise(calls, blobs, tmp: Path) -> Prepared:
    """INPUT BUILDER. Write each distinct vault of the calls as files, once; name the graph of each vault
    (and of the page judged as done) by a namespace of its own."""
    roots, gkeys, ns = {}, [], {}
    for call in calls:
        vkey = hashlib.sha1(json.dumps(call["files"], sort_keys=True).encode()).hexdigest()
        if vkey not in roots:
            root = tmp / vkey
            for rel, h in call["files"].items():
                p = root / rel
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(blobs[h].encode("utf-8", "surrogateescape"))
            root.mkdir(exist_ok=True)
            roots[vkey] = root
        gkey = (vkey, call["as_done"])
        ns.setdefault(gkey, f"g{len(ns)}:")
        gkeys.append(gkey)
    return Prepared(list(calls), roots, gkeys, ns)


def adapter_graphs(prep: Prepared, build) -> dict:
    """INPUT BUILDER. The input graph of every vault of the calls, by `build` (the adapter's `load`): from a
    vault's directory, the page judged as done and the namespace; nothing else."""
    return {gkey: build(prep.roots[gkey[0]], gkey[1], prep.ns[gkey]) for gkey in prep.ns}


def record_oracle(prep: Prepared, ruled) -> list[list[tuple]]:
    """The findings of SCAT's check functions for each call, for the rules the shapes state. This side uses the
    check context, by design, and runs first (before a stub is installed)."""
    vaults = {vkey: read_vault(root) for vkey, root in prep.roots.items()}
    found = []
    for call, (vkey, _) in zip(prep.calls, prep.gkeys, strict=True):
        vault = vaults[vkey]
        by_path = {p.path: p for p in vault.pages}
        pages = [by_path[p] for p in call["pages"]]
        focus = by_path[call["focus"]] if call["focus"] else None
        as_done = by_path[call["as_done"]] if call["as_done"] else None
        report = checks_run._run(vault, pages, call["whole"], focus, as_done, call["vault_rules"])
        found.append(
            [differential.problem_key(p.to_dict()) for p in report.problems if p.rule in ruled]
        )
    prep.vaults = vaults
    return found


def standin_graphs(prep: Prepared) -> dict:
    """The stand-in's input graphs, L1 to L13 (it calls SCAT's check context; `circularity.md` lists where)."""
    out = {}
    for gkey, ns in prep.ns.items():
        vault = prep.vaults[gkey[0]]
        as_done = next((p for p in vault.pages if p.path == gkey[1]), None) if gkey[1] else None
        out[gkey] = scat_records.records_with_facts(vault, as_done, ns)
    return out


def all_rules() -> set[str]:
    """Every rule the shapes file states: the 31 (the 23 of WP5b and the eight of WP5e-U5). Nothing is left out of the replay."""
    return {
        str(o)
        for o in Graph().parse(SHAPES, format="turtle").objects(None, differential.CONFORM.rule)
    }


RULES = sorted(all_rules())
# The record's ledger: every rule id of the catalogue. The replay tries all but SCAT-RECORDS (the 32nd, judged against
# the record store, which is no part of the graph; `docs/domain-rules.md`, route `function`).
NOT_ON_THE_ENGINE = {"SCAT-RECORDS"}
ON_THE_ENGINE = declared_ids(ROOT / "docs" / "domain-rules.md", "SCAT") - NOT_ON_THE_ENGINE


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


def conform_all(graphs_by_side: dict, prep: Prepared) -> dict:
    """The findings of the shapes over each side's graphs, as keys by namespace, by the differential's own worker.
    All sides go to one pool."""
    workers = max(1, min(worker_cap(), os.cpu_count() or 1))
    jobs, labels = [], []
    for side, graphs in graphs_by_side.items():
        texts = {prep.ns[g]: graph.serialize(format="nt") for g, graph in graphs.items()}
        chunks = [[] for _ in range(workers)]
        for i, ns in enumerate(sorted(texts, key=lambda k: -len(texts[k]))):
            chunks[i % workers].append(texts[ns])
        for chunk in chunks:
            if chunk:
                jobs.append((str(SHAPES), None, chunk))  # no restriction: the 31
                labels.append(side)
    parts = map_in_workers(differential._conform_chunk, jobs, workers=workers, recycle=1)
    keyed = {side: defaultdict(list) for side in graphs_by_side}
    for side, part in zip(labels, parts, strict=True):
        for ns, key in part:
            keyed[side][ns].append(key)
    return keyed


# the facts of `docs/rule-form/loader-facts.md` (L1 to L13) a triple belongs to, by the part of the records it states
L3_TYPES = {"Row", "WellFormedRow", "Cell", "TypeCell", "EndCell", "AccountLink"}
L3_PREDICATES = {"tableRow", "statementName", "tellsNode", "tells", "accountLink"}
L5_TYPES = {"Page", "BodyLink", "AmbiguousName", "Vault"}
L5_PREDICATES = {"path", "name", "vault", "named", "bodyLink", "linkName", "reaches", "rowEnd"}
L5_PREDICATES |= {
    "line",
    "column",
    "inPage",
}  # of a link; of a row or a cell they are L3 (by the subject)
# L7 to L13: by the predicate or class they state, and (the nodes the facts make) by the subject
FACT_PREDICATES = {
    "L7": {"frontmatterErrorLine"},
    "L8": {"hasEntry"},
    "L9": {"configParse", "configKey", "capsKind", "capEntry", "layer", "value"},
    "L10": {
        "tableHeaderLine",
        "tableHeaderColumn",
        "headerCell",
        "separatorCell",
        "cellCount",
        "closed",
        "at",
    },
    "L11": {
        "linkCount",
        "leadText",
        "trailText",
        "linkOf",
        "pos",
        "hopOf",
        "fromLink",
        "toLink",
        "word",
    },
    "L12": {"inNarrative", "inStatement", "hopFrom", "hopTo", "occurrenceIn", "occurrenceOf"},
    "L13": {"oldShapeRemnant"},
}
FACT_CLASSES = {
    "L10": {"HeaderCell", "SeparatorCell"},
    "L11": {"StatementItem", "ItemLink", "Hop"},
    "L12": {"Statement", "ToldHop", "Occurrence"},
}
FACT_SUBJECTS = {  # the kind of node (`urn:scat:<ns><kind>:`) each fact makes
    "cap": "L9",
    "hcell": "L10",
    "scell": "L10",
    "stmt": "L11",
    "slink": "L11",
    "shop": "L11",
    "stat": "L12",
    "thop": "L12",
}


def fact_of(triple) -> str:
    """The loader fact a differing triple belongs to: L1 to L13 of `loader-facts.md`; `unmapped:<p>` when no fact
    says it (and then no expected table can list it, which is the point)."""
    s, p, o = triple
    name = str(p).rsplit("#", 1)[-1]
    kind = (re.match(r"urn:scat:(?:g\d+:)?([a-z]+):", str(s)) or [None, ""])[1]
    kind_o = str(o).rsplit("#", 1)[-1]
    if str(s).startswith("urn:occ:"):
        return "L12"
    if kind in FACT_SUBJECTS:
        return FACT_SUBJECTS[kind]
    for fact, names in FACT_PREDICATES.items():
        if name in names:
            return fact
    for fact, classes in FACT_CLASSES.items():
        if p == RDF.type and kind_o in classes:
            return fact
    if p == SKOS.broader:
        return "L6"
    if isinstance(o, Literal) and o.datatype in (REC.Empty, REC.Structured):
        return "L2"
    if name in {"attribution", "attributionProblem"} or name.startswith("cap_"):
        return "L1"
    if name == "tableMalformed":
        return "L4"
    if kind in {"row", "cell"} or name in L3_PREDICATES or (p == RDF.type and kind_o in L3_TYPES):
        return "L3"
    if name in L5_PREDICATES or (p == RDF.type and kind_o in L5_TYPES):
        return "L5"
    return f"unmapped:{name}"


def classify(oracle: set, standin: set, adapter: set) -> str | None:
    """None when the three agree; else the class of the disagreement (see the module docstring)."""
    if oracle == standin == adapter:
        return None
    if adapter == oracle:
        return STANDIN_DEFECT
    if standin == oracle:
        return LOADER_FACT
    if standin == adapter:
        return SHAPE_DEFECT
    return UNCLASSIFIED


@dataclass
class Replay:
    calls: int = 0
    vaults: int = 0
    graphs: int = 0
    seconds: float = 0.0
    totals: dict = field(
        default_factory=lambda: defaultdict(Counter)
    )  # rule -> oracle, standin, adapter
    mismatches: Counter = field(
        default_factory=Counter
    )  # (class, rule, fact) -> (call, rule) cells
    examples: dict = field(default_factory=lambda: defaultdict(list))
    input_differences: Counter = field(
        default_factory=Counter
    )  # (class, fact, predicate) -> triples
    graphs_differing: int = 0


def compare(prep, oracle, standin, adapter, keyed, ruled) -> Replay:
    out = Replay(calls=len(prep.calls), vaults=len(prep.roots), graphs=len(prep.ns))
    facts = {}  # graph key -> the facts its graphs differ in
    for gkey in prep.ns:
        only_standin = set(standin[gkey]) - set(adapter[gkey])
        only_adapter = set(adapter[gkey]) - set(standin[gkey])
        facts[gkey] = {fact_of(t) for t in (*only_standin, *only_adapter)}
        out.graphs_differing += bool(only_standin or only_adapter)
        for cls, triples in ((LOADER_FACT, only_standin), (STANDIN_DEFECT, only_adapter)):
            for t in triples:
                out.input_differences[(cls, fact_of(t), str(t[1]).rsplit("#", 1)[-1])] += 1
    for n, (call, gkey, found) in enumerate(zip(prep.calls, prep.gkeys, oracle, strict=True)):
        checked = set(call["pages"])
        whole_run = call["vault_rules"]
        if whole_run is None:
            by_path = {p.path: p for p in prep.vaults[gkey[0]].pages}
            whole_run = call["whole"] or any(by_path[c].type_key in NODE_TYPES for c in checked)
        sides = {}
        for side in ("standin", "adapter"):
            sides[side] = [
                k
                for k in keyed[side][prep.ns[gkey]]
                if (differential.vault_level(k) and whole_run)
                or (not differential.vault_level(k) and k[1] in checked)
            ]
        for rule in {k[0] for k in (*found, *sides["standin"], *sides["adapter"])} | ruled:
            o = {k for k in found if k[0] == rule}
            s = {k for k in sides["standin"] if k[0] == rule}
            a = {k for k in sides["adapter"] if k[0] == rule}
            out.totals[rule].update(oracle=len(o), standin=len(s), adapter=len(a))
            cls = classify(o, s, a)
            if cls is not None:
                key = (cls, rule, "+".join(sorted(facts[gkey])) or "none")
                out.mismatches[key] += 1
                if len(out.examples[key]) < 3:
                    out.examples[key].append(n)
    return out


def replay(corpus: dict, calls, tmp: Path, build=scat_vault_adapter.load) -> Replay:
    """The whole replay over `calls` of the corpus, the adapter's builder being `build`."""
    started = time.time()
    ruled = set(RULES)
    prep = materialise(calls, corpus["blobs"], tmp)
    oracle = record_oracle(prep, ruled)  # first: the check functions, before anything else
    standin = standin_graphs(prep)
    adapter = adapter_graphs(prep, build)
    keyed = conform_all({"standin": standin, "adapter": adapter}, prep)
    out = compare(prep, oracle, standin, adapter, keyed, ruled)
    out.seconds = round(time.time() - started, 1)
    return out


def table(result: Replay) -> str:
    rows = [
        (
            f"replay: {result.calls} calls, {result.vaults} vaults, {result.graphs} graphs "
            f"({result.graphs_differing} with an input that differs), {result.seconds} s"
        ),
        f"{'rule':26} {'oracle':>7} {'stand-in':>9} {'adapter':>8}",
    ]
    for rule, c in sorted(result.totals.items()):
        rows.append(f"{rule:26} {c['oracle']:7} {c['standin']:9} {c['adapter']:8}")
    rows.append("mismatches of findings (class, rule, fact: cells of call and rule):")
    rows += [
        f"  {k}: {n}  calls {result.examples[k]}" for k, n in sorted(result.mismatches.items())
    ] or ["  none"]
    rows.append("differences of input (class, fact, predicate: triples):")
    rows += [f"  {k}: {n}" for k, n in sorted(result.input_differences.items())] or ["  none"]
    return "\n".join(rows)


def unlisted(result: Replay) -> tuple[set, set]:
    """(what happened and the tables do not list, what the tables list and did not happen)."""
    seen_findings = set(result.mismatches)
    seen_inputs = {(c, f) for c, f, _ in result.input_differences}
    return (
        (seen_findings - set(EXPECTED_MISMATCHES))
        | (seen_inputs - set(EXPECTED_INPUT_DIFFERENCES)),
        (set(EXPECTED_MISMATCHES) - seen_findings)
        | (set(EXPECTED_INPUT_DIFFERENCES) - seen_inputs),
    )


# The probe vaults of the fast tier: the control; a cap file that is missing, not TOML, not a table, and with a cap
# that is not an integer; front matter that does not parse and one that has the wrong shape; a header with an extra cell;
# a row of too many cells; a vault with every kind of old-shape remnant and one with a bad mode; narratives that tell
# statements (one with a lead and a trail, one with a verb that is no edge type), and a chain that another narrative
# completes (two parts in the narrative that tells it). Each of the eight fires, and each of L7 to L13 is stated.
QUICK = [
    "control",
    "cap-1",
    "cap-2",
    "cap-3",
    "cap-4",
    "fm-parse",
    "fm-shape-2",
    "header-extra-cell@done",
    "row-extra@done",
    "old-all",
    "mode-bad-value",
    "stmt-lead-and-trail",
    "stmt-bad-verb@done",
    "hops-chain-5-gap-told-elsewhere",
]


def read_corpus(path: Path) -> dict:
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture(scope="module")
def corpus():
    """The whole recorded corpus and the whole probe corpus, one list of calls (the blobs are keyed by their hash)."""
    recorded_calls, probes = read_corpus(CORPUS), read_corpus(PROBES)
    return {
        "blobs": {**recorded_calls["blobs"], **probes["blobs"]},
        "calls": [*recorded_calls["calls"], *probes["calls"]],
    }


@pytest.fixture(scope="module")
def quick():
    """The probe vaults of `QUICK`: a corpus of its own."""
    probes = read_corpus(PROBES)
    calls = [c for c in probes["calls"] if c.get("probe") in QUICK]
    assert sorted(c["probe"] for c in calls) == sorted(QUICK), set(QUICK) - {
        c["probe"] for c in calls
    }
    return {"blobs": probes["blobs"], "calls": calls}


@pytest.fixture(scope="module")
def recorded(corpus, tmp_path_factory):
    """The vaults of the corpus, and the oracle's findings for it, recorded before any test installs a stub."""
    prep = materialise(corpus["calls"], corpus["blobs"], tmp_path_factory.mktemp("real-loader"))
    return prep, record_oracle(prep, set(RULES)), set(RULES)


@pytest.fixture(scope="module")
def result(corpus, tmp_path_factory):
    out = replay(corpus, corpus["calls"], tmp_path_factory.mktemp("replay"))
    print("\n" + table(out))
    return out


@pytest.fixture(scope="module")
def quick_result(quick, tmp_path_factory):
    out = replay(quick, quick["calls"], tmp_path_factory.mktemp("quick-replay"))
    print("\n" + table(out))
    return out


@slow
def test_every_mismatch_is_classified_and_listed(result):
    assert result.calls >= 2000 and result.vaults >= 1000
    assert all(cls != UNCLASSIFIED for cls, _, _ in result.mismatches), table(result)
    new, stale = unlisted(result)
    assert not new, f"mismatches the table does not list:\n{table(result)}"
    assert not stale, f"the table lists mismatches that did not happen: {stale}"
    assert all(cls != UNCLASSIFIED for cls, _ in EXPECTED_INPUT_DIFFERENCES)


@slow
def test_the_replay_proves_something(result):
    """A rule that never fires in the corpus proves nothing (as in WP5b R-7). All 31 rules are in the replay."""
    assert set(result.totals) == set(RULES) and set(RULES) == ON_THE_ENGINE
    for rule, c in result.totals.items():
        assert c["oracle"] > 0, f"{rule} never fires in the corpus"
        assert c["standin"] > 0 and c["adapter"] > 0, rule


@slow
def test_the_adapter_answers_the_oracle_where_the_standin_does(result):
    """Where the stand-in is equal to SCAT (all of the corpus, WP5b), so is the adapter, by total counts."""
    for rule, c in result.totals.items():
        if not any(k[1] == rule for k in result.mismatches):
            assert c["oracle"] == c["standin"] == c["adapter"], rule


# ---------------------------------------------------------------------------------------------------------
# The fast tier: the same replay over the quick probes, every rule of the 31 in it
# ---------------------------------------------------------------------------------------------------------


def test_quick_the_replay_covers_all_31_rules_and_the_tables_are_empty(quick_result):
    """No assertion of the slow tier is weakened: the same tables, empty, over a small part of the same corpus."""
    out = quick_result
    assert set(RULES) == ON_THE_ENGINE and set(out.totals) == set(RULES), (
        "a rule is left out of the replay"
    )
    assert not EXPECTED_MISMATCHES and not EXPECTED_INPUT_DIFFERENCES
    new, stale = unlisted(out)
    assert not new and not stale, table(out)
    assert not out.mismatches and not out.input_differences, table(out)
    assert out.graphs_differing == 0, table(out)


def test_quick_the_three_sides_are_equal_for_every_rule_and_the_eight_fire(quick_result):
    for rule, c in quick_result.totals.items():
        assert c["oracle"] == c["standin"] == c["adapter"], (rule, dict(c))
    for rule in differential.EIGHT | {"SCAT-MODE-CONFIG"}:
        c = quick_result.totals[rule]
        assert c["oracle"] > 0 and c["standin"] > 0 and c["adapter"] > 0, f"{rule} never fires"


# the facts L7 to L13 the real loader states, and the predicate of each that the seeded loader drops
SEEDED_FACTS = {
    "L7": [REC.frontmatterErrorLine],
    "L8": [REC.hasEntry],
    "L9": [REC.configParse, REC.capsKind, REC.capEntry],
    "L10": [REC.cellCount, REC.headerCell],
    "L11": [REC.leadText],
    "L12": [REC.hopFrom],
    "L13": [REC.oldShapeRemnant],
}
# the rule each fact is the input of, in the order of the facts
SEEDED_RULES = {
    "L7": "SCAT-FM-PARSE",
    "L8": "SCAT-CAP-CONFIG",
    "L9": "SCAT-CAP-CONFIG",
    "L10": "SCAT-TABLE-ROW",
    "L11": "SCAT-STATEMENT",
    "L12": "SCAT-NARRATIVE-PARTS",
    "L13": "SCAT-OLD-SHAPE",
}


def test_quick_a_fact_l7_to_l13_missing_from_the_real_loader_is_classified_and_not_passed(
    quick, tmp_path
):
    """Seeded: an adapter that drops one fact of each of L7 to L13. The mismatches are classified as a loader fact
    missing, name each fact, and the empty table refuses them."""
    drops = [pred for preds in SEEDED_FACTS.values() for pred in preds]

    def without_facts(root, as_done, ns):
        g = scat_vault_adapter.load(root, as_done, ns)
        for pred in drops:
            g.remove((None, pred, None))
        return g

    out = replay(quick, quick["calls"], tmp_path, build=without_facts)
    assert {c for c, _, _ in out.mismatches} == {LOADER_FACT}, table(out)
    named = {f for _, _, facts in out.mismatches for f in facts.split("+")}
    assert named == set(SEEDED_FACTS), table(out)
    assert {r for _, r, _ in out.mismatches} >= set(SEEDED_RULES.values()), table(out)
    new, _ = unlisted(out)
    assert new, "the table accepted a mismatch it does not list"


def test_the_classifier_names_each_class():
    k = ("r", "f", "w", "error", None, None)
    j = ("r", "g", "w", "error", None, None)
    assert classify({k}, {k}, {k}) is None
    assert classify({k}, {k}, set()) == LOADER_FACT
    assert classify({k}, set(), {k}) == STANDIN_DEFECT
    assert classify({k}, set(), set()) == SHAPE_DEFECT
    assert classify({k}, {j}, set()) == UNCLASSIFIED


@slow
def test_a_fact_missing_from_the_real_loader_is_classified_and_not_passed(corpus, tmp_path):
    """Seeded: an adapter that drops what each body link reaches (L5). The first calls of the corpus are replayed;
    the mismatches must be named as a loader fact missing, with the fact, and the empty table must refuse them."""

    def without_reaches(root, as_done, ns):
        g = scat_vault_adapter.load(root, as_done, ns)
        for link in list(g.subjects(RDF.type, REC.BodyLink)):
            g.remove((link, REC.reaches, None))
        return g

    out = replay(corpus, corpus["calls"][:300], tmp_path, build=without_reaches)
    assert out.mismatches, "the seeded defect changed no finding in the calls replayed"
    assert {c for c, _, _ in out.mismatches} == {LOADER_FACT}, table(out)
    assert {f for _, _, f in out.mismatches} == {"L5"}, table(out)
    new, _ = unlisted(out)
    assert new, "the table accepted a mismatch it does not list"


# ---------------------------------------------------------------------------------------------------------
# R-18: the whole input graph is built for every vault of the corpus with the check context unable to exist
# ---------------------------------------------------------------------------------------------------------


def refuse(*_a, **_k):
    raise AssertionError("SCAT's check context was constructed while the input graph was built")


def tiny_vault(tmp_path: Path):
    """A vault of one page and its configuration, written for the cheap tests."""
    (tmp_path / "scat.toml").write_text('attribution = "optional"\n')
    (tmp_path / "concern").mkdir()
    (tmp_path / "concern" / "safe.md").write_text(
        "---\ntype: concern\nstatus: draft\ntitle: Safe\n---\nbody\n"
    )
    return read_vault(tmp_path)


def test_no_oracle_input_the_stub_stops_the_standin(tmp_path, monkeypatch):
    """Control: with `Ctx` stubbed, the stand-in cannot build a graph (it is the oracle's input); so the stub is live."""
    monkeypatch.setattr(Ctx, "__init__", refuse)
    vault = tiny_vault(tmp_path)
    with pytest.raises(AssertionError, match="check context was constructed"):
        scat_records.records(vault, None, "g0:")


@slow
def test_no_oracle_input_the_graph_is_built_without_the_check_context(recorded, monkeypatch):
    prep, oracle, _ruled = recorded
    assert oracle and any(oracle), "the oracle's findings are recorded before the stub is installed"
    monkeypatch.setattr(Ctx, "__init__", refuse)
    graphs = adapter_graphs(prep, scat_vault_adapter.load)
    assert len(graphs) == len(prep.ns) >= 1000
    assert all(len(g) > 0 for g in graphs.values())
    # the findings recorded before are untouched by it
    assert sum(len(f) for f in oracle) > 0


def test_quick_no_oracle_input_the_quick_probes_are_built_without_the_check_context(
    quick, tmp_path, monkeypatch
):
    """The fast tier's version of the stub test: the adapter's graphs, L1 to L13, of the quick probe vaults, with
    `Ctx` unable to exist."""
    prep = materialise(quick["calls"], quick["blobs"], tmp_path)
    monkeypatch.setattr(Ctx, "__init__", refuse)
    graphs = adapter_graphs(prep, scat_vault_adapter.load)
    assert len(graphs) == len(prep.ns) >= len(QUICK)
    assert all(len(g) > 0 for g in graphs.values())
    assert any(len(list(g.subjects(RDF.type, REC.Occurrence))) for g in graphs.values()), (
        "the facts of L12 are built"
    )


def test_no_oracle_input_the_stub_leaves_the_check_context_whole(tmp_path):
    """The stub is undone with its test (a patched `__new__` once broke SCAT's own `Ctx` for the tests after)."""
    vault = tiny_vault(tmp_path)
    assert Ctx(vault).vault is vault
