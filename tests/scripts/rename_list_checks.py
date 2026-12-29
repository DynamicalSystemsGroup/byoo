"""The checks of the rename list, as functions of a list text and a repository.

`test_rename_list.py` runs them on the real list and, on a small repository and small data, shows that
each fails on the fault it is for. A cell that a script generates (the census, the option counts) is
recomputed here from the tree at Q2 by git; nothing is taken from the code that renames.

Reading a name: an identifier is split into words at underscores, digits and case changes
(`ClassDecl` and `class_decl` are the words class, decl), lower-cased, and a term hits it when the
term's words are a run of its words, the last of them in any form the identifier check reads (the term's
word, or with `s`, `es`, `ed` or `ing`: `step` is hit by `steps`, `event log` by `event_logs`). The rule
is the identifier check's own, `check_vocabulary.name_words` and `_inflects`, read from the checkout and
not copied. A term is read the same way (`event log`, `event_log` and `EventLog` are one term; `SURFACE`
and `surface` are one term).

The census counts a line by `git grep -c -w -F -I`, case-sensitive, as it counted at Q2. The kept hits
count by the words: a line of a tracked text file of `spec/` and `tests/` is a hit of a term when, on
the line, each token (a maximal run of letters, digits and underscores) is read as a name, and the
term's words are a run of the words of one token, or of tokens that only spaces or tabs separate
(prose: `the Event Log`), in any case, its last word in the forms above. `RawLosses`, `LOSSES`,
`loss_inputs` and `class Loss:` hit `loss` (and `RawLosses` hits `losses`, a term in the plural, as
itself); `glossary`, `lost`, `lossy` and `closure` are no hits of `loss`, `stepwise` none
of `step` (`stepping` and `permitted` are forms: a doubled final consonant is read), `events_log` none of `event log` (only the last word is inflected), and `event, log` none
either. A line with two hits counts once, and a term's rows are one term's whatever the case they are
written in (a second row of the same file is a fault).

Syntax is not the word. Before a line is read, the keyword `class` of a Python file (a NAME token of the file's
tokens, found with `tokenize`: a string, a comment or a docstring holds none) and the marker of a docstring
role (`:class:` or `:py:class:`, in lower case, before a backtick: the role's target is read as a name) are
taken out. So `class Foo:` is no hit of `class`, `class Foo:  # a class of states` is one (the comment's
word), `See :class:`Foo`` is none and `a class, see :class:`Foo`` is one; `ClassVar`, `class_decls`,
`classes`, `__class__`, a string `"class"` and a file that is not Python (read as whole lines) hit as
before, and so does a Python file that does not tokenise (read as whole lines).
"""

from __future__ import annotations

import ast
import difflib
import importlib.util
import io
import os
import re
import subprocess
import sys
import tarfile
import tokenize
from collections import Counter
from dataclasses import dataclass
from functools import cache
from itertools import pairwise
from pathlib import Path

HEX40 = re.compile(r"[0-9a-f]{40}")
TICKED = re.compile(r"`([^`]+)`")
COUNTED = re.compile(r"`([^`]+)` (\d+)/(\d+)/(\d+)")
ITEM = (
    r"`[a-z][a-z0-9_]*`(?: \([^)]*\))?"  # a new name, in backticks, with its sense in parentheses
)
NEW_CELL = re.compile(rf"{ITEM}(?:; {ITEM})*")
NEW_NAME = re.compile(r"`([a-z][a-z0-9_]*)`(?: \([^)]*\))?")
DECIDED = re.compile(r"DECIDED (\w{3} \d{1,2} \w{3} \d{4}, \d\d:\d\d) \(`[^`]+`")
CALL = re.compile(r"\d+[a-z]?")
NO_FORM = re.compile(r"^Avoid-list words with no code form at Q2:([^.]*)\.", re.MULTILINE)

TABLE = "Rename table"
CALLS = "Calls for the ACE"
FILES = "Files"
KEPT = "Kept hits"
KEPT_RECORDS = "Kept hits (records)"
CENSUS = "Census at Q2"
UNITS = "Units"
IDS = "Test ids"
HAND = "Hand-over"
CLOSED = "Hand-over closed"
TOTALS = "Totals"
HEADERS = {
    TABLE: ["old", "new", "glossary row", "kind", "kept senses", "call"],
    CALLS: ["call", "question", "options and their counts at q2 (spec/ tests/ design)", "decision"],
    FILES: ["pattern", "disposition", "reason"],
    KEPT: ["unit", "file", "term", "count", "reason"],
    KEPT_RECORDS: ["unit", "file", "term", "count", "reason"],
    CENSUS: [
        "term",
        "role",
        "spec/ lines",
        "spec/ names",
        "tests/ lines",
        "tests/ names",
        "tests/ ids",
        "design lines",
        "other lines",
    ],
    UNITS: ["unit", "merge commit", "label", "joined"],
    IDS: ["unit", "disposition", "old id", "new id"],
    HAND: ["item", "what the previous package hands over", "the check that closes it"],
    CLOSED: ["item", "closed by", "commit"],
    TOTALS: ["count", "total", "counted from"],
}
KINDS = ("every sense", "one sense", "avoid", "picture", "verbose")
DISPOSITIONS = ("code", "design", "history", "deferred", "generated", "not text", "other")
ROLES = ("retired", "avoid", "replacement")


# What the scope's kinds table and the glossary's sections 8 and 9 say, word by word.
def _words(text: str) -> tuple[str, ...]:
    return tuple(text.split("|"))


EVERY = _words(
    "step|land|observe|ClassDecl|pairing|waiver|tolerance|processor|tracking|plant|Plant|Outcome"
    "|domain ontology|process ontology|event log"
)
ONE = _words(
    "answer|outcome|oracle|query|queries|class|instance|logging|loss|surface|permit|finding"
    "|proposal|tier"
)
PICTURE = _words("seat|knob|panel|instrument|interlock")
AVOID_WORDS = _words(
    "cause|effect|policy|ontology|protocol|control|institution|operator|socket|port|measurement"
    "|skill|model|system|cooperative|optimise|maximise|win|score|gamify|autonomous"
    "|game form|simulation mode|production mode"
)
EXPECTED_KIND: dict[str, str] = {
    **dict.fromkeys(EVERY, "every sense"),
    **dict.fromkeys(ONE, "one sense"),
    **dict.fromkeys(PICTURE, "picture"),
    **dict.fromkeys((*AVOID_WORDS, "Port"), "avoid"),
    "verbose": "verbose",
}


# --- reading the list ---------------------------------------------------------------------------


@dataclass
class Doc:
    header: list[str]
    sections: dict[str, list[str]]


def parse(text: str) -> Doc:
    header: list[str] = []
    sections: dict[str, list[str]] = {}
    current = header
    for line in text.splitlines():
        if line.startswith("## "):
            current = sections.setdefault(line[3:].strip(), [])
        else:
            current.append(line)
    return Doc(header, sections)


def table_lines(lines: list[str]) -> list[list[str]]:
    return [
        [cell.strip() for cell in line.strip().strip("|").split("|")]
        for line in lines
        if line.lstrip().startswith("|")
    ]


def table_rows(lines: list[str]) -> list[list[str]]:
    return table_lines(lines)[2:]


def table_header(lines: list[str]) -> list[str]:
    rows = table_lines(lines)
    return [cell.lower() for cell in rows[0]] if rows else []


def ticked(cell: str) -> list[str]:
    return TICKED.findall(cell)


def bare(cell: str) -> str:
    """A cell without its backticks (a term, a pattern or a path in code form)."""
    cell = cell.strip()
    return cell[1:-1] if len(cell) > 2 and cell[0] == cell[-1] == "`" else cell


def q_commit(doc: Doc) -> str:
    for line in doc.header:
        if line.startswith("Reference commit Q2"):
            found = HEX40.findall(line)
            return found[0] if found else ""
    return ""


def section_problems(doc: Doc) -> list[str]:
    problems = [f"missing section: {name}" for name in HEADERS if name not in doc.sections]
    for name, columns in HEADERS.items():
        if name in doc.sections and table_header(doc.sections[name]) != columns:
            problems.append(f"{name}: the table header is not {columns}")
    return problems


# --- git ----------------------------------------------------------------------------------------


def git(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", "-c", "core.quotepath=off", *args],
        cwd=repo,
        check=False,
        capture_output=True,
        text=True,
        env={**os.environ, "LC_ALL": "C"},
    )


def has_commit(repo: Path, ref: str) -> bool:
    return git(repo, "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}").returncode == 0


def is_ancestor(repo: Path, ancestor: str, descendant: str) -> bool:
    return git(repo, "merge-base", "--is-ancestor", ancestor, descendant).returncode == 0


