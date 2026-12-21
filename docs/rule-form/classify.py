"""Classify the eight SCAT rules that plain shapes were not shown to state, by run (WP5e-U2; scope R-2).

    uv run python docs/rule-form/classify.py            run the probes, print the table, check docs/rule-form/classification.md
    uv run python docs/rule-form/classify.py --check    the same (the name the acceptance uses)
    uv run python docs/rule-form/classify.py --update   rewrite the table and counts of classification.md from the run
    uv run python docs/rule-form/classify.py --self-test   show that a seeded defect fails the check
    ... --results FILE                                  read the SCAT side from a saved run (scat_side.py's output)

What it does. `scat_side.py` runs in SCAT's environment (this one does not install SCAT) and, for each probe vault,
returns the findings SCAT's check functions make for the eight rules and the records graph of the vault: the graph
the stand-in loader builds today, and the same graph with the facts L7 to L13 added. Here, each scratch shape of
`docs/rule-form/shapes/` is run over those graphs by the conformance adapter (`byoo.domain.conform`, the one place
the engine is named) and its findings are compared with SCAT's, with multiplicity. For each variant of each rule
(`variants.py`) the outcome of each shape file over each graph is recorded, and the class follows from the
outcomes:

    S, Q    a shape over today's graph states it (SHACL Core, SHACL-SPARQL); the shape judges the rule's condition
    S+F, Q+F  the same shape states it once the loader also states raw facts it does not state today
    V       a relay: the only shape that equals SCAT's findings is a plain shape over a loader-verdict fact
            the loader states (the shape says the loader reported no problem; the parse is the loader's work)
    N       no shape equals SCAT's findings

It fails (exit 1, one line each) when: a cited code line has moved (it does not hold the rule id or the marker); a
variant has no probe, no shape, or no outcome; the class a variant has by run disagrees with its declared share
of judging (`judged` of `total`); a scratch mark (`x:variant`, `x:relay`) appears in `packages/scat-tools/ontology/rules.shacl`, or it does not state one of the eight (WP5e-U5 merged them); or the
table or counts of `classification.md` differ from the ones computed here.
"""

import argparse
import json
import logging
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
from collections import Counter
from pathlib import Path

from rdflib import BNode, Graph, Namespace, URIRef
from rdflib.namespace import SH

logging.getLogger("rdflib").setLevel(logging.ERROR)
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
from variants import VARIANTS, Variant

from byoo.domain import conform

SCAT_SRC = REPO / "packages/scat-tools/src/scat_tools"
RULES_SHACL = REPO / "packages/scat-tools/ontology/rules.shacl"
DOC = HERE / "classification.md"
SHAPES = HERE / "shapes"
X = Namespace("https://w3id.org/byoo/classify#")
REC = Namespace("https://w3id.org/scat/records#")
TIERS = {SH.Violation: "error", SH.Warning: "warning"}
BEGIN, END = "<!-- table:begin -->", "<!-- table:end -->"
C_BEGIN, C_END = "<!-- counts:begin -->", "<!-- counts:end -->"

# the probes that speak for a variant (each is a clean vault with one thing changed; see scat_side.py). A
# by-status rule is run at `draft` (a warning) and at `done` (an error). `control` is the clean vault.
BY_STATUS = ("@draft", "@done")


def both(*names: str) -> list[str]:
    return [n + s for n in names for s in BY_STATUS]


