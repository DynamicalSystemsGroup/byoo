"""Checks of the WP3 documents (D-8; scope R-4, R-5, R-8, R-9, R-10, R-11, R-13, R-14, R-15, R-17).

Run from anywhere:

    uv run python docs/contracts/check.py              check the repository the script lives in
    uv run python docs/contracts/check.py --root DIR   check a tree laid out like the repository
    uv run python docs/contracts/check.py --fixture N  check fixtures/good with fixtures/N laid over it
    uv run python docs/contracts/check.py --selftest   run the fixtures: good passes, each defect fails
    uv run python docs/contracts/check.py --emit-b     print table B (every element, full seam lists)

One line per check; a failed check is followed by its problems. Exit status 1 on any failure.
Standard library only; nothing is added to pyproject.toml or uv.lock (R-17).
"""

import argparse
import ast
import csv
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent

CONTRACT_DOCS = {
    "PC": "docs/contracts/process-contract.md",
    "DC": "docs/contracts/domain-contract.md",
    "CC": "docs/contracts/coupling-constraints.md",
}
ASSEMBLY = "docs/contracts/assembly-checks.md"
SPIKE = "docs/contracts/g7-spike.md"
LOGICAL = "docs/architecture/logical.md"
TRACE = "docs/contracts/traceability.md"
D1 = "docs/d1-commonality-variability.md"
D1_CSVS = ["docs/d1-classification.csv", "docs/d1-coupling-policy.csv", "docs/d1-gaps.csv"]
GLOSSARY = "glossary.yaml"
REFERENCES = "work-packages/references.md"
FOUR_CONTRACTS = [*CONTRACT_DOCS.values(), ASSEMBLY]
# Deliverables scanned for physical names (R-10); the spike is scanned with its own exemption.
SCANNED = [*FOUR_CONTRACTS, LOGICAL, TRACE]

# ---------------------------------------------------------------------------------------------
# The grep list of R-10, in one place. Names that the studies of WP2 choose between (the TS-1 to
# TS-4 alternatives) and the common library and format names. Matched case-insensitively, as whole
# words; the repository name "ant-rdf" is not a hit. A hit in a deliverable fails the check.
# ---------------------------------------------------------------------------------------------
PHYSICAL_NAMES = [
    # TS-1 conformance engine
    "shacl",
    "rule catalogue",
    "existing validator",
    # TS-2 canonical store
    "markdown vault",
    "vault",
    "quad store",
    "triple store",
    "event log",
    "graph database",
    # TS-3 serialization
    "frontmatter",
    "turtle",
    "markdown",
    "ttl",
    # common libraries and engines
    "rdflib",
    "pyshacl",
    "owlrl",
    "pydantic",
    "jsonschema",
    "sqlite",
    "sqlalchemy",
    "postgres",
    "postgresql",
    "duckdb",
    "neo4j",
    "oxigraph",
    "jena",
    "fuseki",
    "sparql",
    "networkx",
    "numpy",
    "pandas",
    "protobuf",
    "msgpack",
    "avro",
    "parquet",
    # common formats
    "json",
    "json-ld",
    "jsonld",
    "yaml",
    "toml",
    "csv",
    "xml",
    "html",
    "rdf",
    "owl",
    "n3",
    "trig",
    "n-triples",
    "n-quads",
]
# What the spike (D-5) may name: ant-rdf's own practice, as evidence (R-10). Cited file names
# (`ant:<path>`, a path in backticks) are evidence too and are not scanned.
SPIKE_MAY_NAME = {"shacl", "turtle", "ttl", "rdf", "owl"}

# R-15: names of either pairing's stages, statuses, roles and node types. Not allowed in the four
# contracts outside a section headed "Worked example" and outside table cells that cite D-1 rows.
# The first group is checked as a bare word, the second only in a code span (the words are also
# ordinary English).
NAMES_BARE = [
    "stub",
    "organiser",
    "coder",
    "ethnographer",
    "synthesise",
    "Characterization",
    "Actant",
    "Inscription",
    "Tier-1",
    "Tier-2",
    "Tier-3",
]
NAMES_CODE = [
    "done",
    "draft",
    "plan",
    "capture",
    "code",
    "analyse",
    "report",
    "validate",
    "narrative",
    "node",
]

# R-14: the sections of the logical part of D-7, in order (heading names as in the file).
LOGICAL_HEADINGS = [
    "The state space and its two factors",
    "The base's mechanism",
    "The two contracts in summary",
    "Assembly and closure",
    "The coupling constraints",
    "The interfaces",
    "What the logical level asks of the physical level",
]
SPIKE_HEADINGS_START = [
    "1. Question",
    "2. Method",
    "3. Evidence",
    "4. Finding",
    "5. Implication for the contracts",
    "6. Routing",
]
SPIKE_FORMS = [  # the finding is one of these (R-13)
    "no confirmation record exists",
    "a record exists without a version",
    "a record exists with a version",
    "contradiction",
]

# R-11: terms the documents use that glossary.yaml lacks (D-1 section 10 and the contracts).
GLOSSARY_TERMS = [
    "finding",
    "refusal",
    "trial copy",
    "front-end",
    "tier",
    "scope",
    "waiver",
    "review artefact",
    "assembly check",
    "rejection reason",
    "broken instance",
    "advisory observation",
    "process record",
    "telling",
    "cross term",
]
REQUIRED_INPUTS = [1, 3, 4, 6, 9, 10, 11, 12, 13, 17, 20]  # R-8