@cache
def tracked(repo: Path, q: str) -> tuple[str, ...]:
    done = git(repo, "ls-tree", "-r", "--name-only", "-z", q)
    assert done.returncode == 0, done.stderr
    return tuple(name for name in done.stdout.split("\0") if name)


def header_problems(doc: Doc, repo: Path, head: str = "HEAD") -> list[str]:
    q = q_commit(doc)
    text = "\n".join(doc.header)
    problems = [
        f"the header lacks {needed!r}"
        for needed in ("How to read old code", "How a row is written", "git show Q2:<path>")
        if needed not in text
    ]
    if not HEX40.fullmatch(q):
        return [*problems, "the header must give Q2, the reference commit, as a full hash"]
    if not has_commit(repo, q):
        return [*problems, f"Q2 ({q}) is not a commit of this repository"]
    if not is_ancestor(repo, q, head):
        problems.append(f"Q2 ({q}) is not an ancestor of {head}")
    return problems


# --- the rename table and the calls -------------------------------------------------------------


def call_ids(doc: Doc) -> set[str]:
    return {bare(cells[0]) for cells in table_rows(doc.sections.get(CALLS, []))}


def table_problems(doc: Doc, expected: dict[str, str] | None = None) -> list[str]:
    """The form of each row of the rename table, and that every glossary word has its row."""
    expected = EXPECTED_KIND if expected is None else expected
    lines = doc.sections.get(TABLE, [])
    calls = call_ids(doc)
    problems: list[str] = []
    seen: set[str] = set()
    for cells in table_rows(lines):
        old = bare(cells[0])
        if len(cells) != 6 or not old:
            problems.append(f"{old or cells}: {len(cells)} cells, 6 expected, with an old name")
            continue
        new, kind, call = cells[1], cells[3], cells[5]
        if old in seen:
            problems.append(f"{old}: two rows")
        seen.add(old)
        if kind not in KINDS:
            problems.append(f"{old}: the kind {kind!r} is not one of {KINDS}")
        elif old in expected and expected[old] != kind:
            problems.append(f"{old}: the kind is {kind}, the scope's table says {expected[old]}")
        if not cells[2] or not cells[4]:
            problems.append(f"{old}: the glossary row and the kept senses need a cell each")
        if new == "-":
            problems.append(f"{old}: the new name is a dash: every row is decided")
        elif new == "retired":
            if kind != "verbose":
                problems.append(f"{old}: only the verbose row is retired with no new name")
        elif not NEW_CELL.fullmatch(new):
            problems.append(
                f"{old}: the new name {new!r} is not a name in snake_case, in backticks, "
                "or a list of them by sense, `name` (sense); `name` (sense)"
            )
        if call != "-":
            for each in (c.strip() for c in call.split(",")):
                if each not in calls:
                    problems.append(f"{old}: the call {each!r} is not a call of the calls table")
    listed = [w for found in NO_FORM.findall("\n".join(lines)) for w in ticked(found)]
    problems += [
        f"{w}: has a row and is listed as having no code form" for w in listed if w in seen
    ]
    problems += [
        f"{w}: no row, and not listed as having no code form"
        for w in expected
        if w not in seen and w not in listed
    ]
    problems += [
        f"{w}: listed as having no code form, not an avoid-list word"
        for w in listed
        if w not in AVOID_WORDS
    ]
    return problems


def calls_problems(doc: Doc, repo: Path, q: str, decisions: str | None = None) -> list[str]:
    """Each call has its question, options with counts (recomputed here) and a decision with its time.

    When the text of the decisions file is given, the time must be one it records."""
    rules, _ = rules_of(doc)
    problems: list[str] = []
    seen: set[str] = set()
    for cells in table_rows(doc.sections.get(CALLS, [])):
        call = bare(cells[0])
        if len(cells) != 4 or not CALL.fullmatch(call):
            problems.append(f"{call}: a call row has 4 cells and an id like 3 or 5a")
            continue
        if call in seen:
            problems.append(f"{call}: two rows")
        seen.add(call)
        if not cells[1] or not cells[3]:
            problems.append(f"call {call}: it needs a question and a decision")
        elif not (decided := DECIDED.match(cells[3])):
            problems.append(f"call {call}: not DECIDED, with a time and a reference")
        elif decisions is not None and decided[1] not in decisions:
            problems.append(f"call {call}: {decided[1]} is not a time of the decisions file")
        options = COUNTED.findall(cells[2])
        if len(options) < 2:
            problems.append(f"call {call}: fewer than two options with counts")
        for word, *counted in options:
            got = list(lines_by_group(repo, q, word, rules).values())[:3]
            if [int(n) for n in counted] != got:
                problems.append(f"call {call}: `{word}` counts {counted}, recomputed {got}")
    named = {
        c.strip()
        for cells in table_rows(doc.sections.get(TABLE, []))
        if len(cells) == 6
        for c in cells[5].split(",")
    }
    problems += [f"call {c}: no row of the rename table names it" for c in sorted(seen - named)]
    return problems


# --- the files ----------------------------------------------------------------------------------


@dataclass
class Rule:
    pattern: str
    disposition: str
    reason: str
    rx: re.Pattern

    def matches(self, path: str) -> bool:
        return self.rx.match(path) is not None


def glob_regex(pattern: str) -> re.Pattern:
    """`**` is any run of characters, `*` any run but a slash, `?` one character but a slash."""
    out, i = [], 0
    while i < len(pattern):
        if pattern.startswith("**", i):
            out.append(".*")
            i += 2
            continue
        out.append({"*": "[^/]*", "?": "[^/]"}.get(pattern[i]) or re.escape(pattern[i]))
        i += 1
    return re.compile("".join(out) + r"\Z")


def rules_of(doc: Doc) -> tuple[list[Rule], list[str]]:
    rules: list[Rule] = []
    problems: list[str] = []
    for cells in table_rows(doc.sections.get(FILES, [])):
        if len(cells) != 3 or not bare(cells[0]):
            problems.append(f"{cells[0]}: a rule has 3 cells and a pattern")
            continue
        pattern, disposition, reason = bare(cells[0]), cells[1], cells[2]
        if disposition not in DISPOSITIONS:
            problems.append(f"{pattern}: {disposition!r} is not one of {DISPOSITIONS}")
        if not reason:
            problems.append(f"{pattern}: no reason")
        rules.append(Rule(pattern, disposition, reason, glob_regex(pattern)))
    return rules, problems


def carve_classes(text: str) -> dict[str, str]:
    """The path -> class of the previous carve list's table 'Records: design or history'."""
    doc = parse(text)
    return {
        bare(cells[0]): cells[1]
        for cells in table_rows(doc.sections.get("Records: design or history", []))
        if len(cells) == 3
    }


def file_problems(doc: Doc, repo: Path, q: str, carve_text: str) -> list[str]:
    rules, problems = rules_of(doc)
    files = tracked(repo, q)
    for path in files:
        hit = [r.pattern for r in rules if r.matches(path)]
        if not hit:
            problems.append(f"{path}: no rule matches it")
        elif len(hit) > 1:
            problems.append(f"{path}: {len(hit)} rules match it: {hit}")
    problems += [
        f"{r.pattern}: matches no file at Q2" for r in rules if not any(r.matches(p) for p in files)
    ]
    carve = carve_classes(carve_text)
    design = {r.pattern for r in rules if r.disposition == "design"}
    wanted = {p for p, c in carve.items() if c == "design"}
    problems += [f"{p}: design in the carve list, no design rule" for p in sorted(wanted - design)]
    problems += [
        f"{p}: a design rule, not design in the carve list" for p in sorted(design - wanted)
    ]
    problems += [f"{p}: a design file that is not at Q2" for p in sorted(design) if p not in files]
    for path, kind in carve.items():
        if kind == "history" and path in files:
            got = [r.disposition for r in rules if r.matches(path)]
            if got != ["history"]:
                problems.append(f"{path}: history in the carve list, {got} here")
    return problems


def group_of(path: str, rules: list[Rule]) -> str:
    if path.startswith("spec/"):
        return "spec"
    if path.startswith("tests/"):
        return "tests"
    return (
        "design" if any(r.matches(path) and r.disposition == "design" for r in rules) else "other"
    )


# --- the census ---------------------------------------------------------------------------------


