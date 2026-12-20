"""Checker of the WP2 trade studies: the machine-checkable parts of R-1 to R-9, R-11 to R-14.

Run: uv run python docs/trade-studies/check_studies.py [--allow-empty] [--root PATH] [--repo PATH]
                                                        [--refs PATH] [--require-joint]
  --root PATH       the directory of the studies (default: the directory of this script)
  --repo PATH       the repository root, for MISSION.md and the D-1 record (default: two up)
  --refs PATH       the reference checkouts (default: $BYOO_REFS, or byoo-refs beside the repository)
  --allow-empty     with no study present, report "no studies yet" and exit 0 (otherwise exit 1)
  --require-joint   also check joint-consistency.md and joint_scoring.py (R-11)
Output: one line per failure, `FAIL R-n <file>: <message>`, one `ok` line per rule and study that
passed, and a final count. Exit status 1 on any failure. Standard library only.

Conventions a study follows (the fixtures under fixtures/good/ are the worked example):
- Files: studies are `ts*.md` in the root. Top matter: `Question: TS-n[, TS-m]`, `Script: <file>.py`,
  `Decision: pending`. H2 headings as in R-1.
- Alternatives table (header ID | Alternative | Version or commit | Kind): kind is `reuse as is`,
  `build` or another word. Without a `build` row, a line `No build alternative: <why>`.
- Stability table (header Alternative | Released | Maintained | Licensed | User base | Accessed |
  Install): one row per alternative that is not `build`; Accessed is YYYY-MM-DD; Install, when
  given, is `uv run --with <package>==<version> ...` or `n/a`.
- Criteria table (header ID | Criterion | Weight | Kind | Cites | Reason); Kind holds tags among
  oracle, ant, reuse, reversibility, other; a line `Gates: ...`; the words "the ACE's to change".
  Cites: `mission R-4`, `mission G3`, `mission D-6`, row ids (`X-1 to X-12`, `K-021`, `AC-4`,
  `TS-1`), `D-1 input 19`, `review K5`. A bare `R-4` or an unknown id fails.
- Scores, Result and Robustness blocks between `<!-- name:begin -->` and `<!-- name:end -->`
  lines, written by the study's script (tradelib.py). The Robustness section ends with
  `Robustness verdict: ...`.
- Evidence ids of D-1 section 9.2 and section 11 input 19 are cited in the study, or listed on a
  line holding "does not bear".
- Recommendation: a sentence saying it is a recommendation and that the ACE decides in
  `WP2-decisions.md`, and a table Alternative | Outcome | Why | Revisit trigger, Outcome being
  `recommended` (exactly one) or `not recommended`.
- Sources: bullets `- [A, B] <URL or repo@hash:path> accessed YYYY-MM-DD - note`; a tag is an
  alternative id or `general`.
"""

import argparse
import ast
import csv
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tradelib

HEADINGS = [
    "Question and scope",
    "Desk research",
    "Alternatives",
    "Criteria and weights",
    "Scores and reasons",
    "Result",
    "Robustness",
    "Assumptions about the other studies",
    "Recommendation to the ACE",
    "Checks on this study",
    "Sources",
]
KINDS = ["oracle", "ant", "reuse", "reversibility"]
STORAGE_TERMS = [
    "source content",
    "markdown cache",
    "canonical rendered model",
    "trajectory",
    "stage",
    "statuses",
    "signatures",
    "ux",
    "performance",
    "verifiability",
    "traceability",
]
KNOWN_REFS = ("scat-tools", "ant-rdf")


# ---------------------------------------------------------------- markdown helpers


def split_sections(text):
    """[(heading, body)] for the H2 headings outside code fences, plus the text before the first."""
    secs, cur, fence = [("", [])], None, False
    for line in text.split("\n"):
        if line.lstrip().startswith(("```", "~~~")):
            fence = not fence
        m = None if fence else re.match(r"^##\s+(.*?)\s*#*\s*$", line)
        if m and not line.startswith("###"):
            name = re.sub(r"^\d+[.)]\s*", "", m.group(1)).strip()
            cur = (name, [])
            secs.append(cur)
        else:
            secs[-1][1].append(line)
    return [(h, "\n".join(b)) for h, b in secs]