D1_ID = re.compile(r"(?<![A-Za-z0-9_])[CKOTXPG]-\d+(?![A-Za-z0-9_])")
CONTRACT_ID = re.compile(r"(?<![A-Za-z0-9_])(PC|DC|CC|AX|RR|BI|AN)-(\d+)(?![A-Za-z0-9_])")
LOGICAL_ID = re.compile(r"(?<![A-Za-z0-9_])(SP|MX|CTR|ASM|CPL|IF|PH)-(\d+)(?![A-Za-z0-9_])")
AC_ID = re.compile(r"(?<![A-Za-z0-9_])AC-(\d+)(?![A-Za-z0-9_])")
TS_ID = re.compile(r"(?<![A-Za-z0-9_])TS-(\d+)(?![A-Za-z0-9_])")
NO_SEAM = "no code seam yet"


# ------------------------------------------------------------------------------ markdown helpers
class Tree:
    """A repository-shaped tree to check."""

    def __init__(self, root):
        self.root = Path(root)
        self._cache = {}

    def read(self, rel):
        if rel not in self._cache:
            p = self.root / rel
            self._cache[rel] = p.read_text(encoding="utf-8") if p.is_file() else None
        return self._cache[rel]

    def lines(self, rel):
        t = self.read(rel)
        return None if t is None else t.splitlines()


def headings(text):
    """[(lineno, level, title)] outside fenced blocks."""
    out, fence = [], False
    for n, line in enumerate(text.splitlines(), 1):
        if re.match(r"^\s*```", line):
            fence = not fence
            continue
        m = None if fence else re.match(r"^(#{1,6})\s+(.*?)\s*$", line)
        if m:
            out.append((n, len(m.group(1)), m.group(2)))
    return out


def norm_heading(s):
    return s.replace("`", "").strip()


def split_row(line):
    s = line.strip()
    s = s.removeprefix("|")
    s = s[:-1] if s.endswith("|") and not s.endswith("\\|") else s
    return [c.strip() for c in re.split(r"(?<!\\)\|", s)]


def tables(text):
    """Every table: {'header': [lowercased], 'rows': [[cells]], 'line': n, 'bad': [lineno]}.
    A row whose cell count differs from the header's goes in 'bad'."""
    out, cur, fence = [], None, False
    for n, line in enumerate(text.splitlines(), 1):
        if re.match(r"^\s*```", line):
            fence = not fence
        if fence or not line.lstrip().startswith("|"):
            cur = None
            continue
        cells = split_row(line)
        if cur is None:
            cur = {
                "header": [c.lower().replace("`", "").replace("*", "") for c in cells],
                "rows": [],
                "line": n,
                "bad": [],
                "sep": False,
            }
            out.append(cur)
        elif not cur["sep"]:
            cur["sep"] = all(re.fullmatch(r":?-{3,}:?", c) for c in cells)
        elif len(cells) != len(cur["header"]):
            cur["bad"].append(n)
        else:
            cur["rows"].append(cells)
    return [t for t in out if t["sep"]]


def table_lint(text):
    """Problems in the shape of the tables of a document: a row whose cell count differs from the
    header's, and a block of rows with no header and separator (a blank line inside a table)."""
    out, block, fence = [], [], False
    blocks = []
    for n, line in enumerate(text.splitlines(), 1):
        if re.match(r"^\s*```", line):
            fence = not fence
        if not fence and line.lstrip().startswith("|"):
            block.append((n, line))
        else:
            if block:
                blocks.append(block)
            block = []
    if block:
        blocks.append(block)
    for b in blocks:
        sep = len(b) > 1 and all(re.fullmatch(r":?-{3,}:?", c) for c in split_row(b[1][1]))
        if not sep:
            out.append(
                f"line {b[0][0]}: rows with no header and separator row (a blank line "
                f"inside a table splits it)"
            )
            continue
        width = len(split_row(b[0][1]))
        for n, line in b[2:]:
            if len(split_row(line)) != width:
                out.append(f"line {n}: {len(split_row(line))} cells, header has {width}")
    return out


def find_tables(text, *first_cols):
    want = [c.lower() for c in first_cols]
    return [t for t in tables(text) if t["header"][: len(want)] == want]


def clean(cell):
    return cell.replace("`", "").replace("**", "").strip()


def col(table, name):
    return table["header"].index(name)


def expand(cell, prefix):
    """Ids named in a cell, ranges 'RR-1 to RR-5' expanded, in order."""
    out = []
    pat = re.compile(rf"(?<![A-Za-z0-9_]){prefix}-(\d+)(?:\s+to\s+(?:{prefix}-)?(\d+))?")
    for m in pat.finditer(cell):
        a = int(m.group(1))
        b = int(m.group(2)) if m.group(2) else a
        out.extend(f"{prefix}-{i}" for i in range(a, b + 1))
    return out


def d1_ids_in(cell):
    seen, out = set(), []
    for m in D1_ID.finditer(cell):
        # 'X-1 to X-12' in a seam cell is a list of two ids; only the ends are named.
        if m.group(0) not in seen:
            seen.add(m.group(0))
            out.append(m.group(0))
    return out


def seam_list(cell):
    """Ids of a D-1 seams cell. A range 'X-23 to X-28' names both ends only; the contracts list
    ids singly, and a range in a seam cell is reported by the caller as a defect."""
    return d1_ids_in(cell)


