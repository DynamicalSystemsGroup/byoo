"""TS-5 scratch (WP5d-U3): the four serialisations of the store, measured on the same records.

Throwaway. Run from the repository root:   uv run python spikes/wp5d/ts5/writers.py
Needs rdflib (7.6.0 in the workspace lock). Prints the table quoted in the study, "Spike: the serialisers".

Writers:
  rdflib   a rdflib Graph serialised with `format="turtle"` as it is; also `longturtle` (rdflib 6.1.1 and later)
           and rdflib's N-Triples writer with its lines sorted
  antrdf   ant-rdf's `write_turtle` as written (ant-rdf@d71b34e src/ant_rdf/serialize.py): rdflib's serialiser, then
           every line right-stripped and one trailing newline. Reproduced here in 3 lines, not imported (ant-rdf is
           not installed; its import pulls Pydantic models the store does not need)
  blocks   our own writer, one multi-line block per record, predicates in sorted order, own string escaping
  lines    our own writer, one statement per line (still valid Turtle), same escaping
`at` is written either as xsd:dateTime ("typed") or as a plain string ("plain"); rdflib and antrdf are run both ways.
"""

import hashlib
import json
import os
import random
import subprocess
import sys
import time
from difflib import unified_diff

from rdflib import RDF, Graph, Literal, Namespace
from rdflib.namespace import XSD

B = Namespace("urn:byoo:")
R = Namespace("urn:byoo:rec/")
PREFIX = "@prefix b: <urn:byoo:> .\n@prefix r: <urn:byoo:rec/> .\n\n"
NASTY = 'a "quoted" word, a back\\slash, a tab\t, a\nnewline, a\r\nCRLF, é, 日本語, 🙂'


