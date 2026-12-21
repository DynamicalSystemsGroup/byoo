"""WP2b-U2: determinism of the Turtle store across processes (scope R-4).

For each sample vault the store is written in N fresh processes (default 5), each with a different
`PYTHONHASHSEED` (set in the child's environment) and a different read order: process 0 reads in the natural
order; the others shuffle the order in which files come out of `os.walk`, the order of the pages handed to the
converter, and the order in which triples are added to the graph (seeded by the process number). The parent
compares the bytes of the N Turtle files and prints the number of distinct byte sequences (pass is 1) and, if
more, the diff of the first two.

Two stores are measured per vault:
  - converter: `convert.pages_to_graph` + `graph_to_turtle` (what the spike writes; the store holds no blank
    nodes, and the reification of tellings that `scat_tools.rdf` writes is not part of it);
  - control: `scat_tools.rdf.build` + rdflib's Turtle serializer, as in `reuse-findings.md` (blank nodes: the
    `rdf:Statement` reification of each telling), to show the finding on the same run and vaults.

Run (no change to pyproject or the lock):
  uv run --frozen --package scat-tools --with rdflib==7.6.0 python spikes/wp2b/determinism.py [VAULT ...]
Results: spikes/wp2b/out/determinism.json (git-ignored); the Turtle files of each process under
spikes/wp2b/out/determinism/<vault>/. Exit 0 when every measure ran (distinct counts above 1 are results);
non-zero only when a child or the script fails.
"""

from __future__ import annotations

import argparse
import dataclasses
import difflib
import hashlib
import json
import os
import random
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
SCAT = REPO / "packages" / "scat-tools"
OUT = HERE / "out"
SAMPLE = {
    "examples": "contracts/examples",
    "spike20": "research/toolchain/spike/vault",
    "koi36": "research/range/koi/vault",
    "node-pages210": "research/node-pages/vault",
}
SEEDS = [0, 1, 2, 3, 4242, 7, 99, 12345]  # PYTHONHASHSEED of process i (the first N are used)


def child(kind: str, vault: str, name: str, i: int, out: str) -> int:
    """One fresh process: write the store of `vault` in the read order of process i."""
    import os as _os

    sys.path.insert(0, str(HERE))
    import rdflib
    from rdflib import Graph

    rng = random.Random(i)
    if i > 0:  # shuffled read order: the files os.walk yields
        real_walk = _os.walk

        def shuffled_walk(top, *a, **k):
            for d, dirs, files in real_walk(top, *a, **k):
                files = list(files)
                rng.shuffle(files)
                yield d, dirs, files

        _os.walk = shuffled_walk  # read_vault and the converter both use os.walk

    base = f"urn:scat:{name}:"
    if kind == "converter":
        import convert as cv
        from scat_tools.vault import read_vault

        v = read_vault(vault)
        if i > 0:
            pages = list(v.pages)
            rng.shuffle(pages)
            v = dataclasses.replace(v, pages=tuple(pages))
        g, _ = cv.pages_to_graph(v, base)
    else:
        from scat_tools import rdf

        g = rdf.build(vault, base)
    if i > 0:  # shuffled triple insertion into a fresh graph
        triples = list(g)
        rng.shuffle(triples)
        g2 = Graph()
        for p, n in g.namespaces():
            g2.bind(p, n)
        for t in triples:
            g2.add(t)
        g = g2
    data = g.serialize(format="turtle", encoding="utf-8")
    bnodes = sum(1 for t in g if any(isinstance(x, rdflib.BNode) for x in t))
    Path(out).write_bytes(data)
    print(
        json.dumps(
            {
                "i": i,
                "hashseed": os.environ.get("PYTHONHASHSEED"),
                "bytes": len(data),
                "sha256": hashlib.sha256(data).hexdigest(),
                "triples": len(g),
                "triples_with_blank_node": bnodes,
            }
        )
    )
    return 0


def run_children(kind: str, name: str, vault: Path, n: int, outdir: Path) -> list[dict]:
    rows = []
    for i in range(n):
        f = outdir / f"{kind}-run{i}.ttl"
        env = {**os.environ, "PYTHONHASHSEED": str(SEEDS[i % len(SEEDS)])}
        cmd = [
            sys.executable,
            str(Path(__file__).resolve()),
            "--child",
            kind,
            str(vault),
            name,
            str(i),
            str(f),
        ]
        p = subprocess.run(cmd, check=False, env=env, capture_output=True, text=True)
        if p.returncode != 0:
            raise RuntimeError(f"child {kind} {name} {i} failed: {p.stderr[-800:]}")
        rows.append(json.loads(p.stdout.strip().splitlines()[-1]))
    return rows


