"""Check and count the classification of SCAT's rules (WP5b D-1; scope R-4 ids, R-7 counts).

Run from anywhere:

    uv run --frozen docs/domain-rules.py            check docs/domain-rules.md and print the counts
    uv run --frozen docs/domain-rules.py --update   rewrite the counts block of the table from the code
    uv run --frozen docs/domain-rules.py --table F  check another copy of the table (a seeded defect)

What it reads (read only; nothing is imported from scat_tools, so nothing needs installing):

- the registry: the ids of `SEVERITY`, which `checks/problem.py` derives from `checks/rules.ini` (read here
  from the file), and the
  functions registered with `@page_rule` / `@vault_rule` in the modules `checks/run.py` imports, with the
  ids each emits (string literals and module constants in the function body);
- the table: every row of `docs/domain-rules.md` that starts with a rule id.

It fails (exit 1, one line per problem) when: a registered id has no row, a row names an id that is not
registered, an id has two rows, a registered function emits an id that SEVERITY lacks, or SEVERITY lists an
id no function emits; when a row's severity differs from SEVERITY, its status behaviour does not match
(by-status ids are `threshold` or `ladder`; no other id is), a class, kind or loader code is not one the
document defines, or a class is not backed by a reason; when the code line a row cites does not hold the
id, or the test file it cites is missing or does not mention the id; and when the counts block of the
document differs from the counts computed here.
Standard library only.
"""

import argparse
import ast
import configparser
import re
import sys
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
CHECKS = REPO / "packages/scat-tools/src/scat_tools/checks"
TESTS = REPO / "packages/scat-tools/tests/checks"
DOC = REPO / "docs/domain-rules.md"

ID = re.compile(r"SCAT-[A-Z]+(?:-[A-Z]+)*")
BEGIN, END = "<!-- counts:begin -->", "<!-- counts:end -->"

COLUMNS = ("id", "tests", "severity", "status", "kind", "cls", "why", "loader", "code", "test")
SEVERITIES = {"error", "warning", "by status"}
STATUS = {"none", "threshold", "ladder", "done-only"}
CLASSES = {
    "S": "plain shape, SHACL Core",
    "Q": "plain shape, SHACL-SPARQL",
    "W": "not plain: written form",
    "E": "not plain: configuration or environment",
    "R": "not plain: registered function",
}
PLAIN = {"S", "Q"}
KINDS = {
    "field presence",
    "value in value set",
    "reference cardinality",
    "reference resolves",
    "edge ends match declared pair",
    "identity unique within scope",
    "completeness: reference resolution",
    "completeness: connectivity",
    "completeness: coverage",
    "written form",
    "configuration",
    "exception",
}
LOADER = {"-", "L1", "L2", "L3", "L4", "L5"}


def literals(node: ast.AST, consts: dict[str, str]) -> set[str]:
    """Rule ids named in a function: string literals and module constants holding one."""
    found = set()
    for n in ast.walk(node):
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and ID.fullmatch(n.value):
            found.add(n.value)
        elif isinstance(n, ast.Name) and n.id in consts:
            found.add(consts[n.id])
    return found


def reach(name: str, funcs: dict, consts: dict[str, str], seen: set[str]) -> set[str]:
    """The ids a function emits itself or through the helpers of its module that it calls."""
    if name in seen:
        return set()
    seen.add(name)
    found = literals(funcs[name], consts)
    for n in ast.walk(funcs[name]):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in funcs:
            found |= reach(n.func.id, funcs, consts, seen)
    return found


def registry() -> tuple[dict[str, str], dict[str, set[str]], list[str]]:
    """(id -> severity in SEVERITY, id -> the registered functions that emit it, problems)."""
    problems: list[str] = []
    # SEVERITY is derived (WP5b U3): read the declarations it is derived from, the way problem.py does
    cp = configparser.ConfigParser(interpolation=None, delimiters=("=",), comment_prefixes=("#",))
    cp.optionxform = str
    cp.read_string((CHECKS / "rules.ini").read_text(encoding="utf-8"))
    sev: dict[str, str] = {}
    for rid in cp.sections():
        if rid != "exceptions":
            follows = cp[rid].get("status_form") in {"threshold", "ladder"}
            sev[rid] = "by status" if follows else cp[rid]["tier"]
    src = (CHECKS / "problem.py").read_text(encoding="utf-8")
    if (
        not sev
        or 'BY_STATUS = "by status"' not in src
        or "SEVERITY = REGISTRY.tier_table" not in src
    ):
        problems.append("problem.py: SEVERITY is not derived from rules.ini in the expected form")
    run = ast.parse((CHECKS / "run.py").read_text(encoding="utf-8"))
    modules = [
        a.name
        for n in ast.walk(run)
        if isinstance(n, ast.ImportFrom) and n.module == "scat_tools.checks"
        for a in n.names
        if a.name != "ctx"
    ]
    emitters: dict[str, set[str]] = {}
    for m in modules:
        mod = ast.parse((CHECKS / f"{m}.py").read_text(encoding="utf-8"))
        consts = {
            n.targets[0].id: n.value.value
            for n in mod.body
            if isinstance(n, ast.Assign)
            and isinstance(n.targets[0], ast.Name)
            and isinstance(n.value, ast.Constant)
            and isinstance(n.value.value, str)
            and ID.fullmatch(n.value.value)
        }
        funcs = {f.name: f for f in mod.body if isinstance(f, ast.FunctionDef)}

        for name, f in funcs.items():
            kinds = {d.id for d in f.decorator_list if isinstance(d, ast.Name)}
            if kinds & {"page_rule", "vault_rule"}:
                for rid in reach(name, funcs, consts, set()):
                    emitters.setdefault(rid, set()).add(f"{m}.{name}")
    return sev, emitters, problems


