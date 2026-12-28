"""The identifier renamer, the test-id row generator and the id collector: the renaming units' tools.

scaffold: removed by the package's last unit unless a standing check imports it.

    uv run python scripts/rename_identifiers.py --map step=resolve [--map land=actuate ...]
        [--roots PATH ...] [--inside DIR ...] [--terms FILE] [--dry-run] [--report FILE]
        [--allow-collision FILE:NAME ...]
    uv run python scripts/rename_identifiers.py --rows OLDIDS NEWIDS UNIT [--map old=new ...]
    uv run python scripts/rename_identifiers.py --collect DIR OUT [--exclude PREFIX ...]

The renamer. A map is `old=new` as the rename table writes it (`step=resolve`, `ClassDecl=game_declaration`,
`"domain ontology=world_model"`); the case forms come from the words. It rewrites the NAME tokens of every `.py`
file under the roots (default `spec` and `tests`), so strings, docstrings, comments and the text of f-strings are
untouched (the names in an f-string's braces are code, and are renamed). A name is read as words, as the
vocabulary check reads it (`check_vocabulary.name_words`), and a run of words that a map matches by the check's
own rule (`_runs`: the last word of the old term or its `s`, `es`, `ed`, `ing` forms, a final `e` dropped before
`ed` and `ing`) is replaced; the form is kept (`land_step`, `LandStep`, `LAND_STEP` under `land=actuate` and
`step=resolve`), and so is the inflection (`steps` becomes `resolves`). The names the terms file lists under
`[allowed]` are not renamed, nor are `__dunder__` names. A file or folder under the roots whose name holds the run
is moved (`git mv`, or a plain move where git does not track it) and the import paths follow, being names. The
keys of a `.yaml` file are renamed by a loader walk that edits the key's text at its position, not its value.

What it leaves alone, by a rule that a reviewer can state. A name bound by an import of a module that is not in
the scanned tree (the standard library, a third party: the module's top-level name is no file or folder under
the roots or `--inside`, except a standard-library name that no root holds at its top) is kept wherever it is
written in the file, and so are the attributes of such a name (`os.path`, `pytest.mark`, however long the chain).
Each such attribute that a map would have renamed is counted and listed with its line. A receiver that is not a
name bound by an import (`slice.step` on a variable) cannot be told from byoo's own and is renamed. Keywords are
all renamed, even those of an outside call: `dataclasses.replace(x, logging=y)` and `SimpleNamespace(land=f)` build
byoo's own fields, so the caller keeps a keyword that an outside interface names (`approx(rel=1)`) by sense.

Collisions. Before anything is written, a new name that already is a name of the same file (or a key, or a file
that exists) is reported and the run refuses (exit 1) unless the pair is named with `--allow-collision FILE:NAME`
(the file as printed, the new name). String data is not changed: the summary counts the string constants and
docstrings that hold a renamed term, which the caller edits by sense and lists.

The rows. `--rows` reads two files of collected ids, in collection order, and prints the `Test ids` rows of the
rename list for each id that differs. It fails when the lists differ in length, when an id's file is not mapped
to one file and one file only (and back), and, given the maps, when an old id with the maps applied is not the
new id (before its parameters): a collection that a renamed file reordered would pair the wrong ids.
`--collect` writes the ids that `pytest --collect-only -q tests` collects in a tree, less the ids of this
package's own checkers (`--exclude`, repeatable, replaces the default prefixes).

Exit status: 0 done, 1 a collision or a refusal, 2 a usage or a read error.
"""

from __future__ import annotations

import argparse
import ast
import io
import keyword
import re
import subprocess
import sys
import tokenize
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_vocabulary as cv
import yaml

TERMS = Path(__file__).resolve().with_name("vocabulary-terms.txt")
OWN = (
    "tests/scripts/test_rename_list.py::",
    "tests/scripts/test_rename_tools.py::",
    "tests/scripts/test_vocabulary_identifiers.py::",
)
Span = tuple[tuple[int, int], tuple[int, int]]


def die(message: str, code: int = 2) -> None:
    print(message, file=sys.stderr)
    raise SystemExit(code)


@dataclass(frozen=True)
class Rule:
    old: tuple[str, ...]
    new: tuple[str, ...]