def _vocabulary():
    """The identifier check's module, read from the checkout: its way of reading a name and of inflecting a
    word are used here as they are, so that the search and the check cannot read a name differently."""
    path = Path(__file__).resolve().parents[2] / "scripts" / "check_vocabulary.py"
    spec = importlib.util.spec_from_file_location("check_vocabulary", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


VOCABULARY = _vocabulary()
inflects = VOCABULARY._inflects


def words(text: str) -> tuple[str, ...]:
    return tuple(VOCABULARY.name_words(text))


def has_run(found: tuple[str, ...], wanted: tuple[str, ...], inflect: bool = False) -> bool:
    """Whether `wanted` is a run of `found`; with `inflect`, its last word may be an inflection (`inflects`)."""
    n = len(wanted)
    return bool(wanted) and any(
        found[i : i + n - 1] == wanted[:-1]
        and (inflects(found[i + n - 1], wanted[-1]) if inflect else found[i + n - 1] == wanted[-1])
        for i in range(len(found) - n + 1)
    )


def lines_by_group(repo: Path, q: str, term: str, rules: list[Rule]) -> Counter:
    """The lines of each group at Q2 holding `term` as a whole word, in the order spec, tests, design, other."""
    done = git(repo, "grep", "-c", "-w", "-F", "-I", "-e", term, q)
    counts: Counter = Counter(dict.fromkeys(("spec", "tests", "design", "other"), 0))
    for line in done.stdout.splitlines():
        path, _, count = line.removeprefix(q + ":").rpartition(":")
        counts[group_of(path, rules)] += int(count)
    return counts


def identifiers(tree: ast.AST):
    """Each occurrence of a name in a syntax tree: definitions, parameters, attributes, keyword
    arguments, variables and constants, imports (module and alias), globals and exception names."""
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef):
            yield node.name
        elif isinstance(node, ast.arg):
            yield node.arg
        elif isinstance(node, ast.Attribute):
            yield node.attr
        elif isinstance(node, ast.keyword) and node.arg:
            yield node.arg
        elif isinstance(node, ast.Name):
            yield node.id
        elif isinstance(node, ast.alias):
            yield node.name
            if node.asname:
                yield node.asname
        elif isinstance(node, ast.ImportFrom) and node.module:
            yield node.module
        elif isinstance(node, ast.Global | ast.Nonlocal):
            yield from node.names
        elif isinstance(node, ast.ExceptHandler) and node.name:
            yield node.name


@cache
def name_words(repo: Path, q: str) -> dict[str, Counter]:
    """For spec and tests, the words of every name in the `.py` files at Q2 (and of each file's name)."""
    done = subprocess.run(
        ["git", "archive", "--format=tar", q, "spec", "tests"],
        cwd=repo,
        check=False,
        capture_output=True,
    )
    assert done.returncode == 0, done.stderr.decode()
    require_python(sys.version_info)
    found: dict[str, Counter] = {"spec": Counter(), "tests": Counter()}
    with tarfile.open(fileobj=io.BytesIO(done.stdout)) as tar:
        for member in tar:
            if not (member.isfile() and member.name.endswith(".py")):
                continue
            group = member.name.split("/")[0]
            source = tar.extractfile(member).read()  # type: ignore[union-attr]
            tree = ast.parse(
                source
            )  # a file that does not parse stops the census, never undercounts
            found[group][words(Path(member.name).stem)] += 1
            for name in identifiers(tree):
                found[group][words(name)] += 1
    return found


def census_cells(
    repo: Path, q: str, term: str, rules: list[Rule], baseline: list[str]
) -> list[int]:
    wanted = words(term)
    lines = lines_by_group(repo, q, term, rules)
    names = name_words(repo, q)
    hits = [sum(n for w, n in names[g].items() if has_run(w, wanted)) for g in ("spec", "tests")]
    ids = sum(1 for each in baseline if has_run(words(each), wanted))
    return [
        lines["spec"],
        hits[0],
        lines["tests"],
        hits[1],
        ids,
        lines["design"],
        lines["other"],
    ]


def census_rows(doc: Doc) -> list[tuple[str, str, list[str]]]:
    return [
        (bare(c[0]), c[1], c[2:])
        for c in table_rows(doc.sections.get(CENSUS, []))
        if len(c) == len(HEADERS[CENSUS])
    ]


def census_problems(doc: Doc, repo: Path, q: str, baseline: list[str]) -> list[str]:
    rules, _ = rules_of(doc)
    problems: list[str] = []
    seen: set[str] = set()
    columns = HEADERS[CENSUS][2:]
    for term, role, cells in census_rows(doc):
        if term in seen:
            problems.append(f"{term}: two rows")
        seen.add(term)
        if role not in ROLES:
            problems.append(f"{term}: the role {role!r} is not one of {ROLES}")
        if not all(c.isdigit() for c in cells):
            problems.append(f"{term}: a cell is not a count: {cells}")
            continue
        got = census_cells(repo, q, term, rules, baseline)
        problems += [
            f"{term}: {column} is {cell}, recomputed {want}"
            for column, cell, want in zip(columns, cells, got, strict=True)
            if int(cell) != want
        ]
    return problems


def cross_problems(doc: Doc) -> list[str]:
    """The census holds what the table names: each old name and no-code-form word, each new name."""
    census = {term: role for term, role, _ in census_rows(doc)}
    zero = {term: cells[1] == cells[3] == "0" for term, _, cells in census_rows(doc)}
    problems: list[str] = []
    olds: set[str] = set()
    news: set[str] = set()
    for cells in table_rows(doc.sections.get(TABLE, [])):
        if len(cells) == 6:
            olds.add(bare(cells[0]))
            news |= {n.replace("_", " ") for n in new_names(cells[1])}
    listed = {
        w
        for found in NO_FORM.findall("\n".join(doc.sections.get(TABLE, [])))
        for w in ticked(found)
    }
    for word in sorted(olds | listed):
        if word not in census:
            problems.append(f"{word}: a name of the table, no census row")
    for word in sorted(listed):
        if word in census and not zero[word]:
            problems.append(f"{word}: listed as having no code form, yet a name in spec/ or tests/")
    for word in sorted(news - set(census)):
        problems.append(f"{word}: a new name, no census row")
    for term, role in census.items():
        if role == "replacement" and term not in news:
            problems.append(f"{term}: a replacement that no row has as its new name")
        if role != "replacement" and term not in olds | listed:
            problems.append(f"{term}: a {role} word that no row of the table names")
    return problems


# --- the baseline, the test ids and the hand-over -----------------------------------------------


def baseline_problems(baseline: list[str]) -> list[str]:
    problems = [f"no '::' in the line {line!r}" for line in baseline if "::" not in line]
    problems += [
        f"the id is in the baseline twice: {i}" for i, n in Counter(baseline).items() if n > 1
    ]
    return problems


@dataclass
class IdRow:
    unit: str
    disposition: str
    old: str | None
    new: str


def parse_id(cell: str) -> str | None:
    """The id of a cell between its first and last backtick, or None for a dash."""
    return None if cell.strip() == "-" else bare(cell)


def id_rows(doc: Doc) -> tuple[list[IdRow], list[str]]:
    """The rows of the test-id table: `re-id'd` (an id in the baseline, its new id) and `added` (a dash,
    then an id that is not in the baseline). No test is deleted, so there is no `removed` row."""
    rows: list[IdRow] = []
    problems: list[str] = []
    for cells in table_rows(doc.sections.get(IDS, [])):
        label = " | ".join(cells)
        if len(cells) != 4:
            problems.append(f"test id row has {len(cells)} cells, 4 expected: {label}")
            continue
        unit, disposition, old, new = cells[0], cells[1], parse_id(cells[2]), parse_id(cells[3])
        bad = [x for x in (old, new) if x is not None and ("::" not in x or "|" in x)]
        if disposition == "removed":
            problems.append(f"no test is deleted, so there is no removed row: {label}")
        elif disposition not in ("re-id'd", "added"):
            problems.append(f"{disposition!r} is not one of re-id'd, added: {label}")
        elif not unit or unit == "-":
            problems.append(f"no unit named: {label}")
        elif disposition == "added" and old is not None:
            problems.append(f"an added row has a dash for the old id: {label}")
        elif new is None or bad or (disposition == "re-id'd" and old is None):
            problems.append(f"not a test id (a path::name, no pipe): {label}")
        elif old == new:
            problems.append(f"the new id equals the old: {old}")
        else:
            rows.append(IdRow(unit, disposition, old, new))
    return rows, problems


def id_problems(doc: Doc, baseline: list[str], collected: list[str], own: str) -> list[str]:
    rows, problems = id_rows(doc)
    in_baseline, now = set(baseline), set(collected)
    for kind, ids in (
        ("old", [r.old for r in rows if r.old]),
        ("new", [r.new for r in rows]),
    ):
        problems += [
            f"{i} is listed twice as a {kind} id" for i, n in Counter(ids).items() if n > 1
        ]
    for row in rows:
        if row.old is not None and row.old not in in_baseline:
            problems.append(f"{row.disposition}: {row.old} is not in the baseline")
        if row.disposition == "added" and row.new in in_baseline:
            problems.append(f"added: {row.new} is already in the baseline")
        if row.new not in now:
            problems.append(f"{row.disposition}: {row.new} is not collected now")
        problems += [
            f"{i} is this checker's own id, outside the rows"
            for i in (row.old, row.new)
            if i is not None and i.startswith(own)
        ]
    return problems


