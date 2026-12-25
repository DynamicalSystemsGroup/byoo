"""Check and count the classification of SCAT's rules (WP5b D-1; scope R-4 ids, R-7 counts).

Run from anywhere:

    uv run --frozen docs/domain-rules.py            check docs/domain-rules.md and print the counts
    uv run --frozen docs/domain-rules.py --update   rewrite the counts block of the table from the code
    uv run --frozen docs/domain-rules.py --table F  check another copy of the table (a seeded defect)

What it reads (read only; nothing is imported from scat_tools, so nothing needs installing):

- the registry: the ids of `SEVERITY`, which `checks/problem.py` derives from `checks/rules.ini` and the ladders
  of `coupling.ini` (read here from the files), and the
  functions registered with `@page_rule` / `@vault_rule` in the modules `checks/run.py` imports, with the
  ids each emits (string literals and module constants in the function body);
- the table: every row of `docs/domain-rules.md` that starts with a rule id;
- the shapes: the rule ids that `packages/scat-tools/ontology/rules.shacl` states (the route column must agree).

It fails (exit 1, one line per problem) when: a registered id has no row, a row names an id that is not
registered, an id has two rows, a registered function emits an id that SEVERITY lacks, or SEVERITY lists an
id no function emits; when the route of a row disagrees with the shapes file; when a row's severity differs from SEVERITY, its status behaviour does not match
(by-status ids are `threshold` or `ladder`; no other id is), a class, kind or loader code is not one the
document defines, or a class is not backed by a reason; when the code line a row cites does not hold the
id, or the test file it cites is missing or does not mention the id; and when the counts block of the
document differs from the counts computed here.

WP5e-U2: the class of each of the eight rows must equal the class `docs/rule-form/classify.py` found by run, as
recorded in the per-rule table of `docs/rule-form/classification.md` (F: plain with new loader facts; V: a relay
of a loader verdict, a plain shape over a loader-verdict fact; N: no shape; the classes S and Q are plain over
today's graph).

WP5f-U4 (R-11): every rule states a locality (`record`, `neighbourhood <n>` or `global: <reason>`): the `locality` key
of its section in `rules.ini`, the last column of the table and the table of the section "Locality" must agree, and the
script fails on a rule without one, on a malformed one, on a global one whose reason is under 20 characters, and on a
rule of the section "Locality" with no statement of what it reads.

D-6 (WP5b U6, R-13): the same run also checks the section "Status readers" of the document. It scans the domain
files of packages/scat-tools (checks/**, tbox.py, tbox_view.py, ontology/scat.ttl, guides/**, mcp_server/prompts.py)
for the status tokens `done`, `stub`, `BY_STATUS`, `required_from`, `requiredFrom` and for the read calls
`status_of`, `by_status`, `as_done`, `carries_status`, `NO_STATUS_TYPES`, `TBOX.statuses`, and fails when the
hits differ from the tables of the section: a file with hits and no row (or a row and no hits), a total that
differs, a listed reader place (file:line) that holds no token, a form or coupling element the document does
not define, a test that is not in tests/domain/test_status_readers.py, or a counts block that differs.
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
PKG = REPO / "packages/scat-tools"
SCAT_SRC = PKG / "src/scat_tools"
READER_TESTS = REPO / "tests/domain/test_status_readers.py"
CONTRACTS = REPO / "docs/contracts"
SHAPES = REPO / "packages/scat-tools/ontology/rules.shacl"
ROUTES = {"shape", "function"}

ID = re.compile(r"SCAT-[A-Z]+(?:-[A-Z]+)*")
# WP5f R-11: the forms of a rule's locality (`rules.ini`, the last column of the table, the table of the section "Locality")
LOCALITY = re.compile(r"record|neighbourhood [1-9][0-9]*|global: \S.*")
MIN_REASON = 20  # characters a global rule's reason is at least
BEGIN, END = "<!-- counts:begin -->", "<!-- counts:end -->"

COLUMNS = (
    "id",
    "tests",
    "severity",
    "status",
    "kind",
    "cls",
    "why",
    "loader",
    "code",
    "test",
    "route",
    "locality",
)
SEVERITIES = {"error", "warning", "by status"}
STATUS = {"none", "threshold", "ladder", "done-only"}
CLASSES = {
    "S": "plain shape, SHACL Core",
    "Q": "plain shape, SHACL-SPARQL",
    "F": "plain shape only once the loader states new raw facts (WP5e-U2: docs/rule-form/classification.md)",
    "V": "relay: a variant is a plain shape over a loader-verdict fact the loader states (a parser's rejection)",
    "N": "no shape equals the check (none by run)",
    "U": "not tried: the rule judges the pages against the record store (X_P), which is no part of the graph of "
    "X_D the loader builds; no shape was run for it (WP5d-U8)",
}
PLAIN = {"S", "Q"}
WITH_FACTS = {"F"}
RELAYS = {"V"}
# a rule whose shipped shape is a relay (it repeats a verdict the loader gives and judges nothing; `rules.shacl`,
# `:ModeConfig` tests only `rec:attributionProblem`): it is among the plain shapes and is counted apart
SHIPPED_RELAYS = {"SCAT-MODE-CONFIG"}
CLASSIFICATION = REPO / "docs/rule-form/classification.md"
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
LOADER = {"-", "L1", "L2", "L3", "L4", "L5", "L6", "L7", "L8", "L9", "L10", "L11", "L12", "L13"}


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
    # the rules graded by status are those that carry a ladder in the pairing's coupling declarations
    cc = configparser.ConfigParser(interpolation=None, delimiters=("=",), comment_prefixes=("#",))
    cc.optionxform = str
    cc.read_string((PKG / "src/scat_tools/coupling.ini").read_text(encoding="utf-8"))
    graded = {cc[s]["constraint"] for s in cc.sections() if cc[s].get("kind") == "ladder"}
    sev: dict[str, str] = {}
    for rid in cp.sections():
        if rid != "exceptions":
            sev[rid] = "by status" if rid in graded else cp[rid]["tier"]
    src = (CHECKS / "problem.py").read_text(encoding="utf-8")
    if (
        not sev
        or 'BY_STATUS = "by status"' not in src
        or "REGISTRY.tier_table()" not in src
        or "coupling.LADDERED" not in src
    ):
        problems.append(
            "problem.py: SEVERITY is not derived from rules.ini and coupling.ini in the expected form"
        )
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


def ini_localities() -> tuple[dict[str, str], list[str]]:
    """(rule id -> the `locality` statement of its section in rules.ini, problems)."""
    cp = configparser.ConfigParser(interpolation=None, delimiters=("=",), comment_prefixes=("#",))
    cp.optionxform = str
    cp.read_string((CHECKS / "rules.ini").read_text(encoding="utf-8"))
    found: dict[str, str] = {}
    problems: list[str] = []
    for rid in cp.sections():
        if rid == "exceptions":
            continue
        value = " ".join(cp[rid].get("locality", "").split())
        found[rid] = value
        problems += locality_problems(rid, value, "rules.ini")
    return found, problems


def locality_problems(rid: str, value: str, where: str) -> list[str]:
    if not value:
        return [f"{rid}: no locality in {where}"]
    if not LOCALITY.fullmatch(value):
        return [
            f"{rid}: locality `{value}` in {where} is none of record, neighbourhood <n>, global: <reason>"
        ]
    if value.startswith("global") and len(value.removeprefix("global:").strip()) < MIN_REASON:
        return [f"{rid}: the reason of a global rule in {where} is under {MIN_REASON} characters"]
    return []


def read_locality_table(text: str) -> tuple[dict[str, tuple[str, str]], list[str]]:
    """The table of the section "Locality": rule id -> (locality, what it reads); rows start `| SCAT-`."""
    rows: dict[str, tuple[str, str]] = {}
    problems: list[str] = []
    for line in text.splitlines():
        if not line.startswith("| SCAT-"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 3:
            problems.append(f"locality table: row has {len(cells)} cells, not 3: {line[:60]}")
        elif cells[0] in rows:
            problems.append(f"locality table: id has two rows: {cells[0]}")
        else:
            rows[cells[0]] = (cells[1], cells[2])
    return rows, problems


def check_locality(rows, text: str) -> list[str]:
    ini, out = ini_localities()
    table, more = read_locality_table(text)
    out += more
    by_id = {r["id"]: r["locality"] for r in rows}
    for rid, value in ini.items():
        if rid in by_id and by_id[rid] != value:
            out.append(f"{rid}: the table says `{by_id[rid]}`, rules.ini says `{value}`")
        if rid not in table:
            out.append(f"{rid}: no row in the table of the section Locality")
        else:
            if table[rid][0] != value:
                out.append(
                    f"{rid}: the section Locality says `{table[rid][0]}`, rules.ini says `{value}`"
                )
            if len(table[rid][1]) < MIN_REASON:
                out.append(f"{rid}: the section Locality does not say what the rule reads")
    out += [
        f"locality table names {i}, which is not a rule of rules.ini"
        for i in sorted(set(table) - set(ini))
    ]
    for rid, value in by_id.items():
        out += locality_problems(rid, value, "the table")
    return out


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


def shaped(path: Path = SHAPES) -> set[str]:
    """The rule ids the shapes file states (`conform:rule "<id>"`)."""
    return set(re.findall(r'conform:rule "([^"]+)"', path.read_text(encoding="utf-8")))


def check(rows, sev, emitters) -> list[str]:
    out: list[str] = []
    stated = shaped()
    out += [f"the shapes state {i}, which is not registered" for i in sorted(stated - set(sev))]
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
        if r["route"] not in ROUTES:
            out.append(f"{i}: route `{r['route']}` is not one of {sorted(ROUTES)}")
        elif (r["route"] == "shape") != (i in stated):
            out.append(f"{i}: route `{r['route']}` disagrees with the shapes file ({SHAPES.name})")
        elif r["route"] == "shape" and r["cls"] not in PLAIN | WITH_FACTS | RELAYS:
            out.append(f"{i}: route `shape` for a rule classed `{r['cls']}`, which no shape equals")
        if r["cls"] == "U" and r["route"] != "function":
            out.append(
                f"{i}: class `U` (not tried as a shape) is a rule that stays on its function"
            )
        if not set(r["loader"].replace(" ", "").split(",")) <= LOADER:
            out.append(f"{i}: loader code `{r['loader']}` is not one the document defines")
        if len(r["why"]) < 20 or len(r["tests"]) < 10:
            out.append(f"{i}: the row gives no reason or no statement of what it tests")
        out += check_evidence(r)
    return out


def classified() -> dict[str, str]:
    """Rule id -> the class its row must have, from the per-rule table of `docs/rule-form/classification.md`
    (the table `classify.py` generates from its run): V or N if any variant is; else F if any needs new facts;
    else Q or S."""
    text = CLASSIFICATION.read_text(encoding="utf-8")
    out = {}
    for m in re.finditer(r"^\| `(SCAT-[A-Z-]+)` \| \d+ \| ([^|]+) \|", text, re.MULTILINE):
        classes = [c.strip() for c in m.group(2).split(",")]
        if "V" in classes or "N" in classes:
            out[m.group(1)] = "V" if "V" in classes else "N"
        elif any(c.endswith("+F") for c in classes):
            out[m.group(1)] = "F"
        else:
            out[m.group(1)] = "Q" if "Q" in classes else "S"
    return out


def check_classified(rows) -> list[str]:
    """The eight rows agree with the run of `docs/rule-form/classify.py` (WP5e-U2)."""
    want = classified()
    out = [
        f"{i}: classed by run in classification.md but has no row"
        for i in sorted(set(want) - {r["id"] for r in rows})
    ]
    for r in rows:
        if r["id"] in want and r["cls"] != want[r["id"]]:
            out.append(
                f"{r['id']}: class `{r['cls']}`, but classification.md (by run) says `{want[r['id']]}`"
            )
        if r["id"] not in want and r["cls"] in WITH_FACTS | RELAYS | {"N"}:
            out.append(f"{r['id']}: class `{r['cls']}` has no run in classification.md")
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
    # a test of the checks package, or (a path from the repository root) a test of the root suite
    t = REPO / r["test"] if r["test"].startswith("tests/") else TESTS / r["test"]
    if not t.is_file():
        out.append(f"{i}: test file {r['test']} does not exist")
    elif not re.search(rf"{re.escape(i)}(?![A-Z-])", t.read_text(encoding="utf-8")):
        out.append(f"{i}: test file {r['test']} does not mention {i}")
    return out


def locality_line(rows) -> str:
    kinds = Counter(r["locality"].split()[0].removesuffix(":") for r in rows)
    reach = Counter(r["locality"] for r in rows if r["locality"].startswith("neighbourhood"))
    reaches = ", ".join(
        f"{k.split()[1]} hop{'s' if k != 'neighbourhood 1' else ''}: {n}"
        for k, n in sorted(reach.items())
    )
    return f"locality: record {kinds['record']}, neighbourhood {kinds['neighbourhood']} ({reaches}), global {kinds['global']}"


def counts(rows, emitters) -> str:
    cls = Counter(r["cls"] for r in rows)
    plain = sum(cls[c] for c in PLAIN)
    facts = sum(cls[c] for c in WITH_FACTS)
    relay_ids = sum(cls[c] for c in RELAYS)
    n = len(rows)
    relays = SHIPPED_RELAYS & {r["id"] for r in rows if r["cls"] in PLAIN}
    sev = Counter(r["severity"] for r in rows)
    stat = Counter(r["status"] for r in rows)
    dep = sum(1 for r in rows if r["cls"] in PLAIN and r["loader"] != "-")
    route = Counter(r["route"] for r in rows)
    stay = sorted(r["id"] for r in rows if r["route"] == "function")
    funcs = {f for fs in emitters.values() for f in fs}
    lines = [
        f"rule ids: {n} (registered functions: {len(funcs)})",
        f"plain shape: {plain} (SHACL Core {cls['S']}, SHACL-SPARQL {cls['Q']})",
        f"plain shape with no loader dependency: {plain - dep}",
        "of the plain shapes, a relay of a loader verdict: {} ({})".format(
            len(relays), ", ".join(sorted(relays))
        ),
        f"judging shapes over today's graph: {plain - len(relays)} (plain shapes {plain}, less the shipped relay)",
        f"judging shapes once the loader states facts: {facts}",
        "relays (each a plain shape over a loader-verdict fact the loader states): {} "
        "(shipped: {}; of the eight: {})".format(
            relay_ids + len(relays), ", ".join(sorted(relays)), relay_ids
        ),
        f"the {n} ids: judging over today's graph {plain - len(relays)} + judging once the loader states facts {facts} + relays {relay_ids + len(relays)} + not tried {cls['U']} = {plain - len(relays) + facts + relay_ids + len(relays) + cls['U']}",
        f"no shape equals the check: {cls['N']}",
        f"engine route: shape {route['shape']} (proven equal by the differential test), function {route['function']}",
        "not on the engine: " + (", ".join(stay) or "none"),
        locality_line(rows),
        "severity: error {}, warning {}, by status {}".format(
            sev["error"], sev["warning"], sev["by status"]
        ),
        "status behaviour: none {}, threshold {}, ladder {}, done-only {}".format(
            stat["none"], stat["threshold"], stat["ladder"], stat["done-only"]
        ),
        (
            "TS-1: closed as A (WP5e-decisions): each of the 31 rules ported is a pySHACL shape over the graph and the "
            "loader's facts (SCAT-RECORDS, added by WP5d, is not tried); no rule form of byoo's own is built"
        ),
    ]
    return "\n".join(lines)


# ---- D-6: the status readers (WP5b U6, R-13)

READS = re.compile(
    r"\b(done|stub|BY_STATUS|required_from|requiredFrom|status_of|by_status|as_done"
    r"|carries_status|NO_STATUS_TYPES)\b|TBOX\.statuses"
)
R_BEGIN, R_END = "<!-- readers-counts:begin -->", "<!-- readers-counts:end -->"
R_COLUMNS = ("id", "place", "form", "reads", "element", "test")
H_COLUMNS = ("file", "hits", "listed", "other")
FORMS = {
    "F1": "declares a threshold (a field's requiredFrom, the marker, a rule's status behaviour)",
    "F2": "reads a declared threshold",
    "F3": "default threshold when none is declared",
    "F4": "by-status grading (the marker, the derived table, the severity of a finding)",
    "F5": "by-status gate (a rule judges a page only when its status is a valid one)",
    "F6": "field required from the top status (above the least)",
    "F7": "silent at the least status (the ladder's floor)",
    "F8": "a rule that applies only from the top status",
    "F9": "a page judged as if it had the top status (the substitution)",
    "F10": "message or fix wording that follows status",
    "F11": "reads the status vocabulary or the status of a page (process state)",
    "F12": "which page types carry a status",
}
ELEMENT = re.compile(r"(?:CC|PC|DC)-\d+")


def domain_files() -> list[Path]:
    """The domain files of packages/scat-tools (not WP5a's process side), relative paths sorted."""
    files = [p for p in (SCAT_SRC / "checks").rglob("*") if p.is_file()]
    files += [SCAT_SRC / "tbox.py", SCAT_SRC / "tbox_view.py", PKG / "ontology/scat.ttl"]
    files += [SCAT_SRC / "mcp_server/prompts.py"]
    files += [p for p in (SCAT_SRC / "guides").rglob("*") if p.is_file()]
    files = [p for p in files if "__pycache__" not in p.parts and p.suffix != ".pyc"]
    return sorted(files, key=lambda p: p.relative_to(PKG).as_posix())


def reader_hits() -> dict[str, dict[int, int]]:
    """rel path -> {line: number of token hits}, for the files with at least one hit."""
    out: dict[str, dict[int, int]] = {}
    for p in domain_files():
        lines = {}
        for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            k = len(READS.findall(line))
            if k:
                lines[n] = k
        if lines:
            out[p.relative_to(PKG).as_posix()] = lines
    return out


def read_tables(path: Path) -> tuple[list[dict[str, str]], list[dict[str, str]], str, list[str]]:
    text = path.read_text(encoding="utf-8")
    readers, files, problems = [], [], []
    for line in text.splitlines():
        if line.startswith("| SR-"):
            cols, into = R_COLUMNS, readers
        elif line.startswith(("| `src/", "| `ontology/")):
            cols, into = H_COLUMNS, files
        else:
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != len(cols):
            problems.append(f"readers: row has {len(cells)} cells, not {len(cols)}: {line[:60]}")
            continue
        into.append(dict(zip(cols, (c.replace("`", "") for c in cells), strict=True)))
    return readers, files, text, problems


def contract_elements() -> set[str]:
    found: set[str] = set()
    for f in CONTRACTS.glob("*.md"):
        found |= set(
            re.findall(r"^\| ((?:CC|PC|DC)-\d+) \|", f.read_text(encoding="utf-8"), re.MULTILINE)
        )
    return found


def check_readers(readers, files, hits) -> list[str]:
    out: list[str] = []
    elements = contract_elements()
    tests = set(
        re.findall(r"^def (test_\w+)", READER_TESTS.read_text(encoding="utf-8"), re.MULTILINE)
    )
    ids = Counter(r["id"] for r in readers)
    out += [f"readers: id {i} has {n} rows" for i, n in sorted(ids.items()) if n > 1]
    places: Counter = Counter(r["place"] for r in readers)
    out += [f"readers: place {p} is listed {n} times" for p, n in sorted(places.items()) if n > 1]
    listed: Counter = Counter()
    for r in readers:
        m = re.fullmatch(r"(.+):(\d+)", r["place"])
        if not m:
            out.append(f"{r['id']}: place `{r['place']}` is not path:line")
            continue
        path, n = m.group(1), int(m.group(2))
        if n not in hits.get(path, {}):
            out.append(f"{r['id']}: {path}:{n} holds no status token (a moved or reworded line?)")
        else:
            listed[path] += hits[path][n]
        if r["form"] not in FORMS:
            out.append(f"{r['id']}: form `{r['form']}` is not one of {sorted(FORMS)}")
        elems = [e.strip() for e in r["element"].split(",")]
        for e in elems:
            if not ELEMENT.fullmatch(e) or e not in elements:
                out.append(f"{r['id']}: coupling element `{e}` is not an element of docs/contracts")
        if len(r["reads"]) < 20:
            out.append(f"{r['id']}: the row does not say which X_D facet reads which X_P value")
        if r["test"] not in tests:
            out.append(
                f"{r['id']}: test `{r['test']}` is not in tests/domain/test_status_readers.py"
            )
    rows = {f["file"]: f for f in files}
    nrows = Counter(f["file"] for f in files)
    out += [f"hits table: file {f} has {n} rows" for f, n in sorted(nrows.items()) if n > 1]
    for path in sorted(set(hits) - set(rows)):
        out.append(f"hits table: {path} has {sum(hits[path].values())} hits and no row")
    for path in sorted(set(rows) - set(hits)):
        out.append(f"hits table: {path} has a row and no hits in the file")
    for path, row in rows.items():
        if path not in hits:
            continue
        total = sum(hits[path].values())
        try:
            want_total, want_listed = int(row["hits"]), int(row["listed"])
        except ValueError:
            out.append(f"hits table: {path}: hits and listed must be numbers")
            continue
        if want_total != total:
            out.append(f"hits table: {path} has {total} hits, the table says {want_total}")
        if want_listed != listed[path]:
            out.append(
                f"hits table: {path}: the listed readers hold {listed[path]} hits, "
                f"the table says {want_listed}"
            )
        if total > listed[path] and len(row["other"]) < 10:
            out.append(f"hits table: {path}: the hits that are not readers are not accounted for")
    for path in sorted(set(listed) - set(rows)):
        out.append(f"readers: {path} has listed readers and no row in the hits table")
    return out


def reader_counts(readers, files, hits) -> str:
    forms = Counter(r["form"] for r in readers)
    total = sum(sum(v.values()) for v in hits.values())
    listed = sum(int(f["listed"]) for f in files if f["listed"].isdigit())
    return "\n".join(
        [
            f"domain files scanned: {len(domain_files())}, with a hit: {len(hits)}",
            f"token hits: {total} (at listed reader places {listed}, other {total - listed})",
            f"reader places listed: {len(readers)}",
            "by form: "
            + ", ".join(f"{k} {forms[k]}" for k in sorted(forms, key=lambda k: int(k[1:]))),
        ]
    )


def d6(table: Path, update: bool) -> tuple[list[str], str]:
    readers, files, text, problems = read_tables(table)
    hits = reader_hits()
    problems += check_readers(readers, files, hits)
    block = reader_counts(readers, files, hits)
    m = re.search(rf"{R_BEGIN}\n```\n(.*?)\n```\n{R_END}", text, re.DOTALL)
    if update and m:
        text = text[: m.start(1)] + block + text[m.end(1) :]
        table.write_text(text, encoding="utf-8")
    elif not m:
        problems.append(f"the readers counts block ({R_BEGIN} ... {R_END}) is missing")
    elif m.group(1) != block:
        problems.append(
            "the readers counts block differs from the counts computed here; run --update"
        )
    return problems, block


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--table", type=Path, default=DOC, help="the table to check")
    ap.add_argument("--update", action="store_true", help="rewrite the counts block")
    args = ap.parse_args()
    sev, emitters, problems = registry()
    rows, text, more = read_rows(args.table)
    problems += (
        more + check(rows, sev, emitters) + check_classified(rows) + check_locality(rows, text)
    )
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
    d6_problems, d6_block = d6(args.table, args.update)
    problems += d6_problems
    print("\nstatus readers (D-6)\n" + d6_block)
    for p in problems:
        print(f"FAIL {p}", file=sys.stderr)
    print("FAIL" if problems else "ok", f"({len(problems)} problems)" if problems else "")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
