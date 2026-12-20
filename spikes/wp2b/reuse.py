"""WP2b reuse probe (R-8): what exists that a pages <-> Turtle converter could reuse.

    uv run --with rdflib --with pydantic --with pyyaml python spikes/wp2b/reuse.py

Probes rdflib (Turtle serializer, canonicalisation), scat_tools (rdf.export_rdf, export.export_edges,
vault.read_vault) and ant-rdf's serialize.write_turtle. Each probe runs 5 times, each time in a fresh
process with a different PYTHONHASHSEED, and prints the sha256 of what it emitted. One distinct hash
means byte-deterministic across processes. scat-tools and ant-rdf are read and run, never changed;
output goes to a scratch directory outside the repository. Prints plain lines; exits 0 unless the
probe itself could not run.
"""

import hashlib
import importlib.metadata
import json
import os
import random
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCAT_SRC = ROOT / "packages" / "scat-tools" / "src"
ANT_REPO = Path(os.environ.get("ANT_RDF", "/Users/z/Documents/GitHub/ant-rdf"))
SEEDS = (0, 1, 2, 3, 4242)
VAULTS = {
    "examples(contracts)": "packages/scat-tools/contracts/examples",
    "spike(20)": "packages/scat-tools/research/toolchain/spike/vault",
    "koi(36)": "packages/scat-tools/research/range/koi/vault",
    "node-pages(210)": "packages/scat-tools/research/node-pages/vault",
}


def _run(cmd, **kw):
    return subprocess.run(cmd, check=False, **kw)


def sha(data: bytes | str) -> str:
    if isinstance(data, str):
        data = data.encode("utf-8")
    return hashlib.sha256(data).hexdigest()[:16]


# ---------------------------------------------------------------- workers (one fresh process each)


def _canon_hash(g) -> str:
    from rdflib.compare import to_canonical_graph

    lines = sorted(to_canonical_graph(g).serialize(format="nt").splitlines())
    return sha("\n".join(lines))


def w_rdflib_iri(run: int) -> dict:
    """Plain IRI graph, triples added in a run-dependent order."""
    from rdflib import Graph, Literal, Namespace
    from rdflib.namespace import RDF, RDFS

    ex = Namespace("urn:ex:")
    triples = []
    for i in range(60):
        triples.append((ex[f"n{i}"], RDF.type, ex.Node))
        triples.append((ex[f"n{i}"], RDFS.label, Literal(f"node {i}")))
        triples.append((ex[f"n{i}"], ex.holds, ex[f"n{(i * 7) % 60}"]))
    random.Random(run).shuffle(triples)
    g = Graph()
    g.bind("ex", ex)
    for t in triples:
        g.add(t)
    return {"raw": sha(g.serialize(format="turtle")), "canon": _canon_hash(g), "triples": len(g)}


def w_rdflib_bnode(run: int) -> dict:
    """Graph with blank nodes and rdf:List collections (the shape SCAT's statements use)."""
    from rdflib import BNode, Graph, Literal, Namespace
    from rdflib.collection import Collection

    ex = Namespace("urn:ex:")
    g = Graph()
    g.bind("ex", ex)
    for i in range(12):
        st = ex[f"st/{i}"]
        nodes = BNode()
        Collection(g, nodes, [ex[f"n{j}"] for j in range(i % 4 + 2)])
        g.add((st, ex.pathNodes, nodes))
        r = BNode()
        g.add((r, ex.source, st))
        g.add((r, ex.note, Literal(f"telling {i}")))
    return {"raw": sha(g.serialize(format="turtle")), "canon": _canon_hash(g), "triples": len(g)}


def w_rdflib_reserialize(run: int) -> dict:
    """Parse a Turtle file (the output of export_rdf on the 20-page vault) and serialize it again."""
    sys.path.insert(0, str(SCAT_SRC))
    from rdflib import Graph
    from scat_tools import rdf

    with tempfile.TemporaryDirectory() as d:
        out = Path(d) / "a.ttl"
        rdf.export_rdf(out, root=ROOT / VAULTS["spike(20)"])
        first = out.read_text(encoding="utf-8")
        g = Graph().parse(data=first, format="turtle")
        second = g.serialize(format="turtle")
    return {"raw": sha(second), "same_as_input": int(first == second), "triples": len(g)}


def w_scat_export_rdf(vault: str) -> dict:
    sys.path.insert(0, str(SCAT_SRC))
    from rdflib import Graph
    from scat_tools import rdf

    with tempfile.TemporaryDirectory() as d:
        out = Path(d) / "g.ttl"
        n = rdf.export_rdf(out, root=ROOT / VAULTS[vault])
        data = out.read_bytes()
        canon = _canon_hash(Graph().parse(data=data.decode(), format="turtle"))
    return {"raw": sha(data), "canon": canon, "triples": n, "bytes": len(data)}