def final_ids_problems(saved: list[str], collected: tuple[str, ...]) -> list[str]:
    """The saved ids are what the frozen commit collects: the same ids, in the same order and number."""
    problems = [
        f"saved, not collected at the frozen commit: {i}"
        for i in sorted(set(saved) - set(collected))
    ]
    problems += [
        f"collected at the frozen commit, not saved: {i}"
        for i in sorted(set(collected) - set(saved))
    ]
    if not problems and tuple(saved) != collected:
        problems.append("the saved ids differ from the collection in order or in count")
    return problems


@dataclass(frozen=True)
class Exempt:
    """A whole test file that another package created after Q2: it has no Q2 ids to map."""

    path: str
    package: str
    reason: str


# By whole file only, never a Q2 file: ids added inside a Q2 file are `added` rows of the list. These files
# still face the vocabulary check, which reads the whole of `tests/`; the baseline is never refreshed.
NEW_FILE = "a whole file written after Q2: it has no Q2 ids to map, and it still faces the vocabulary check"
EXEMPT: tuple[Exempt, ...] = (
    Exempt("tests/scripts/test_documentation_scope.py", "the documentation scope record", NEW_FILE),
    Exempt(
        "tests/scripts/test_vocabulary_identifiers.py",
        "the renaming package's vocabulary check",
        NEW_FILE,
    ),
)


def exempt_problems(exempt: tuple[Exempt, ...], baseline: list[str], root: Path) -> list[str]:
    """The table is true: each file is in the tree, is no file of the baseline, and is named once."""
    problems = [f"{p}: two rows" for p, n in Counter(e.path for e in exempt).items() if n > 1]
    for e in exempt:
        if not e.package or not e.reason:
            problems.append(f"{e.path}: a package and a reason are needed")
        if not (root / e.path).is_file():
            problems.append(f"{e.path}: the file does not exist")
        if any(i.startswith(e.path + "::") for i in baseline):
            problems.append(f"{e.path}: a baseline id has this path (a Q2 file is never exempt)")
    return problems


def coverage_problems(
    doc: Doc, baseline: list[str], collected: list[str], exempt: tuple[Exempt, ...] = EXEMPT
) -> list[str]:
    """The ids collected now against the baseline as the rows map it, exactly: a test is added only by a row.

    The ids of the exempt files (whole new files) are left out."""
    rows, _ = id_rows(doc)
    expected = (set(baseline) - {r.old for r in rows}) | {r.new for r in rows}
    skipped = {e.path for e in exempt}
    collected = [i for i in collected if i.split("::", 1)[0] not in skipped]
    now, counts = set(collected), Counter(collected)
    problems = [f"collected twice: {i}" for i in sorted(i for i in counts if counts[i] > 1)]
    problems += [f"expected by the list, not collected: {i}" for i in sorted(expected - now)]
    problems += [f"collected, not named by the list: {i}" for i in sorted(now - expected)]
    return problems


# --- the chained labels of the test ids ----------------------------------------------------------

# A unit that has no merge yet is named in a label by a letter group, digits and perhaps a letter.
LABEL_FORM = re.compile(r"[A-Z]+\d+[a-z]?")
JOINED = ("merge", "fast-forward")


@dataclass(frozen=True)
class Unit:
    name: str
    commit: str
    label: str
    joined: str  # how the unit's commit entered the history: one of JOINED


def unit_rows(doc: Doc) -> tuple[list[Unit], list[str]]:
    """The rows of 'Units': a unit, the commit that merged it, the label its rows of 'Test ids' carry (the unit's
    name or the start of it: a part of a unit is labelled as the unit) and how it joined (a merge commit, or its own
    commit by fast-forward). Rows of one label are together."""
    units: list[Unit] = []
    problems: list[str] = []
    for cells in table_rows(doc.sections.get(UNITS, [])):
        if len(cells) != 4 or not all(cells):
            problems.append(f"a unit row has 4 cells, all filled: {' | '.join(cells)}")
            continue
        name, commit, label, joined = cells[0], bare(cells[1]), cells[2], cells[3]
        if joined not in JOINED:
            problems.append(f"{name}: {joined!r} is not one of {JOINED}")
        elif not HEX40.fullmatch(commit):
            problems.append(f"{name}: {commit!r} is not a full commit hash")
        elif not name.startswith(label):
            problems.append(f"{name}: the label {label} is not the unit's name or the start of it")
        elif commit in {u.commit for u in units}:
            problems.append(f"{name}: {commit} is listed twice")
        else:
            units.append(Unit(name, commit, label, joined))
    labels = [u.label for u in units]
    problems += [
        f"{label}: a label is split over rows that others separate"
        for i, label in enumerate(labels)
        if i and label != labels[i - 1] and label in labels[:i]
    ]
    return units, problems


def label_order(units: list[Unit]) -> dict[str, int]:
    return {label: i for i, label in enumerate(dict.fromkeys(u.label for u in units))}


def unit_problems(doc: Doc, repo: Path, head: str = "HEAD") -> list[str]:
    """The Units table equals the units that git shows. Each row's commit is on the first-parent line of Q2 to `head`,
    in merge order there, and its subject is `Merge <stem><unit>` if the row says `merge` and `<stem><unit>` (the
    unit's own commit) if it says `fast-forward`; the stem is read from the table's own subjects. Each merge of the
    line named `Merge <stem><unit>` is a row, unless it is after the last row and no label of a test id names its
    unit."""
    units, problems = unit_rows(doc)
    if not units:
        problems.append("the Units table has no unit row")
    problems += [
        f"{u.name}: {u.commit} is not a commit of this repository"
        for u in units
        if not has_commit(repo, u.commit)
    ]
    log = git(repo, "log", "--first-parent", "--format=%H\t%s", f"{q_commit(doc)}..{head}")
    line = [tuple(row.split("\t", 1)) for row in log.stdout.splitlines()]
    order = {commit: (n, subject) for n, (commit, subject) in enumerate(reversed(line))}
    on_line = [u for u in units if u.commit in order]
    stem = next(
        (
            m[1]
            for u in on_line
            if (m := re.match(rf"(?:Merge )?(.*?){re.escape(u.name)}[: ]", order[u.commit][1]))
        ),
        "",
    )
    for u in units:
        if has_commit(repo, u.commit) and u not in on_line:
            problems.append(f"{u.name}: {u.commit} is not on the first-parent line of {head}")
    for u in on_line:
        form = ("Merge " if u.joined == "merge" else "") + stem + u.name
        if not re.match(rf"{re.escape(form)}[: ]", order[u.commit][1]):
            problems.append(
                f"{u.name}: the subject of {u.commit} is not {form!r}, the form of a {u.joined} unit"
            )
    problems += [
        f"{later.name}: {earlier.commit} (of {earlier.name}) is not an ancestor of {later.commit}: not in merge order"
        for earlier, later in pairwise(on_line)
        if order[earlier.commit][0] > order[later.commit][0]
    ]
    named = {label for row in id_rows(doc)[0] for label in row.unit.split(", ")}
    rows = {u.commit for u in units}
    last = max((order[u.commit][0] for u in on_line), default=-1)
    for commit, subject in line:
        merge = re.match(rf"Merge {re.escape(stem)}(\w+)[: ]", subject)
        if (
            merge
            and commit not in rows
            and (
                order[commit][0] < last or any(re.fullmatch(f"{n}[a-z]?", merge[1]) for n in named)
            )
        ):
            problems.append(f"{merge[1]}: the merge {commit} is not a row of the table")
    return problems


def label_problems(doc: Doc) -> list[str]:
    """The label of an id row names units of the table, in merge order, each once; a unit that has no merge yet
    (not in the table) is read for its form and comes after those of the table."""
    order = label_order(unit_rows(doc)[0])
    problems: list[str] = []
    for row in id_rows(doc)[0]:
        seen: list[str] = []
        for label in row.unit.split(", "):
            if label in seen:
                problems.append(f"{row.new}: {label} is twice in the label")
            elif label in order:
                if any(x not in order for x in seen):
                    problems.append(
                        f"{row.new}: {label}, a unit of the table, comes after a unit not yet merged"
                    )
                elif any(order[x] > order[label] for x in seen):
                    problems.append(
                        f"{row.new}: {label} is not in merge order in the label {row.unit!r}"
                    )
            elif not LABEL_FORM.fullmatch(label):
                problems.append(
                    f"{row.new}: {label!r} is not a unit of the table, nor the form of one not yet merged"
                )
            seen.append(label)
    return problems