# ------------------------------------------------------------------------------ the model
class Model:
    def __init__(self, tree):
        self.t = tree
        self.problems_parse = []
        self.elements = {}  # id -> dict(contract, needed, seams(list), row)
        self.element_order = []
        self.dups = []
        self.d1_ids = set()
        self.gap_ids = []
        for rel in D1_CSVS:
            text = tree.read(rel)
            if text is None:
                self.problems_parse.append(f"{rel}: missing")
                continue
            for r in csv.DictReader(text.splitlines()):
                self.d1_ids.add(r["id"])
                if rel.endswith("gaps.csv"):
                    self.gap_ids.append(r["id"])
        d1 = tree.read(D1) or ""
        self.ac_ids = []
        self.ts_ids = []
        self.inputs = {}  # n -> (input, from)
        for tb in tables(d1):
            h = tb["header"]
            if h[:2] == ["id", "need"]:
                self.ac_ids += [clean(r[0]) for r in tb["rows"]]
            elif h[:2] == ["id", "question"]:
                self.ts_ids += [clean(r[0]) for r in tb["rows"]]
            elif h[:2] == ["#", "input"]:
                for r in tb["rows"]:
                    if clean(r[0]).isdigit():
                        self.inputs[int(clean(r[0]))] = (r[1], r[3])
        self._load_contracts()
        self._load_assembly()
        self._load_logical_ids()

    def _load_contracts(self):
        for prefix, rel in CONTRACT_DOCS.items():
            text = self.t.read(rel)
            if text is None:
                self.problems_parse.append(f"{rel}: missing")
                continue
            for tb in tables(text):
                h = tb["header"]
                if h[:1] != ["id"] or "d-1 seams" not in h:
                    continue
                if tb["bad"]:
                    self.problems_parse.append(
                        f"{rel}: table at line {tb['line']} has rows with the wrong number of "
                        f"cells at lines {tb['bad']}"
                    )
                for r in tb["rows"]:
                    eid = clean(r[0])
                    if not re.fullmatch(rf"{prefix}-\d+", eid):
                        continue
                    if eid in self.elements:
                        self.dups.append(eid)
                    self.elements[eid] = {
                        "contract": rel,
                        "needed": clean(r[col(tb, "needed by")]),
                        "seams": seam_list(r[col(tb, "d-1 seams")]),
                        "seam_cell": r[col(tb, "d-1 seams")],
                    }
                    self.element_order.append(eid)

    def _load_assembly(self):
        text = self.t.read(ASSEMBLY)
        self.ax, self.rr, self.bi, self.an = {}, {}, {}, {}
        self.ax_order, self.rr_order, self.bi_order, self.an_order = [], [], [], []
        self.coverage = {}
        self.assembly_dups = []
        if text is None:
            self.problems_parse.append(f"{ASSEMBLY}: missing")
            return
        for tb in tables(text):
            h = tb["header"]
            if tb["bad"]:
                self.problems_parse.append(
                    f"{ASSEMBLY}: table at line {tb['line']} has rows with the wrong number of "
                    f"cells at lines {tb['bad']}"
                )
            if h[:3] == ["id", "check", "tests"]:
                for r in tb["rows"]:
                    i = clean(r[0])
                    self._put(
                        self.ax,
                        self.ax_order,
                        i,
                        {
                            "check": clean(r[1]),
                            "elements": [],
                            "reasons": r[col(tb, "reasons")],
                            "needed": clean(r[col(tb, "needed by")]),
                            "seams": seam_list(r[col(tb, "d-1 seams")]),
                            "els": r[col(tb, "elements")],
                        },
                    )
            elif h[:3] == ["id", "check", "requirement"]:
                for r in tb["rows"]:
                    self._put(
                        self.rr,
                        self.rr_order,
                        clean(r[0]),
                        {
                            "check": clean(r[1]),
                            "ax": clean(r[2]),
                            "found": r[col(tb, "found")],
                            "where": r[col(tb, "where")],
                            "required": r[col(tb, "required")],
                        },
                    )
            elif h[:3] == ["id", "triggers", "check"]:
                for r in tb["rows"]:
                    self._put(
                        self.bi,
                        self.bi_order,
                        clean(r[0]),
                        {
                            "triggers": clean(r[1]),
                            "check": clean(r[2]),
                            "desc": r[col(tb, "description")],
                        },
                    )
            elif h[:2] == ["id", "observation"]:
                for r in tb["rows"]:
                    self._put(self.an, self.an_order, clean(r[0]), {})
            elif h[:3] == ["element", "contract", "covered by"]:
                for r in tb["rows"]:
                    self.coverage[clean(r[0])] = {
                        "by": r[2],
                        "reason": r[col(tb, "deferral reason")],
                        "owner": r[col(tb, "owner")],
                    }
        for i, a in self.ax.items():
            a["elements"] = [e for p in ("PC", "DC", "CC") for e in expand(a["els"], p)]

    def _put(self, d, order, key, val):
        if key in d:
            self.assembly_dups.append(key)
        d[key] = val
        order.append(key)

    def _load_logical_ids(self):
        text = self.t.read(LOGICAL) or ""
        self.logical_ids = set(
            re.findall(r"^\|\s*\**((?:SP|MX|CTR|ASM|CPL|IF|PH)-\d+)\**\s*\|", text, re.MULTILINE)
        )

    def defined(self):
        out = set(self.elements) | set(self.ax) | set(self.rr) | set(self.bi) | set(self.an)
        return out


