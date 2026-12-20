#!/usr/bin/env python3
"""Checks of the WP1 record (R-1 to R-8, R-12). Tests of the record, not base code.

Usage: check.py [--docs DIR] [--root DIR] SUBCOMMAND
  schema      R-1   columns, class vocabulary, SPLIT: in mixed rows, unique ids
  coverage    R-2   modules, scat.ttl terms, lifecycle stages/transitions, contracts files
  terms       R-3   string literals equal to a stage/status/role/node-type term lie in a row
  resolve     R-4   every row's path:lines resolves at its recorded hash
  coupling    R-5   requiredFrom lines and every "done" literal in checks/ and ops/ in a row
  policy      R-6   each survey 'Policy in code' location has a row
  gaps        R-7   verdict vocabulary and evidence cell
  gap-refs    R-7/R-8 file:line citations in the gap table resolve at the recorded hashes
  breakdown   R-12  ids cited in the record resolve; the record names each input path
  all         run every subcommand in one process (use run_all.sh for per-check output)
Exit status is non-zero on any failure. A missing record file makes `breakdown` print SKIP.
Needs rdflib for coverage/terms/coupling (uv run --no-project --isolated --with rdflib python -I check.py ...).
"""

import ast
import csv
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
DOCS = HERE.parent
HEADER = ["id", "kind", "path", "lines", "class", "reason", "ref_hash"]
GAP_HEADER = ["id", "gap", "verdict", "scat_has_or_lacks", "ant_evidence", "scat_evidence"]
CLASSES = {"mechanism", "domain", "process", "mixed"}
VERDICTS = {"needed by ANT", "needed-by-ANT", "not needed", "not-needed", "unknown"}
CONTEXT = {"docs": DOCS, "root": REPO}


# ---------------------------------------------------------------- helpers
def refs():
    """Parse work-packages/references.md: {'scat': (path, hash), 'ant': (path, hash)}."""
    text = (CONTEXT["root"] / "work-packages" / "references.md").read_text()
    out = {}
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 5 and cells[0] in ("scat-tools", "ant-rdf"):
            h = re.findall(r"\b[0-9a-f]{40}\b", line)
            out["scat" if cells[0] == "scat-tools" else "ant"] = (cells[1], h[-1])
    if set(out) != {"scat", "ant"}:
        raise SystemExit("references.md: could not read both reference rows")
    return out


_cache = {}


def show(repo, path):
    """File text at the recorded hash, or None if absent. Read-only (git show)."""
    key = (repo, path)
    if key not in _cache:
        d, h = refs()[repo]
        p = subprocess.run(
            ["git", "-C", d, "show", f"{h}:{path}"], check=False, capture_output=True
        )
        _cache[key] = p.stdout.decode("utf-8", "replace") if p.returncode == 0 else None
    return _cache[key]


def ls_tree(repo, prefix):
    d, h = refs()[repo]
    p = subprocess.run(
        ["git", "-C", d, "ls-tree", "-r", "--name-only", h, prefix],
        capture_output=True,
        text=True,
        check=True,
    )
    return p.stdout.split("\n")[:-1]


def repo_of(row_hash, ctx_refs=None):
    for name, (_, h) in refs().items():
        if h.startswith(row_hash) or row_hash.startswith(h):
            return name
    return None


def read_csv(name, header=HEADER):
    path = CONTEXT["docs"] / name
    with open(path, newline="", encoding="utf-8") as f:
        rd = csv.reader(f)
        head = next(rd, None)
        if head != header:
            raise SystemExit(f"FAIL {name}: header {head} != {header}")
        return [dict(zip(header, r)) for r in rd if r]


def rows_all():
    return read_csv("d1-classification.csv") + read_csv("d1-coupling-policy.csv")


def span(row):
    m = re.fullmatch(r"(\d+)-(\d+)", row["lines"].strip())
    return (int(m[1]), int(m[2])) if m else None


def index(rows):
    """{path: [(a, b), ...]} for rows that name scat-tools files."""
    idx = {}
    for r in rows:
        s = span(r)
        if s:
            idx.setdefault(r["path"], []).append(s)
    return idx


