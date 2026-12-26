"""WP5b U4: replay the corpus through SCAT's check functions and through the shapes, and compare (R-7).

Runs in SCAT's environment (it imports `scat_tools`), by `tests/domain/test_differential.py`:

    uv run --frozen --package scat-tools python tests/domain/scat_differential.py CORPUS SHAPES OUT.json --scratch DIR

For every recorded call of the checks (a vault as its files stood, the pages checked, the page judged as done):
the problems SCAT's functions return, and the findings the adapter returns for the shapes over the graph of the
vault's records. A finding is compared by (rule id, file, location, severity), location being the `where` text
and the line and column the problem names. Only the rules the shapes file states are compared; the shapes run
once for a vault (and for each page judged as done), and a call keeps the findings of the pages it checked.

WP5e-U5 adds: the eight rules of `docs/rule-form/classification.md` (they are compared whether or not the shapes
file states them yet, so a missing shape shows as a difference), the loader facts L7 to L13 in the graph
(`scat_stand_in.records_with_facts`), and multiplicity: a finding is counted as many times as SCAT's problem says
(`repeat`) and as many times as the shapes report it, and the report lists, for every rule, the calls where the two
counts differ. Options:

    --only R1,R2   compare only those rules, and run only the shapes that state them
    --seed N1,N2   run with seeded defects in a scratch copy of loader facts (`FACT_SEEDS`), to show the comparison fails
    --scratch DIR  write the corpus's vaults under DIR (the test's `tmp_path`); without it, in a temporary folder
                   removed when the run ends

    uv run --frozen --package scat-tools python tests/domain/scat_differential.py CORPUS SHAPES OUT.json [options]
"""

import argparse
import contextlib
import gzip
import hashlib
import json
import os
import sys
import tempfile
import time
from collections import Counter, defaultdict
from pathlib import Path

import scat_stand_in
from rdflib import BNode, Graph, Literal, URIRef
from rdflib.namespace import SH
from scat_tools.checks import run as checks_run
from scat_tools.checks.ctx import NODE_TYPES
from scat_tools.checks.problem import REGISTRY
from scat_tools.vault import read_vault

from byoo.domain import CONFORM, conform

if __name__ == "__main__":  # run as a program: pytest's `pythonpath` does not reach it
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "support"))

from pool_support import WorkerMap, worker_cap

TIERS = {SH.Violation: "error", SH.Warning: "warning"}
VAULT_FILE = "scat.toml"
# the eight rules of WP5e (docs/rule-form/classification.md): compared even where the shapes file does not state them
EIGHT = frozenset(
    {
        "SCAT-CAP-CONFIG",
        "SCAT-FM-PARSE",
        "SCAT-FM-SHAPE",
        "SCAT-NARRATIVE-PARTS",
        "SCAT-OLD-SHAPE",
        "SCAT-STATEMENT",
        "SCAT-TABLE-HEADER",
        "SCAT-TABLE-ROW",
    }
)


def page_path(iri) -> str:
    _, kind, tail = scat_stand_in.decode(iri)
    assert kind == "page", iri
    return tail


def where_of(finding, graph) -> tuple:
    """(file, where, line, column) of a finding, as the problem of that rule states it: the record is a page and
    the finding is about one of its fields."""
    return (page_path(finding.record), f"field `{finding.place}`", None, None)


def vault_where(finding, graph):
    return (VAULT_FILE, f"field `{finding.place}`", None, None)


def link_where(finding, graph):
    """A finding on a link of a body: the page it is in, the name it names, the line it is on."""
    node = URIRef(finding.record)
    page = graph.value(node, scat_stand_in.REC.inPage)
    path = page_path(page)
    return (
        path,
        f"link [[{graph.value(node, scat_stand_in.REC.linkName)}]]",
        int(graph.value(node, scat_stand_in.REC.line)),
        None,
    )