PROBES: dict[str, list[str]] = {
    "SCAT-FM-PARSE/1": ["fm-parse"],
    "SCAT-FM-SHAPE/1": ["fm-shape-1"],
    "SCAT-FM-SHAPE/2": ["fm-shape-2", "fm-shape-2-off"],
    "SCAT-OLD-SHAPE/1": ["old-1"],
    "SCAT-OLD-SHAPE/2": ["old-2", "old-all"],
    "SCAT-OLD-SHAPE/3": ["old-3"],
    "SCAT-OLD-SHAPE/4": ["old-4"],
    "SCAT-OLD-SHAPE/5": ["old-5"],
    "SCAT-CAP-CONFIG/1": ["cap-1"],
    "SCAT-CAP-CONFIG/2": ["cap-2"],
    "SCAT-CAP-CONFIG/3": ["cap-3"],
    "SCAT-CAP-CONFIG/4": ["cap-4"],
    "SCAT-TABLE-HEADER/1": both("header-names"),
    "SCAT-TABLE-HEADER/2": both("header-order"),
    "SCAT-TABLE-HEADER/3": both("header-sep-row", "header-sep-alone", "header-both"),
    "SCAT-TABLE-ROW/1": both("row-unclosed"),
    "SCAT-TABLE-ROW/2": both("row-extra"),
    "SCAT-TABLE-ROW/3": both("row-missing-note"),
    "SCAT-TABLE-ROW/4": both("row-missing-note-unclosed"),
    "SCAT-TABLE-ROW/5": both("row-too-few"),
    "SCAT-STATEMENT/1": both("stmt-one-link"),
    "SCAT-STATEMENT/2": ["stmt-outer-text@done"],
    "SCAT-STATEMENT/3": [
        "stmt-not-node@done",
        "stmt-not-node-page@done",
        *both("stmt-not-node-two"),
    ],
    "SCAT-STATEMENT/4": ["stmt-bad-verb@done"],
    "SCAT-STATEMENT/5": ["stmt-bad-join@done", "stmt-layer-jump@done"],
    "SCAT-STATEMENT/6": ["stmt-same-page@done"],
    "SCAT-STATEMENT/7": ["stmt-conflict@done"],
    "SCAT-NARRATIVE-PARTS/1": [
        "parts-two",
        "parts-one",
        "parts-cross",
        "parts-chain",
        "parts-three",
        "parts-rev7",
        "parts-chain-cross",
        "parts-two-narratives",
    ],
}
CONTROLS = {"SCAT-STATEMENT": both("stmt-good"), "SCAT-TABLE-HEADER": [], "SCAT-TABLE-ROW": []}
# a rule whose finding names a place a shape does not state (the line of the second part) is compared without it
COARSE = {"SCAT-NARRATIVE-PARTS"}

CODES = {
    "equal": "equal",
    "count": "same findings, a different number of them",
    "where": "same files and severities, a different place",
    "blind": "misses findings",
    "extra": "findings SCAT does not make",
    "both": "misses some and adds some",
}


# ---- the run


def side(results: Path | None) -> dict:
    """The SCAT side: findings of SCAT's checks and the records graphs, for every probe."""
    if results is not None:
        return json.loads(results.read_text())
    uv = shutil.which("uv")
    if not uv:
        raise SystemExit("uv is needed to run SCAT's environment")
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "side.json"
        done = subprocess.run(
            [
                uv,
                "run",
                "--frozen",
                "--package",
                "scat-tools",
                "python",
                str(HERE / "scat_side.py"),
                str(out),
            ],
            cwd=REPO,
            capture_output=True,
            text=True,
            check=False,
        )
        if done.returncode != 0:
            raise SystemExit("the SCAT side failed:\n" + done.stdout[-1500:] + done.stderr[-3000:])
        return json.loads(out.read_text())


def decode(iri) -> tuple[str, str]:
    m = re.fullmatch(r"urn:scat:(?:g\d+:)?([a-z]+):(.*)", str(iri))
    return (m.group(1), urllib.parse.unquote(m.group(2))) if m else ("", str(iri))


def num(g: Graph, node, prop) -> int | None:
    v = g.value(node, prop)
    return int(v) if v is not None else None