def function_of(test_id: str) -> tuple[str, str]:
    """The file and the function (`Class::name`) of a test id, less its parameters."""
    path, _, rest = test_id.partition("::")
    return path, rest.partition("[")[0]


def test_functions_of(source: bytes) -> tuple[str, ...]:
    """The names (`Class::name`) of the tests a module collects, in order: the functions whose name begins with
    `test`, and the methods of its `Test` classes, those a class takes from a base class of the module included."""
    try:
        tree = ast.parse(source)
    except (SyntaxError, ValueError):
        return ()
    classes = {n.name: n for n in tree.body if isinstance(n, ast.ClassDef)}

    def methods(node: ast.ClassDef, depth: int = 0) -> list[str]:
        own = [
            n.name
            for n in node.body
            if isinstance(n, ast.FunctionDef | ast.AsyncFunctionDef) and n.name.startswith("test")
        ]
        for base in node.bases if depth < 5 else []:
            if isinstance(base, ast.Name) and base.id in classes:
                own += [m for m in methods(classes[base.id], depth + 1) if m not in own]
        return own

    found: list[str] = []
    for node in tree.body:
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef) and node.name.startswith(
            "test"
        ):
            found.append(node.name)
        elif isinstance(node, ast.ClassDef) and node.name.startswith("Test"):
            found += [f"{node.name}::{m}" for m in methods(node)]
    return tuple(found)


def python_blobs(repo: Path, commit: str) -> dict[str, str]:
    """The `.py` files of `tests/` at a commit, as path to blob."""
    done = git(repo, "ls-tree", "-r", "-z", commit, "--", "tests")
    assert done.returncode == 0, done.stderr
    entries = [e.partition("\t") for e in done.stdout.split("\0") if e]
    return {path: info.split()[2] for info, _, path in entries if path.endswith(".py")}


def read_functions(repo: Path, oids: set[str]) -> dict[str, tuple[str, ...]]:
    """The test functions of each blob, all read by one `git cat-file --batch`."""
    done = subprocess.run(
        ["git", "cat-file", "--batch"],
        cwd=repo,
        input="".join(f"{o}\n" for o in sorted(oids)).encode(),
        capture_output=True,
        check=True,
    )
    parsed: dict[str, tuple[str, ...]] = {}
    at = 0
    for oid in sorted(oids):
        end = done.stdout.index(b"\n", at)
        size = int(done.stdout[at:end].split()[2])
        parsed[oid] = test_functions_of(done.stdout[end + 1 : end + 1 + size])
        at = end + 2 + size
    return parsed


def renamed_files(repo: Path, before: str, after: str) -> dict[str, str]:
    """The files of `tests/` that git finds renamed between two commits (30%: a test file is often edited as it moves)."""
    done = git(repo, "diff", "-M30%", "--name-status", before, after, "--", "tests")
    cells = [line.split("\t") for line in done.stdout.splitlines()]
    return {c[1]: c[2] for c in cells if len(c) == 3 and c[0].startswith("R")}


class Replay:
    """The test functions of the tests tree at Q2 and after each unit's merge, and how each state follows from
    the one before: the functions of a file are aligned with those of the file it becomes (equal runs of names, and
    runs of one length that were renamed in place); a function in a run of unlike lengths cannot be told."""

    def __init__(self, repo: Path, q: str, units: list[Unit]):
        self.units = units
        commits = [q, *(u.commit for u in units)]
        blobs = [python_blobs(repo, c) for c in commits]
        parsed = read_functions(repo, {o for each in blobs for o in each.values()})
        self.blobs = blobs
        self.states = [{p: parsed[o] for p, o in each.items()} for each in blobs]
        self.moves = [renamed_files(repo, a, b) for a, b in pairwise(commits)]
        self.aligned: dict[tuple[int, str], tuple[str | None, dict[int, int], set[int]]] = {}

    def align(self, k: int, path: str) -> tuple[str | None, dict[int, int], set[int]]:
        """The file `path` of state k-1 as it is in state k: (its path there, before index to after index, the after
        indices that sit in a run of unlike lengths); the path is None when the file is gone."""
        if (k, path) not in self.aligned:
            new = self.moves[k - 1].get(path, path)
            before, after = self.states[k - 1][path], self.states[k].get(new)
            pairs: dict[int, int] = {}
            unsure: set[int] = set()
            if after is None:
                new = None
            elif self.blobs[k - 1][path] == self.blobs[k][new]:
                pairs = {i: i for i in range(len(before))}
            else:
                for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(
                    None, before, after, autojunk=False
                ).get_opcodes():
                    if tag == "equal" or (tag == "replace" and i2 - i1 == j2 - j1):
                        pairs.update(zip(range(i1, i2), range(j1, j2)))
                    elif tag == "replace":
                        unsure.update(range(j1, j2))
            self.aligned[(k, path)] = (new, pairs, unsure)
        return self.aligned[(k, path)]

    def chain(self, path: str, name: str) -> tuple[list[str], tuple[str, str] | None] | None:
        """The labels of the units after which the function's name or file differs from before, in order, and where
        the function ends (its file and name after the last unit; None where it cannot be followed to the end).
        None when the function is not one of Q2's."""
        names = self.states[0].get(path, ())
        if name not in names:
            return None
        index = len(names) - 1 - names[::-1].index(name)
        found: list[str] = []
        for k, unit in enumerate(self.units, 1):
            new, pairs, _ = self.align(k, path)
            if new is None or index not in pairs:
                return found, None
            if new != path or self.states[k][new][pairs[index]] != self.states[k - 1][path][index]:
                found.append(unit.label)
            path, index = new, pairs[index]
        return found, (path, self.states[-1][path][index])

    def holds(self, path: str, name: str) -> bool:
        return name in self.states[-1].get(path, ())

    def first_state(self, path: str, name: str) -> int | None:
        """The earliest state (0 is Q2, k the merge of the k-th unit) that holds the function, found by following it
        back through its renames; None when a run of unlike lengths hides where it came from."""
        index = len(names := self.states[-1][path]) - 1 - names[::-1].index(name)
        for k in range(len(self.units), 0, -1):
            came = {new: old for old, new in self.moves[k - 1].items()}.get(path, path)
            if came not in self.states[k - 1]:
                return k
            _, pairs, unsure = self.align(k, came)
            back = {after: before for before, after in pairs.items()}
            if index in back:
                path, index = came, back[index]
            elif index in unsure:
                return None
            else:
                return k
        return 0


def replay_problems(doc: Doc, repo: Path) -> list[str]:
    """What git says each re-id'd test went through: every unit that renamed it, or moved its file, is in its label
    (a label may name more: a unit that renamed only the data of a parameter shows in no function name); and an
    added test is not labelled with a unit before the one that first holds it. A row labelled with a unit that has
    no merge yet is read for its form (`label_problems`) and, if added, no further."""
    units, _ = unit_rows(doc)
    order = label_order(units)
    replay = Replay(repo, q_commit(doc), units)
    problems: list[str] = []
    for row in id_rows(doc)[0]:
        labels = row.unit.split(", ")
        if row.disposition == "re-id'd" and row.old:
            path, name = function_of(row.old)
            followed = replay.chain(path, name)
            if followed is None:
                problems.append(f"{row.old}: no test function at Q2")
            elif missing := [x for x in dict.fromkeys(followed[0]) if x not in labels]:
                problems.append(
                    f"{row.old}: renamed in {missing} by git, and the label {row.unit!r} does not name it"
                )
        elif row.disposition == "added" and all(x in order for x in labels):
            path, name = function_of(row.new)
            if not replay.holds(path, name):
                problems.append(f"{row.new}: no test function at the last unit")
            elif (first := replay.first_state(path, name)) and order[labels[0]] < order[
                units[first - 1].label
            ]:
                problems.append(
                    f"{row.new}: labelled {row.unit!r}, but {units[first - 1].name} first holds it"
                )
    return problems


def chain_problems(doc: Doc, repo: Path, head: str = "HEAD") -> list[str]:
    """The faults of the labels of the test ids: of the Units table against git, of the labels against the table,
    and (when the table holds) of the labels against the replay of git."""
    problems = unit_problems(doc, repo, head)
    table_holds = not problems
    problems += label_problems(doc)
    return [*problems, *replay_problems(doc, repo)] if table_holds else problems


STATUS_FILES = (
    "notes/mission-2/functional/spec.md",
    "notes/mission-2/logical/board.md",
    "notes/mission-2/logical/FA-1.md",
    "notes/mission-2/logical/placement.md",
    "notes/mission-2/logical/crew-stations.md",
    "notes/mission-2/physical/test-design.md",
)
HANDED = ("binding", "status line", "moved code", "crew-stations.md")