def parse_maps(specs: list[str]) -> list[Rule]:
    """The rules of `old=new` texts; both sides are read as words."""
    rules = []
    for spec in specs:
        old, eq, new = spec.partition("=")
        rule = Rule(tuple(cv.name_words(old)), tuple(cv.name_words(new)))
        if not (eq and rule.old and rule.new):
            die(f"a map is old=new, not {spec!r}")
        rules.append(rule)
    if len({r.old for r in rules}) != len(rules):
        die("a term is mapped twice: run one sense at a time")
    return rules


def _suffix(word: str, base: str) -> str:
    for suffix in ("", "s", "es", "ed", "ing"):
        if word == base + suffix:
            return suffix
    return word[len(base) - 1 :]  # the base's final `e` dropped before `ed` or `ing`


def _inflect(word: str, suffix: str) -> str:
    if suffix in ("ed", "ing") and word.endswith("e"):
        return word[:-1] + suffix
    return word + "s" if suffix == "es" and word.endswith("e") else word + suffix


def _case(word: str) -> str:
    return (
        "upper" if len(word) > 1 and word.isupper() else "title" if word[:1].isupper() else "lower"
    )


class Namer:
    """The new text of a name (or any text) under the rules: the matched runs replaced, the form kept."""

    def __init__(self, rules: list[Rule], allowed: list[str] = ()):
        self.rules, self.allowed, self._seen = rules, list(allowed), {}

    def __call__(self, text: str) -> str:
        if text not in self._seen:
            self._seen[text] = self._rename(text)
        return self._seen[text]

    def _rename(self, text: str) -> str:
        if text.startswith("__") and text.endswith("__"):
            return text
        spans = list(cv._WORD.finditer(text))
        words = [m.group().lower() for m in spans]
        free = set(range(len(words)))
        for phrase in self.allowed:
            for run in cv._runs(words, phrase.split()):
                free -= set(run)
        hits = sorted(
            (
                (run.start, run.stop, rule)
                for rule in self.rules
                for run in cv._runs(words, list(rule.old), True)
                if set(run) <= free
            ),
            key=lambda h: (h[0] - h[1], h[0]),  # the longest run first, then the leftmost
        )
        taken: set[int] = set()
        chosen = []
        for start, stop, rule in hits:
            if not taken & set(range(start, stop)):
                taken |= set(range(start, stop))
                chosen.append((start, stop, rule))
        out, at = [], 0
        for start, stop, rule in sorted(chosen, key=lambda h: h[0]):
            first, last = spans[start].start(), spans[stop - 1].end()
            out += [text[at:first], self._form(text[first:last], spans[start:stop], rule)]
            at = last
        return "".join(out) + text[at:]

    @staticmethod
    def _form(old_text: str, old: list[re.Match], rule: Rule) -> str:
        new = list(rule.new)
        new[-1] = _inflect(new[-1], _suffix(old[-1].group().lower(), rule.old[-1]))
        cases = [_case(m.group()) for m in old]
        cased = []
        for i, word in enumerate(new):
            case = cases[min(i, len(cases) - 1)]
            cased.append(
                word.upper() if case == "upper" else word.capitalize() if case == "title" else word
            )
        glued = all(c == "title" for c in cases) and "_" not in old_text
        return ("" if glued else "_").join(cased)


# ---- what an outside import binds ----


@dataclass
class Skips:
    """The places the renamer keeps: names an outside import binds, and what hangs on them."""

    protected: set[str] = field(default_factory=set)
    nodes: set[int] = field(default_factory=set)  # ids of the syntax nodes whose names are kept
    spans: list[Span] = field(
        default_factory=list
    )  # the import statements and aliases of outside modules
    positions: set[tuple[int, int]] = field(default_factory=set)  # tokens of kept attributes


def inside_names(parts: list[tuple[str, ...]]) -> set[str]:
    """The names a module of the tree can be imported by: each path's top name, and the nested ones that are not
    standard-library names (a standard-library name counts only where a root holds it at its top)."""
    names = {"byoo"}
    for path in parts:
        names |= {p for p in path[1:] if p not in sys.stdlib_module_names} | {path[0]}
    return names