def cells(line):
    return [c.strip() for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]


def tables(body):
    """[(header cells, [row cells])] for the pipe tables of a text."""
    out, block = [], []
    for line in body.split("\n") + [""]:
        if line.strip().startswith("|"):
            block.append(line)
        elif block:
            if len(block) >= 2 and re.fullmatch(r"[\s|:-]+", block[1]):
                out.append((cells(block[0]), [cells(x) for x in block[2:]]))
            block = []
    return out


def col(header, *names):
    low = [h.lower() for h in header]
    for n in names:
        for i, h in enumerate(low):
            if h == n or h.startswith(n):
                return i
    return None


def find_table(body, *required):
    for header, rows in tables(body):
        if all(col(header, r) is not None for r in required):
            return header, rows
    return None


def cell(row, i):
    return row[i] if i is not None and i < len(row) else ""


# ---------------------------------------------------------------- ids and their resolution

ITEM = r"(?:G\d+|[RD]-\d+)"
MASTER = re.compile(
    r"(?P<inp>D-1\s+input\s+(?P<in1>\d+)(?:\s*(?:to|-)\s*(?P<in2>\d+))?)"
    r"|(?P<rev>review\s+K(?P<rv1>\d+)(?:\s+to\s+K?(?P<rv2>\d+))?)"
    r"|(?P<mis>mission\s+(?P<mlist>" + ITEM + r"(?:\s+to\s+" + ITEM + r")?"
    r"(?:\s*(?:,|;|and)\s*(?:mission\s+)?" + ITEM + r"(?:\s+to\s+" + ITEM + r")?)*))"
    r"|(?P<hy>\b(?P<pfx>AC|TS|C|K|O|T|X|P|G)-(?P<n1>\d+)(?:\s+to\s+(?:(?P=pfx)-)?(?P<n2>\d+))?)"
    r"|(?P<bk>(?<![-\w])K(?P<kn>[1-7])\b)"
    r"|(?P<bad>\b[A-Z]{1,3}-\d+\b)"
)


def ids_in(text):
    """(ids, endpoints, bad): canonical ids with ranges expanded, the ids of the written
    endpoints only (those that must resolve), and unqualified or unknown-looking tokens."""
    ids, ends, bad = set(), set(), []
    for m in MASTER.finditer(text):
        if m.group("inp"):
            a, b = int(m.group("in1")), int(m.group("in2") or m.group("in1"))
            ids |= {f"D-1 input {i}" for i in range(a, b + 1)}
            ends |= {f"D-1 input {a}", f"D-1 input {b}"}
        elif m.group("rev"):
            a, b = int(m.group("rv1")), int(m.group("rv2") or m.group("rv1"))
            ids |= {f"review K{i}" for i in range(a, b + 1)}
            ends |= {f"review K{a}", f"review K{b}"}
        elif m.group("mis"):
            for part in re.split(r"\s*(?:,|;|\band\b)\s*", m.group("mlist")):
                part = re.sub(r"^mission\s+", "", part)
                items = re.findall(ITEM, part)
                if len(items) == 2 and "-" in items[0] and items[0][0] == items[1][0]:
                    a, b = int(items[0][2:]), int(items[1][2:])
                    ids |= {f"mission {items[0][0]}-{i}" for i in range(a, b + 1)}
                else:
                    ids |= {f"mission {i}" for i in items}
                ends |= {f"mission {i}" for i in items}
        elif m.group("hy"):
            p, a = m.group("pfx"), int(m.group("n1"))
            b = int(m.group("n2") or a)
            ids |= {f"{p}-{i}" for i in range(a, b + 1)}
            ends |= {f"{p}-{a}", f"{p}-{b}"}
        elif m.group("bk"):
            ids.add(f"review K{m.group('kn')}")
            ends.add(f"review K{m.group('kn')}")
        else:
            bad.append(m.group("bad"))
    return ids, ends, bad