def handover_problems(
    doc: Doc, repo: Path, q: str, status_files: tuple[str, ...] = STATUS_FILES
) -> list[str]:
    rows = table_rows(doc.sections.get(HAND, []))
    problems = [
        f"{c[0] or c}: a row has 3 cells, all filled" for c in rows if len(c) != 3 or not all(c)
    ]
    firsts = " ".join(c[0].lower() for c in rows)
    problems += [f"no row for {need!r}" for need in HANDED if need not in firsts]
    text = "\n".join("|".join(c) for c in rows)
    for path in status_files:
        shown = git(repo, "show", f"{q}:{path}")
        status = [ln for ln in shown.stdout.splitlines()[:12] if "**Status**" in ln]
        if shown.returncode != 0 or not any("Draft" in ln for ln in status):
            problems.append(f"{path}: no status line reading 'Draft' at Q2")
        if path not in text:
            problems.append(f"{path}: the hand-over names no row for it")
    return problems


def defined_names(source: str) -> set[str]:
    """The names of the functions a Python source defines, at any depth (a test method is its function's name)."""
    return {
        node.name
        for node in ast.walk(ast.parse(source))
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef)
    }


def entry_problems(item: str, entry: str, source: str | None, where: str) -> list[str]:
    """The faults of one thing a closing row names (`path` or `path::function`) in the file `source`, which is
    None when there is no such file; `where` says where it was read (the checkout, or a commit). A function is a
    test the run collects: a module function or a method of a `Test...` group, whose name begins with `test`."""
    path, _, name = entry.partition("::")
    if source is None:
        return [f"{item}: {path} is not a file{where}"]
    if not name:
        return []
    if not path.endswith(".py"):
        return [f"{item}: {entry} is not a Python file, so it names no function"]
    try:
        found = defined_names(source)
    except SyntaxError:
        return [f"{item}: {path}{where} does not parse"]
    tests = test_functions_of(source.encode())
    if name in tests or name in {test.rpartition("::")[2] for test in tests}:
        return []
    if name in found:
        return [
            f"{item}: {name} in {path}{where} is not a test (a nested def, or a name that does not begin with test)"
        ]
    return [f"{item}: {name} is not defined in {path}{where}"]


def closing_problems(doc: Doc, repo: Path, head: str = "HEAD", at: str | None = None) -> list[str]:
    """Each row of 'Hand-over' has exactly one row of 'Hand-over closed', and each closing row names, in backticks,
    at least one test (`path::function`) and perhaps records (`path`) that exist in the checkout (at the commit
    `at`, read through git, when that is given) and at the commit the row gives, a commit that is an ancestor of
    `head` (of `at` when that is given: a frozen history does not move with the head)."""
    closing = [cells for cells in table_rows(doc.sections.get(CLOSED, [])) if cells]
    items = [cells[0] for cells in table_rows(doc.sections.get(HAND, [])) if cells]
    given = Counter(cells[0] for cells in closing)
    problems = [
        f"{item}: {given[item]} closing rows, one expected" for item in items if given[item] != 1
    ]
    problems += [f"{item}: closes no row of 'Hand-over'" for item in given if item not in items]
    for cells in closing:
        if len(cells) != 3 or not all(cells):
            problems.append(f"a closing row has 3 cells, all filled: {' | '.join(cells)}")
            continue
        item, entries, commit = cells[0], ticked(cells[1]), bare(cells[2])
        if not entries:
            problems.append(f"{item}: no test or record named in backticks")
        elif not any("::" in entry for entry in entries):
            problems.append(f"{item}: names no test (`path::function`), only records")
        for entry in entries:
            path = entry.partition("::")[0]
            file = repo / path
            if at:
                shown = git(repo, "show", f"{at}:{path}")
                source = shown.stdout if shown.returncode == 0 else None
            else:
                source = file.read_text(encoding="utf-8") if file.is_file() else None
            problems += entry_problems(item, entry, source, f" at {at[:8]}" if at else "")
        if not HEX40.fullmatch(commit):
            problems.append(f"{item}: {commit!r} is not a full commit hash")
        elif not has_commit(repo, commit):
            problems.append(f"{item}: {commit} is not a commit of this repository")
        elif not is_ancestor(repo, commit, at or head):
            problems.append(f"{item}: {commit} is not an ancestor of {at or head}")
        else:
            for entry in entries:
                path = entry.partition("::")[0]
                shown = git(repo, "show", f"{commit}:{path}")
                source = shown.stdout if shown.returncode == 0 else None
                problems += entry_problems(item, entry, source, f" at {commit[:8]}")
    return problems


FINAL_SEARCH = re.compile(r"([0-9][0-9,]*) hits, every one a kept row")
COUNT = re.compile(r"[1-9][0-9]{0,2}(?:,[0-9]{3})+|0|[1-9][0-9]*")


def count_of(cell: str) -> int | None:
    """A count written whole or in groups of three digits (ASCII digits, no leading zero), else None."""
    return int(cell.replace(",", "")) if COUNT.fullmatch(cell) else None


def totals(doc: Doc, baseline: list[str], final: list[str] | None = None) -> dict[str, int]:
    """Every count of the list, recomputed from the list's own tables (and the baseline file, and the ids saved
    at the frozen commit when they are given): no tree, no git."""

    def rows(name: str) -> list[list[str]]:
        return table_rows(doc.sections.get(name, []))

    counts: dict[str, int] = {}
    table = rows(TABLE)
    counts["rename table rows"] = len(table)
    for kind in KINDS:
        counts[f"rename table rows: {kind}"] = sum(1 for c in table if c[3:4] == [kind])
    counts["calls"] = len(rows(CALLS))
    files = rows(FILES)
    counts["files rules"] = len(files)
    for disposition in DISPOSITIONS:
        counts[f"files rules: {disposition}"] = sum(1 for c in files if c[1:2] == [disposition])
    counts["census rows"] = len(rows(CENSUS))
    for section, name in ((KEPT, "code table"), (KEPT_RECORDS, "records table")):
        kept, _ = kept_rows(doc, section)
        counts[f"kept rows: {name}"] = sum(len(by_file) for by_file in kept.values())
        counts[f"kept hits: {name}"] = sum(sum(by_file.values()) for by_file in kept.values())
    counts["kept hits: both tables"] = (
        counts["kept hits: code table"] + counts["kept hits: records table"]
    )
    ids, _ = id_rows(doc)
    counts["test id rows"] = len(ids)
    for disposition in ("re-id'd", "added"):
        counts[f"test id rows: {disposition}"] = sum(1 for r in ids if r.disposition == disposition)
    order = label_order(unit_rows(doc)[0])
    named = dict.fromkeys(label for r in ids for label in r.unit.split(", "))
    for unit in sorted(named, key=lambda u: order.get(u, len(order))):
        counts[f"test id rows: unit {unit}"] = sum(unit in r.unit.split(", ") for r in ids)
    counts["baseline ids"] = len(baseline)
    if final is not None:
        counts["test ids at the frozen commit"] = len(final)
    counts["hand-over rows"] = len(rows(HAND))
    counts["hand-over closing rows"] = len(rows(CLOSED))
    counts["units"] = len(rows(UNITS))
    return counts


def totals_problems(doc: Doc, baseline: list[str], final: list[str] | None = None) -> list[str]:
    """The section 'Totals' states each count of `totals` once and right, and its note quotes the final search's
    count of hits as the kept hits of both tables."""
    want = totals(doc, baseline, final)
    lines = doc.sections.get(TOTALS, [])
    problems: list[str] = []
    seen: set[str] = set()
    for cells in table_rows(lines):
        if len(cells) != 3 or not all(cells):
            problems.append(f"a totals row has 3 cells, all filled: {' | '.join(cells)}")
            continue
        name, cell = cells[0], cells[1]
        value = count_of(cell)
        if name in seen:
            problems.append(f"{name}: two rows")
        elif value is None:
            problems.append(f"{name}: {cell!r} is not a count")
        elif name not in want:
            problems.append(f"{name}: no such count")
        elif value != want[name]:
            problems.append(f"{name}: the list says {value}, its tables give {want[name]}")
        seen.add(name)
    problems += [f"{name}: no row" for name in want if name not in seen]
    quoted = [
        m[1]
        for line in lines
        if not line.lstrip().startswith("|")
        for m in FINAL_SEARCH.finditer(line)
    ]
    if not quoted:
        problems.append("the note does not quote the final search ('N hits, every one a kept row')")
    problems += [
        f"the note quotes {n if count_of(n) is None else count_of(n)} hits, but the tables hold {want['kept hits: both tables']}"
        for n in quoted
        if count_of(n) != want["kept hits: both tables"]
    ]
    return problems