def analyse(text: str, tree: ast.Module, inside: set[str]) -> Skips:
    lines = text.split("\n")

    def col(line: int, byte: int) -> int:
        return len(lines[line - 1].encode()[:byte].decode(errors="ignore"))

    def span(n: ast.AST) -> Span:
        return (n.lineno, col(n.lineno, n.col_offset)), (
            n.end_lineno,
            col(n.end_lineno, n.end_col_offset),
        )

    def outside(module: str) -> bool:
        return module.split(".")[0] not in inside

    skips = Skips()
    nodes = list(ast.walk(tree))
    for node in nodes:
        if isinstance(node, ast.ImportFrom) and node.level == 0 and outside(node.module or ""):
            skips.nodes |= {id(node), *map(id, node.names)}
            skips.protected |= {a.asname or a.name for a in node.names}
            skips.spans.append(span(node))
        elif isinstance(node, ast.Import):
            for alias in (a for a in node.names if outside(a.name)):
                skips.nodes.add(id(alias))
                skips.protected.add(alias.asname or alias.name.split(".")[0])
                skips.spans.append(span(alias))

    def starts_outside(node: ast.AST) -> bool:
        while isinstance(node, ast.Attribute):
            node = node.value
        return isinstance(node, ast.Name) and node.id in skips.protected

    for node in nodes:
        if isinstance(node, ast.Attribute) and starts_outside(node.value):
            start = col(node.end_lineno, node.end_col_offset) - len(node.attr)
            skips.positions.add((node.end_lineno, start))
            skips.nodes.add(id(node))
    return skips


# ---- the files ----


@dataclass
class Result:
    text: str
    renames: Counter = field(default_factory=Counter)  # (old, new) -> tokens
    names: set[str] = field(default_factory=set)
    skipped: list[tuple[int, str]] = field(
        default_factory=list
    )  # outside attributes a map would rename
    strings: int = 0
    docstrings: int = 0


def rewrite_python(text: str, namer: Namer, inside: set[str]) -> Result:
    tree = ast.parse(text)
    skips = analyse(text, tree, inside)
    res = Result(text)
    edits = []
    for tok in tokenize.generate_tokens(io.StringIO(text).readline):
        if tok.type != tokenize.NAME or keyword.iskeyword(tok.string):
            continue
        res.names.add(tok.string)
        new = namer(tok.string)
        if new == tok.string:
            continue
        if tok.start in skips.positions:
            res.skipped.append((tok.start[0], tok.string))
        elif tok.string not in skips.protected and not any(
            a <= tok.start < b for a, b in skips.spans
        ):
            edits.append((tok.start, tok.string, new))
            res.renames[(tok.string, new)] += 1
    rows = text.split("\n")
    for (row, at), old, new in sorted(edits, reverse=True):
        rows[row - 1] = rows[row - 1][:at] + new + rows[row - 1][at + len(old) :]
    res.text = "\n".join(rows)
    docs = {
        id(n.body[0].value)
        for n in ast.walk(tree)
        if isinstance(n, ast.Module | ast.ClassDef | ast.FunctionDef | ast.AsyncFunctionDef)
        and n.body
        and isinstance(n.body[0], ast.Expr)
        and isinstance(n.body[0].value, ast.Constant)
    }
    for n in ast.walk(tree):
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and namer(n.value) != n.value:
            res.docstrings += id(n) in docs
            res.strings += id(n) not in docs
    return res


def rewrite_yaml(text: str, namer: Namer) -> Result:
    res, edits, seen = Result(text), [], set()

    def walk(node: yaml.Node) -> None:
        if id(node) in seen:
            return
        seen.add(id(node))
        if isinstance(node, yaml.MappingNode):
            for key, value in node.value:
                if isinstance(key, yaml.ScalarNode):
                    res.names.add(key.value)
                    new = namer(key.value)
                    start, end = key.start_mark.index, key.end_mark.index
                    quote = text[start] if text[start + 1 : end - 1] == key.value else ""
                    if new != key.value and text[start:end] == quote + key.value + quote:
                        edits.append((start, end, quote + new + quote))
                        res.renames[(key.value, new)] += 1
                    elif new != key.value:
                        die(
                            f"cannot edit the yaml key {key.value!r} at line {key.start_mark.line + 1}"
                        )
                walk(key)
                walk(value)
        elif isinstance(node, yaml.SequenceNode):
            for item in node.value:
                walk(item)

    for doc in yaml.compose_all(text, Loader=yaml.SafeLoader):
        walk(doc)
    for start, end, new in sorted(edits, reverse=True):
        res.text = res.text[:start] + new + res.text[end:]
    return res