class Known:
    """The ids that exist: the mission, the D-1 record and tables, the commonality review."""

    def __init__(self, repo):
        self.repo = repo
        self.missing = []
        self.ids = set()
        for name in ("d1-classification.csv", "d1-coupling-policy.csv", "d1-gaps.csv"):
            p = repo / "docs" / name
            if not p.exists():
                self.missing.append(f"docs/{name}")
                continue
            with p.open(newline="") as f:
                for row in csv.DictReader(f):
                    m = re.fullmatch(r"([A-Z]+)-(\d+)", row["id"].strip())
                    if m:
                        self.ids.add(f"{m.group(1)}-{int(m.group(2))}")
        self.d1 = self.read("docs/d1-commonality-variability.md")
        for m in re.finditer(r"^\|\s*(AC|TS)-(\d+)\s*\|", self.d1, re.MULTILINE):
            self.ids.add(f"{m.group(1)}-{int(m.group(2))}")
        sec11 = self.slice(r"^## 11\.")
        self.inputs = {
            f"D-1 input {m.group(1)}" for m in re.finditer(r"^\|\s*(\d+)\s*\|", sec11, re.MULTILINE)
        }
        mission = self.read("MISSION.md")
        self.mission = {
            f"mission {m.group(1)}" for m in re.finditer(r"^- \*\*(G\d+)\.", mission, re.MULTILINE)
        }
        self.mission |= {
            f"mission {m.group(1)}"
            for m in re.finditer(r"^\|\s*([RD]-\d+)\s*\|", mission, re.MULTILINE)
        }
        review = self.read("notes/inputs/commonality-review-process-logic.md")
        self.review = {
            f"review K{m.group(1)}"
            for m in re.finditer(r"^- \*\*K(\d)\.\*\*", review, re.MULTILINE)
        }

    def read(self, rel):
        p = self.repo / rel
        if not p.exists():
            self.missing.append(rel)
            return ""
        return p.read_text()

    def slice(self, start_pattern, level="## "):
        lines, out, on = self.d1.split("\n"), [], False
        for line in lines:
            if re.match(start_pattern, line):
                on = True
                continue
            if on and (line.startswith("## ") or (level == "### " and line.startswith("### "))):
                break
            if on:
                out.append(line)
        return "\n".join(out)

    def resolves(self, i):
        return i in self.ids or i in self.inputs or i in self.mission or i in self.review

    def evidence(self, question):
        """The ids that section 9.2 names for a question and that section 11 input 19 names."""
        sec = self.slice(r"^### 9\.2", "### ")
        out = set()
        for line in sec.split("\n"):
            c = cells(line) if line.startswith("|") else []
            if len(c) >= 4 and c[0] == question:
                out |= ids_in(c[3])[0]
        for line in self.slice(r"^## 11\.").split("\n"):
            c = cells(line) if line.startswith("|") else []
            if len(c) >= 4 and c[0] == "19":
                out |= ids_in(c[-1])[0]
        return out


# ---------------------------------------------------------------- the study


class Study:
    def __init__(self, path):
        self.path = path
        self.name = path.name
        self.text = path.read_text()
        self.secs = split_sections(self.text)
        self.by_name = {}
        for h, b in self.secs:
            self.by_name.setdefault(h.lower(), b)
        m = re.search(r"^Question:\s*(.+)$", self.text, re.MULTILINE)
        self.questions = re.findall(r"TS-\d+", m.group(1)) if m else []
        self.has_question_line = bool(m)
        m = re.search(r"^Script:\s*`?([^\s`]+)`?\s*$", self.text, re.MULTILINE)
        self.script = m.group(1) if m else None

    def section(self, name):
        return self.by_name.get(name.lower())

    def alternatives(self):
        """[(id, name, version, kind)] of the Alternatives table, or None."""
        t = find_table(self.section("Alternatives") or "", "id", "alternative", "kind")
        if not t:
            return None
        h, rows = t
        i, n, v, k = col(h, "id"), col(h, "alternative"), col(h, "version"), col(h, "kind")
        return [(cell(r, i), cell(r, n), cell(r, v), cell(r, k)) for r in rows]

    def criteria(self):
        t = find_table(
            self.section("Criteria and weights") or "", "id", "criterion", "weight", "cites"
        )
        if not t:
            return None
        h, rows = t
        idx = {k: col(h, k) for k in ("id", "criterion", "weight", "kind", "cites", "reason")}
        return [{k: cell(r, i) for k, i in idx.items()} for r in rows]


