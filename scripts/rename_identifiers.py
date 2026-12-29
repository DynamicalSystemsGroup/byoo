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
`step=resolve`). The names the terms file lists under
`[allowed]` are not renamed, nor are `__dunder__` names.

Inflected forms fail closed. A name that holds the term only in an inflected form (`steps`, `observed`, `observing`;
the suffix `s`, `es`, `ed`, `ing`, a final `e` dropped, a final consonant doubled: `permitted`, `stepping`; a final consonant and `y` made `ies` or `ied`: `policies`) is refused (exit 1, nothing written, like a collision)
unless the maps give that exact form an entry: `--map observed=seen` renames that form to the given name, and
`--map steps=keep` says that the plain suffix on the new name reads right (`resolves`). The summary names every
refused name (file:line) and lists the forms that still need an entry. A name that holds only the base form is
renamed as before. Where two entries match the same words the longest run wins (`ClassDecl` under `class` and
`class decl`), then a form's own entry over a base map's inflection, then the entry listed first: the order of
the maps does not matter between a form and its base. A file or folder under the roots whose name holds the run
is moved (`git mv`, or a plain move where git does not track it) and the import paths follow, being names. The
keys of a `.yaml` file are renamed by a loader walk that edits the key's text at its position, not its value.

An exact name is kept beside the rename of its words by an entry whose two sides are that one name, with a capital
(`--map surface=adapter --map SURFACE=SURFACE --map SURFACE_CONFTEST=SURFACE_CONFTEST`): the name as written and
whole is left alone, and `surface`, `Surface` and `SURFACE_LAST` are renamed. An entry that matches no name does
nothing. The same name given a keep and a rename (`SURFACE=SURFACE` with `SURFACE=ADAPTER`), or two renames of one
term, is `a term is mapped twice` (exit 2). The proof and the row generator read the maps through the same
`parse_maps`, so they treat the entries alike. An equal-sided entry of words, or of a name with no capital
(`"logging pipeline=logging pipeline"`), is an ordinary rule: the longest run wins and the words stay.