def cell_where(finding, graph):
    """A finding on a cell of a row: the page, `row n cell `holds``, the cell's line and column."""
    node = URIRef(finding.record)
    rec = scat_stand_in.REC
    row = graph.value(node, rec.inRow)
    holds = str(graph.value(node, rec.holds)).replace("edge-type", "type")
    return (
        page_path(graph.value(node, rec.inPage)),
        f"row {graph.value(row, rec.n)} cell `{holds}`",
        int(graph.value(node, rec.line)),
        int(graph.value(node, rec.column)),
    )


def row_where(finding, graph):
    node = URIRef(finding.record)
    rec = scat_stand_in.REC
    return (
        page_path(graph.value(node, rec.inPage)),
        f"row {graph.value(node, rec.n)}",
        int(graph.value(node, rec.line)),
        int(graph.value(node, rec.column)),
    )


def link_column_where(finding, graph):
    file, where, line, _ = link_where(finding, graph)
    return (file, where, line, int(graph.value(URIRef(finding.record), scat_stand_in.REC.column)))


def table_where(finding, graph):
    return (page_path(finding.record), "table", None, None)


def frontmatter_where(finding, graph):
    return (page_path(finding.record), "frontmatter", None, None)


def body_where(finding, graph):
    return (page_path(finding.record), "body", None, None)


def fm_parse_where(finding, graph):
    """The page and the line the parser named (L7), when it named one."""
    node = URIRef(finding.record)
    line = graph.value(node, scat_stand_in.REC.frontmatterErrorLine)
    return (page_path(finding.record), "frontmatter", int(line) if line is not None else None, None)


def old_shape_where(finding, graph):
    """SCAT-OLD-SHAPE: the one finding for the vault (`vault shape`), or a narrative's old key."""
    _, kind, _ = scat_stand_in.decode(finding.record)
    if kind == "vault":
        return (VAULT_FILE, "vault shape", None, None)
    return where_of(finding, graph)


def table_header_where(finding, graph):
    """SCAT-TABLE-HEADER: the page, `table header`, and the header's line and column (L10)."""
    node, rec = URIRef(finding.record), scat_stand_in.REC
    return (
        page_path(finding.record),
        "table header",
        int(graph.value(node, rec.tableHeaderLine)),
        int(graph.value(node, rec.tableHeaderColumn)),
    )


def item_where(finding, graph):
    """SCAT-STATEMENT: the page of the item, `statement`, the item's line (L11), column 1."""
    node, rec = URIRef(finding.record), scat_stand_in.REC
    return (
        page_path(graph.value(node, rec.inPage)),
        "statement",
        int(graph.value(node, rec.line)),
        1,
    )


def parts_where(finding, graph):
    """SCAT-NARRATIVE-PARTS: the narrative, `statements`, the line of the first statement of the second part (the
    focus node of the shape is that statement, L12), column 1."""
    node, rec = URIRef(finding.record), scat_stand_in.REC
    return (
        page_path(graph.value(node, rec.inNarrative)),
        "statements",
        int(graph.value(node, rec.line)),
        1,
    )


# rule id -> where a finding of that rule is: (file, where, line, column) from the finding and the graph
LOCATION = {
    "SCAT-MODE-CONFIG": vault_where,
    "SCAT-CAP": vault_where,
    "SCAT-CAP-CONFIG": vault_where,
    "SCAT-FM-PARSE": fm_parse_where,
    "SCAT-OLD-SHAPE": old_shape_where,
    "SCAT-TABLE-HEADER": table_header_where,
    "SCAT-TABLE-ROW": row_where,
    "SCAT-STATEMENT": item_where,
    "SCAT-NARRATIVE-PARTS": parts_where,
    "SCAT-LINK-DANGLING-BODY": link_where,
    "SCAT-NAME": frontmatter_where,
    "SCAT-UNCODED": body_where,
    "SCAT-TABLE-TYPE": cell_where,
    "SCAT-END-NOLINK": cell_where,
    "SCAT-END-NOPAGE": cell_where,
    "SCAT-END-NOTNODE": cell_where,
    "SCAT-TABLE-LAYERS": row_where,
    "SCAT-LINK-NOTINTABLE": link_column_where,
    "SCAT-NOEDGES": table_where,
}
VAULT_RULES = {
    "SCAT-MODE-CONFIG",
    "SCAT-CAP",
    "SCAT-CAP-CONFIG",
}  # the rules that run at vault scope (`checks/ctx.py` VAULT_RULES); SCAT-OLD-SHAPE is both (see `vault_level`)