class Report:
    def __init__(self):
        self.failures = 0
        self.warnings = 0

    def fail(self, rule, study, msg):
        self.failures += 1
        lines = msg.rstrip().split("\n")
        print(f"FAIL {rule} {study}: {lines[0]}")
        for extra in lines[1:6]:
            print(f"     {extra}")

    def warn(self, rule, study, msg):
        self.warnings += 1
        print(f"WARN {rule} {study}: {msg}")


# ---------------------------------------------------------------- the checks; each returns messages


def check_r1(s, ctx):
    found = [
        (i, h) for i, (h, _) in enumerate(s.secs) if h.lower() in [x.lower() for x in HEADINGS]
    ]
    names = [h.lower() for _, h in found]
    out = [f'heading "{h}" is missing' for h in HEADINGS if h.lower() not in names]
    present = [h.lower() for h in HEADINGS if h.lower() in names]
    if names != present:
        out.append("headings are out of order; found: " + ", ".join(h for _, h in found))
    return out


def check_r2(s, ctx):
    alts = s.alternatives()
    if alts is None:
        return ["no Alternatives table with columns ID, Alternative, Version or commit, Kind"]
    out = []
    if len(alts) < 2:
        out.append(f"at least two alternatives are needed, found {len(alts)}")
    if not any("reuse as is" in k.lower() for *_, k in alts):
        out.append("no alternative is marked `reuse as is` in the Kind column")
    ids = [a[0] for a in alts]
    out += [f"duplicate alternative id {i}" for i in sorted({x for x in ids if ids.count(x) > 1})]
    for i, name, ver, kind in alts:
        if not i or not name or not kind:
            out.append(f"alternative row {i or name or '?'} lacks an id, a name or a kind")
        if not ver or (not kind.lower().startswith("build") and not re.search(r"\d", ver)):
            out.append(f"alternative {i} has no version or repo@hash")
    no_build = alts and not any(k.lower().startswith("build") for *_, k in alts)
    if no_build and not re.search(
        r"^No build alternative:\s*\S", s.section("Alternatives"), re.MULTILINE
    ):
        out.append(
            "no build alternative is offered and there is no `No build alternative: <why>` line"
        )
    return out


def check_r3(s, ctx):
    alts = s.alternatives() or []
    tools = [a[0] for a in alts if not a[3].lower().startswith("build")]
    if not tools:
        return []
    t = find_table(
        s.text, "alternative", "released", "maintained", "licensed", "user base", "accessed"
    )
    if not t:
        return [
            "no stability table (Alternative, Released, Maintained, Licensed, User base, Accessed)"
        ]
    h, rows = t
    out = []
    ai = col(h, "alternative")
    inst = col(h, "install")
    by_id = {cell(r, ai).split(" ")[0]: r for r in rows}
    for a in tools:
        r = by_id.get(a)
        if r is None:
            out.append(f"no stability record for {a}")
            continue
        for f in ("released", "maintained", "licensed", "user base", "accessed"):
            if not cell(r, col(h, f)):
                out.append(f"stability record of {a}: {h[col(h, f)]} is empty")
        d = cell(r, col(h, "accessed"))
        if d and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", d):
            out.append(f"stability record of {a}: Accessed is not YYYY-MM-DD ({d!r})")
        c = cell(r, inst)
        if (
            inst is not None
            and c
            and c.lower() != "n/a"
            and not re.search(r"uv run --with \S+==\S+", c)
        ):
            out.append(f"Install of {a} must be a `uv run --with <package>==<version>` command")
    return out