# ---- the plan ----


@dataclass
class Plan:
    results: dict[Path, Result] = field(default_factory=dict)
    moves: list[tuple[Path, Path]] = field(default_factory=list)
    collisions: list[str] = field(default_factory=list)
    scanned: int = 0


def _walk(root: Path) -> list[Path]:
    """The files and folders under a root (a file given as a root is itself), less compiled and hidden ones."""
    if root.is_file():
        return [root]
    return sorted(
        p
        for p in root.rglob("*")
        if not any(x == "__pycache__" or x.startswith(".") for x in p.relative_to(root).parts)
        and p.suffix not in {".pyc", ".pyo"}
    )


def build_plan(roots: list[Path], inside: list[Path], namer: Namer, allow: set[str]) -> Plan:
    plan = Plan()
    names = inside_names(
        [
            f.relative_to(root).with_suffix("").parts
            for root in {*roots, *inside}
            if root.is_dir()
            for f in _walk(root)
            if f.suffix == ".py"
        ]
    )
    for path in sorted({f for root in roots for f in _walk(root) if f.is_file()}):
        plan.scanned += 1
        try:
            text = path.read_bytes().decode()
            if path.suffix == ".py":
                res = rewrite_python(text, namer, names)
            elif path.suffix in {".yaml", ".yml"}:
                res = rewrite_yaml(text, namer)
            else:
                continue
        except (SyntaxError, UnicodeDecodeError, yaml.YAMLError) as exc:
            die(f"cannot read {path}: {exc}")
        plan.results[path] = res
        news: dict[str, set[str]] = {}
        for old, new in res.renames:
            news.setdefault(new, set()).add(old)
        for new, olds in sorted(news.items()):
            if (new in res.names or len(olds) > 1) and f"{path}:{new}" not in allow:
                plan.collisions.append(f"collision: {path}: {new} (from {', '.join(sorted(olds))})")
    targets: Counter = Counter()
    below = {p for root in roots if root.is_dir() for p in _walk(root)}
    for path in sorted(
        below, key=lambda p: -len(p.parts)
    ):  # a folder's contents move before it does
        stem = path.stem if path.is_file() else path.name
        new = namer(stem)
        if new != stem:
            target = path.with_name(new + (path.suffix if path.is_file() else ""))
            targets[target] += 1
            if target.exists() or targets[target] > 1:
                plan.collisions.append(
                    f"collision: {target}: {new} (from {stem}) exists as a file or folder"
                )
            plan.moves.append((path, target))
    return plan


def _tracked(path: Path) -> bool:
    done = subprocess.run(
        ["git", "ls-files", "--", str(path)], check=False, capture_output=True, text=True
    )
    return bool(done.stdout.strip())


def apply(plan: Plan) -> None:
    for path, res in plan.results.items():
        if res.renames:
            path.write_bytes(res.text.encode())
    for old, new in plan.moves:
        if _tracked(old):
            subprocess.run(["git", "mv", str(old), str(new)], check=True, capture_output=True)
        else:
            old.rename(new)


def summary(plan: Plan) -> tuple[str, str]:
    """The printed summary, and the report (the summary and the detail per file)."""
    changed = {p: r for p, r in plan.results.items() if r.renames}
    skipped = [f"  {p}:{line} {name}" for p, r in plan.results.items() for line, name in r.skipped]
    strings = sum(r.strings for r in plan.results.values())
    docs = sum(r.docstrings for r in plan.results.values())
    shown = "\n".join(
        [
            f"files: {len(changed)} changed of {plan.scanned} scanned",
            f"tokens renamed: {sum(sum(r.renames.values()) for r in changed.values())}",
            f"file moves: {len(plan.moves)}",
            f"outside-module attributes skipped: {len(skipped)}",
            f"strings holding a renamed term, left to the caller: {strings} (docstrings: {docs})",
            f"collisions: {len(plan.collisions)}",
            *skipped,
            *(f"  {c}" for c in plan.collisions),
        ]
    )
    detail = []
    for path, res in sorted(plan.results.items()):
        if res.renames or res.strings or res.docstrings:
            detail.append(
                f"{path}: tokens {sum(res.renames.values())}, strings {res.strings}, docstrings {res.docstrings}"
            )
            detail += [f"    {o} -> {n} x{c}" for (o, n), c in sorted(res.renames.items())]
    detail += [f"move {old} -> {new}" for old, new in plan.moves]
    return shown, "\n".join([shown, "", *detail]) + "\n"


