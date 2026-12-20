"""TS-5 scratch (WP5d-U3): what one file per record costs to load and to `git status` at 1000, 5000 and 10000.

Throwaway. Run from the repository root:   uv run python spikes/wp5d/ts5/load_scale.py
Writes N one-record Turtle files with rdflib's serializer (the decided form, typed xsd:dateTime instants) into
a scratch git repository, commits them, then times (1) parsing every file into one rdflib Graph, three runs,
and (2) `git status` and `git add -A` on the clean tree. Times depend on the machine.
"""

import shutil
import subprocess
import tempfile
import time
from pathlib import Path

from rdflib import RDF, Graph, Literal, Namespace
from rdflib.namespace import XSD

B = Namespace("urn:byoo:")
R = Namespace("urn:byoo:rec/")


def record_text(i):
    g = Graph()
    g.bind("b", B)
    g.bind("r", R)
    s = R[f"{i:016x}"]
    g.add((s, RDF.type, B.StatusChange))
    g.add((s, B.by, Literal("alice")))
    g.add(
        (
            s,
            B.at,
            Literal(
                f"2026-12-20T{i // 3600 % 24:02d}:{i // 60 % 60:02d}:{i % 60:02d}Z",
                datatype=XSD.dateTime,
            ),
        )
    )
    g.add((s, B.subject, Literal(f"page-{i % 700:04d}")))
    g.add((s, B.to, Literal("done")))
    return g.serialize(format="turtle")


def git(d, *a):
    return subprocess.run(["git", "-C", str(d), *a], capture_output=True, text=True, check=True)


def main():
    print(
        "| records (files) | parse every file into one Graph, 3 runs | git status, clean tree | git add -A, nothing changed |"
    )
    print("|---|---|---|---|")
    for n in (1000, 5000, 10000):
        d = Path(tempfile.mkdtemp(prefix="ts5-scale-"))
        try:
            (d / ".byoo/records").mkdir(parents=True)
            for i in range(n):
                (d / f".byoo/records/{i:016x}.ttl").write_text(record_text(i), encoding="utf-8")
            git(d, "init", "-q")
            git(d, "-c", "user.name=s", "-c", "user.email=s@x.org", "add", "-A")
            git(d, "-c", "user.name=s", "-c", "user.email=s@x.org", "commit", "-q", "-m", "records")
            runs = []
            for _ in range(3):
                g = Graph()
                t0 = time.perf_counter()
                for f in sorted((d / ".byoo/records").glob("*.ttl")):
                    g.parse(f, format="turtle")
                runs.append(time.perf_counter() - t0)
            assert len(set(g.subjects(RDF.type, B.StatusChange))) == n
            t0 = time.perf_counter()
            git(d, "status", "--porcelain")
            st = time.perf_counter() - t0
            t0 = time.perf_counter()
            git(d, "add", "-A")
            ad = time.perf_counter() - t0
            print(
                f"| {n} | {', '.join(f'{x:.2f} s' for x in runs)} | {st * 1000:.0f} ms | {ad * 1000:.0f} ms |"
            )
        finally:
            shutil.rmtree(d, ignore_errors=True)


if __name__ == "__main__":
    main()