def check_r4(s, ctx):
    crit = s.criteria()
    if crit is None:
        return ["no criteria table with columns ID, Criterion, Weight, Kind, Cites, Reason"]
    out = []
    total, kinds = 0.0, set()
    for c in crit:
        try:
            w = float(c["weight"])
        except ValueError:
            out.append(f"weight of {c['id']} is not a number ({c['weight']!r})")
            continue
        if w <= 0:
            out.append(f"weight of {c['id']} must be positive, got {w}")
        total += w
        kinds |= {k for k in re.split(r"[\s,;/]+", c["kind"].lower()) if k}
        if not c["reason"]:
            out.append(f"criterion {c['id']} has no one-line reason for its weight")
        if not c["cites"].strip():
            out.append(f"criterion {c['id']} has an empty Cites cell: it must cite a requirement")
            continue
        ids, ends, bad = ids_in(c["cites"])
        for b in bad:
            out.append(
                f"criterion {c['id']} cites {b} without its source (write `mission {b}` or a row id)"
            )
        for e in sorted(ends):
            if not ctx.known.resolves(e):
                out.append(f"criterion {c['id']} cites {e}, which does not resolve")
        if not ids and not bad:
            out.append(f"criterion {c['id']} cites no id that can be read ({c['cites']!r})")
    if abs(total - 1.0) > 1e-6:
        out.append(f"weights sum to {total:.6f}, they must sum to 1")
    out += [f"no criterion has the kind `{k}`" for k in KINDS if k not in kinds]
    if not 6 <= len(crit) <= 10:
        ctx.report.warn("R-4", s.name, f"{len(crit)} criteria; the default is six to ten")
    sec = s.section("Criteria and weights")
    if not re.search(r"^Gates:\s*\S", sec, re.MULTILINE):
        out.append("no `Gates: ...` line (write `Gates: none` when there is none)")
    if not re.search(r"ACE'?s? to change", sec):
        out.append("the weights are not marked as the ACE's to change")
    return out


def check_r5(s, ctx):
    if not s.has_question_line or not s.questions:
        return ["no `Question: TS-n` line, so the evidence ids cannot be looked up"]
    expected = set()
    for q in s.questions:
        expected |= ctx.known.evidence(q)
    cited = ids_in(s.text)[0]
    for line in s.text.split("\n"):
        if re.search(r"does not bear", line, re.IGNORECASE):
            cited |= ids_in(line)[0]
    missing = sorted(
        expected - cited, key=lambda x: (x.split("-")[0], int(re.sub(r"\D", "", x) or 0))
    )
    if missing:
        return [
            f"{len(missing)} evidence id(s) of D-1 section 9.2 and input 19 neither cited nor listed "
            "on a `does not bear` line: " + ", ".join(missing)
        ]
    return []


def parse_scores_block(block):
    t = tables(block)
    return t[0] if t else None


def check_r6(s, ctx):
    out = []
    alts, crit = s.alternatives(), s.criteria()
    block = tradelib.extract(s.text, "scores")
    if block is None:
        out.append("scores block (marked lines scores:begin and scores:end) is missing")
    elif alts is not None and crit is not None:
        t = parse_scores_block(block)
        if not t:
            out.append("scores block holds no table")
        else:
            h, rows = t
            a_ids = [x.split(" ")[0] for x in h[2:]]
            c_ids = [cell(r, 0).split(" ")[0] for r in rows]
            if sorted(a_ids) != sorted(a[0] for a in alts):
                out.append(f"scores table alternatives {a_ids} differ from the Alternatives table")
            if sorted(c_ids) != sorted(c["id"] for c in crit):
                out.append(f"scores table criteria {c_ids} differ from the Criteria table")
            good = 0
            for r in rows:
                for j, v in enumerate(r[2:]):
                    if re.fullmatch(r"[1-5]: \S.*", v):
                        good += 1
                    else:
                        out.append(
                            f"cell {c_ids[rows.index(r)]} x {a_ids[j]} has no integer score 1 to 5 with a reason"
                        )
            want = len(alts) * len(crit)
            if good != want:
                out.append(f"{good} scored cells with reasons, alternatives x criteria is {want}")
            ctable = {c["id"]: c["weight"] for c in crit}
            for r in rows:
                cid = cell(r, 0).split(" ")[0]
                try:
                    if cid in ctable and abs(float(cell(r, 1)) - float(ctable[cid])) > 5e-4:
                        out.append(
                            f"weight of {cid} in the scores table differs from the Criteria table"
                        )
                except ValueError:
                    out.append(f"weight of {cid} in the scores table is not a number")
    for name in ("result",):
        if tradelib.extract(s.text, name) is None:
            out.append(f"{name} block (marked lines {name}:begin and {name}:end) is missing")
    if not s.script:
        out.append("no `Script: <file>.py` line naming the scoring script")
        return out
    script = s.path.parent / s.script
    if not script.exists():
        out.append(f"script {s.script} not found beside the study")
        return out
    env = dict(
        os.environ, PYTHONPATH=os.pathsep.join([str(HERE), os.environ.get("PYTHONPATH", "")])
    )
    p = subprocess.run(
        [sys.executable, str(script), "--check"],
        cwd=script.parent,
        env=env,
        capture_output=True,
        text=True,
        timeout=900,
        check=False,
    )
    if p.returncode != 0:
        first = (p.stderr.strip().split("\n") or [""])[0]
        out.append(
            f"script {s.script} --check failed (exit {p.returncode}): {first}\n" + p.stderr.strip()
        )
    return out