def new_names(cell: str) -> list[str]:
    """The names of a New cell: one, or one for each sense (a sense may quote other names)."""
    if not NEW_CELL.fullmatch(cell):
        return []
    names: list[str] = []
    position = 0
    while position < len(cell):
        item = NEW_NAME.match(cell, position)
        assert item is not None
        names.append(item[1])
        position = item.end() + 2  # past "; "
    return names


def glossary_words(text: str) -> list[str]:
    """The words in the first column of the glossary's section 8 (words to avoid) and section 9 (code names):
    each cell is split at commas; a piece that starts with 'for' and a bracketed remark are not words."""
    found: list[str] = []
    for heading in ("## 8. Words to avoid", "## 9. Code names to change"):
        if heading not in text:
            continue
        body = text.split(heading, 1)[1].split("\n## ", 1)[0]
        for cells in table_rows(body.splitlines()):
            for piece in cells[0].split(","):
                word = re.sub(r"\s*\(.*?\)", "", piece.strip().strip("`")).strip().strip("`")
                if word and not word.startswith("for "):
                    found.append(word)
    return found


FLOOR = (3, 12)


def require_python(version: tuple[int, ...]) -> None:
    """The census parses the specification, which is written for Python 3.12 and later: exit 2 with the
    message, before anything is read, under an older interpreter."""
    if tuple(version[:2]) < FLOOR:
        have = ".".join(str(n) for n in version[:3])
        need = ".".join(str(n) for n in FLOOR)
        print(
            f"this tool needs Python {need} or later (this is {have}); run it with `uv run`",
            file=sys.stderr,
        )
        raise SystemExit(2)


# --- the kept hits -------------------------------------------------------------------------------


TOKEN = re.compile(r"[A-Za-z0-9_]+")


def segments(line: str) -> list[tuple[str, ...]]:
    """The words of a line in runs: each token (`[A-Za-z0-9_]+`) is read as a name, and tokens that only
    spaces or tabs separate are one run, so a term of two words is found in prose and in a name alike."""
    found: list[tuple[str, ...]] = []
    here: list[str] = []
    end = 0
    for token in TOKEN.finditer(line):
        if here and line[end : token.start()].strip(" \t"):
            found.append(tuple(here))
            here = []
        here += words(token.group())
        end = token.end()
    return [*found, tuple(here)] if here else found


def hits_term(line: str, term: tuple[str, ...]) -> bool:
    """Whether the term's words are a run of the words of a name or of the prose on the line, its last word
    in any of the forms the identifier check reads (`inflects`: `s`, `es`, `ed`, `ing`, a doubled final consonant)."""
    return any(has_run(run, term, True) for run in segments(line))


ROLE = re.compile(r":(?:py:)?class:(?=`)")


def keyword_spans(path: Path, text: str | None = None) -> dict[int, list[tuple[int, int]]]:
    """The columns of each NAME token `class` of a Python file (or of its `text`, when that is given: the file
    as a commit holds it), by line number: the keyword of a class statement (a NAME token `class` is always
    the keyword: a string, a comment or a docstring is no NAME token). A file that does not tokenise has
    none, and its lines are read whole."""
    spans: dict[int, list[tuple[int, int]]] = {}
    try:
        with io.StringIO(text) if text is not None else tokenize.open(path) as handle:
            for token in tokenize.generate_tokens(handle.readline):
                if token.type == tokenize.NAME and token.string == "class":
                    spans.setdefault(token.start[0], []).append((token.start[1], token.end[1]))
    except (tokenize.TokenError, SyntaxError, UnicodeDecodeError):
        return {}
    return spans


def blank_syntax(line: str, keywords: list[tuple[int, int]]) -> str:
    """The line with the syntax that is not the word taken out: the keyword `class` (by its columns) and the
    marker of a docstring role (`:class:` or `:py:class:` before a backtick: the role's target is read)."""
    for start, end in sorted(keywords, reverse=True):
        line = line[:start] + " " * (end - start) + line[end:]
    return ROLE.sub(lambda marker: " " * len(marker.group()), line)


def stem(term: tuple[str, ...]) -> tuple[str, ...]:
    """The words a line must hold, in order, for the term to hit it: the last word's `e` is not kept, nor the
    `y` that follows a consonant (`carries` and `carried` hold `carr`)."""
    last = term[-1].removesuffix("e") if term and len(term[-1]) > 1 else ""
    if VOCABULARY._ends_in_consonant_y(term[-1] if term else ""):
        last = term[-1][:-1]
    return (*term[:-1], last) if term and last else term


def tree_hits(
    repo: Path, terms: list[str], roots: tuple[str, ...] = ("spec", "tests"), at: str | None = None
) -> dict[str, dict[str, int]]:
    """For each term, the lines of each tracked text file under the roots (folders or file paths; by
    default `spec/` and `tests/`; as the working tree is now, or as the commit `at` holds them) that hit it: a line hits a term when the
    term's words are a run of the words of a name or of the prose on it, whatever the case (see the
    module note); a line with two hits counts once. Only a Python file has its keyword blanked.

    `git grep -i` lists the lines that hold the term's words in order, and the words decide."""
    wanted = {term: words(term) for term in terms}
    found: dict[str, dict[str, int]] = {term: {} for term in terms}
    if not terms or not roots:
        return found
    # the last word of a term ending in `e` loses it in `-ed` and `-ing`, and a `y` after a consonant becomes `-ies` and `-ied`: the prefilter takes the stem
    patterns = [arg for w in wanted.values() for arg in ("-e", ".*".join(map(re.escape, stem(w))))]
    done = git(
        repo, "grep", "-z", "-n", "-I", "-i", "-E", *patterns, *([at] if at else []), "--", *roots
    )
    assert done.returncode in (0, 1), done.stderr
    text = done.stdout
    spans: dict[
        str, dict[int, list[tuple[int, int]]]
    ] = {}  # the keyword's columns, by file, read once
    for entry in text.split("\n"):
        path, nul, rest = entry.partition("\0")
        number, nul2, line = rest.partition("\0")
        if not (nul and nul2):
            continue
        path = path.removeprefix(f"{at}:") if at else path
        if path.endswith(".py") and path not in spans:
            source = git(repo, "show", f"{at}:{path}").stdout if at else None
            spans[path] = keyword_spans(repo / path, source)
        line = blank_syntax(line, spans.get(path, {}).get(int(number), []))
        for term, term_words in wanted.items():
            if hits_term(line, term_words):
                found[term][path] = found[term].get(path, 0) + 1
    return found


def kept_rows(doc: Doc, section: str = KEPT) -> tuple[dict[str, dict[str, int]], list[str]]:
    """The rows of a kept-hits table (by default 'Kept hits') as term -> file -> count, and the faults of
    their form."""
    wanted: dict[str, dict[str, int]] = {}
    spelt: dict[
        tuple[str, ...], str
    ] = {}  # a term's rows are one term's whatever the case it is written in
    problems: list[str] = []
    for cells in table_rows(doc.sections.get(section, [])):
        label = " | ".join(cells)
        if len(cells) != 5:
            problems.append(f"a kept row has 5 cells: {label}")
            continue
        unit, file, term, count, reason = (
            cells[0],
            bare(cells[1]),
            bare(cells[2]),
            cells[3],
            cells[4],
        )
        if not unit or unit == "-" or not file or not term:
            problems.append(f"a kept row needs a unit, a file and a term: {label}")
        elif not count.isdigit() or int(count) == 0:
            problems.append(f"{term} in {file}: {count!r} is not a count of one or more lines")
        elif not reason:
            problems.append(f"{term} in {file}: a reason is needed")
        else:
            term = spelt.setdefault(words(term), term)
            if file in wanted.get(term, {}):
                problems.append(f"{term} in {file}: two rows")
            else:
                wanted.setdefault(term, {})[file] = int(count)
    return wanted, problems


def design_files(doc: Doc) -> list[str]:
    """The design set as the rules of 'Files' name it: the paths (at Q2) that they mark `design`, in order."""
    rules, _ = rules_of(doc)
    return sorted(r.pattern for r in rules if r.disposition == "design")


# The size of the design set: the paths the rules of 'Files' mark `design`, each read at Q2.
DESIGN_FILES = 51


def design_count_problems(now: list[str], here: set[str], expected: int) -> list[str]:
    """A fault when the design set, as it resolves to tracked files, is not `expected` files: a rename was
    not found, or two files were matched to one path. The count holds whatever the rename threshold is."""
    found = len({path for path in now if path in here})
    if found == expected:
        return []
    got = f"the design set resolves to {found} tracked files, {expected} are expected"
    return [got + ": a rename was not found, or two files were matched to one path"]