def rid(rec):
    body = json.dumps(rec, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(body.encode()).hexdigest()[:16]


def records(n):
    rng = random.Random(7)
    out, heads = [], {}
    for i in range(n):
        s = f"page-{rng.randrange(max(n // 2, 1)):04d}"
        rec = {
            "kind": "StatusChange",
            "by": rng.choice(["alice", "bob"]),
            "at": f"2026-12-20T{(i // 3600) % 24:02d}:{(i // 60) % 60:02d}:{i % 60:02d}Z",
            "subject": s,
            "to": rng.choice(["stub", "draft", "done"]),
        }
        if s in heads:
            rec["from"], rec["after"] = "draft", [heads[s]]
        rec["id"] = rid(rec)
        heads[s] = rec["id"]
        out.append(rec)
    w = {
        "kind": "Waiver",
        "by": "alice",
        "at": "2026-12-20T12:00:00Z",
        "constraint": "C-1",
        "subject": "page-0001",
        "justification": NASTY,
        "expires": "2027-01-01T00:00:00Z",
    }
    w["id"] = rid(w)
    out.append(w)
    return out


def esc(s):
    out = []
    for ch in s:
        out.append(
            {"\\": "\\\\", '"': '\\"', "\n": "\\n", "\r": "\\r", "\t": "\\t"}.get(ch)
            or (f"\\u{ord(ch):04x}" if ord(ch) < 0x20 else ch)
        )
    return "".join(out)


def pairs(rec):
    for k in sorted(rec):
        if k in ("id", "kind"):
            continue
        if k == "after":
            yield f"b:{k}", ", ".join(f"r:{x}" for x in rec[k])
        else:
            yield f"b:{k}", f'"{esc(str(rec[k]))}"'


def blocks(recs, typed):
    out = [PREFIX]
    for r in sorted(recs, key=lambda r: (r["at"], r["id"])):
        ps = list(pairs(r))
        out.append(f"r:{r['id']} a b:{r['kind']} ;\n")
        out.append(" ;\n".join(f"    {p} {o}" for p, o in ps) + " .\n\n")
    return "".join(out)


def lines(recs, typed):
    out = [PREFIX]
    for r in sorted(recs, key=lambda r: (r["at"], r["id"])):
        out.append(" ; ".join([f"r:{r['id']} a b:{r['kind']}"] + [f"{p} {o}" for p, o in pairs(r)]))
        out.append(" .\n")
    return "".join(out)


def graph(recs, typed):
    g = Graph()
    g.bind("b", B)
    g.bind("r", R)
    for r in recs:
        s = R[r["id"]]
        g.add((s, RDF.type, B[r["kind"]]))
        for k, v in r.items():
            if k in ("id", "kind"):
                continue
            if k == "after":
                for x in v:
                    g.add((s, B[k], R[x]))
            elif k in ("at", "expires") and typed:
                g.add((s, B[k], Literal(v, datatype=XSD.dateTime)))
            else:
                g.add((s, B[k], Literal(str(v))))
    return g


def rdflib_w(recs, typed):
    return graph(recs, typed).serialize(format="turtle")


def antrdf_w(recs, typed):
    data = graph(recs, typed).serialize(format="turtle", encoding="utf-8").decode("utf-8")
    return "\n".join(line.rstrip() for line in data.splitlines()) + "\n"


def longturtle_w(recs, typed):
    return graph(recs, typed).serialize(format="longturtle")


def nt_w(recs, typed):
    """Sorted N-Triples: rdflib's `nt` writer, lines sorted (the writer itself gives no order)."""
    data = graph(recs, typed).serialize(format="nt", encoding="utf-8").decode("utf-8")
    return "\n".join(sorted(x for x in data.splitlines() if x.strip())) + "\n"


WRITERS = {
    "rdflib serialiser as it is": rdflib_w,
    "rdflib longturtle": longturtle_w,
    "sorted N-Triples (rdflib nt, lines sorted)": nt_w,
    "ant-rdf write_turtle": antrdf_w,
    "own block writer": blocks,
    "own line writer": lines,
}
TYPED = {"rdflib serialiser as it is", "rdflib longturtle", "ant-rdf write_turtle"}


def parse(text):
    g = Graph()
    g.parse(data=text, format="turtle")
    out = {}
    for s in g.subjects(RDF.type, None):
        rec = {"id": str(s)[len(str(R)) :], "kind": str(g.value(s, RDF.type))[len(str(B)) :]}
        for p, o in g.predicate_objects(s):
            if p == RDF.type:
                continue
            k = str(p)[len(str(B)) :]
            if k == "after":
                rec.setdefault(k, []).append(str(o)[len(str(R)) :])
            else:
                rec[k] = str(o)
        if "after" in rec:
            rec["after"] = sorted(rec["after"])
        out[rec["id"]] = rec
    return out


def seeds_hash(name, typed):
    hs = set()
    for seed in (0, 1, 2, 3, 4242):
        env = dict(os.environ, PYTHONHASHSEED=str(seed))
        r = subprocess.run(
            [sys.executable, __file__, "--emit", name, "typed" if typed else "plain"],
            env=env,
            capture_output=True,
            check=True,
        )
        hs.add(hashlib.sha256(r.stdout).hexdigest())
    return len(hs)


def main():
    if len(sys.argv) == 4 and sys.argv[1] == "--emit":
        recs = records(66)
        random.Random(int(os.environ["PYTHONHASHSEED"])).shuffle(recs)
        sys.stdout.buffer.write(WRITERS[sys.argv[2]](recs, sys.argv[3] == "typed").encode("utf-8"))
        return
    import rdflib

    print(
        f"rdflib {rdflib.__version__}; 66 records plus one Waiver with a hostile note; 1000 for the timings"
    )
    print()
    print(
        "| writer | `at` as | bytes at 67 records | distinct outputs over 5 hash seeds and shuffled input "
        "| reparsed records equal the written ones | ids recomputed from reparsed values equal | "
        "write, parse, write gives the same bytes | lines changed by appending one record | write 1000 records |"
    )
    print("|---|---|---|---|---|---|---|---|---|")
    recs = records(66)
    extra = {
        "kind": "StatusChange",
        "by": "carol",
        "at": "2026-12-21T09:00:00Z",
        "subject": "page-0003",
        "to": "done",
    }
    extra["id"] = rid(extra)
    for name, w in WRITERS.items():
        for typed in (True, False) if name in TYPED else (False,):
            text = w(recs, typed)
            back = parse(text)
            want = {r["id"]: r for r in recs}
            equal = back == want
            ids_ok = all(
                rid({k: v for k, v in r.items() if k != "id"}) == i for i, r in back.items()
            )
            again = w(list(back.values()), typed) == text
            more = w(recs + [extra], typed)
            changed = sum(
                1
                for d in unified_diff(text.splitlines(), more.splitlines(), lineterm="", n=0)
                if d[:1] in "+-" and d[:3] not in ("+++", "---")
            )
            big = records(1000)
            t0 = time.perf_counter()
            w(big, typed)
            dt = time.perf_counter() - t0
            print(
                f"| {name} | {'xsd:dateTime' if typed else 'plain string'} | {len(text.encode())} | "
                f"{seeds_hash(name, typed)} | {'yes' if equal else 'no'} | {'yes' if ids_ok else 'NO'} | "
                f"{'yes' if again else 'no'} | {changed} | {dt * 1000:.0f} ms |"
            )
    # what the parser returns for a typed instant
    g = Graph().parse(
        data='@prefix xsd: <http://www.w3.org/2001/XMLSchema#> . <urn:a> <urn:p> "2026-12-20T13:00:00Z"^^xsd:dateTime .',
        format="turtle",
    )
    print()
    print(
        "a typed instant written `2026-12-20T13:00:00Z` is read back by rdflib as:",
        [str(o) for o in g.objects()],
    )


if __name__ == "__main__":
    main()