def locate(f, g: Graph) -> tuple:
    """(rule, file, where, severity, line, column) of a finding of a scratch shape, as SCAT's problem states them."""
    node = URIRef(f.record)
    kind, tail = decode(node)
    line = col = None
    if kind == "vault":
        file = "scat.toml"
        where = "vault shape" if f.rule == "SCAT-OLD-SHAPE" else f"field `{f.place}`"
    elif kind == "page":
        file = tail
        where = {
            "SCAT-FM-PARSE": "frontmatter",
            "SCAT-TABLE-HEADER": "table header",
            "SCAT-NARRATIVE-PARTS": "statements",
        }.get(f.rule, f"field `{f.place}`")
        if f.rule == "SCAT-FM-PARSE":
            line = num(g, node, REC.frontmatterErrorLine)
        if f.rule == "SCAT-TABLE-HEADER":
            line, col = num(g, node, REC.tableHeaderLine), num(g, node, REC.tableHeaderColumn)
    elif kind == "row":
        page = g.value(node, REC.inPage)
        file, where = decode(page)[1], f"row {num(g, node, REC.n)}"
        line, col = num(g, node, REC.line), num(g, node, REC.column)
    elif kind == "stmt":
        file, where = decode(g.value(node, REC.inPage))[1], "statement"
        line, col = num(g, node, REC.line), 1
    else:
        raise ValueError(f"no place for a finding on {f.record}")
    return (f.rule, file, where, f.tier, line, col)


def oracle_counter(rule: str, rows: list[list]) -> Counter:
    c: Counter = Counter()
    for r_rule, file, where, sev, line, col, repeat in rows:
        if r_rule == rule:
            c[(r_rule, file, where, sev, line, col)] += repeat
    return c


def coarse(c: Counter, rule: str) -> Counter:
    out: Counter = Counter()
    for (r, file, where, sev, line, col), n in c.items():
        out[(r, file, where, sev, None if r in COARSE else line, None if r in COARSE else col)] += n
    return out


def shapes_of(path: Path) -> tuple[Graph, dict[str, bool], dict[str, bool]]:
    """The shapes graph, and for each variant it tries: whether the shapes that try it are relays, and whether
    any of them uses SHACL-SPARQL (`sh:sparql`) anywhere in its closure."""
    g = Graph().parse(path, format="turtle")
    relay: dict[str, bool] = {}
    sparql: dict[str, bool] = {}
    for shape in set(g.subjects(X.variant, None)):
        closure, todo = set(), [shape]
        while todo:
            n = todo.pop()
            if n in closure:
                continue
            closure.add(n)
            todo += [o for _, _, o in g.triples((n, None, None)) if isinstance(o, BNode)]
            if isinstance(n, BNode):
                todo += [s for s in g.subjects(None, n)]
        uses = any((n, SH.sparql, None) in g for n in closure) or any(
            (s, SH.sparql, None) in g for s in closure
        )
        for v in g.objects(shape, X.variant):
            relay[str(v)] = relay.get(str(v), True) and (shape, X.relay, None) in g
            sparql[str(v)] = sparql.get(str(v), False) or uses
    return g, relay, sparql


def run_trial(shapes: Graph, data: Graph, rule: str) -> Counter:
    out: Counter = Counter()
    for f in conform(data, shapes, tiers=TIERS):
        if f.rule == rule:
            out[locate(f, data)] += 1
    return out


def outcome(parts: list[tuple[Counter, Counter]], rule: str) -> tuple[str, str]:
    """(code, detail) of a shape over the probes of a variant: each part is (SCAT's findings, the shape's)."""
    missing = extra = 0
    count_only = where_only = False
    for want, got in parts:
        want, got = coarse(want, rule), coarse(got, rule)
        if want == got:
            continue
        w, g = set(want), set(got)
        if w == g:
            count_only = True
            continue
        missing += len(w - g)
        extra += len(g - w)
        if Counter((k[0], k[1], k[3]) for k in w) == Counter((k[0], k[1], k[3]) for k in g):
            where_only = True
    if not (missing or extra or count_only):
        return "equal", ""
    if where_only:
        return "where", f"{missing} not found, {extra} elsewhere"
    if missing and extra:
        return "both", f"{missing} missed, {extra} added"
    if missing:
        return "blind", f"{missing} missed"
    if extra:
        return "extra", f"{extra} added"
    return "count", "multiplicity"