def w_scat_export_edges(vault: str) -> dict:
    sys.path.insert(0, str(SCAT_SRC))
    from scat_tools import export

    with tempfile.TemporaryDirectory() as d:
        res = export.export_edges(Path(d) / "t", root=ROOT / VAULTS[vault])
        files = sorted((Path(d) / "t").glob("*")) if (Path(d) / "t").exists() else []
        blob = b"".join(f.name.encode() + f.read_bytes() for f in files)
    refused = len(res.refused) if hasattr(res, "refused") else -1
    return {"raw": sha(blob), "files": len(files), "refused": refused}


def w_scat_read_vault(vault: str) -> dict:
    sys.path.insert(0, str(SCAT_SRC))
    from scat_tools.vault import read_vault

    v = read_vault(ROOT / VAULTS[vault])
    rows = [
        (
            p.path,
            p.name,
            json.dumps(p.fields, sort_keys=True, default=str),
            p.body,
            [(lk.target, lk.line, lk.column) for lk in p.body_links],
        )
        for p in v.pages
    ]
    keys = sum(len(p.fields) for p in v.pages)
    return {"raw": sha(json.dumps(rows, default=str)), "pages": len(v.pages), "fields": keys}


def _ant_dataset():
    sys.path.insert(0, str(ANT_REPO / "src"))
    from ant_rdf import serialize
    from ant_rdf.models import Actant, Network

    objs = [
        Actant(
            iri=f"http://example.org/a{i}",
            label=f"a{i}",
            description=f"actant {i}",
            case="c",
            participates_in=[f"http://example.org/n{j}" for j in range(3, 0, -1)],
        )
        for i in range(10)
    ] + [Network(iri="http://example.org/n1", label="n1", description="network", case="c")]
    return serialize, objs


def w_ant_write_turtle(run: int) -> dict:
    serialize, objs = _ant_dataset()
    random.Random(run).shuffle(objs)
    ds = serialize.build_dataset(*objs)
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "o.ttl"
        serialize.write_turtle(ds, p)
        data = p.read_bytes()
    return {"raw": sha(data), "triples": len(ds.default_graph), "bytes": len(data)}


def w_ant_reserialize(run: int) -> dict:
    """Parse ant-rdf's committed store file and write it through write_turtle."""
    serialize, _ = _ant_dataset()
    from ant_rdf.graph import new_dataset

    src = ANT_REPO / "instances" / "shared" / "practices.ttl"
    ds = new_dataset()
    ds.default_graph.parse(src, format="turtle")
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "o.ttl"
        serialize.write_turtle(ds, p)
        data = p.read_bytes()
    return {
        "raw": sha(data),
        "same_as_committed": int(data == src.read_bytes()),
        "triples": len(ds.default_graph),
    }


def w_versions(_: str) -> dict:
    out = {"python": sys.version.split()[0]}
    for m in ("rdflib", "pydantic", "PyYAML"):
        try:
            out[m] = importlib.metadata.version(m)
        except importlib.metadata.PackageNotFoundError:
            out[m] = "missing"
    return out


WORKERS = {
    "rdflib_iri": (w_rdflib_iri, int),
    "rdflib_bnode": (w_rdflib_bnode, int),
    "rdflib_reserialize": (w_rdflib_reserialize, int),
    "scat_export_rdf": (w_scat_export_rdf, str),
    "scat_export_edges": (w_scat_export_edges, str),
    "scat_read_vault": (w_scat_read_vault, str),
    "ant_write_turtle": (w_ant_write_turtle, int),
    "ant_reserialize": (w_ant_reserialize, int),
    "versions": (w_versions, str),
}


# ---------------------------------------------------------------- parent


def run_worker(name: str, arg: str, seed: int) -> dict:
    env = dict(os.environ, PYTHONHASHSEED=str(seed))
    p = _run(
        [sys.executable, __file__, "--worker", name, arg],
        env=env,
        capture_output=True,
        text=True,
        cwd=tempfile.gettempdir(),
    )
    if p.returncode != 0:
        return {"error": (p.stderr.strip().splitlines() or ["failed"])[-1][:200]}
    return json.loads(p.stdout.strip().splitlines()[-1])