# ------------------------------------------------------------------------------ checks
def check_parse(m):
    p = list(m.problems_parse)
    for rel in [*FOUR_CONTRACTS, LOGICAL, TRACE]:
        p += [f"{rel}: {q}" for q in table_lint(m.t.read(rel) or "")]
    p += [f"element id repeated in the contracts: {i}" for i in sorted(set(m.dups))]
    for e, row in m.elements.items():  # R-1, R-2, R-9: needed by and at least one seam
        if row["needed"] not in ("SCAT", "ANT", "both"):
            p.append(f"{e}: 'Needed by' is '{row['needed']}', not SCAT, ANT or both")
        if not row["seams"]:
            p.append(f"{e}: no D-1 seam id")
    for a, row in m.ax.items():
        if row["needed"] not in ("SCAT", "ANT", "both"):
            p.append(f"{a}: 'Needed by' is '{row['needed']}', not SCAT, ANT or both")
        if not row["seams"]:
            p.append(f"{a}: no D-1 seam id")
    return p


def check_assembly(m):
    """R-4: three checks, unique codes, every message form complete, ranges agree with rows."""
    p = []
    if not m.ax:
        return [f"{ASSEMBLY}: no requirements table (header ID, Check, Tests, ...)"]
    for i in sorted(set(m.assembly_dups)):
        p.append(f"id repeated in {ASSEMBLY}: {i}")
    checks = {a["check"][:1] for a in m.ax.values()}
    if checks != {"1", "2", "3"}:
        p.append(f"the requirements must belong to checks 1, 2 and 3; found {sorted(checks)}")
    for rid, r in m.rr.items():
        for f in ("found", "where", "required"):
            if not clean(r[f]):
                p.append(f"{rid}: empty message part '{f}'")
        if r["ax"] not in m.ax:
            p.append(f"{rid}: names requirement '{r['ax']}' which does not exist")
        elif m.ax[r["ax"]]["check"][:1] != r["check"][:1]:
            p.append(f"{rid}: check {r['check']} differs from that of {r['ax']}")
    for aid, a in m.ax.items():
        named = set(expand(a["reasons"], "RR"))
        rows = {rid for rid, r in m.rr.items() if r["ax"] == aid}
        if not named:
            p.append(f"{aid}: no rejection reason")
        if named - set(m.rr):
            p.append(f"{aid}: names reasons with no row: {sorted(named - set(m.rr))}")
        if named != rows:
            p.append(
                f"{aid}: Reasons cell {sorted(named)} differs from the reasons that name it "
                f"{sorted(rows)}"
            )
        if not a["elements"]:
            p.append(f"{aid}: names no contract element")
    claim = re.search(
        r"(\d+) requirements, (\d+) reasons, (\d+) instances and (\d+) advisory observations",
        m.t.read(ASSEMBLY) or "",
    )
    if claim:
        got = tuple(map(int, claim.groups()))
        have = (len(m.ax), len(m.rr), len(m.bi), len(m.an))
        if got != have:
            p.append(
                f"the document counts {got} (requirements, reasons, instances, advisory) "
                f"but its tables hold {have}"
            )
    return p


def check_broken(m):
    """R-5: every RR has a BI, every AX and every one of the three checks has one."""
    p = []
    trig = {}
    for bid, b in m.bi.items():
        if b["triggers"] not in m.rr:
            p.append(f"{bid}: triggers '{b['triggers']}' which is not a rejection reason")
            continue
        trig.setdefault(b["triggers"], []).append(bid)
        if m.rr[b["triggers"]]["check"][:1] != b["check"][:1]:
            p.append(f"{bid}: check {b['check']} differs from that of {b['triggers']}")
        if len(clean(b["desc"]).split()) < 4:
            p.append(f"{bid}: description is not a paragraph in words")
    for rid in m.rr:
        if rid not in trig:
            p.append(f"{rid}: no broken instance")
    for aid in m.ax:
        if not any(r["ax"] == aid and rid in trig for rid, r in m.rr.items()):
            p.append(f"{aid}: no broken instance")
    for c in "123":
        if not any(rid in trig and r["check"][:1] == c for rid, r in m.rr.items()):
            p.append(f"check {c}: no broken instance")
    return p


def check_coverage(m):
    """Cross-references of the contracts: the coverage table of the assembly checks against the
    elements and against the Elements column of the requirements; worked examples present."""
    p = []
    cov = m.coverage
    for e in m.elements:
        if e not in cov:
            p.append(f"{e}: not in the coverage table of {ASSEMBLY}")
    for e in cov:
        if e not in m.elements:
            p.append(f"{e}: in the coverage table but not a contract element")
    for e, c in cov.items():
        by = expand(c["by"], "AX")
        if by:
            for a in by:
                if a not in m.ax:
                    p.append(f"{e}: covered by {a}, which does not exist")
                elif e not in m.ax[a]["elements"]:
                    p.append(f"{e}: coverage says {a}, whose Elements column does not list it")
        elif clean(c["by"]) == "deferred":
            if not clean(c["reason"]) or not clean(c["owner"]):
                p.append(f"{e}: deferred without a reason and an owner")
        else:
            p.append(f"{e}: 'Covered by' is neither requirements nor 'deferred'")
    for a, row in m.ax.items():
        for e in row["elements"]:
            if e in cov and a not in expand(cov[e]["by"], "AX"):
                p.append(f"{a}: lists {e}, whose coverage row does not name {a}")
    for rel in (CONTRACT_DOCS["CC"], ASSEMBLY):
        titles = [t for _, _, t in headings(m.t.read(rel) or "")]
        if "Worked example" not in titles:
            p.append(f"{rel}: no section headed 'Worked example' (R-6)")
    return p