def read_rows(path: Path) -> tuple[list[dict[str, str]], str, list[str]]:
    text = path.read_text(encoding="utf-8")
    rows, problems = [], []
    for line in text.splitlines():
        if not line.startswith("| `SCAT-"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != len(COLUMNS):
            problems.append(f"row has {len(cells)} cells, not {len(COLUMNS)}: {line[:60]}")
            continue
        row = dict(zip(COLUMNS, (c.replace("`", "") for c in cells), strict=True))
        rows.append(row)
    return rows, text, problems


def check(rows, sev, emitters) -> list[str]:
    out: list[str] = []
    ids = Counter(r["id"] for r in rows)
    reg = set(sev)
    out += [f"registered id has no row: {i}" for i in sorted(reg - set(ids))]
    out += [f"row names an id that is not registered: {i}" for i in sorted(set(ids) - reg)]
    out += [f"id has {n} rows: {i}" for i, n in sorted(ids.items()) if n > 1]
    out += [f"no registered function emits {i}" for i in sorted(reg - set(emitters))]
    out += [
        f"a registered function emits {i}, which SEVERITY lacks"
        for i in sorted(set(emitters) - reg)
    ]
    for r in rows:
        i = r["id"]
        if i not in reg:
            continue
        if r["severity"] != sev[i]:
            out.append(f"{i}: severity `{r['severity']}`, SEVERITY says `{sev[i]}`")
        if r["status"] not in STATUS:
            out.append(f"{i}: status behaviour `{r['status']}` is not one of {sorted(STATUS)}")
        follows = r["status"] in {"threshold", "ladder"}
        if follows != (sev[i] == "by status"):
            out.append(f"{i}: status behaviour `{r['status']}` does not fit severity `{sev[i]}`")
        if r["cls"] not in CLASSES:
            out.append(f"{i}: class `{r['cls']}` is not one of {sorted(CLASSES)}")
        if r["kind"] not in KINDS:
            out.append(f"{i}: kind `{r['kind']}` is not one the document defines")
        if not set(r["loader"].replace(" ", "").split(",")) <= LOADER:
            out.append(f"{i}: loader code `{r['loader']}` is not one the document defines")
        if len(r["why"]) < 20 or len(r["tests"]) < 10:
            out.append(f"{i}: the row gives no reason or no statement of what it tests")
        out += check_evidence(r)
    return out


def check_evidence(r) -> list[str]:
    i, out = r["id"], []
    m = re.fullmatch(r"([a-z]+\.py):(\d+)", r["code"])
    if not m:
        return [f"{i}: code evidence `{r['code']}` is not file.py:line"]
    lines = (CHECKS / m.group(1)).read_text(encoding="utf-8").splitlines()
    n = int(m.group(2))
    if not 1 <= n <= len(lines) or f'"{i}"' not in lines[n - 1]:
        out.append(f'{i}: line {n} of {m.group(1)} does not hold "{i}"')
    t = TESTS / r["test"]
    if not t.is_file():
        out.append(f"{i}: test file {r['test']} does not exist")
    elif not re.search(rf"{re.escape(i)}(?![A-Z-])", t.read_text(encoding="utf-8")):
        out.append(f"{i}: test file {r['test']} does not mention {i}")
    return out


def counts(rows, emitters) -> str:
    cls = Counter(r["cls"] for r in rows)
    plain = sum(cls[c] for c in PLAIN)
    n = len(rows)
    sev = Counter(r["severity"] for r in rows)
    stat = Counter(r["status"] for r in rows)
    dep = sum(1 for r in rows if r["cls"] in PLAIN and r["loader"] != "-")
    funcs = {f for fs in emitters.values() for f in fs}
    lines = [
        f"rule ids: {n} (registered functions: {len(funcs)})",
        f"plain shape: {plain} (SHACL Core {cls['S']}, SHACL-SPARQL {cls['Q']})",
        f"plain shape with no loader dependency: {plain - dep}",
        "not plain: {} (written form {}, configuration or environment {}, registered function {})".format(
            n - plain, cls["W"], cls["E"], cls["R"]
        ),
        "severity: error {}, warning {}, by status {}".format(
            sev["error"], sev["warning"], sev["by status"]
        ),
        "status behaviour: none {}, threshold {}, ladder {}, done-only {}".format(
            stat["none"], stat["threshold"], stat["ladder"], stat["done-only"]
        ),
        "TS-1 trigger (all but at most two plain): {} ({} not plain)".format(
            "met" if n - plain <= 2 else "not met", n - plain
        ),
    ]
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--table", type=Path, default=DOC, help="the table to check")
    ap.add_argument("--update", action="store_true", help="rewrite the counts block")
    args = ap.parse_args()
    sev, emitters, problems = registry()
    rows, text, more = read_rows(args.table)
    problems += more + check(rows, sev, emitters)
    block = counts(rows, emitters)
    m = re.search(rf"{BEGIN}\n```\n(.*?)\n```\n{END}", text, re.DOTALL)
    if args.update and m:
        text = text[: m.start(1)] + block + text[m.end(1) :]
        args.table.write_text(text, encoding="utf-8")
    elif not m:
        problems.append(f"the counts block ({BEGIN} ... {END}) is missing")
    elif m.group(1) != block:
        problems.append("the counts block differs from the counts computed here; run --update")
    print(block)
    for p in problems:
        print(f"FAIL {p}", file=sys.stderr)
    print("FAIL" if problems else "ok", f"({len(problems)} problems)" if problems else "")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
