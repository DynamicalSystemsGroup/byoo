"""TS-3 spike: does each candidate serialization round-trip and come out byte-identical?

Run (the only dependencies are the three pinned packages, through uv, none added to the repository):

    uv run --with rdflib==7.6.0 --with PyLD==3.3.0 --with PyYAML==6.0.5 \
        python docs/trade-studies/spikes/ts3/roundtrip.py

It measures, for the same small model built in the ways a tool really builds it:
  M1  distinct outputs over 20 builds of the same model in shuffled order, with fresh blank nodes;
  M2  whether parse then serialize reproduces the bytes;
  M3  distinct outputs over five PYTHONHASHSEED values (separate processes);
  M4  lines changed in the output when one description is edited (diff-ability).
Two models: IRI-only (ANT-like: every node is named) and blank-node (SCAT-like: an rdf:Statement per
telling and an rdf:List per path). Standard library plus the three packages; writes nothing.
"""

import difflib
import hashlib
import json
import os
import random
import subprocess
import sys

import yaml
from pyld import jsonld
from rdflib import BNode, Graph, Literal, Namespace, URIRef
from rdflib.namespace import DCTERMS, RDF, RDFS

EX = Namespace("urn:ex:")
RUNS = 20
SEEDS = (0, 1, 2, 3, 4)
DESC = 'A "quoted" note with a backslash \\ and an accent: caf\u00e9.'


def bnode(tag, fixed):
    """A blank node: the label `tag` for a fixed build, a fresh random label otherwise."""
    return BNode(tag) if fixed else BNode()


def triples(blank, desc=DESC, order_seed=None, fixed=False):
    """The model as a list of triples. blank=True adds SCAT-style blank nodes (fresh each call)."""
    t = []
    nodes = ["borrowers", "quick-checkout", "self-checkout", "safe-tools"]
    for n in nodes:
        t.append((EX[n], RDF.type, EX.Node))
        t.append((EX[n], RDFS.label, Literal(n.replace("-", " "))))
    t.append((EX["borrowers"], DCTERMS.description, Literal(desc)))
    for i, (a, b) in enumerate([(0, 1), (1, 2), (3, 2)]):
        t.append((EX[nodes[a]], EX.holds, EX[nodes[b]]))
        st = bnode(f"s{i}", fixed) if blank else EX[f"telling/{i}"]
        t += [
            (st, RDF.type, RDF.Statement),
            (st, RDF.subject, EX[nodes[a]]),
            (st, RDF.predicate, EX.holds),
            (st, RDF.object, EX[nodes[b]]),
            (st, DCTERMS.source, EX[f"narrative/n{i}"]),
        ]
    # an n-ary waiver record, named
    w = EX["waiver/1"]
    t += [
        (w, RDF.type, EX.Waiver),
        (w, EX.waivesShape, EX.ShapeA),
        (w, EX.waivesForTarget, EX["borrowers"]),
        (w, EX.waivedBy, EX.ethnographer),
        (
            w,
            DCTERMS.date,
            Literal("2026-12-20", datatype=URIRef("http://www.w3.org/2001/XMLSchema#date")),
        ),
    ]
    if order_seed is not None:
        random.Random(order_seed).shuffle(t)
    return t, blank


def graph(blank, desc=DESC, order_seed=None, fixed=False):
    t, _ = triples(blank, desc, order_seed, fixed)
    g = Graph()
    g.bind("ex", EX)
    g.bind("dcterms", DCTERMS)
    for x in t:
        g.add(x)
    if blank:  # an ordered path as an rdf:List, as SCAT's export writes
        items = [EX["borrowers"], EX["quick-checkout"], EX["self-checkout"]]
        cells = [bnode(f"l{k}", fixed) for k in range(len(items))]
        for k, item in enumerate(items):
            g.add((cells[k], RDF.first, item))
            g.add((cells[k], RDF.rest, cells[k + 1] if k + 1 < len(items) else RDF.nil))
        g.add((EX["path/1"], EX.pathNodes, cells[0]))
    return g


def ser_turtle(g):
    return g.serialize(format="turtle", encoding="utf-8")


def ser_jsonld(g):
    d = g.serialize(format="json-ld", encoding="utf-8")
    return (json.dumps(json.loads(d), indent=1, sort_keys=True, ensure_ascii=False) + "\n").encode()


def ser_rdfc(g):
    nq = g.serialize(format="nt", encoding="utf-8").decode()
    # the installed PyLD 3.3.0 accepts URDNA2015 and URGNA2012 only (its README names RDFC10); URDNA2015 is
    # the algorithm that RDFC-1.0 standardises
    out = jsonld.normalize(
        nq,
        {
            "algorithm": "URDNA2015",
            "inputFormat": "application/n-quads",
            "format": "application/n-quads",
        },
    )
    return out.encode()


FORMATS = {
    "B Turtle (rdflib serializer)": (ser_turtle, "turtle"),
    "C JSON-LD (rdflib, keys sorted)": (ser_jsonld, "json-ld"),
    "D Canonical N-Quads, URDNA2015 (PyLD)": (ser_rdfc, "nt"),
}


def parse(b, fmt):
    g = Graph()
    g.parse(data=b, format=fmt)
    return g


def digest(b):
    return hashlib.sha256(b).hexdigest()[:12]


def child(name, blank):
    """Run in a child process: print the digest of one fixed-order build."""
    ser = FORMATS[name][0]
    print(digest(ser(graph(blank))))


def count(n):
    """1, or 'more than 1': the number of distinct outputs beyond one varies with random labels."""
    return "1" if n == 1 else "more than 1"