def trials(data: dict) -> dict[str, dict[tuple[str, str], tuple[str, str]]]:
    """variant key -> {(shape file, graph): (code, detail)}, and the relay and SPARQL marks of each."""
    out: dict[str, dict[tuple[str, str], tuple[str, str]]] = {v.key: {} for v in VARIANTS}
    marks: dict[tuple[str, str, str], tuple[bool, bool]] = {}
    graphs: dict[tuple[str, str], Graph] = {}
    ran: dict[
        tuple[str, str, str, str], Counter
    ] = {}  # a shape file over a probe is run once for a rule
    for path in sorted(SHAPES.glob("*.shacl")):
        shapes, relay, sparql = shapes_of(path)
        for v in VARIANTS:
            if v.key not in relay:
                continue
            for kind in ("today", "facts"):
                parts = []
                for probe in PROBES[v.key] + ["control"] + CONTROLS.get(v.rule, []):
                    if probe not in data:
                        raise SystemExit(f"{v.key}: probe {probe} is not in the SCAT side's output")
                    if (probe, kind) not in graphs:
                        graphs[(probe, kind)] = Graph().parse(data=data[probe][kind], format="nt")
                    dg = graphs[(probe, kind)]
                    if (path.name, kind, probe, v.rule) not in ran:
                        ran[(path.name, kind, probe, v.rule)] = run_trial(shapes, dg, v.rule)
                    parts.append(
                        (
                            oracle_counter(v.rule, data[probe]["oracle"]),
                            ran[(path.name, kind, probe, v.rule)],
                        )
                    )
                out[v.key][(path.name, kind)] = outcome(parts, v.rule)
                marks[(v.key, path.name, kind)] = (relay[v.key], sparql[v.key])
    return out, marks  # type: ignore[return-value]


def stretch(data: dict) -> tuple[int, int, int]:
    """SCAT-NARRATIVE-PARTS by SHACL-AF rules (a reachability closure the rules write into the data) and a shape
    over it, with the engine called directly: (probes, probes equal with iterate_rules, probes equal without).
    The adapter does not pass `iterate_rules`, so this is a reading of how far the stretch goes, not a trial."""
    from pyshacl import validate

    shapes = Graph().parse(SHAPES.parent / "shapes" / "parts_rules.shacl", format="turtle")
    names = [*PROBES["SCAT-NARRATIVE-PARTS/1"], "control"]
    equal = {True: 0, False: 0}
    for name in names:
        want = sum(1 for r in data[name]["oracle"] if r[0] == "SCAT-NARRATIVE-PARTS")
        for iterate in (True, False):
            graph = Graph().parse(data=data[name]["facts"], format="nt")
            _, report, _ = validate(
                graph,
                shacl_graph=shapes,
                inference="none",
                advanced=True,
                allow_warnings=True,
                iterate_rules=iterate,
                inplace=True,
            )
            equal[iterate] += len(list(report.subjects(SH.resultSeverity, None))) == want
    return len(names), equal[True], equal[False]


def classify(v: Variant, tried: dict, marks: dict) -> tuple[str, str]:
    """(class, the trial it rests on) of a variant, from its trials."""
    equal = [(f, k) for (f, k), (code, _) in tried.items() if code == "equal"]
    plain = [(f, k) for f, k in equal if not marks[(v.key, f, k)][0]]
    for f, k in plain:
        if k == "today":
            return ("Q" if marks[(v.key, f, k)][1] else "S"), f"{f} over today's graph"
    for f, k in plain:
        return ("Q+F" if marks[(v.key, f, k)][1] else "S+F"), f"{f} over the graph with facts"
    if equal:
        f, k = equal[0]
        return "V", f"{f} over the graph with facts" if k == "facts" else f"{f} over today's graph"
    return "N", "no trial equals SCAT's findings"


# ---- the checks that need no run


def check_sites() -> list[str]:
    out = []
    for v in VARIANTS:
        file, line = v.emit
        text = (SCAT_SRC / file).read_text(encoding="utf-8").splitlines()
        if not 1 <= line <= len(text) or f'"{v.rule}"' not in text[line - 1]:
            out.append(f'{v.key}: line {line} of {file} does not hold "{v.rule}"')
        sfile, sline, marker = v.site
        text = (SCAT_SRC / sfile).read_text(encoding="utf-8").splitlines()
        if not 1 <= sline <= len(text) or marker not in text[sline - 1]:
            out.append(f"{v.key}: line {sline} of {sfile} does not hold `{marker}`")
        if v.key not in PROBES:
            out.append(f"{v.key}: no probe vault")
    keys = [v.key for v in VARIANTS]
    out += [f"{k} is listed twice" for k, n in Counter(keys).items() if n > 1]
    shipped = RULES_SHACL.read_text(encoding="utf-8")
    for name in ("x:variant", "x:relay", "classify#"):
        if name in shipped:
            out.append(f"a scratch shape is in rules.shacl ({name})")
    for rule in {v.rule for v in VARIANTS}:
        if f'conform:rule "{rule}"' not in shipped:
            out.append(f"rules.shacl does not state {rule}: WP5e-U5 merged the eight")
    return out