def covered(idx, path, line):
    return any(a <= line <= b for a, b in idx.get(path, []))


def src_files():
    return [f for f in ls_tree("scat", "src/scat_tools") if f.endswith(".py")]


def ttl_text():
    return show("scat", "ontology/scat.ttl")


def ttl_graph():
    from rdflib import Graph

    g = Graph()
    g.parse(data=ttl_text(), format="turtle")
    return g


def docstring_nodes(tree):
    ids = set()
    for n in ast.walk(tree):
        if isinstance(n, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            b = n.body
            if (
                b
                and isinstance(b[0], ast.Expr)
                and isinstance(b[0].value, ast.Constant)
                and isinstance(b[0].value.value, str)
            ):
                ids.add(id(b[0].value))
    return ids


def literal_hits(path, wanted):
    """[(line, value)] of string literals (not docstrings) whose value is in `wanted`."""
    src = show("scat", path)
    if src is None:
        return []
    tree = ast.parse(src)
    skip = docstring_nodes(tree)
    return [
        (n.lineno, n.value)
        for n in ast.walk(tree)
        if isinstance(n, ast.Constant)
        and isinstance(n.value, str)
        and id(n) not in skip
        and n.value in wanted
    ]


def fmt(fails, limit=40):
    out = fails[:limit]
    if len(fails) > limit:
        out.append(f"... and {len(fails) - limit} more")
    return out


# ---------------------------------------------------------------- checks
def check_schema():
    f = []
    seen = set()
    for name in ("d1-classification.csv", "d1-coupling-policy.csv"):
        for n, r in enumerate(read_csv(name), start=2):
            where = f"{name}:{n} {r['id']}"
            if r["id"] in seen or not r["id"]:
                f.append(f"{where}: empty or duplicate id")
            seen.add(r["id"])
            if r["class"] not in CLASSES:
                f.append(f"{where}: class {r['class']!r} not in {sorted(CLASSES)}")
            if r["class"] == "mixed" and not re.search(r"SPLIT:\s*\S", r["reason"]):
                f.append(f"{where}: mixed row without a non-empty 'SPLIT:' in reason")
            for col in ("kind", "path", "lines", "reason", "ref_hash"):
                if not r[col].strip():
                    f.append(f"{where}: empty {col}")
            if span(r) is None:
                f.append(f"{where}: lines {r['lines']!r} is not 'a-b'")
    return f


def check_coverage():
    f = []
    cls = read_csv("d1-classification.csv")
    idx = index(cls)
    # modules, both ways
    files = set(src_files())
    rowpy = {
        r["path"]
        for r in cls
        if r["path"].startswith("src/scat_tools") and r["path"].endswith(".py")
    }
    for p in sorted(files - rowpy):
        f.append(f"uncovered module (no row): {p}")
    for p in sorted(rowpy - files):
        f.append(f"row names a module not at the hash: {p}")
    print(f"modules at hash: {len(files)}; with rows: {len(rowpy & files)}")
    # contracts files, both ways (examples included)
    cfiles = set(ls_tree("scat", "contracts"))
    crow = {r["path"] for r in cls if r["path"].startswith("contracts/")}
    for p in sorted(cfiles - crow):
        f.append(f"uncovered contracts file (no row): {p}")
    for p in sorted(crow - cfiles):
        f.append(f"row names a contracts file not at the hash: {p}")
    print(f"contracts files at hash: {len(cfiles)}")
    # scat.ttl terms
    from rdflib import RDF, Namespace

    g = ttl_graph()
    S = Namespace("https://w3id.org/scat#")
    text = ttl_text().splitlines()
    terms = sorted(
        {str(s)[len(S) :] for s in g.subjects(RDF.type, None) if str(s).startswith(str(S))}
    )
    print(f"scat.ttl typed terms: {len(terms)}")
    for t in terms:
        line = next(
            (i for i, l in enumerate(text, 1) if re.match(rf"scat:{re.escape(t)}\s", l)), None
        )
        if line is None:
            f.append(f"scat.ttl term {t}: definition line not found")
        elif not covered(idx, "ontology/scat.ttl", line):
            f.append(f"scat.ttl term {t} (line {line}) is in no classification row")
    # lifecycle stages and transitions
    life = show("scat", "contracts/lifecycle.md").splitlines()
    start = next(i for i, l in enumerate(life) if l.startswith("```yaml lifecycle"))
    block = next(i for i in range(start + 1, len(life)) if life[i].startswith("```"))
    stages, sect = [], None
    for i in range(start + 1, block):
        l = life[i]
        if re.match(r"^\w+:", l):
            sect = l.split(":")[0]
        m = re.match(r"^  (\w+):\s*$", l)
        if m and sect == "stages":
            stages.append((m[1], i + 1))
    trans = [
        (m[1], i + 1)
        for i in range(start + 1, block)
        if (m := re.search(r"\{id: (L\d+),", life[i]))
    ]
    print(f"lifecycle stages: {len(stages)}; transitions: {len(trans)}")
    if len(trans) != 20:
        f.append(f"expected 20 transitions L1-L20, found {len(trans)}")
    lrows = [r for r in cls if r["path"] == "contracts/lifecycle.md"]
    for name, line in stages:
        if not any(
            span(r) and span(r)[0] <= line <= span(r)[1] and r["kind"] == "stage" for r in lrows
        ):
            f.append(f"lifecycle stage {name} (line {line}) has no stage row")
    for tid, line in trans:
        if not any(
            span(r)
            and span(r)[0] <= line <= span(r)[1]
            and r["kind"] == "transition"
            and re.search(rf"\b{tid}\b", r["reason"])
            for r in lrows
        ):
            f.append(f"lifecycle transition {tid} (line {line}) has no transition row naming it")
    return f


def term_set():
    from rdflib import OWL, RDF, RDFS, SKOS, Namespace
    from rdflib.collection import Collection

    g = ttl_graph()
    S = Namespace("https://w3id.org/scat#")
    terms = {}
    life = show("scat", "contracts/lifecycle.md")
    start = life.index("```yaml lifecycle")
    block = life.index("```", start + 5)
    y = life[start:block]
    stage_block = y.split("\nstages:")[1].split("\ndetects:")[0]
    for m in re.finditer(r"^  (\w+):\s*$", stage_block, re.MULTILINE):
        terms[m[1]] = "stage"
    terms["unknown"] = "stage"
    for m in re.finditer(r"from: (\w+), to: (\w+)", y):
        for s in m.groups():
            if s != "any":
                terms.setdefault(s, "stage")
    ml = g.value(S.StatusValues, SKOS.memberList)
    for member in Collection(g, ml):
        terms[str(g.value(member, SKOS.notation))] = "status"
    for m in re.finditer(r"decides: (\w+)", y):
        terms[m[1]] = "role"
    for m in re.finditer(r"produced_by: the ((?:[\w-]+)(?: person)?)\b", y, re.MULTILINE):
        terms[m[1].strip()] = "role"
        terms[m[1].strip().split()[0]] = "role"
    for c in g.subjects(RDF.type, OWL.Class):
        k = g.value(c, S.key)
        if k is None or not str(c).startswith(str(S)):
            continue
        # the four node types are subclasses of skos:Concept; other keyed classes are page types
        terms[str(k)] = "node-type" if (c, RDFS.subClassOf, SKOS.Concept) in g else "page-type"
    return terms


def check_terms():
    f = []
    terms = term_set()
    print("terms: " + ", ".join(f"{t}({k})" for t, k in sorted(terms.items())))
    idx = index(rows_all())
    nhit = {t: 0 for t in terms}
    for p in src_files():
        for line, val in literal_hits(p, set(terms)):
            nhit[val] += 1
            if not covered(idx, p, line):
                f.append(f"literal {val!r} ({terms[val]}) at {p}:{line} is in no row")
    print("literal hits per term: " + ", ".join(f"{t}={n}" for t, n in sorted(nhit.items())))
    for t, n in nhit.items():
        if n == 0:
            print(f"note: term {t!r} has no string-literal hit in src/scat_tools")
    return f


def check_resolve():
    f = []
    for name in ("d1-classification.csv", "d1-coupling-policy.csv"):
        for r in read_csv(name):
            repo = repo_of(r["ref_hash"])
            if repo is None:
                f.append(f"{r['id']}: ref_hash {r['ref_hash']!r} matches no recorded reference")
                continue
            text = show(repo, r["path"])
            if text is None:
                f.append(f"{r['id']}: {r['path']} does not exist at {r['ref_hash']}")
                continue
            s = span(r)
            n = len(text.splitlines())
            if s is None or not (1 <= s[0] <= s[1] <= n):
                f.append(f"{r['id']}: lines {r['lines']} outside {r['path']} (1-{n})")
    return f


def check_coupling():
    f = []
    idx = index(read_csv("d1-coupling-policy.csv"))
    ttl = ttl_text().splitlines()
    rf = [i for i, l in enumerate(ttl, 1) if "requiredFrom" in l]
    print(f"requiredFrom lines in scat.ttl: {len(rf)} {rf}")
    if not rf:
        f.append("no requiredFrom lines found in scat.ttl")
    for i in rf:
        if not covered(idx, "ontology/scat.ttl", i):
            f.append(f"scat.ttl:{i} requiredFrom is in no coupling/policy row")
    n = 0
    lines = set()
    for p in src_files():
        if not re.match(r"src/scat_tools/(checks|ops)/", p):
            continue
        for line, _ in literal_hits(p, {"done"}):
            n += 1
            lines.add((p, line))
            if not covered(idx, p, line):
                f.append(f'{p}:{line} "done" literal is in no coupling/policy row')
    print(f'"done" literals under checks/ and ops/: {n} ast nodes on {len(lines)} distinct lines')
    return f


def check_policy():
    f = []
    survey = (CONTEXT["root"] / "notes/inputs/prior-art-survey.md").read_text()
    line = next((l for l in survey.splitlines() if "Policy in code" in l), None)
    if line is None:
        return ["survey has no 'Policy in code' line"]
    toks = re.findall(r"`([^`]+)`", line)
    print("survey locations: " + ", ".join(toks))
    pol = [r for r in read_csv("d1-coupling-policy.csv")]
    allrows = rows_all()
    for t in toks:
        m = re.fullmatch(r"([\w/]+\.py)(?::(\d+))?", t)
        if m:
            cands = [r for r in pol if r["path"].endswith("/" + m[1]) or r["path"] == m[1]]
            if m[2]:
                ln = int(m[2])
                cands = [
                    r
                    for r in allrows
                    if (r["path"].endswith("/" + m[1]))
                    and span(r)
                    and span(r)[0] <= ln <= span(r)[1]
                    and r in pol
                ]
            if not cands:
                f.append(f"survey location {t}: no coupling/policy row")
        elif re.fullmatch(r"[A-Z_]+", t):
            if not any(re.search(rf"\b{t}\b", r["reason"]) for r in pol):
                f.append(f"survey location {t}: no coupling/policy row mentions it")
        elif re.fullmatch(r'"?\w+"?', t):
            w = t.strip('"')
            if not any(re.search(rf"\b{w}\b", r["reason"]) for r in pol):
                f.append(f"survey location {t}: no coupling/policy row mentions it")
        # directories (checks/, ops/) are covered by the coupling check
    return f


def norm_verdict(v):
    return v.strip()


def check_gaps():
    f = []
    rows = read_csv("d1-gaps.csv", GAP_HEADER)
    seen = set()
    for r in rows:
        if r["id"] in seen:
            f.append(f"{r['id']}: duplicate id")
        seen.add(r["id"])
        if r["verdict"].strip() not in VERDICTS:
            f.append(f"{r['id']}: verdict {r['verdict']!r} not in {sorted(VERDICTS)}")
        if not r["ant_evidence"].strip():
            f.append(f"{r['id']}: empty ant_evidence")
        if r["verdict"].strip().lower().startswith("needed") and not r["scat_has_or_lacks"].strip():
            f.append(f"{r['id']}: needed by ANT without what SCAT has or lacks")
    print(f"gaps: {len(rows)}")
    return f


CITE = re.compile(r"\b(ant|scat):([\w./-]+?\.\w+):(\d+)(?:-(\d+))?")


def check_gap_refs():
    f = []
    n = 0
    for r in read_csv("d1-gaps.csv", GAP_HEADER):
        for col in ("scat_has_or_lacks", "ant_evidence", "scat_evidence"):
            for m in CITE.finditer(r[col]):
                n += 1
                text = show(m[1], m[2])
                if text is None:
                    f.append(f"{r['id']} {col}: {m[1]}:{m[2]} not found at the recorded hash")
                    continue
                a = int(m[3])
                b = int(m[4] or a)
                if not (1 <= a <= b <= len(text.splitlines())):
                    f.append(
                        f"{r['id']} {col}: {m[0]} outside the file (1-{len(text.splitlines())})"
                    )
    print(f"gap citations checked: {n}")
    return f


ID_RE = re.compile(r"\b(C|K|O|T|X|P|G|AC|TS)-(\d+)\b")
INPUTS = [
    "notes/inputs/commonality-review-process-logic.md",
    "notes/inputs/trade-study-abstract-vs-fork.md",
    "notes/inputs/prior-art-survey.md",
]


def check_breakdown():
    rec = CONTEXT["docs"] / "d1-commonality-variability.md"
    if not rec.exists():
        print(f"SKIP: {rec} is absent (the record is written by another unit)")
        return []
    f = []
    text = rec.read_text()
    known = {}
    for r in rows_all():
        m = ID_RE.fullmatch(r["id"])
        if m:
            known[(m[1], int(m[2]))] = 1
    for r in read_csv("d1-gaps.csv", GAP_HEADER):
        m = ID_RE.fullmatch(r["id"])
        if m:
            known[(m[1], int(m[2]))] = 1
    findings = CONTEXT["docs"] / "d1-parts" / "ant-findings.md"
    ftext = findings.read_text() if findings.exists() else ""
    for m in ID_RE.finditer(ftext):
        known[(m[1], int(m[2]))] = 1
    # AC-n and TS-n are defined by the record itself: a defining occurrence starts a line/table cell/heading
    for m in re.finditer(r"^[\s|>*#\-]*\**\b(AC|TS)-(\d+)\b", text, re.MULTILINE):
        known[(m[1], int(m[2]))] = 1
    cited = {(m[1], int(m[2])): m[0] for m in ID_RE.finditer(text)}
    for key, shown in sorted(cited.items()):
        if key not in known:
            f.append(f"cited id {shown} resolves to no row, gap, finding or definition")
    for p in INPUTS:
        if p not in text:
            f.append(f"record does not name input file {p}")
    print(f"ids cited in the record: {len(cited)}")
    return f


CHECKS = {
    "schema": ("R-1", check_schema),
    "coverage": ("R-2", check_coverage),
    "terms": ("R-3", check_terms),
    "resolve": ("R-4", check_resolve),
    "coupling": ("R-5", check_coupling),
    "policy": ("R-6", check_policy),
    "gaps": ("R-7", check_gaps),
    "gap-refs": ("R-7/R-8", check_gap_refs),
    "breakdown": ("R-12", check_breakdown),
}


def main():
    a = sys.argv[1:]
    while a and a[0] in ("--docs", "--root"):
        CONTEXT[a[0][2:]] = Path(a[1]).resolve()
        a = a[2:]
    if len(a) != 1 or (a[0] != "all" and a[0] not in CHECKS):
        sys.exit(__doc__)
    names = list(CHECKS) if a[0] == "all" else [a[0]]
    bad = 0
    for n in names:
        rid, fn = CHECKS[n]
        fails = fn()
        print(f"{'FAIL' if fails else 'PASS'} {n} ({rid}): {len(fails)} failure(s)")
        for x in fmt(fails):
            print("  - " + x)
        bad += bool(fails)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