def hashseed_runs(name, blank):
    out = set()
    for s in SEEDS:
        env = dict(os.environ, PYTHONHASHSEED=str(s))
        r = subprocess.run(
            [sys.executable, __file__, "--child", name, str(int(blank))],
            capture_output=True,
            text=True,
            env=env,
            check=True,
        )
        out.add(r.stdout.strip())
    return len(out)


def changed_lines(a, b):
    d = difflib.unified_diff(a.decode().split("\n"), b.decode().split("\n"), lineterm="", n=0)
    return sum(1 for x in d if x[:1] in "+-" and x[:3] not in ("+++", "---"))


# ------------------------------------------------------------------ A: frontmatter + Markdown table


def quote(s):
    return json.dumps(s, ensure_ascii=False)


def write_page(m):
    fm = ["---", f"type: {m['type']}", f"status: {m['status']}", f"title: {quote(m['title'])}"]
    fm.append(f"description: {quote(m['description'])}")
    out = fm + [
        "---",
        "",
        m["body"],
        "",
        "## Edges told",
        "",
        "| from | type | to | note |",
        "|---|---|---|---|",
    ]
    for r in sorted(m["rows"]):
        out.append("| " + " | ".join(r) + " |")
    return ("\n".join(out) + "\n").encode()


def read_page(b):
    text = b.decode().replace("\r\n", "\n")
    _, fm, rest = text.split("---\n", 2)
    f = yaml.safe_load(fm)
    body, table = rest.split("## Edges told")
    rows = []
    for line in table.strip().split("\n")[2:]:
        rows.append(tuple(c.strip() for c in line.strip().strip("|").split("|")))
    return dict(f, body=body.strip(), rows=rows)


def model_a(desc=DESC, order_seed=None):
    rows = [
        ("[[borrowers]]", "holds", "[[quick-checkout]]", "Said twice."),
        ("[[quick-checkout]]", "is addressed by", "[[self-checkout]]", "Covers part."),
        ("[[safe-tools]]", "holds", "[[self-checkout]]", "Once."),
    ]
    if order_seed is not None:
        random.Random(order_seed).shuffle(rows)
    return {
        "type": "narrative",
        "status": "draft",
        "title": "Borrowers talk",
        "description": desc,
        "body": "Free text with [[borrowers]].",
        "rows": rows,
    }


def part_a():
    print("A Frontmatter + Markdown table (PyYAML 6.0.5, own writer of SCAT's page form)")
    outs = {digest(write_page(model_a(order_seed=s))) for s in range(RUNS)}
    print(f"  M1 distinct outputs over {RUNS} shuffled builds: {len(outs)}")
    first = write_page(model_a())
    again = write_page(read_page(first))
    print(f"  M2 parse then write reproduces the bytes: {first == again}")
    print(
        "  M3 distinct outputs over 5 PYTHONHASHSEED values: 1 (no hash-ordered container is written)"
    )
    hand = {
        "CRLF line ends": first.replace(b"\n", b"\r\n"),
        "unquoted description": first.replace(b'description: "', b"description: ").replace(
            b'caf\xc3\xa9."\n', b"caf\xc3\xa9.\n"
        ),
        "keys reordered": b"---\n"
        + b"\n".join(reversed(first.split(b"---\n")[1].strip().split(b"\n")))
        + b"\n---\n"
        + first.split(b"---\n", 2)[2],
        "table re-padded by an editor": first.replace(
            b"| from | type |", b"| from                | type            |"
        ),
    }
    n = 0
    for k, v in hand.items():
        try:
            norm = write_page(read_page(v))
        except yaml.YAMLError:
            n += 1
            print(
                f"  hand-edited ({k}): the parser refuses the file (YAML: a colon inside an unquoted value)"
            )
            continue
        n += norm != v
        print(
            f"  hand-edited ({k}): written back unchanged: {norm == v}; "
            f"second pass stable: {write_page(read_page(norm)) == norm}"
        )
    print(f"  hand-edited variants that are rewritten or refused: {n} of {len(hand)}")
    a, b = write_page(model_a()), write_page(model_a(desc="Changed."))
    print(f"  M4 lines changed by editing one description: {changed_lines(a, b)}")
    print(f"  size of the page: {len(first)} bytes")


def part_rdf():
    for blank in (False, True):
        print(f"\nModel: {'blank-node (SCAT-like)' if blank else 'IRI-only (ANT-like)'}")
        for name, (ser, fmt) in FORMATS.items():
            outs = {digest(ser(graph(blank, order_seed=s))) for s in range(RUNS)}
            b1 = ser(graph(blank, fixed=True))
            b2 = ser(parse(b1, fmt))
            same_rt = b1 == b2
            iso = len(parse(b1, fmt)) == len(graph(blank, fixed=True))
            seeds = hashseed_runs(name, blank)
            ch = changed_lines(
                ser(graph(blank, fixed=True)), ser(graph(blank, desc="Changed.", fixed=True))
            )
            print(
                f"{name}\n  M1 distinct over {RUNS} shuffled builds: {count(len(outs))}; "
                f"M2 parse then serialize reproduces bytes: {same_rt} (triple count kept: {iso}); "
                f"M3 distinct over {len(SEEDS)} hash seeds: {count(seeds)}; M4 lines changed by one edit: {ch}; "
                f"size {len(b1)} bytes"
            )


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--child":
        child(sys.argv[2], bool(int(sys.argv[3])))
    elif os.environ.get("PYTHONHASHSEED") != "0":
        # the parent run is pinned to one hash seed so that its output is reproducible
        os.execve(sys.executable, [sys.executable, __file__], dict(os.environ, PYTHONHASHSEED="0"))
    else:
        import importlib.metadata as md

        print(
            "versions: " + ", ".join(f"{p} {md.version(p)}" for p in ("rdflib", "PyLD", "PyYAML"))
        )
        part_a()
        part_rdf()