An exact name renamed only where it is named (a limited entry): `--map OLD=NEW@PATH`, `--map OLD=NEW@PATH::UNIT`,
with more `@PATH[::UNIT]` to name more places. OLD and NEW are each one name, case-exact and whole (`MEASURE`,
`take_reading`); PATH is a file path as the tools print it (`tests/logical/test_logical_time.py`) or a glob
(`tests/logical/*.py`, where `*` also crosses `/`); UNIT is a unit as the proof lists them, `function` or
`Class` or `Class.method` (a unit covers what is inside it: a class covers its methods; what a function nests is the
function's; a yaml file has no unit, so only a PATH limits it). A limit names a module-level function, a class or a
method; an inner (nested) function is reached through its enclosing unit. `OLD=OLD@PATH` keeps the name there. A limit that
matches nothing is not an error.

The most specific entry wins. For a name where it stands, the entries that cover it are ranked: the unlimited ones
(a words entry such as `measure=...`, the exact keep `NAME=NAME`, or no entry) are the default and lowest; then a
glob; then a path (a PATH without `*`, `?` or `[`); and a unit beats a file, whatever the file's kind: `PATH::Class`
beats `PATH`, `PATH::Class.method` beats `PATH::Class` (the deeper the unit the more specific), and between two
units of one depth a path beats a glob. So an unlimited `plant=world` with `plant=emulated@tests/a.py` (a file
exception) and `plant=world@tests/a.py::Run` (a unit exception in it) and `NAME=X@FILE::Class` with
`NAME=Y@FILE::Class.method` all work. Two limited entries of the same rank for one name (two globs that both match the
file; two globs of one class) are `overlapping entries` (exit 2, nothing written); the same name with the same path
and unit twice is `a term is mapped twice` (exit 2, at parse time). The row generator reads an id's file and each
name's unit (`t/a.py::Run::measure` is the unit `Run.measure` of `t/a.py`) the same way, and the proof reads the
unit it is comparing, all through `parse_maps` and `Namer.at`.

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
rename list for each id that differs. It needs every `--map` of the unit (exit 2 without one). Each old id is paired
with the new id its path and names map to (the maps applied part by part), inside the group of new ids that share
that path and those names: the parameters pair by text, then by the maps applied to the text, then by position among
those left, so a rename that reorders the collection (sorted parameters) gives the right rows. It fails (exit 1,
every fault named) when the lists differ in length, when an old id's mapped path and names are not collected
(`misaligned`), when a new id is left unpaired, and when a file is not mapped to one file and one file only (and
back). `--pairs FILE` (lines `old<TAB>new`) gives the pairs of tests renamed by hand, which the maps do not reach.
`--collect` writes the ids that `pytest --collect-only -q tests` collects in a tree, less the ids of this
package's own checkers (`--exclude`, repeatable, replaces the default prefixes).

Exit status: 0 done, 1 a collision or a refusal, 2 a usage, a read or a write error. The run plans every file before
it writes any, and the files and the moves are done all or none (a file that cannot be written, a `git mv` that
fails or an interrupt leaves the tree as it was: the moves made are made back and the files put back; if that fails
too the run says the tree is half applied); the interpreter floor (Python 3.12 or later) is said first, as in the proof and the rule-table applier.
"""

from __future__ import annotations

import argparse
import ast
import fnmatch
import io
import itertools
import keyword
import re
import subprocess
import sys
import tokenize
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scaffold_safety

scaffold_safety.require()  # the interpreter floor, before an import that an older Python cannot parse
import check_vocabulary as cv
import yaml

TERMS = Path(__file__).resolve().with_name("vocabulary-terms.txt")
OWN = (
    "tests/scripts/test_apply_rule_table.py::",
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
    spelled: str = ""  # the old side as written, for the check against an exact keep
    joins: tuple[str, ...] = ()  # the text the new side has before each of its words, as written


NAME = re.compile(r"[A-Za-z_]\w*")
GLOB = re.compile(r"[*?\[]")
DEFS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)


@dataclass(frozen=True)
class Scoped:
    """An exact name renamed only where it is named: `old=new@PATH[::SCOPE][@PATH[::SCOPE]...]`."""

    old: str
    new: str
    scopes: tuple[tuple[str, str | None], ...]  # (a path or glob, a unit's qualified name or None)

    def rank(self, path: str, qual: str) -> tuple[int, int] | None:
        """How specific the entry is for a name read in this file and unit, or None where it does not cover it:
        (the unit's depth: 0 for none, 1 for `Class` or `function`, 2 for `Class.method`...; the file's: 1 for a glob,
        2 for a path). A unit inside a file beats the file; a path beats a glob; the unlimited default is below all."""
        found = [
            (0 if unit is None else 1 + unit.count("."), 1 if GLOB.search(glob) else 2)
            for glob, unit in self.scopes
            if fnmatch.fnmatchcase(path, glob)
            and (unit is None or qual == unit or qual.startswith(unit + "."))
        ]
        return max(found, default=None)


EXACT = re.compile(
    r"(?=\w*[A-Z])[A-Za-z_]\w*"
)  # one name with a capital: `SURFACE`, `SURFACE_CONFTEST`


def parse_maps(specs: list[str]) -> tuple[list[Rule | Scoped], frozenset]:
    """The rules of `old=new` texts, both sides read as words, and what is kept.

    The kept are the forms marked `old=keep` (as word tuples) and the exact names: an entry whose two sides are
    the same one name with a capital (`SURFACE=SURFACE`) keeps that name, as written and whole, beside a rename of
    its words (`surface=adapter`); the set holds each exact name as a string.
    """
    rules, keeps = [], set()
    for spec in specs:
        old, eq, new = spec.partition("=")
        if eq and "@" in new:
            rules.append(_scoped(spec, old, new))
            continue
        rule = Rule(tuple(cv.name_words(old)), tuple(cv.name_words(new)), old, _joins(new))
        if not (eq and rule.old and rule.new):
            die(f"a map is old=new, not {spec!r}")
        if new == "keep":
            keeps.add(rule.old)
        elif old == new and EXACT.fullmatch(old):
            keeps.add(old)
        else:
            rules.append(rule)
    words_rules = [r for r in rules if isinstance(r, Rule)]
    spelled = {r.spelled for r in words_rules}
    if len({r.old for r in words_rules}) != len(words_rules) or spelled & {
        k for k in keeps if isinstance(k, str)
    }:
        die("a term is mapped twice: run one sense at a time")
    scoped = [r for r in rules if isinstance(r, Scoped)]
    for i, one in enumerate(scoped):
        for two in scoped[i + 1 :]:
            if one.old == two.old and set(one.scopes) & set(two.scopes):
                die("a term is mapped twice: run one sense at a time")
    return rules, frozenset(keeps)


def _joins(new: str) -> tuple[str, ...]:
    """What the new side as written has before each of its words after the first: `_`, or nothing where a digit is
    glued to a letter (`fa1`), so that a name composed from the entry keeps the entry's own spelling."""
    spans = list(cv._WORD.finditer(new))
    return tuple(new[a.end() : b.start()] for a, b in itertools.pairwise(spans))


def _scoped(spec: str, old: str, rest: str) -> Scoped:
    new, *where = rest.split("@")
    scopes = []
    for item in where:
        glob, sep, unit = item.partition("::")
        if not glob or (sep and not unit):
            die(f"a scope is PATH or PATH::UNIT, not {item!r} in {spec!r}")
        scopes.append((glob, unit or None))
    if not (NAME.fullmatch(old) and NAME.fullmatch(new)):
        die(f"a limited entry renames one exact name to one name: {spec!r}")
    return Scoped(old, new, tuple(scopes))


def _suffix(word: str, base: str) -> str:
    for suffix in ("", "s", "es", "ed", "ing"):
        if word == base + suffix:
            return suffix
    for suffix in ("ed", "ing"):  # the final consonant doubled: `permitted`, `stepping`
        if cv._doubles(base) and word == base + base[-1] + suffix:
            return suffix
    if cv._ends_in_consonant_y(base):  # the final `y` made `ies` or `ied`: `policies`, `queried`
        for suffix in ("ies", "ied"):
            if word == base[:-1] + suffix:
                return suffix
    return word[len(base) - 1 :]  # the base's final `e` dropped before `ed` or `ing`


def _inflect(word: str, suffix: str) -> str:
    if suffix in (
        "ies",
        "ied",
    ):  # `keep`: the plain suffix on the new name, the `y` made `i` if it ends in one
        if cv._ends_in_consonant_y(word):
            return word[:-1] + suffix
        return word + ("s" if suffix == "ies" else "ed")
    if suffix in ("ed", "ing") and word.endswith("e"):
        return word[:-1] + suffix
    return word + "s" if suffix == "es" and word.endswith("e") else word + suffix


def _case(word: str) -> str:
    return (
        "upper" if len(word) > 1 and word.isupper() else "title" if word[:1].isupper() else "lower"
    )


class Namer:
    """The new text of a name (or any text) under the rules: the matched runs replaced, the form kept."""

    def __init__(self, rules: list[Rule | Scoped], allowed: list[str] = (), keeps=frozenset()):
        self.rules = [r for r in rules if isinstance(r, Rule)]
        self.scoped = [r for r in rules if isinstance(r, Scoped)]
        self.allowed, self.keeps, self._seen = list(allowed), keeps, {}
        self._scoped_names = {r.old for r in self.scoped}
        self.ctx: tuple[str, str] | None = None  # the file and the unit the next names are read in
        self.exact = frozenset(
            k for k in keeps if isinstance(k, str)
        )  # names kept whole, as written
        self.refusals: dict[str, list[str]] = {}  # name -> the inflected forms no entry covers

    def __call__(self, text: str) -> str:
        """The new name; an inflected form without an entry is noted in `refusals`."""
        out, refused = self.get(text)
        if refused:
            self.refusals[text] = refused
        return out

    def at(self, path: str | None, qual: str = "") -> None:
        """Say where the next names are: the file and the unit (`Class.method`), or nowhere (file names, ids' parts
        of path, strings): a limited entry applies only to a name read where it names."""
        self.ctx = None if path is None else (path, qual)

    def get(self, text: str) -> tuple[str, list[str]]:
        """The new text and the inflected forms in it that no entry covers (a string asks this, not the call)."""
        ctx = self.ctx if text in self._scoped_names else None
        if (text, ctx) not in self._seen:
            self._seen[text, ctx] = self._limited(text, ctx) if ctx else self._rename(text)
        return self._seen[text, ctx]

    def _limited(self, text: str, ctx: tuple[str, str]) -> tuple[str, list[str]]:
        """The most specific entry for the name where it stands wins: a unit beats a file, a path beats a glob, a
        glob beats the unlimited default (a words entry, an exact keep, or no entry); two limited entries of the
        same specificity are `overlapping entries`."""
        ranked = [(r.rank(*ctx), r) for r in self.scoped if r.old == text]
        ranked = [(k, r) for k, r in ranked if k is not None]
        if not ranked:
            return self._rename(text)
        best = max(k for k, _ in ranked)
        tied = [r for k, r in ranked if k == best]
        if len(tied) > 1:
            die(
                f"overlapping entries for {text!r} in {ctx[0]}"
                f"{'::' + ctx[1] if ctx[1] else ''}: {len(tied)} entries of one specificity"
            )
        return tied[0].new, []

    def _rename(self, text: str) -> tuple[str, list[str]]:
        if (text.startswith("__") and text.endswith("__")) or text in self.exact:
            return text, []
        spans = list(cv._WORD.finditer(text))
        words = [m.group().lower() for m in spans]
        free = set(range(len(words)))
        for phrase in self.allowed:
            for run in cv._runs(words, phrase.split()):
                free -= set(run)
        hits = sorted(
            (
                (run.start, run.stop, rule, words[run.stop - 1] != rule.old[-1])
                for rule in self.rules
                for run in cv._runs(words, list(rule.old), True)
                if set(run) <= free
            ),
            # the longest run, then a form's own entry before a base map's inflection, then the
            # leftmost, then the entry listed first
            key=lambda h: (h[0] - h[1], h[3], h[0]),
        )
        taken: set[int] = set()
        chosen = []
        for start, stop, rule, _ in hits:
            if not taken & set(range(start, stop)):
                taken |= set(range(start, stop))
                chosen.append((start, stop, rule))
        out, at, refused = [], 0, []
        for start, stop, rule in sorted(chosen, key=lambda h: h[0]):
            first, last = spans[start].start(), spans[stop - 1].end()
            suffix = _suffix(words[stop - 1], rule.old[-1])
            if suffix and tuple(words[start:stop]) not in self.keeps:
                refused.append(" ".join(words[start:stop]))
            out += [text[at:first], self._form(text[first:last], spans[start:stop], rule, suffix)]
            at = last
        return "".join(out) + text[at:], refused

    @staticmethod
    def _form(old_text: str, old: list[re.Match], rule: Rule, suffix: str) -> str:
        new = list(rule.new)
        new[-1] = _inflect(new[-1], suffix)
        cases = [_case(m.group()) for m in old]
        cased = []
        for i, word in enumerate(new):
            case = cases[min(i, len(cases) - 1)]
            cased.append(
                word.upper() if case == "upper" else word.capitalize() if case == "title" else word
            )
        letters = [c for m, c in zip(old, cases) if not m.group().isdigit()]  # a digit has no case
        glued = bool(letters) and all(c == "title" for c in letters) and "_" not in old_text
        if glued:
            return "".join(cased)
        out = [cased[0]]
        # a digit word keeps the join the entry wrote: `fa1` glued, `iso_8601` with its underscore
        for i, word in enumerate(cased[1:], 1):
            digit = new[i][:1].isdigit() and len(rule.joins) >= i
            out += [rule.joins[i - 1] if digit else "_", word]
        return "".join(out)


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
    names: dict[str, list[tuple[int, str]]] = field(default_factory=dict)  # name -> (line, kind)
    refusals: list[tuple[int, str, str]] = field(default_factory=list)  # line, name, form
    skipped: list[tuple[int, str]] = field(default_factory=list)  # outside attributes
    strings: int = 0
    docstrings: int = 0


def unit_of_each_line(tree: ast.Module, lines: int) -> list[str]:
    """The unit each line is in, as the proof lists units: a class's own statements, a method, a function (what is
    nested in a function is part of it), else `<module>`; indexed by line number."""
    spans: list[tuple[int, int, str]] = []

    def walk(body: list[ast.stmt], prefix: str) -> None:
        for st in (s for s in body if isinstance(s, DEFS)):
            first = min([st.lineno, *(d.lineno for d in st.decorator_list)])
            spans.append((first, st.end_lineno, prefix + st.name))
            if isinstance(st, ast.ClassDef):
                walk(st.body, f"{prefix}{st.name}.")

    walk(tree.body, "")
    found = ["<module>"] * (lines + 2)
    for first, last, qual in sorted(spans, key=lambda t: (t[0], -t[1])):
        found[first : last + 1] = [qual] * (last - first + 1)
    return found


def rewrite_python(text: str, namer: Namer, inside: set[str], path: str | None = None) -> Result:
    tree = ast.parse(text)
    skips = analyse(text, tree, inside)
    res = Result(text)
    units = unit_of_each_line(tree, text.count("\n") + 1)
    edits, prev = [], ""
    for tok in tokenize.generate_tokens(io.StringIO(text).readline):
        before, prev = prev, prev if tok.type in (tokenize.NL, tokenize.COMMENT) else tok.string
        if tok.type != tokenize.NAME or keyword.iskeyword(tok.string):
            continue
        res.names.setdefault(tok.string, []).append(
            (tok.start[0], "attribute" if before == "." else "name")
        )
        namer.at(path, units[tok.start[0]])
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
            res.refusals += [(tok.start[0], tok.string, f) for f in namer.get(tok.string)[1]]
    namer.at(None)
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
        if (
            isinstance(n, ast.Constant)
            and isinstance(n.value, str)
            and namer.get(n.value)[0] != n.value
        ):
            res.docstrings += id(n) in docs
            res.strings += id(n) not in docs
    return res


def rewrite_yaml(text: str, namer: Namer, path: str | None = None) -> Result:
    res, edits, seen = Result(text), [], set()
    namer.at(path)

    def walk(node: yaml.Node) -> None:
        if id(node) in seen:
            return
        seen.add(id(node))
        if isinstance(node, yaml.MappingNode):
            for key, value in node.value:
                if isinstance(key, yaml.ScalarNode):
                    res.names.setdefault(key.value, []).append((key.start_mark.line + 1, "key"))
                    new = namer(key.value)
                    start, end = key.start_mark.index, key.end_mark.index
                    quote = text[start] if text[start + 1 : end - 1] == key.value else ""
                    if new != key.value and text[start:end] == quote + key.value + quote:
                        edits.append((start, end, quote + new + quote))
                        res.renames[(key.value, new)] += 1
                        line = key.start_mark.line + 1
                        res.refusals += [(line, key.value, f) for f in namer.get(key.value)[1]]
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
    namer.at(None)
    for start, end, new in sorted(edits, reverse=True):
        res.text = res.text[:start] + new + res.text[end:]
    return res


# ---- the plan ----


@dataclass
class Plan:
    results: dict[Path, Result] = field(default_factory=dict)
    moves: list[tuple[Path, Path]] = field(default_factory=list)
    collisions: list[str] = field(default_factory=list)
    refusals: list[str] = field(default_factory=list)  # `path:line name`, one per inflected form
    forms: set[str] = field(default_factory=set)  # the forms that need an entry
    scanned: int = 0


def _walk(root: Path) -> list[Path]:
    """The files and folders under a root (a file given as a root is itself), less compiled and hidden ones."""
    if root.is_file():
        return [root]
    return sorted(
        p
        for p in root.rglob("*")
        if "__pycache__" not in p.relative_to(root).parts and p.suffix not in {".pyc", ".pyo"}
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
                res = rewrite_python(text, namer, names, path.as_posix())
            elif path.suffix in {".yaml", ".yml"}:
                res = rewrite_yaml(text, namer, path.as_posix())
            else:
                continue
        except (SyntaxError, UnicodeDecodeError, yaml.YAMLError) as exc:
            die(f"cannot read {path}: {exc}")
        plan.results[path] = res
        for line, name, form in res.refusals:
            plan.refusals.append(f"{path}:{line} {name}")
            plan.forms.add(form)
        news: dict[str, set[str]] = {}
        for old, new in res.renames:
            news.setdefault(new, set()).add(old)
        for new, olds in sorted(news.items()):
            if (new in res.names or len(olds) > 1) and f"{path}:{new}" not in allow:
                where = ", ".join(f"{n} ({k})" for n, k in res.names.get(new, []))
                plan.collisions.append(
                    f"collision: {path}: {new} (from {', '.join(sorted(olds))})"
                    + (f" exists at {where}" if where else "")
                )
    targets: Counter = Counter()
    below = {p for root in roots if root.is_dir() for p in _walk(root)}
    for path in sorted(
        below, key=lambda p: -len(p.parts)
    ):  # a folder's contents move before it does
        stem = path.stem if path.is_file() else path.name
        new = namer(stem)
        if new != stem:
            for form in namer.get(stem)[1]:
                plan.refusals.append(f"{path} {stem}")
                plan.forms.add(form)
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


def _move(old: Path, new: Path) -> None:
    """Move a file or folder: `git mv` when git tracks it, else a rename."""
    if _tracked(old):
        subprocess.run(["git", "mv", str(old), str(new)], check=True, capture_output=True)
    else:
        old.rename(new)


def apply(plan: Plan) -> None:
    """Write the changed files and make the moves, all or none.

    The files go through `scaffold_safety.write_all`. If a move then fails (a `git mv` that cannot take the index,
    an interrupt), the moves already made are made back, in reverse, and the files are put back as they were read
    through `write_all` again, and the failure is raised again with the tree as it was. If the undoing itself
    fails the tree is half applied: that is said, naming what could not be undone, and no file is called unchanged.
    """
    files = {path: res.text.encode() for path, res in plan.results.items() if res.renames}
    before = {path: path.read_bytes() for path in files}
    scaffold_safety.write_all(files)
    made: list[tuple[Path, Path]] = []
    try:
        for old, new in plan.moves:
            _move(old, new)
            made.append((old, new))
    except BaseException:
        stuck = []
        for old, new in reversed(made):
            try:
                _move(new, old)
            except (OSError, subprocess.CalledProcessError) as exc:
                stuck.append(f"{new} -> {old}: {exc}")
        try:
            scaffold_safety.write_all(before)
        except OSError as exc:
            stuck.append(f"the files: {exc}")
        if stuck:
            raise Unfinished("; ".join(stuck)) from None
        raise


class Unfinished(Exception):
    """A move failed and the undoing failed too: the tree is half applied."""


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
            f"inflected forms without an entry: {len(plan.refusals)}",
            *skipped,
            *(f"  {c}" for c in plan.collisions),
            *(f"  {r}" for r in plan.refusals),
            *([f"forms needing an entry: {', '.join(sorted(plan.forms))}"] if plan.forms else []),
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


def _split_id(test_id: str) -> tuple[str, str]:
    """An id as (path and names, the parameters in their brackets or the empty string)."""
    head, bracket, params = test_id.partition("[")
    return head, bracket + params


def map_id(namer: Namer, test_id: str) -> str:
    """An id's path and names with the maps applied part by part (the parameters are left to the pairing)."""
    head, params = _split_id(test_id)
    path, sep, names = head.partition("::")
    namer.at(None)
    mapped = "/".join(namer(part) for part in path.split("/"))
    parts = names.split("::")
    out = []
    for i, part in enumerate(parts):
        namer.at(path, ".".join(parts[: i + 1]))  # the unit the name is of: `Class.test`
        out.append(namer(part))
    namer.at(None)
    return mapped + sep + "::".join(out) + params


def id_rows(
    old: list[str],
    new: list[str],
    unit: str,
    namer: Namer | None = None,
    pairs: dict[str, str] | None = None,
) -> list[str]:
    """The rows for the ids that differ, each old id paired with the new id its path and names map to.

    With the maps, an old id is paired within the group of new ids that share its mapped path and names (never by
    position over the whole list, which a rename that reorders the collection shifts): the parameters pair by text,
    then by the maps applied to the text, then by position among those left. `pairs` gives an old id and its new id
    for a test whose name the maps do not reach. Every fault is named and no row is given.
    """
    if len(old) != len(new):
        die(f"{len(old)} old ids, {len(new)} new ids: the lists must be the same length", 1)
    pairs = dict(pairs or {})
    problems: list[str] = []
    taken = set(pairs.values())
    groups: dict[str, list[str]] = {}
    for n in new:
        if n not in taken:
            groups.setdefault(_split_id(n)[0], []).append(n)
    matched: dict[str, str] = dict(pairs)
    by_group: dict[str, list[str]] = {}
    for o in old:
        if o in pairs:
            continue
        mapped = map_id(namer, o) if namer else o
        by_group.setdefault(_split_id(mapped)[0], []).append(o)
    for key, olds in by_group.items():
        news = list(groups.pop(key, []))
        if not news:
            problems += [
                f"misaligned: {o} with the maps is not collected (expected {key})" for o in olds
            ]
            continue
        left = []
        for o in olds:
            params = _split_id(o)[1]
            want = [params, namer(params) if namer else params]
            hit = next((n for w in want for n in news if _split_id(n)[1] == w), None)
            if hit is None:
                left.append(o)
            else:
                news.remove(hit)
                matched[o] = hit
        if len(left) != len(news):
            problems += [f"misaligned: {o} has no new id under {key}" for o in left]
            problems += [f"unpaired new id: {n}" for n in news]
            continue
        matched.update(zip(left, news, strict=True))
    left_old = [o for o in old if o not in matched]
    left_new = [n for n in new if n not in matched.values()]
    forward, back = {}, {}
    for o, n in [*matched.items(), *zip(left_old, left_new, strict=False)]:
        of, nf = o.split("::", 1)[0], n.split("::", 1)[0]
        if forward.setdefault(of, nf) != nf or back.setdefault(nf, of) != of:
            problems.append(f"the file mapping is not one to one: {of} -> {nf}")
    if problems:
        die("\n".join(dict.fromkeys(problems)), 1)
    return [f"| {unit} | re-id'd | `{o}` | `{matched[o]}` |" for o in old if matched[o] != o]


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
    ap.add_argument("--pairs", type=Path, metavar="FILE")
    ap.add_argument("--collect", nargs=2, type=Path, metavar=("DIR", "OUT"))
    ap.add_argument("--exclude", action="append", metavar="PREFIX")
    args = ap.parse_args(argv)
    if args.collect:
        collect(*args.collect, tuple(args.exclude or OWN))
        return 0
    rules, keeps = parse_maps(args.map)
    allowed = cv.read_identifier_terms(args.terms)[1] if args.terms.is_file() else []
    namer = Namer(rules, allowed, keeps)
    if args.rows:
        if not rules:
            die("--rows needs every --map of the unit: ids paired by position alone can be wrong")
        old, new = read_ids(args.rows[0]), read_ids(args.rows[1])
        pairs = dict(x.split("\t", 1) for x in read_ids(args.pairs)) if args.pairs else {}
        for row in id_rows(old, new, args.rows[2], namer, pairs):
            print(row)
        return 0
    if not rules or not all(r.exists() for r in args.roots):
        ap.error("--map is required, and every root must exist")
    plan = build_plan(args.roots, args.inside, namer, set(args.allow_collision))
    shown, report = summary(plan)
    print(shown)
    if args.report:
        args.report.write_text(report)
    if plan.collisions or plan.refusals:
        print("refused: nothing was written", file=sys.stderr)
        return 1
    if not args.dry_run:
        try:
            apply(plan)
        except Unfinished as exc:
            die(
                f"cannot write or move, and cannot undo: {exc}; the tree is half applied: git status shows it"
            )
        except (OSError, subprocess.CalledProcessError) as exc:
            if isinstance(exc, subprocess.CalledProcessError):
                detail = f"{' '.join(exc.cmd)}: {exc.stderr.decode().strip()}"
            else:
                detail = str(exc)
            die(f"cannot write or move: {detail}; no file was changed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