def first_diff(a: Path, b: Path, limit: int = 24) -> list[str]:
    la, lb = a.read_text(encoding="utf-8").splitlines(), b.read_text(encoding="utf-8").splitlines()
    return list(difflib.unified_diff(la, lb, a.name, b.name, lineterm="", n=1))[:limit]


def measure(name: str, vault: Path, n: int, outroot: Path) -> dict:
    outdir = outroot / "determinism" / name
    outdir.mkdir(parents=True, exist_ok=True)
    result: dict = {"vault": name, "path": str(vault), "processes": n}
    for kind in ("converter", "control"):
        rows = run_children(kind, name, vault, n, outdir)
        distinct = sorted({r["sha256"] for r in rows})
        res = {
            "runs": rows,
            "distinct_byte_sequences": len(distinct),
            "bytes": rows[0]["bytes"],
            "triples": rows[0]["triples"],
            "triples_with_blank_node": rows[0]["triples_with_blank_node"],
            "identical": len(distinct) == 1,
        }
        if len(distinct) > 1:
            first = outdir / f"{kind}-run0.ttl"
            other = next(
                outdir / f"{kind}-run{r['i']}.ttl" for r in rows if r["sha256"] != rows[0]["sha256"]
            )
            res["diff_first_two_distinct"] = first_diff(first, other)
        result[kind] = res
    return result


def summary(r: dict) -> str:
    lines = [f"== {r['vault']}  ({r['path']}), {r['processes']} fresh processes"]
    for kind, label in (
        ("converter", "converter store"),
        ("control", "control scat_tools.rdf.build"),
    ):
        k = r[kind]
        seeds = ",".join(str(x["hashseed"]) for x in k["runs"])
        lines.append(
            f"{label}: {k['distinct_byte_sequences']} distinct byte sequence(s) over {r['processes']} runs "
            f"(PYTHONHASHSEED {seeds}) -> {'IDENTICAL' if k['identical'] else 'DIFFERENT'}; "
            f"{k['triples']} triples, {k['bytes']} bytes, triples with a blank node: {k['triples_with_blank_node']}"
        )
        if not k["identical"]:
            lines.append(
                "  diff of the first two distinct outputs (illustration; the labels differ every run):"
            )
            lines.extend("    " + x for x in k["diff_first_two_distinct"][:14])
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("vaults", nargs="*", help="vault directories (default: the sample set of R-1)")
    ap.add_argument(
        "--runs", type=int, default=5, help="fresh processes per vault (default 5, at most 8)"
    )
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument(
        "--child", nargs=5, metavar=("KIND", "VAULT", "NAME", "I", "FILE"), help=argparse.SUPPRESS
    )
    a = ap.parse_args(argv)
    if a.child:
        kind, vault, name, i, f = a.child
        return child(kind, vault, name, int(i), f)
    if not 2 <= a.runs <= len(SEEDS):
        ap.error(f"--runs must be between 2 and {len(SEEDS)}")
    import rdflib

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    vaults = (
        {Path(v).resolve().name: Path(v).resolve() for v in a.vaults}
        if a.vaults
        else {n: SCAT / rel for n, rel in SAMPLE.items()}
    )
    print(f"WP2b-U2 determinism: rdflib {rdflib.__version__}, python {sys.version.split()[0]}")
    results = []
    for name, v in vaults.items():
        r = measure(name, v, a.runs, out)
        results.append(r)
        print(summary(r))
        print()
    ok = all(r["converter"]["identical"] for r in results)
    print(f"converter store byte-identical across processes on all vaults: {ok}")
    print(
        "note: the converter store holds no blank nodes (it does not write the rdf:Statement reification of "
        "tellings; the tables are not parsed), so its determinism says nothing about a store that would hold "
        "tellings; the control shows that construct is the one that varies, and it would need stable IRIs."
    )
    (out / "determinism.json").write_text(
        json.dumps(
            {
                "rdflib": rdflib.__version__,
                "python": sys.version.split()[0],
                "vaults": results,
                "converter_identical_all": ok,
            },
            indent=1,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"wrote {out / 'determinism.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