def design_files_now(
    doc: Doc, repo: Path, expected: int | None = None, at: str | None = None
) -> tuple[list[str], list[str]]:
    """The design set where it is now: a path of the rules that is not tracked (the index, with what is
    staged) is read at the path that rename detection gives it from Q2, so a renamed design file is
    searched under its new name (a file much changed in the move still counts: the similarity asked
    for is 20%, below git's default of 50%). A path that is neither tracked nor renamed is a fault, and
    so is a design set that is not `expected` files when that is given. With `at` (a commit), the set is
    that of the commit: its files, and the renames from Q2 to it."""
    paths = design_files(doc)
    here = set(
        git(
            repo, *(("ls-tree", "-r", "--name-only", at) if at else ("ls-files",))
        ).stdout.splitlines()
    )
    moved: dict[str, str] = {}
    hint = ""
    if any(path not in here for path in paths):
        done = git(
            repo,
            "diff",
            *([] if at else ["--cached"]),
            "-M20%",
            "--name-status",
            q_commit(doc),
            *([at] if at else []),
        )
        hint = "" if done.returncode == 0 else " (Q2 could not be read in this clone)"
        for line in done.stdout.splitlines():
            cells = line.split("\t")
            if len(cells) == 3 and cells[0].startswith("R"):
                moved[cells[1]] = cells[2]
    now = sorted(moved.get(path, path) for path in paths)
    faults = [
        f"{p}: a design file that is neither tracked nor renamed{hint}"
        for p in now
        if p not in here
    ]
    return now, faults + ([] if expected is None else design_count_problems(now, here, expected))


def table_problems_against_tree(
    wanted: dict[str, dict[str, int]],
    files_lines: dict[str, dict[str, int]],
    design: set[str],
    records: bool,
    scope: set[str] | None = None,
) -> list[str]:
    """For each term that has a row, each file's lines in the tree equal the row's count, and a row has a
    hit. A hit with no row is a fault in the files of the scope (every file when there is none). The rows
    of the records table name design files and those of the code table name none."""
    problems: list[str] = []
    by_words = {words(term): lines for term, lines in files_lines.items()}
    for term, rows in wanted.items():
        tree = by_words.get(words(term), {})
        for file in sorted(rows.keys() | tree.keys()):
            here, row = tree.get(file, 0), rows.get(file)
            if row is not None and (file in design) != records:
                if records:
                    problems.append(f"{term}: {file} is not a design file, its row is a code row")
                else:
                    problems.append(
                        f"{term}: {file} is a design file: its row belongs in {KEPT_RECORDS!r}"
                    )
            elif row is None:
                if scope is None or file in scope:
                    problems.append(f"{term}: {file} has {here} lines of it, no row")
            elif not here:
                problems.append(f"{term}: {file} has a row, and no hit in the tree")
            elif here != row:
                problems.append(f"{term}: {file}: the row says {row}, the tree has {here}")
    return problems


# True: every design file must lie in a finished folder (the folders were finished one at a time while the
# records were edited; a small list in a test asks for that with `all_folders=False`).
ALL_FOLDERS = True
FOLDER = re.compile(r"^- `([^`]+)`\s*$")


def finished_folders(doc: Doc, design: list[str] | None = None) -> tuple[list[str], list[str]]:
    """The folders on the list of finished folders of 'Kept hits (records)' (a line `- `path``, one folder
    to a line; no such line is an empty list), and the faults of the list: a folder listed twice, and a
    folder that holds no design file (of `design`, by default the paths of the rules)."""
    design = design_files(doc) if design is None else design
    folders: list[str] = []
    problems: list[str] = []
    for line in doc.sections.get(KEPT_RECORDS, []):
        found = FOLDER.match(line.strip())
        if not found:
            continue
        folder = found.group(1)
        if folder in folders:
            problems.append(f"{folder}: a finished folder is listed twice")
            continue
        folders.append(folder)
        if not any(path.startswith(folder + "/") for path in design):
            problems.append(f"{folder}: a finished folder holds no design file")
    return folders, problems


def in_folders(path: str, folders: list[str]) -> bool:
    return any(path.startswith(folder + "/") for folder in folders)


def search_terms(doc: Doc) -> list[str]:
    """Every term of the rename table that the search knows: the old names of its rows (every kind: retired
    in every sense, in one sense, the avoid list, the picture's words) and the avoid-list words that the
    table's note says have no code form, each once whatever its case. The vocabulary terms file holds the
    rows of the every-sense kind, so it adds none."""
    lines = doc.sections.get(TABLE, [])
    listed = [w for found in NO_FORM.findall("\n".join(lines)) for w in ticked(found)]
    terms: dict[tuple[str, ...], str] = {}
    for cells in table_rows(lines):
        if cells and bare(cells[0]):
            terms.setdefault(words(bare(cells[0])), bare(cells[0]))
    for word in listed:
        terms.setdefault(words(word), word)
    return list(terms.values())


def kept_hit_problems(
    doc: Doc,
    files_lines: dict[str, dict[str, int]],
    record_lines: dict[str, dict[str, int]] | None = None,
    finished_lines: dict[str, dict[str, int]] | None = None,
    all_folders: bool = False,
    design_paths: list[str] | None = None,
) -> list[str]:
    """The faults of both tables. A row is checked wherever its file is: the tree's lines in the file
    (`files_lines` for the code table, `record_lines` for the records table) equal the row's count. A hit
    with no row is a fault in the code table's files for a term that has a row there, and in the records
    table only in a finished folder, for every term of the rename table (`finished_lines`: its hits in the
    design files of the finished folders), so that the folders may be finished one at a time. With
    `all_folders`, every design file counts as finished and a design file outside the folders is a fault."""
    code, problems = kept_rows(doc)
    records, more = kept_rows(doc, KEPT_RECORDS)
    paths = design_files(doc) if design_paths is None else design_paths
    design = set(paths)
    folders, listed = finished_folders(doc, paths)
    problems += more + listed
    problems += table_problems_against_tree(code, files_lines, design, False)
    scope = design if all_folders else {path for path in design if in_folders(path, folders)}
    problems += table_problems_against_tree(records, record_lines or {}, design, True, scope)
    lines = finished_lines or {}
    had = {words(term) for term in records}
    extra = {term: {} for term in lines if words(term) not in had}
    problems += table_problems_against_tree(extra, lines, design, True, scope)
    if all_folders:
        problems += [
            f"{path}: its folder is not on the list of finished folders"
            for path in sorted(design)
            if not in_folders(path, folders)
        ]
    return problems


def kept_hits(
    doc: Doc,
    repo: Path,
    all_folders: bool | None = None,
    design_count: int | None = None,
    at: str | None = None,
) -> tuple[int, list[str]]:
    """The hits that the rows hold, and every fault: of a row's form, or of a row against the tree (the code
    table against `spec/` and `tests/`, the records table's rows against the design files, and every term of
    the rename table against the design files of the finished folders). `all_folders` (default `ALL_FOLDERS`)
    asks that every design file lie in a finished folder, and `design_count` that the design set be that many files.
    With `at` (a commit) the tree is that commit's, read through git."""
    code, _ = kept_rows(doc)
    records, _ = kept_rows(doc, KEPT_RECORDS)
    now, lost = design_files_now(doc, repo, design_count, at)
    design = tuple(now)
    folders, _ = finished_folders(doc, now)
    every = ALL_FOLDERS if all_folders is None else all_folders
    done = design if every else tuple(path for path in design if in_folders(path, folders))
    had = {words(term) for term in records}
    extra = [term for term in search_terms(doc) if words(term) not in had]
    problems = kept_hit_problems(
        doc,
        tree_hits(repo, sorted(code), at=at),
        tree_hits(repo, sorted(records), design, at),
        tree_hits(repo, extra, done, at),
        every,
        now,
    )
    problems += lost
    return sum(sum(rows.values()) for table in (code, records) for rows in table.values()), problems


def main(root: Path | None = None, at: str | None = None) -> int:
    """`uv run python tests/scripts/rename_list_checks.py [COMMIT]` (the working tree, or the commit through git):
    prints 'N hits, every one a kept row' for the terms that have rows in the list's 'Kept hits' or 'Kept hits
    (records)', or each fault and exit status 1."""
    # this checkout's design set has a fixed size; a root that is given is a small repository
    count = DESIGN_FILES if root is None else None
    root = root or Path(__file__).resolve().parents[2]
    doc = parse((root / "work-packages" / "WP20-rename-list.md").read_text(encoding="utf-8"))
    n, problems = kept_hits(doc, root, design_count=count, at=at)
    for problem in problems:
        print(problem)
    if not problems:
        print(f"{n} hits, every one a kept row")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main(at=sys.argv[1] if len(sys.argv) > 1 else None))