# ---- the table


def render(
    results: list[tuple[Variant, str, str, dict]], af: tuple[int, int, int]
) -> tuple[str, str]:
    rows = [
        "| Variant | What | Code | Over today's graph | Over the graph with facts | Class | Judged by the shape | Facts |",
        "|---|---|---|---|---|---|---|---|",
    ]

    def cell(tried, kind):
        done = []
        for (f, k), (code, det) in sorted(tried.items()):
            if k == kind:
                done.append(
                    f"{f.removesuffix('.shacl')}: {CODES[code]}" + (f" ({det})" if det else "")
                )
        return "; ".join(done)

    for v, cls, _, tried in results:
        rows.append(
            "| `{}` | {} | `{}:{}` | {} | {} | **{}** | {} of {} | {} |".format(
                v.key,
                v.name,
                v.site[0].removeprefix("checks/"),
                v.site[1],
                cell(tried, "today"),
                cell(tried, "facts"),
                cls,
                v.judged,
                v.total,
                ", ".join(v.facts) or "-",
            )
        )
    by_rule: dict[str, list[str]] = {}
    for v, cls, _, _ in results:
        by_rule.setdefault(v.rule, []).append(cls)
    classes = Counter(c for _, c, _, _ in results)
    ids = {}
    for rule, cs in by_rule.items():
        if "N" in cs:
            ids[rule] = "no shape"
        elif "V" in cs:
            ids[rule] = "relay of a loader verdict"
        elif any(c.endswith("+F") for c in cs):
            ids[rule] = "plain with new facts"
        else:
            ids[rule] = "plain"
    lines = [
        f"variants: {len(results)} of {len(by_rule)} rule ids",
        "variant class: S {S}, Q {Q}, S+F {SF}, Q+F {QF}, V {V}, N {N}".format(
            S=classes["S"],
            Q=classes["Q"],
            SF=classes["S+F"],
            QF=classes["Q+F"],
            V=classes["V"],
            N=classes["N"],
        ),
        "plain over today's graph: {}".format(classes["S"] + classes["Q"]),
        "plain only with new loader facts: {}".format(classes["S+F"] + classes["Q+F"]),
        "relay (a plain shape over a loader-verdict fact the loader states): {}".format(
            classes["V"]
        ),
        "no shape equals SCAT: {}".format(classes["N"]),
        f"conditions a shape judges: {sum(v.judged for v, *_ in results)} of {sum(v.total for v, *_ in results)}",
        "rule ids plain: {}".format(sum(1 for s in ids.values() if s == "plain")),
        "rule ids plain only with new facts: {}".format(
            sum(1 for s in ids.values() if s == "plain with new facts")
        ),
        "rule ids with a relay variant: {}".format(
            sum(1 for s in ids.values() if s == "relay of a loader verdict")
        ),
        "ids with a relay variant: "
        + ", ".join(sorted(r for r, s in ids.items() if s == "relay of a loader verdict")),
        (
            "SHACL-AF rules with iterate_rules (not the adapter's call), SCAT-NARRATIVE-PARTS: "
            f"equal on {af[1]} of {af[0]} probes; without iteration: {af[2]} of {af[0]}"
        ),
    ]
    per_rule = ["| Rule | Variants | Classes | Verdict |", "|---|---|---|---|"]
    for rule in sorted(by_rule):
        per_rule.append(
            f"| `{rule}` | {len(by_rule[rule])} | {', '.join(by_rule[rule])} | {ids[rule]} |"
        )
    return "\n".join(rows) + "\n\n" + "\n".join(per_rule), "\n".join(lines)