def check_r7(s, ctx):
    sec = s.section("Robustness")
    if sec is None:
        return []
    out = []
    block = tradelib.extract(s.text, "robustness")
    if block is None:
        out.append("robustness block (marked lines robustness:begin and robustness:end) is missing")
    else:
        for needle, what in (
            ("One weight at a time", "the one-at-a-time sweep"),
            ("Dirichlet(1)", "the random-weight runs"),
            ("plus or minus 1", "the random score-error runs"),
        ):
            if needle not in block:
                out.append(f"robustness block lacks {what} ({needle!r})")
        if "%" not in block:
            out.append("robustness block reports no win shares")
    lines = [x for x in sec.split("\n") if x.strip()]
    last = lines[-1].strip() if lines else ""
    if not last.startswith("Robustness verdict:"):
        out.append("the Robustness section must end with a `Robustness verdict:` line")
    else:
        v = last[len("Robustness verdict:") :]
        if len(v.split()) < 3 or "robust" not in v.lower():
            out.append(
                "the Robustness verdict must say whether the leading alternative is robust, and what flips it"
            )
    return out


DECIDED = [
    r"\b(?:ACE|we|chief engineer|supervisor)\s+(?:has\s+|have\s+)?(?:decided|chose|chosen|selected|adopted)\b",
    r"\b(?:is|was|been)\s+(?:decided|chosen|selected|adopted)\b",
    r"\bdecision\s+(?:is|was)\s+made\b",
]


def check_r8(s, ctx):
    out = []
    for m in re.finditer(r"^\W*decision\W*:\s*(.*)$", s.text, re.IGNORECASE | re.MULTILINE):
        v = m.group(1).strip(" *_`.").lower()
        if v != "pending":
            out.append(
                f'a "Decision:" line other than "Decision: pending" ({m.group(0).strip()!r})'
            )
    for pat in DECIDED:
        m = re.search(pat, s.text, re.IGNORECASE)
        if m:
            out.append(f"decided wording found ({m.group(0)!r}); a study records no decision")
    sec = s.section("Recommendation to the ACE")
    if sec is None:
        return out
    low = sec.lower()
    if "recommendation" not in low or "ace decides" not in low or "wp2-decisions.md" not in low:
        out.append(
            "the section must say it is a recommendation and that the ACE decides in `WP2-decisions.md`"
        )
    alts = s.alternatives()
    t = find_table(sec, "alternative", "outcome", "why", "revisit trigger")
    if not t:
        out.append("no recommendation table (Alternative, Outcome, Why, Revisit trigger)")
        return out
    h, rows = t
    ai, oi, wi, ti = col(h, "alternative"), col(h, "outcome"), col(h, "why"), col(h, "revisit")
    seen, rec = {}, 0
    for r in rows:
        aid = cell(r, ai).split(" ")[0]
        seen[aid] = r
        outcome = cell(r, oi).lower()
        if outcome == "recommended":
            rec += 1
        elif outcome != "not recommended":
            out.append(f"outcome of {aid} must be `recommended` or `not recommended`")
        if not cell(r, wi):
            out.append(f"{aid} has no reason in the Why column")
        if not cell(r, ti):
            out.append(f"revisit trigger of {aid} is missing")
    if rec != 1:
        out.append(f"exactly one alternative must be `recommended`, found {rec}")
    for a in alts or []:
        if a[0] not in seen:
            out.append(
                f"alternative {a[0]} is not listed in the recommendation table with why it lost and its trigger"
            )
    return out