def check_ids(m):
    """Every id cited in a deliverable exists: PC/DC/CC/AX/RR/BI/AN, the logical ids, AC, TS and
    the D-1 row and gap ids."""
    p = []
    defined = m.defined()
    for rel in [*FOUR_CONTRACTS, SPIKE, LOGICAL, TRACE]:
        text = m.t.read(rel)
        if text is None:
            p.append(f"{rel}: missing")
            continue
        seen = set()
        for n, line in enumerate(text.splitlines(), 1):
            for mt in CONTRACT_ID.finditer(line):
                i = mt.group(0)
                if i not in defined and (i, n) not in seen:
                    seen.add((i, n))
                    p.append(f"{rel}:{n}: {i} is not defined")
            for mt in LOGICAL_ID.finditer(line):
                i = mt.group(0)
                if i not in m.logical_ids and (i, n) not in seen:
                    seen.add((i, n))
                    p.append(f"{rel}:{n}: {i} is not defined in {LOGICAL}")
            for mt in AC_ID.finditer(line):
                if mt.group(0) not in m.ac_ids:
                    p.append(f"{rel}:{n}: {mt.group(0)} is not an amendment candidate of D-1")
            for mt in TS_ID.finditer(line):
                if mt.group(0) not in m.ts_ids:
                    p.append(f"{rel}:{n}: {mt.group(0)} is not a trade-study candidate of D-1")
            for mt in D1_ID.finditer(line):
                if mt.group(0) not in m.d1_ids and (mt.group(0), n) not in seen:
                    seen.add((mt.group(0), n))
                    p.append(f"{rel}:{n}: {mt.group(0)} is not a row or gap id of D-1")
    return p


def resolve_path(tree, ref):
    """'path#heading' -> problem string or None."""
    ref = ref.strip().strip("`").strip()
    if "#" not in ref:
        return f"'{ref}' is not path#heading"
    path, head = ref.split("#", 1)
    text = tree.read(path.strip())
    if text is None:
        return f"'{ref}': file {path} does not exist"
    want = norm_heading(head)
    if not any(norm_heading(t) == want for _, _, t in headings(text)):
        return f"'{ref}': no heading '{want}' in {path}"
    return None


def parse_trace(m):
    text = m.t.read(TRACE)
    if text is None:
        return None, None, None, [f"{TRACE}: missing"]
    A = B = G = None
    for tb in tables(text):
        h = tb["header"]
        if "item" in h and "answered by" in h:
            A = tb
        elif "element" in h and "d-1 seams" in h:
            B = tb
        elif "term" in h and "proposed sense" in h:
            G = tb
    errs = []
    for name, tb in (
        ("table A (Item, Answered by, ...)", A),
        ("table B (Element, ..., D-1 seams)", B),
        ("the glossary table (Term, Proposed sense)", G),
    ):
        if tb is None:
            errs.append(f"{TRACE}: no {name}")
        elif tb["bad"]:
            errs.append(f"{TRACE}: {name} has rows with the wrong number of cells at {tb['bad']}")
    return A, B, G, errs


def check_table_a(m):
    """R-8."""
    A, _, _, errs = parse_trace(m)
    p = [e for e in errs if "table A" in e or "missing" in e]
    if A is None:
        return p
    ci, ca, cr, co = (
        col(A, "item"),
        col(A, "answered by"),
        col(A, "deferral reason"),
        col(A, "owner"),
    )
    rows = {}
    for r in A["rows"]:
        item = clean(r[ci]).lower()
        mt = re.fullmatch(r"input (\d+)|(g-\d+)|(ac-\d+)", item)
        if not mt:
            p.append(f"table A: row '{r[ci]}' is not 'input n', 'G-n' or 'AC-n'")
            continue
        key = f"input {mt.group(1)}" if mt.group(1) else item.upper()
        if key in rows:
            p.append(f"table A: row {key} repeated")
        rows[key] = r
        ans = clean(r[ca])
        if not ans:
            p.append(f"table A: {key} has an empty 'Answered by'")
        elif ans.lower() == "deferred":
            if not clean(r[cr]) or not clean(r[co]):
                p.append(f"table A: {key} is deferred without a reason and an owner")
        else:
            for ref in [x for x in re.split(r";", r[ca]) if x.strip()]:
                bad = resolve_path(m.t, ref)
                if bad:
                    p.append(f"table A: {key}: {bad}")
    need = [f"input {n}" for n in sorted(m.inputs)]
    for n in REQUIRED_INPUTS:
        if n not in m.inputs:
            p.append(f"D-1 section 11 has no input {n} (R-8 names it)")
    need += list(m.gap_ids) + list(m.ac_ids)
    for k in need:
        if k not in rows:
            p.append(f"table A: no row for {k}")
    # gaps and amendment candidates cited by the eleven required inputs (read from D-1 section 11)
    for n in REQUIRED_INPUTS:
        if n in m.inputs:
            cited = set(re.findall(r"\b(?:G-\d+|AC-\d+)\b", " ".join(m.inputs[n])))
            for k in sorted(cited):
                if k not in rows:
                    p.append(f"table A: input {n} cites {k}, which has no row")
    return p