def vault_level(key) -> bool:
    """A finding that SCAT makes only when the vault rules run: a vault rule's, or SCAT-OLD-SHAPE's on `scat.toml`
    (its other variant, a narrative's old key, is a page rule)."""
    return key[0] in VAULT_RULES or key[1] == VAULT_FILE


# seeded defects in a scratch copy of a loader fact (R-8): each edits the records graph of a vault after the loader
# stated it, and the comparison must then fail for the rule named
def _seed_drop_invalid_toml(g):
    g.remove((None, scat_stand_in.REC.configParse, Literal("invalid")))


def _seed_front_matter_line(g):
    for s_, _, o in list(g.triples((None, scat_stand_in.REC.frontmatterErrorLine, None))):
        g.set((s_, scat_stand_in.REC.frontmatterErrorLine, Literal(int(o) + 1)))


def _seed_drop_attribution_problem(g):
    g.remove((None, scat_stand_in.REC.attributionProblem, None))


def _seed_cell_count(g):
    for s_, _, o in list(g.triples((None, scat_stand_in.REC.cellCount, None))):
        g.set((s_, scat_stand_in.REC.cellCount, Literal(int(o) + 1)))


def _seed_drop_old_folder_remnant(g):
    g.remove((None, scat_stand_in.REC.oldShapeRemnant, Literal("folder")))


def _seed_unscoped_occurrences(g):
    """Each end of a hop is the page itself, not the page as one narrative tells it: a path leaves the narrative."""
    rec = scat_stand_in.REC
    for pred in (rec.hopFrom, rec.hopTo):
        for hop, _, occ in list(g.triples((None, pred, None))):
            g.set((hop, pred, g.value(occ, rec.occurrenceOf)))


def _seed_statement_links_blind(g):
    g.remove((None, scat_stand_in.REC.leadText, None))


FACT_SEEDS = {
    "relay-config-parse-dropped": ("SCAT-CAP-CONFIG", _seed_drop_invalid_toml),
    "relay-front-matter-line-off": ("SCAT-FM-PARSE", _seed_front_matter_line),
    "relay-attribution-problem-dropped": ("SCAT-MODE-CONFIG", _seed_drop_attribution_problem),
    "fact-cell-count-off": ("SCAT-TABLE-ROW", _seed_cell_count),
    "fact-old-folder-remnant-dropped": ("SCAT-OLD-SHAPE", _seed_drop_old_folder_remnant),
    "fact-occurrences-unscoped": ("SCAT-NARRATIVE-PARTS", _seed_unscoped_occurrences),
    "fact-statement-lead-text-dropped": ("SCAT-STATEMENT", _seed_statement_links_blind),
}


def shape_key(f, graph) -> tuple:
    file, where, line, col = LOCATION.get(f.rule, where_of)(f, graph)
    return (f.rule, file, where, f.tier, line, col)


def problem_key(p) -> tuple:
    return (p["rule"], p["file"], p["where"], p["severity"], p["line"], p["column"])


def restrict(shapes: Graph, rules: set[str]) -> Graph:
    """The shapes graph without the shapes of any rule but `rules` (a top-level shape names its rule)."""
    for top in list(shapes.subjects(CONFORM.rule, None)):
        if str(shapes.value(top, CONFORM.rule)) in rules:
            continue
        todo = [top]
        while todo:
            n = todo.pop()
            todo += [o for o in shapes.objects(n, None) if isinstance(o, BNode)]
            shapes.remove((n, None, None))
    return shapes