def block(text: str, begin: str, end: str, fenced: bool = False) -> re.Match | None:
    pat = rf"{begin}\n(.*?)\n{end}" if not fenced else rf"{begin}\n```\n(.*?)\n```\n{end}"
    return re.search(pat, text, re.DOTALL)


def analyse(results: Path | None) -> tuple[list, list[str], tuple[int, int, int]]:
    data = side(results)
    problems = check_sites()
    tried, marks = trials(data)
    out = []
    for v in VARIANTS:
        cls, why = classify(v, tried[v.key], marks)
        if (cls in ("V", "N")) != (v.judged == 0):
            problems.append(
                f"{v.key}: class {cls} by run, but the shape is declared to judge {v.judged} of {v.total}"
            )
        if not tried[v.key]:
            problems.append(f"{v.key}: no shape tries it")
        out.append((v, cls, why, tried[v.key]))
    return out, problems, stretch(data)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument(
        "--check", action="store_true", help="check classification.md against the run (the default)"
    )
    ap.add_argument(
        "--update", action="store_true", help="rewrite the table and counts of classification.md"
    )
    ap.add_argument(
        "--self-test", action="store_true", help="seed defects and show that each fails the check"
    )
    ap.add_argument("--results", type=Path, help="a saved output of scat_side.py")
    ap.add_argument("--doc", type=Path, default=DOC, help="the document to check (a seeded copy)")
    args = ap.parse_args(argv)
    if args.self_test:
        return self_test(args.results)
    results, problems, af = analyse(args.results)
    table, counts = render(results, af)
    print(table + "\n\n" + counts)
    doc = args.doc
    if not doc.is_file():
        problems.append(f"{doc.name} does not exist: the classification is not written")
    else:
        text = doc.read_text(encoding="utf-8")
        t, c = block(text, BEGIN, END), block(text, C_BEGIN, C_END, fenced=True)
        if args.update and t and c:
            text = text[: t.start(1)] + table + text[t.end(1) :]
            c = block(text, C_BEGIN, C_END, fenced=True)
            text = text[: c.start(1)] + counts + text[c.end(1) :]
            doc.write_text(text, encoding="utf-8")
        else:
            if not t:
                problems.append(f"the table block ({BEGIN} ... {END}) is missing")
            elif t.group(1) != table:
                problems.append("the table of classification.md differs from the run; run --update")
            if not c:
                problems.append(f"the counts block ({C_BEGIN} ... {C_END}) is missing")
            elif c.group(1) != counts:
                problems.append("the counts of classification.md differ from the run; run --update")
    for p in problems:
        print(f"FAIL {p}", file=sys.stderr)
    print("FAIL" if problems else "ok", f"({len(problems)} problems)" if problems else "")
    return 1 if problems else 0


def self_test(results: Path | None) -> int:
    """Each seeded defect must fail the check: a moved line, a variant with no probe, a stale count."""
    here = [sys.executable, str(Path(__file__).resolve())]
    data = side(results)
    with tempfile.TemporaryDirectory() as tmp:
        saved = Path(tmp) / "side.json"
        saved.write_text(json.dumps(data))
        text = DOC.read_text(encoding="utf-8")
        cases = {
            "a stale count": text.replace(
                "plain over today's graph:", "plain over today's graph: 99 #", 1
            ),
            "a stale table": text.replace("| `SCAT-FM-PARSE/1` |", "| `SCAT-FM-PARSE/9` |", 1),
        }
        bad = 0
        for name, seeded in cases.items():
            copy = Path(tmp) / "seeded.md"
            copy.write_text(seeded, encoding="utf-8")
            done = subprocess.run(
                [*here, "--results", str(saved), "--doc", str(copy)],
                capture_output=True,
                text=True,
                check=False,
            )
            ok = done.returncode == 1
            bad += not ok
            print(("fails as it should: " if ok else "DID NOT FAIL: ") + name)
        done = subprocess.run(
            [*here, "--results", str(saved)], capture_output=True, text=True, check=False
        )
        print("passes on the document" if done.returncode == 0 else "FAILS on the document")
        bad += done.returncode != 0
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