def b_expected(m, eid):
    """The full seam list of an element: its own cell; for a check, also the seams of the
    elements it tests (the cells in the requirements table are abbreviated)."""
    if eid in m.elements:
        return list(m.elements[eid]["seams"])
    out = list(m.ax[eid]["seams"])
    for e in m.ax[eid]["elements"]:
        if e in m.elements:
            for s in m.elements[e]["seams"]:
                if s not in out:
                    out.append(s)
    return out


def b_needed(m, eid):
    return m.elements[eid]["needed"] if eid in m.elements else m.ax[eid]["needed"]


def check_table_b(m):
    """R-9."""
    _, B, _, errs = parse_trace(m)
    p = [e for e in errs if "table B" in e or "missing" in e]
    if B is None:
        return p
    ce, cn, cs, cnote = (
        col(B, "element"),
        col(B, "needed by"),
        col(B, "d-1 seams"),
        col(B, "notes"),
    )
    rows = {}
    for r in B["rows"]:
        e = clean(r[ce])
        if e in rows:
            p.append(f"table B: {e} repeated")
        rows[e] = r
    every = [*m.elements, *m.ax]
    for e in every:
        if e not in rows:
            p.append(f"table B: no row for {e}")
    for e in rows:
        if e not in every:
            p.append(f"table B: row {e} is not an element of the contracts")
    for e in every:
        if e not in rows:
            continue
        r = rows[e]
        ids = d1_ids_in(r[cs])
        if not ids:
            p.append(f"table B: {e} has no D-1 seam id")
        for i in ids:
            if i not in m.d1_ids:
                p.append(f"table B: {e}: {i} does not resolve in the D-1 tables")
        if clean(r[cn]) != b_needed(m, e):
            p.append(
                f"table B: {e}: needed-by '{clean(r[cn])}' differs from the contract's "
                f"'{b_needed(m, e)}'"
            )
        missing = [s for s in b_expected(m, e) if s not in ids]
        if missing:
            p.append(f"table B: {e}: seam list lacks {missing} (the full list is the contract's)")
        if ids and all(i.startswith("G-") for i in ids) and NO_SEAM not in r[cnote]:
            p.append(f"table B: {e} has only gap ids and is not marked '{NO_SEAM}'")
    return p


def check_glossary(m):
    """R-11: each term is proposed (listed under 'Proposed glossary additions', absent from glossary.yaml)
    or adopted (in glossary.yaml); a term that is neither fails."""
    _, _, G, errs = parse_trace(m)
    p = [e for e in errs if "glossary" in e or "missing" in e]
    titles = [t for _, _, t in headings(m.t.read(TRACE) or "")]
    if "Proposed glossary additions" not in titles:
        p.append(f"{TRACE}: no section 'Proposed glossary additions'")
    if G is None:
        return p
    gl = m.t.read(GLOSSARY) or ""
    have = {k.strip().lower() for k in re.findall(r"^([^\s#:][^:]*):", gl, re.MULTILINE)}
    terms = [clean(r[col(G, "term")]).lower() for r in G["rows"]]
    for t in GLOSSARY_TERMS:
        if t not in terms and t not in have:
            p.append(f"glossary additions: no row for '{t}', and it is not in {GLOSSARY}")
    for r in G["rows"]:
        if not clean(r[col(G, "proposed sense")]):
            p.append(f"glossary additions: '{clean(r[0])}' has no proposed sense")
    for t in terms:
        if t in have and t not in GLOSSARY_TERMS:
            p.append(f"glossary additions: '{t}' is already in {GLOSSARY}")
    if "flagged" not in " ".join(t.lower() for t in titles):
        p.append(f"{TRACE}: no 'Flagged' section")
    elif not titles[-1].lower().startswith("flagged"):
        p.append(f"{TRACE}: the 'Flagged' section is not the last section")
    return p


def name_pattern(names, flags=re.IGNORECASE):
    alt = "|".join(sorted((re.escape(n) for n in names), key=len, reverse=True))
    return re.compile(rf"(?<![A-Za-z0-9_])(?:{alt})(?![A-Za-z0-9_])", flags)


def strip_evidence(line):
    line = re.sub(r"ant[-_]rdf", "", line, flags=re.IGNORECASE)
    line = re.sub(r"ant:[^\s`,;)]+", "", line)
    return re.sub(r"`[^`]*[/.][A-Za-z0-9_-]+[^`]*`", "", line)  # backticked file paths


def check_physical(m):
    """R-10."""
    p = []
    pat = name_pattern(PHYSICAL_NAMES)
    for rel in SCANNED:
        text = m.t.read(rel)
        if text is None:
            p.append(f"{rel}: missing")
            continue
        for n, line in enumerate(text.splitlines(), 1):
            for h in sorted(
                {
                    x.group(0).lower()
                    for x in pat.finditer(re.sub(r"ant[-_]rdf", "", line, flags=re.IGNORECASE))
                }
            ):
                p.append(f"{rel}:{n}: names '{h}'")
    spike = m.t.read(SPIKE)
    if spike is None:
        p.append(f"{SPIKE}: missing")
    else:
        pat2 = name_pattern([x for x in PHYSICAL_NAMES if x not in SPIKE_MAY_NAME])
        for n, line in enumerate(spike.splitlines(), 1):
            for h in sorted({x.group(0).lower() for x in pat2.finditer(strip_evidence(line))}):
                p.append(f"{SPIKE}:{n}: names '{h}' (only {sorted(SPIKE_MAY_NAME)} as evidence)")
    return p