def _conform_chunk(args):
    """In a worker: the findings of the shapes over the records of some vaults, as keys by namespace."""
    if (
        len(args) == 2
    ):  # the form tests/domain/test_real_loader.py calls it in: no restriction of the shapes
        args = (args[0], None, args[1])
    shapes_path, only, texts = args
    data = Graph()
    for text in texts:
        data.parse(data=text, format="nt")
    shapes = Graph().parse(shapes_path, format="turtle")
    if only:
        restrict(shapes, only)
    found = conform(data, shapes, registry=REGISTRY, tiers=TIERS)
    return [(scat_stand_in.decode(f.record)[0], shape_key(f, data)) for f in found]


def main(corpus_path, shapes_path, out_path, only=None, seed=None, *, scratch):
    """Replay the corpus and write the report to `out_path`; the vaults are written under the folder `scratch`."""
    started = time.time()
    with gzip.open(corpus_path, "rt", encoding="utf-8") as f:
        corpus = json.load(f)
    blobs, calls = corpus["blobs"], corpus["calls"]
    shapes = Graph().parse(shapes_path, format="turtle")
    ruled = {str(o) for o in shapes.objects(None, CONFORM.rule)} | EIGHT
    if only:
        ruled &= only
    tmp = Path(scratch)
    tmp.mkdir(parents=True, exist_ok=True)
    vaults = {}
    stats = defaultdict(
        lambda: {
            "calls": 0,
            "oracle": 0,
            "shape": 0,
            "oracle_dups": 0,
            "oracle_n": 0,
            "shape_n": 0,
            "mismatches": [],
            "mult_mismatches": [],
        }
    )
    probes = {}  # a call that names itself ("probe"): rule -> (SCAT's findings, the shapes'), for the eight
    prepared = []  # (call index, call, graph key, pages)
    graphs = {}  # graph key -> its namespace
    texts = {}  # namespace -> the records of that vault as N-Triples
    for n, call in enumerate(calls):
        vkey = hashlib.sha1(json.dumps(call["files"], sort_keys=True).encode()).hexdigest()
        if vkey not in vaults:
            root = tmp / vkey
            for rel, h in call["files"].items():
                p = root / rel
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(blobs[h].encode("utf-8", "surrogateescape"))
            root.mkdir(exist_ok=True)
            vaults[vkey] = read_vault(root)
        vault = vaults[vkey]
        by_path = {p.path: p for p in vault.pages}
        pages = [by_path[p] for p in call["pages"]]
        as_done = by_path[call["as_done"]] if call["as_done"] else None
        gkey = (vkey, call["as_done"])
        if (
            gkey not in graphs
        ):  # the records of each distinct vault go in one graph, each under its own namespace
            graphs[gkey] = f"g{len(graphs)}:"
            records = scat_stand_in.records_with_facts(vault, as_done, graphs[gkey])
            for name in seed or ():
                FACT_SEEDS[name][1](records)
            texts[graphs[gkey]] = records.serialize(format="nt")
        prepared.append((n, call, gkey, pages))
    workers = max(1, min(worker_cap(), os.cpu_count() or 1))
    chunks = [[] for _ in range(workers)]
    for i, ns in enumerate(sorted(texts, key=lambda k: -len(texts[k]))):
        chunks[i % workers].append(texts[ns])  # the largest first, dealt round the workers
    jobs = [(str(shapes_path), only, c) for c in chunks if c]
    # the shapes run in the workers while this process runs the check functions
    with WorkerMap(_conform_chunk, jobs, workers=workers, recycle=1) as pending:
        oracles = []
        for n, call, gkey, pages in prepared:
            vault = vaults[gkey[0]]
            by_path = {p.path: p for p in vault.pages}
            focus = by_path[call["focus"]] if call["focus"] else None
            as_done = by_path[call["as_done"]] if call["as_done"] else None
            report = checks_run._run(
                vault, pages, call["whole"], focus, as_done, call["vault_rules"]
            )
            # each problem, once for each identical message it stands for (`repeat`)
            oracles.append(
                [
                    (problem_key(d), d["repeat"])
                    for d in (p.to_dict() for p in report.problems if p.rule in ruled)
                ]
            )
        keyed = defaultdict(list)  # namespace -> keys of the findings of that vault
        for part in pending.get():
            for ns, key in part:
                keyed[ns].append(key)
    for (n, call, gkey, pages), oracle_rep in zip(prepared, oracles, strict=True):
        oracle = [k for k, _ in oracle_rep]
        oracle_multi = Counter()
        for k, repeat in oracle_rep:
            oracle_multi[k] += repeat
        checked = set(call["pages"])
        whole_run = call["vault_rules"]
        if whole_run is None:
            whole_run = call["whole"] or any(p.type_key in NODE_TYPES for p in pages)
        shape = [
            k
            for k in keyed[graphs[gkey]]
            if k[0] in ruled
            and ((vault_level(k) and whole_run) or (not vault_level(k) and k[1] in checked))
        ]
        o, s = Counter(oracle), Counter(shape)
        for rule in {k[0] for k in (*oracle, *shape)} | ruled:
            st = stats[rule]
            ok = {k for k in o if k[0] == rule}
            sk = {k for k in s if k[0] == rule}
            st["calls"] += 1
            st["oracle"] += len(ok)
            st["shape"] += len(sk)
            st["oracle_dups"] += sum(1 for k in ok if sum(1 for q in oracle if q == k) > 1)
            om = {k: c for k, c in oracle_multi.items() if k[0] == rule}
            sm = {k: c for k, c in s.items() if k[0] == rule}
            st["oracle_n"] += sum(om.values())
            st["shape_n"] += sum(sm.values())
            if ok != sk and len(st["mismatches"]) < 5:
                st["mismatches"].append(
                    {
                        "call": n,
                        "oracle_only": sorted(map(list, ok - sk), key=str),
                        "shape_only": sorted(map(list, sk - ok), key=str),
                    }
                )
            if ok != sk:
                st["mismatch_calls"] = st.get("mismatch_calls", 0) + 1
            if call.get("probe") and rule in EIGHT:
                probes.setdefault(call["probe"], {})[rule] = {
                    "oracle": sum(om.values()),
                    "shape": sum(sm.values()),
                    "equal": om == sm,
                }
            if om != sm:
                st["mult_mismatch_calls"] = st.get("mult_mismatch_calls", 0) + 1
                if len(st["mult_mismatches"]) < 5:
                    st["mult_mismatches"].append(
                        {
                            "call": n,
                            "oracle": sorted(([*k, c] for k, c in om.items()), key=str),
                            "shape": sorted(([*k, c] for k, c in sm.items()), key=str),
                        }
                    )
    out = {
        "calls": len(calls),
        "vaults": len(vaults),
        "graphs": len(graphs),
        "seconds": round(time.time() - started, 1),
        "rules": stats,
        "probes": probes,
    }
    Path(out_path).write_text(json.dumps(out, indent=1, default=list))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("corpus")
    ap.add_argument("shapes")
    ap.add_argument("out")
    ap.add_argument("--only", default="", help="comma-separated rule ids: compare only these")
    ap.add_argument("--seed", default="", help="comma-separated names of FACT_SEEDS to apply")
    ap.add_argument("--scratch", help="the folder the vaults are written in (else a temporary one)")
    a = ap.parse_args()
    seeds = [n for n in a.seed.split(",") if n]
    unknown = [n for n in seeds if n not in FACT_SEEDS]
    if unknown:
        ap.error(f"no such fact seed: {unknown}; they are {sorted(FACT_SEEDS)}")
    with (
        contextlib.nullcontext(a.scratch)
        if a.scratch
        else tempfile.TemporaryDirectory(prefix="differential-")
    ) as scratch:
        main(
            a.corpus,
            a.shapes,
            a.out,
            {r for r in a.only.split(",") if r} or None,
            seeds,
            scratch=scratch,
        )
