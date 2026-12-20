"""WP5b U4: replay the corpus through SCAT's check functions and through the shapes, and compare (R-7).

Runs in SCAT's environment (it imports `scat_tools`), by `tests/domain/test_differential.py`:

    uv run --frozen --package scat-tools python tests/domain/scat_differential.py CORPUS SHAPES OUT.json

For every recorded call of the checks (a vault as its files stood, the pages checked, the page judged as done):
the problems SCAT's functions return, and the findings the adapter returns for the shapes over the graph of the
vault's records. A finding is compared by (rule id, file, location, severity), location being the `where` text
and the line and column the problem names. Only the rules the shapes file states are compared; the shapes run
once for a vault (and for each page judged as done), and a call keeps the findings of the pages it checked.
"""

import gzip
import hashlib
import json
import multiprocessing
import os
import sys
import tempfile
import time
from collections import Counter, defaultdict
from pathlib import Path

import scat_records
from rdflib import Graph, URIRef
from rdflib.namespace import SH
from scat_tools.checks import run as checks_run
from scat_tools.checks.ctx import NODE_TYPES
from scat_tools.checks.problem import REGISTRY
from scat_tools.vault import read_vault

from byoo.domain import CONFORM, conform

TIERS = {SH.Violation: "error", SH.Warning: "warning"}
VAULT_FILE = "scat.toml"


def page_path(iri) -> str:
    _, kind, tail = scat_records.decode(iri)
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
    page = graph.value(node, scat_records.REC.inPage)
    path = page_path(page)
    return (
        path,
        f"link [[{graph.value(node, scat_records.REC.linkName)}]]",
        int(graph.value(node, scat_records.REC.line)),
        None,
    )


def cell_where(finding, graph):
    """A finding on a cell of a row: the page, `row n cell `holds``, the cell's line and column."""
    node = URIRef(finding.record)
    rec = scat_records.REC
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
    rec = scat_records.REC
    return (
        page_path(graph.value(node, rec.inPage)),
        f"row {graph.value(node, rec.n)}",
        int(graph.value(node, rec.line)),
        int(graph.value(node, rec.column)),
    )


def link_column_where(finding, graph):
    file, where, line, _ = link_where(finding, graph)
    return (file, where, line, int(graph.value(URIRef(finding.record), scat_records.REC.column)))


def table_where(finding, graph):
    return (page_path(finding.record), "table", None, None)


def frontmatter_where(finding, graph):
    return (page_path(finding.record), "frontmatter", None, None)


def body_where(finding, graph):
    return (page_path(finding.record), "body", None, None)


# rule id -> where a finding of that rule is: (file, where, line, column) from the finding and the graph
LOCATION = {
    "SCAT-MODE-CONFIG": vault_where,
    "SCAT-CAP": vault_where,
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
}  # the rules that run at vault scope (`checks/ctx.py` VAULT_RULES)


def shape_key(f, graph) -> tuple:
    file, where, line, col = LOCATION.get(f.rule, where_of)(f, graph)
    return (f.rule, file, where, f.tier, line, col)


def problem_key(p) -> tuple:
    return (p["rule"], p["file"], p["where"], p["severity"], p["line"], p["column"])


def _conform_chunk(args):
    """In a worker: the findings of the shapes over the records of some vaults, as keys by namespace."""
    shapes_path, texts = args
    data = Graph()
    for text in texts:
        data.parse(data=text, format="nt")
    shapes = Graph().parse(shapes_path, format="turtle")
    found = conform(data, shapes, registry=REGISTRY, tiers=TIERS)
    return [(scat_records.decode(f.record)[0], shape_key(f, data)) for f in found]


def main(corpus_path, shapes_path, out_path):
    started = time.time()
    with gzip.open(corpus_path, "rt", encoding="utf-8") as f:
        corpus = json.load(f)
    blobs, calls = corpus["blobs"], corpus["calls"]
    shapes = Graph().parse(shapes_path, format="turtle")
    ruled = {str(o) for o in shapes.objects(None, CONFORM.rule)}
    tmp = Path(tempfile.mkdtemp(prefix="differential-"))
    vaults = {}
    stats = defaultdict(
        lambda: {"calls": 0, "oracle": 0, "shape": 0, "oracle_dups": 0, "mismatches": []}
    )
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
            texts[graphs[gkey]] = scat_records.records(vault, as_done, graphs[gkey]).serialize(
                format="nt"
            )
        prepared.append((n, call, gkey, pages))
    workers = max(1, min(8, os.cpu_count() or 1))
    chunks = [[] for _ in range(workers)]
    for i, ns in enumerate(sorted(texts, key=lambda k: -len(texts[k]))):
        chunks[i % workers].append(texts[ns])  # the largest first, dealt round the workers
    with multiprocessing.get_context("fork").Pool(workers) as pool:
        # the shapes run in the workers while this process runs the check functions
        pending = pool.map_async(_conform_chunk, [(str(shapes_path), c) for c in chunks if c])
        oracles = []
        for n, call, gkey, pages in prepared:
            vault = vaults[gkey[0]]
            by_path = {p.path: p for p in vault.pages}
            focus = by_path[call["focus"]] if call["focus"] else None
            as_done = by_path[call["as_done"]] if call["as_done"] else None
            report = checks_run._run(
                vault, pages, call["whole"], focus, as_done, call["vault_rules"]
            )
            oracles.append([problem_key(p.to_dict()) for p in report.problems if p.rule in ruled])
        keyed = defaultdict(list)  # namespace -> keys of the findings of that vault
        for part in pending.get():
            for ns, key in part:
                keyed[ns].append(key)
    for (n, call, gkey, pages), oracle in zip(prepared, oracles, strict=True):
        checked = set(call["pages"])
        whole_run = call["vault_rules"]
        if whole_run is None:
            whole_run = call["whole"] or any(p.type_key in NODE_TYPES for p in pages)
        shape = [
            k
            for k in keyed[graphs[gkey]]
            if (k[0] in VAULT_RULES and whole_run) or (k[0] not in VAULT_RULES and k[1] in checked)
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
    out = {
        "calls": len(calls),
        "vaults": len(vaults),
        "graphs": len(graphs),
        "seconds": round(time.time() - started, 1),
        "rules": stats,
    }
    Path(out_path).write_text(json.dumps(out, indent=1, default=list))


if __name__ == "__main__":
    main(*sys.argv[1:4])