def worked_example_skip(lines):
    """Line numbers (1-based) inside a section headed 'Worked example'."""
    skip, depth = set(), None
    fence = False
    for n, line in enumerate(lines, 1):
        if re.match(r"^\s*```", line):
            fence = not fence
        mt = None if fence else re.match(r"^(#{1,6})\s+(.*)", line)
        if mt:
            lvl = len(mt.group(1))
            if depth is not None and lvl <= depth:
                depth = None
            if mt.group(2).startswith("Worked example"):
                depth = lvl
        if depth is not None:
            skip.add(n)
    return skip


def check_names(m):
    """R-15."""
    p = []
    bare = name_pattern(NAMES_BARE, 0)
    code = re.compile(r"`(" + "|".join(NAMES_CODE) + r")`")
    for rel in FOUR_CONTRACTS:
        lines = m.t.lines(rel)
        if lines is None:
            p.append(f"{rel}: missing")
            continue
        skip = worked_example_skip(lines)
        for n, line in enumerate(lines, 1):
            if n in skip:
                continue
            cells = split_row(line) if line.lstrip().startswith("|") else [line]
            for c in cells:
                if d1_ids_in(c):  # a table cell that cites D-1 rows
                    continue
                for h in sorted(
                    {x.group(0) for x in bare.finditer(c)} | {x.group(1) for x in code.finditer(c)}
                ):
                    p.append(f"{rel}:{n}: names '{h}' outside a worked example")
    return p


def check_logical(m):
    """R-14."""
    text = m.t.read(LOGICAL)
    if text is None:
        return [f"{LOGICAL}: missing"]
    h2 = [t for _, lvl, t in headings(text) if lvl == 2]
    p = []
    pos = -1
    for want in LOGICAL_HEADINGS:
        if want not in h2:
            p.append(f"{LOGICAL}: no section heading '{want}'")
        else:
            i = h2.index(want)
            if i < pos:
                p.append(f"{LOGICAL}: '{want}' is out of order")
            pos = max(pos, i)
    if "traceability.md" not in text:
        p.append(f"{LOGICAL}: does not point to table B in traceability.md (seam ties)")
    return p


_git_cache = {}


def ant_checkout(tree):
    text = tree.read(REFERENCES)
    if not text:
        return None
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 5 and cells[0] == "ant-rdf":
            h = re.findall(r"\b[0-9a-f]{40}\b", line)
            if h and Path(cells[1]).is_dir():
                return cells[1], h[-1]
    return None


def check_spike(m):
    """R-13: the six sections, the finding's form, the cites parse and (when the checkout is
    available) resolve at the recorded hash."""
    text = m.t.read(SPIKE)
    if text is None:
        return [f"{SPIKE}: missing"]
    p = []
    titles = [t for _, lvl, t in headings(text) if lvl == 2]
    for want in SPIKE_HEADINGS_START:
        if want not in titles:
            p.append(f"{SPIKE}: no section '{want}'")
    mt = re.search(
        r"^## 4\. Finding\s*\n(.*?)(?=^## )", text + "\n## end", re.DOTALL | re.MULTILINE
    )
    if mt:
        first = re.search(r"\*\*(.+?)\*\*", mt.group(1))
        form = first.group(1).lower() if first else ""
        if not any(form.startswith(f) for f in SPIKE_FORMS):
            p.append(f"{SPIKE}: the finding '{form[:60]}' is not one of {SPIKE_FORMS}")
    cites = re.findall(r"ant:([A-Za-z0-9_./-]+):(\d+)(?:-(\d+))?", text)
    if not cites:
        p.append(f"{SPIKE}: no cite of the form ant:<path>:<lines>")
    resolved = skipped = 0
    co = ant_checkout(m.t)
    for path, a, b in cites:
        a, b = int(a), int(b or a)
        if a < 1 or b < a:
            p.append(f"{SPIKE}: cite ant:{path}:{a}-{b} is not a line range")
            continue
        if co is None:
            skipped += 1
            continue
        key = (co, path)
        if key not in _git_cache:
            r = subprocess.run(
                ["git", "-C", co[0], "show", f"{co[1]}:{path}"],
                capture_output=True,
                text=True,
                check=False,
            )
            _git_cache[key] = r.stdout.splitlines() if r.returncode == 0 else None
        body = _git_cache[key]
        if body is None:
            p.append(f"{SPIKE}: cite ant:{path} does not exist at {co[1][:7]}")
        elif b > len(body):
            p.append(f"{SPIKE}: cite ant:{path}:{a}-{b} is past the end ({len(body)} lines)")
        else:
            resolved += 1
    m.spike_note = f"{len(cites)} cites, {resolved} resolved, {skipped} not resolved (no checkout)"
    return p