def probe(label: str, name: str, args: list[str], keys=("raw",)) -> None:
    for arg in args:
        res = [run_worker(name, arg if name in STR_ARG else str(i), s) for i, s in enumerate(SEEDS)]
        tag = f"{label} [{arg}]" if name in STR_ARG else label
        if any("error" in r for r in res):
            print(
                f"PROBE {tag}: ERROR {res[0].get('error') or next(r for r in res if 'error' in r)}"
            )
            continue
        for k in keys:
            hs = [r[k] for r in res]
            verdict = (
                "DETERMINISTIC"
                if len(set(hs)) == 1
                else f"NONDETERMINISTIC ({len(set(hs))} distinct)"
            )
            print(
                f"PROBE {tag} {k}: {verdict}  hashes(seeds {','.join(map(str, SEEDS))})={' '.join(hs)}"
            )
        extra = {k: v for k, v in res[0].items() if k not in keys and k != "canon" and k != "raw"}
        if extra:
            print(f"      info: {extra}")


STR_ARG = {"scat_export_rdf", "scat_export_edges", "scat_read_vault", "versions"}


def libs() -> None:
    """Candidate libraries for frontmatter and Markdown-table parsing; each only imported, nothing added."""
    cands = [
        (
            "python-frontmatter",
            "frontmatter",
            "frontmatter",
            "frontmatter.loads('---\\na: 1\\n---\\nbody\\n').metadata",
        ),
        (
            "markdown-it-py",
            "markdown_it",
            "markdown_it",
            "len([t for t in __import__('markdown_it').MarkdownIt('commonmark').enable('table').parse('|a|b|\\n|-|-|\\n|1|2|\\n') if t.type=='table_open'])",
        ),
        (
            "mistune",
            "mistune",
            "mistune",
            "mistune.create_markdown(plugins=['table'], renderer='ast')('|a|b|\\n|-|-|\\n|1|2|\\n')[0]['type']",
        ),
        (
            "ruamel.yaml",
            "ruamel.yaml",
            "ruamel.yaml",
            "ruamel.yaml.YAML().load('a: 1  # c\\nb: 2\\n')",
        ),
    ]
    for pkg, _mod, imp, expr in cands:
        code = f"import {imp}; print(repr({expr}))"
        p = _run(
            ["uv", "run", "--no-project", "--with", pkg, "python", "-c", code],
            capture_output=True,
            text=True,
            cwd=tempfile.gettempdir(),
        )
        out = (
            p.stdout.strip() or p.stderr.strip().splitlines()[-1:][0]
            if (p.stdout or p.stderr)
            else ""
        )
        print(
            f"LIB {pkg}: {'importable, ok' if p.returncode == 0 else 'FAILED'}  sample -> {out[:120]}"
        )


def main() -> int:
    if len(sys.argv) >= 4 and sys.argv[1] == "--worker":
        fn, conv = WORKERS[sys.argv[2]]
        print(json.dumps(fn(conv(sys.argv[3]))))
        return 0
    print("== environment")
    print("versions:", run_worker("versions", "", 0))
    print(
        f"ant-rdf: {ANT_REPO} @ {_run(['git', '-C', str(ANT_REPO), 'rev-parse', '--short', 'HEAD'], capture_output=True, text=True).stdout.strip()}"
    )
    sha_scat = _run(
        ["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"], capture_output=True, text=True
    ).stdout.strip()
    print(f"byoo HEAD (carries packages/scat-tools): {sha_scat}")
    for k, v in VAULTS.items():
        n = len(list((ROOT / v).rglob("*.md")))
        print(f"vault {k}: {v} ({n} .md files)")
    print("== rdflib")
    probe(
        "rdflib turtle, IRI graph, shuffled insertion", "rdflib_iri", ["x"], keys=("raw", "canon")
    )
    probe("rdflib turtle, bnodes + rdf:List", "rdflib_bnode", ["x"], keys=("raw", "canon"))
    probe("rdflib parse(scat ttl) -> serialize", "rdflib_reserialize", ["x"], keys=("raw",))
    print(
        "== scat_tools.rdf.export_rdf (raw = bytes written; canon = rdflib.compare canonical N-Triples, sorted)"
    )
    probe("scat export_rdf", "scat_export_rdf", list(VAULTS), keys=("raw", "canon"))
    print("== scat_tools.export.export_edges (CSV + Markdown edge tables, not RDF)")
    probe("scat export_edges", "scat_export_edges", list(VAULTS))
    print("== scat_tools.vault.read_vault (page reader: fields, body, links)")
    probe("scat read_vault", "scat_read_vault", list(VAULTS))
    print("== ant-rdf serialize.write_turtle")
    probe("ant write_turtle (model objects, shuffled)", "ant_write_turtle", ["x"])
    probe("ant write_turtle (parse committed ttl -> write)", "ant_reserialize", ["x"])
    print("== libraries (import check only, via uv run --with; nothing added to the project)")
    libs()
    return 0


if __name__ == "__main__":
    sys.exit(main())