URL = re.compile(r"^https?://\S+$")
REPO = re.compile(r"^([\w.-]+)@([0-9a-f]{7,40}):(\S+)$")


def refs_dir(ctx):
    for c in (
        ctx.refs,
        os.environ.get("BYOO_REFS"),
        ctx.repo.parent / "byoo-refs",
        ctx.repo.parent.parent / "byoo-refs",
    ):
        if c and Path(c).is_dir():
            return Path(c)
    return None


def check_r9(s, ctx):
    sec = s.section("Sources")
    if sec is None:
        return []
    alts = [a[0] for a in (s.alternatives() or [])]
    out, count = [], {a: set() for a in alts}
    for line in sec.split("\n"):
        m = re.match(r"^\s*(?:[-*]|\d+\.)\s+(?:\[([^\]]*)\]\s+)?(\S+)(.*)$", line)
        if not m:
            continue
        tags, tok, rest = m.group(1), m.group(2), m.group(3)
        if tags is None:
            out.append(f"source {tok} has no [alternative ids] tag")
        for t in re.split(r"[\s,]+", (tags or "").strip()):
            if t and t != "general" and t not in alts:
                out.append(f"source {tok} is tagged with unknown alternative {t}")
            if t in count:
                count[t].add(tok)
        if not re.search(r"accessed\s+\d{4}-\d{2}-\d{2}\b", rest):
            out.append(f"source {tok} has no `accessed YYYY-MM-DD` date")
        rm = REPO.match(tok)
        if not URL.match(tok) and not rm:
            out.append(f"source of bad form (not a URL or repo@hash:path): {tok!r}")
        elif rm:
            repo, h, path = rm.groups()
            base = refs_dir(ctx)
            d = base / repo if base else None
            if d is None or not d.is_dir():
                if repo in KNOWN_REFS:
                    out.append(
                        f"reference checkout of {repo} not found; pass --refs PATH to resolve {tok}"
                    )
                continue
            r = subprocess.run(
                ["git", "-C", str(d), "cat-file", "-e", f"{h}:{path}"],
                capture_output=True,
                check=False,
            )
            if r.returncode != 0:
                out.append(
                    f"source {tok} does not resolve in the reference checkout (git show {h}:{path})"
                )
    for a, toks in count.items():
        if len(toks) < 2:
            out.append(f"alternative {a} has {len(toks)} source(s); at least 2 are needed")
    return out


def check_r12(s, ctx):
    if not any(q in ("TS-2", "TS-4") for q in s.questions):
        return []
    low = s.text.lower()
    out = [f"the TS-2/TS-4 study does not mention {t!r}" for t in STORAGE_TERMS if t not in low]
    n = len(s.alternatives() or [])
    if low.count("hard-wire") < n:
        out.append(
            f"each alternative needs a statement on whether it would hard-wire SCAT's vault ({n} needed)"
        )
    return out


# ---------------------------------------------------------------- the directory checks


def check_index(root, studies, ctx):
    out = []
    readme = root / "README.md"
    if not readme.exists():
        return ["README.md (the index) is missing"]
    text = readme.read_text()
    for p in sorted(root.iterdir()):
        if (
            p.is_file()
            and p.name != "README.md"
            and not p.name.startswith(".")
            and p.name not in text
        ):
            out.append(f"README.md does not list {p.name}")
    for m in re.finditer(r"python\s+([\w./-]+\.py)", text):
        rel = m.group(1)
        if (
            not (ctx.repo / rel).exists()
            and not (root / rel).exists()
            and not (root / Path(rel).name).exists()
        ):
            out.append(f"README.md command refers to {rel}, which does not exist")
    for s in studies:
        lines = [x for x in text.split("\n") if s.name in x]
        if lines and not any(
            "pending the ace's decision" in x.lower() or "wp2-decisions.md" in x.lower()
            for x in lines
        ):
            out.append(
                f"the README.md line of {s.name} must carry the status `pending the ACE's decision`"
            )
    if (
        any(q in ("TS-2", "TS-4") for s in studies for q in s.questions)
        and "mission D-6" not in text
    ):
        out.append("README.md does not name the study that is mission D-6")
    return out