def check_stdlib(m):
    """R-17: standard library only."""
    p = []
    tree = ast.parse(Path(__file__).read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        mods = []
        if isinstance(node, ast.Import):
            mods = [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            mods = [node.module]
        for mod in mods:
            if mod.split(".")[0] not in sys.stdlib_module_names:
                p.append(f"imports '{mod}', which is not in the standard library")
    return p


CHECKS = [
    (
        "parse",
        "tables well formed (header, separator, cell counts); element ids unique",
        check_parse,
    ),
    ("R-4", "assembly checks: reasons, requirements, message forms agree", check_assembly),
    ("R-5", "broken instances: every reason, requirement and check has one", check_broken),
    ("xref", "cross-references: coverage table, worked examples", check_coverage),
    ("ids", "every PC/DC/CC/AX/RR/BI/AN/AC/TS/D-1 id cited exists", check_ids),
    (
        "R-8",
        "table A: every input, gap and amendment candidate answered or deferred",
        check_table_a,
    ),
    ("R-9", "table B: every element tied to resolving D-1 seams, full lists", check_table_b),
    ("R-10", "no physical choice named (grep list)", check_physical),
    ("R-11", "proposed glossary additions; flagged section last", check_glossary),
    ("R-13", "spike: sections, form of the finding, cites", check_spike),
    ("R-14", "logical.md: the sections, in order, with seam ties", check_logical),
    ("R-15", "no pairing's names in the contracts outside worked examples", check_names),
    ("R-17", "check.py uses the standard library only", check_stdlib),
]


def run(tree, out=print, only=None):
    """Run the checks; return the names of those that failed."""
    m = Model(tree)
    failed = []
    for name, what, fn in CHECKS:
        if only and name not in only:
            continue
        probs = fn(m)
        note = (
            f" ({m.spike_note})"
            if name == "R-13" and not probs and hasattr(m, "spike_note")
            else ""
        )
        out(f"{'ok  ' if not probs else 'FAIL'} {name:<5} {what}{note}")
        for q in probs[:25]:
            out(f"       - {q}")
        if len(probs) > 25:
            out(f"       ... and {len(probs) - 25} more")
        if probs:
            failed.append(name)
    return failed


def emit_b(tree):
    m = Model(tree)
    names = {"PC": "process", "DC": "domain", "CC": "coupling", "AX": "assembly"}
    print("| Element | Contract | Needed by | D-1 seams | Notes |")
    print("|---|---|---|---|---|")
    for e in [*m.element_order, *m.ax_order]:
        ids = b_expected(m, e)
        note = NO_SEAM if all(i.startswith("G-") for i in ids) else ""
        print(f"| {e} | {names[e[:2]]} | {b_needed(m, e)} | {', '.join(ids)} | {note} |")


# ------------------------------------------------------------------------------ fixtures
FIXTURES = HERE / "fixtures"
DEFECTS = {  # fixture name -> the checks it must fail (and no others)
    "missing-row": "R-8",  # table A has no row for a gap
    "unresolved-path": "R-8",  # a row answers by a heading that is not in the file
    "deferral-no-owner": "R-8",  # a deferral with no owner
    "dangling-id": "ids",  # a contract cites an element that is not defined
    "banned-name": "R-10",  # a contract names a storage engine
    "missing-heading": "R-14",  # logical.md lacks a required section
    "names-outside-example": "R-15",  # a contract names a pairing's status outside an example
    "reason-without-instance": "R-5",  # a rejection reason no broken instance triggers
    "element-not-in-b": "R-9",  # an element with no row in table B
    "broken-table": "parse",  # a blank line inside a table of logical.md
    "seam-unresolved": "ids R-9",  # table B cites a seam id that D-1 does not have
    "glossary-neither": "R-11",  # a term neither listed as proposed nor in glossary.yaml
}
PASSING = {  # fixture name -> why it must pass (besides good, where every term is proposed only)
    "glossary-adopted": "a term is in glossary.yaml and no longer listed as proposed",
    "glossary-adopted-listed": "a term is in glossary.yaml and still listed as proposed",
}


def overlaid(name):
    """A temporary tree: fixtures/good with fixtures/<name> laid over it."""
    tmp = Path(tempfile.mkdtemp(prefix="wp3-check-"))
    shutil.copytree(FIXTURES / "good", tmp, dirs_exist_ok=True)
    if name != "good":
        shutil.copytree(FIXTURES / name, tmp, dirs_exist_ok=True)
    return tmp


def selftest():
    bad = 0
    for name in ["good", *PASSING, *DEFECTS]:
        tmp = overlaid(name)
        try:
            lines = []
            failed = run(Tree(tmp), out=lines.append)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        want = DEFECTS[name].split() if name in DEFECTS else []
        ok = sorted(failed) == sorted(want)
        print(
            f"{'ok  ' if ok else 'FAIL'} fixture {name:<24} fails {failed or 'nothing'}"
            f"  (expected {want or 'nothing'})"
        )
        if not ok:
            bad += 1
            print("\n".join(lines))
    return 1 if bad else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--root", help="a tree laid out like the repository (default: this one)")
    ap.add_argument("--fixture", help="check fixtures/good with fixtures/NAME laid over it")
    ap.add_argument("--selftest", action="store_true", help="run every fixture")
    ap.add_argument("--emit-b", action="store_true", help="print table B from the contracts")
    a = ap.parse_args(argv)
    if a.selftest:
        return selftest()
    if a.fixture:
        tmp = overlaid(a.fixture)
        try:
            return 1 if run(Tree(tmp)) else 0
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
    tree = Tree(a.root or REPO)
    if a.emit_b:
        emit_b(tree)
        return 0
    return 1 if run(tree) else 0


if __name__ == "__main__":
    sys.exit(main())