# ---- the rows and the collector ----


def id_rows(old: list[str], new: list[str], unit: str, namer: Namer | None = None) -> list[str]:
    """The rows for the ids that differ; the lists' faults are all named, and no row is given."""
    if len(old) != len(new):
        die(f"{len(old)} old ids, {len(new)} new ids: the lists must be the same length", 1)
    problems, forward, back = [], {}, {}
    for o, n in zip(old, new, strict=True):
        of, nf = o.split("::", 1)[0], n.split("::", 1)[0]
        if forward.setdefault(of, nf) != nf or back.setdefault(nf, of) != of:
            problems.append(f"the file mapping is not one to one: {of} -> {nf}")
        if namer and namer(o.split("[", 1)[0]) != n.split("[", 1)[0]:
            problems.append(f"misaligned: {o} with the maps is not {n}")
    if problems:
        die("\n".join(dict.fromkeys(problems)), 1)
    return [
        f"| {unit} | re-id'd | `{o}` | `{n}` |" for o, n in zip(old, new, strict=True) if o != n
    ]


def collect(tree: Path, out: Path, exclude: tuple[str, ...]) -> None:
    cmd = [
        sys.executable,
        "-m",
        "pytest",
        "--collect-only",
        "-q",
        "-p",
        "no:cacheprovider",
        "tests",
    ]
    done = subprocess.run(cmd, cwd=tree, check=False, capture_output=True, text=True)
    if done.returncode:
        die(f"the collection failed in {tree}:\n{done.stdout[-2000:]}{done.stderr[-2000:]}")
    ids = [i for i in done.stdout.splitlines() if "::" in i and not i.startswith(exclude)]
    out.write_text("".join(f"{i}\n" for i in ids))


def read_ids(path: str) -> list[str]:
    return [x.strip() for x in Path(path).read_text().splitlines() if x.strip()]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--map", action="append", default=[], metavar="OLD=NEW")
    ap.add_argument("--roots", nargs="+", type=Path, default=[Path("spec"), Path("tests")])
    ap.add_argument("--inside", nargs="+", type=Path, default=[Path("spec"), Path("tests")])
    ap.add_argument("--terms", type=Path, default=TERMS)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--report", type=Path)
    ap.add_argument("--allow-collision", action="append", default=[], metavar="FILE:NAME")
    ap.add_argument("--rows", nargs=3, metavar=("OLDIDS", "NEWIDS", "UNIT"))
    ap.add_argument("--collect", nargs=2, type=Path, metavar=("DIR", "OUT"))
    ap.add_argument("--exclude", action="append", metavar="PREFIX")
    args = ap.parse_args(argv)
    if args.collect:
        collect(*args.collect, tuple(args.exclude or OWN))
        return 0
    rules = parse_maps(args.map)
    namer = Namer(rules, cv.read_identifier_terms(args.terms)[1] if args.terms.is_file() else [])
    if args.rows:
        old, new = read_ids(args.rows[0]), read_ids(args.rows[1])
        for row in id_rows(old, new, args.rows[2], namer if rules else None):
            print(row)
        return 0
    if not rules or not all(r.exists() for r in args.roots):
        ap.error("--map is required, and every root must exist")
    plan = build_plan(args.roots, args.inside, namer, set(args.allow_collision))
    shown, report = summary(plan)
    print(shown)
    if args.report:
        args.report.write_text(report)
    if plan.collisions:
        print("refused: nothing was written", file=sys.stderr)
        return 1
    if not args.dry_run:
        apply(plan)
    return 0


if __name__ == "__main__":
    sys.exit(main())