def check_joint(root, studies, ctx):
    jd, js = root / "joint-consistency.md", root / "joint_scoring.py"
    out = [f"{p.name} is missing" for p in (jd, js) if not p.exists()]
    if out:
        return out
    text = jd.read_text()
    for s in studies:
        for a in s.alternatives() or []:
            if a[1] and a[1] not in text:
                out.append(
                    f"alternative {a[1]!r} of {s.name} does not appear in joint-consistency.md"
                )
    if not re.search(r"^Joint verdict:", text, re.MULTILINE):
        out.append("joint-consistency.md has no `Joint verdict:` line")
    env = dict(
        os.environ, PYTHONPATH=os.pathsep.join([str(HERE), os.environ.get("PYTHONPATH", "")])
    )
    p = subprocess.run(
        [sys.executable, str(js), "--check"],
        cwd=root,
        env=env,
        capture_output=True,
        text=True,
        timeout=900,
        check=False,
    )
    if p.returncode != 0:
        out.append(
            f"joint_scoring.py --check failed (exit {p.returncode}): {(p.stderr.strip().splitlines() or [''])[0]}"
        )
    return out


def check_r14(root):
    out = []
    local = {p.stem for p in root.glob("*.py")} | {"tradelib"}
    for p in sorted(root.glob("*.py")):
        try:
            tree = ast.parse(p.read_text())
        except SyntaxError as e:
            out.append((p.name, f"does not parse: {e}"))
            continue
        for node in ast.walk(tree):
            mods = []
            if isinstance(node, ast.Import):
                mods = [a.name for a in node.names]
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                mods = [node.module]
            for m in mods:
                top = m.split(".")[0]
                if top not in sys.stdlib_module_names and top not in local:
                    out.append((p.name, f"imports {top}, which is not the standard library"))
    return out


class Ctx:
    pass


def run_check(report, rule, name, fn, *args):
    try:
        msgs = fn(*args)
    except Exception as e:  # noqa: BLE001 - a checker fault is a failure, never a pass
        msgs = [f"checker error ({type(e).__name__}: {e})"]
    for m in msgs:
        report.fail(rule, name, m)
    if not msgs:
        print(f"ok   {rule} {name}")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check the WP2 trade studies.")
    ap.add_argument("--root", default=str(HERE))
    ap.add_argument("--repo", default=str(HERE.parents[1]))
    ap.add_argument("--refs")
    ap.add_argument("--allow-empty", action="store_true")
    ap.add_argument("--require-joint", action="store_true")
    a = ap.parse_args(argv)
    root = Path(a.root).resolve()
    ctx = Ctx()
    ctx.repo, ctx.refs, ctx.report = Path(a.repo).resolve(), a.refs, Report()
    rep = ctx.report
    studies = [Study(p) for p in sorted(root.glob("ts*.md"))]
    for name, msg in check_r14(root):
        rep.fail("R-14", name, msg)
    if not studies:
        print("no studies yet")
        if rep.failures:
            return 1
        return 0 if a.allow_empty else 1
    ctx.known = Known(ctx.repo)
    for m in ctx.known.missing:
        rep.fail("R-4", "(setup)", f"{m} needed to resolve ids is missing")
    fns = [
        ("R-1", check_r1), ("R-2", check_r2), ("R-3", check_r3), ("R-4", check_r4),
        ("R-5", check_r5), ("R-6", check_r6), ("R-7", check_r7), ("R-8", check_r8),
        ("R-9", check_r9), ("R-12", check_r12),
    ]  # fmt: skip
    for s in studies:
        for rule, fn in fns:
            run_check(rep, rule, s.name, fn, s, ctx)
    run_check(rep, "R-13", "README.md", check_index, root, studies, ctx)
    if a.require_joint:
        run_check(rep, "R-11", "joint-consistency.md", check_joint, root, studies, ctx)
    if not rep.failures:
        print("ok   R-14 scripts import the standard library only")
    print(f"{rep.failures} failure(s), {rep.warnings} warning(s) in {len(studies)} study file(s)")
    return 1 if rep.failures else 0


if __name__ == "__main__":
    sys.exit(main())
