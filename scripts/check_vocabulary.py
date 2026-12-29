"""The vocabulary check: a word list scanned for in the base by whole words, and the import rule.

    uv run python scripts/check_vocabulary.py             both checks
    uv run python scripts/check_vocabulary.py --words     the vocabulary only
    uv run python scripts/check_vocabulary.py --imports   the import rule only
    uv run python scripts/check_vocabulary.py --identifiers --terms FILE --allow FILE
                                                          the identifier check only (see below)
    options: --base DIR (default src/byoo), --terms FILE (the words to scan for, default none)

The vocabulary. The first mission's word lists (SCAT's, ANT's, the agentic process's and the glossary's, read
from the entry packages) are dropped, and with them the reading of `packages/*`; the check that fails on
retired code identifiers is `--identifiers`, below. What stays is the machinery. The words come from an optional `--terms`
file: one term per line, `#` starts a comment, a term may be several words, a `[ordinary]` line starts the
ordinary English words and a `[distinctive]` line returns to the others. The base is scanned as whole words;
a name is split at underscores and capitals, so `coder_role` holds the word `coder`; a hyphen or an underscore
in a term matches either. Every hit is named with its file and line and the script exits 1.

Ordinary English words. Some terms are also ordinary words (`plan`, `done`, `report`, `index`...). The base
may write them in prose, so for those the scan reads code only: string values (not docstrings) and the names
the base declares (functions, classes, module-level and class-level names, split at underscores and
capitals like the others), and not comments, docstrings or local variables and attributes.

The repository's licence text. A file byte-identical to the root `LICENSE` (the Apache-2.0 text a package
carries as its licence file) is not scanned: it is legal text, not the scanned package's vocabulary. An edited
copy, or any other file of any name (a `NOTICE`), is scanned like the rest.

The identifier check. The terms file names the code names retired in every sense (`scripts/vocabulary-terms.txt`);
this check reads names, not prose. It reads each `.py` file under the roots (`--roots`, default `spec/` and
`tests/`; the documentation's paths are added to `SCANNED` when the documentation is written) by its syntax tree
and each `.yaml` file by a safe loader walk, and yields (file, line, kind, name) for: module, file and folder
names; classes, functions and test names; parameters of every kind (lambdas too); keyword arguments at calls;
attributes; names (variables, constants, except-handler names); class fields (annotated names); imported
modules, names and aliases; global and nonlocal names; match captures and rests; type parameters; the ids of
`parametrize(ids=[...])` and `pytest.param(id=...)` given as string constants; and yaml keys. String values,
docstrings, f-strings and comments are data and are not read (the sorted search and the review read prose).
A name is split into lower-case words at underscores, capitals, digits and any other character, and a term hits
a name when its words are a run of the name's words (`land_step` holds `land` and `step`; `class decl` is
`ClassDecl`), the term's last word standing for itself and for `s`, `es`, `ed` and `ing` forms of it, and for `ed`
and `ing` with a final `e` dropped (`step` holds `steps`; `land` holds `landed`; `observe` holds `observing`), and for
`ed` and `ing` with a doubled final consonant (`step` holds `stepping`; `permit` holds `permitted`; `_doubles` says
which words may double: `open` and `visit` keep their undoubled forms too, `heat`, `park` and `show` never double),
and, for a term that ends in a consonant and `y`, for `ies` and `ied` (`policy` holds `policies`, `query` holds
`queried`; a vowel before the `y` (`play`) takes the plain `s` only);
`landscape`, `steppe`, `Stepford` and `landlord` are other words. A term of several words is a run of words, so
`classdecl` (one word) is not `class decl`. The terms file's `[allowed]` group lists names, as words in sequence, that hold a term and are
allowed whole (`verbose store`); a name that holds one and the bare term elsewhere is still a hit. A term
written `kind: words` (`attribute: logging`, one of the kinds above) is a hit in names of that kind only: the
ledger slot's attribute is retired, while the standard library's `logging` (an import, a name) is not.
The allow table (`--allow`, `scripts/vocabulary-allow.txt`) has one row per file and term, `path|term|count|reason`.
A hit no row covers fails with file, line, term and kind; so does a file whose count passes its row's, and a row
that the tree no longer meets in full (stale). `--seed-allow` prints a table, every row transitional, for the
tree as it is. Exit 1 on a problem, 2 on a file that cannot be read or a table that is not well formed.

The import rule. `src/byoo/` imports nothing from a pairing or an entry package (`PAIRING_PACKAGES`), and
`byoo.process` imports nothing from `byoo.domain` (the process side is checked on its own, PH-1).

No files to scan. A base that is absent, or holds no file (no `.py` file, for the import rule), has nothing
to check: each check passes and says so.

Exit status: 0 clean, 1 a hit, 2 a usage or setup error.
"""

from __future__ import annotations

import argparse
import ast
import io
import re
import sys
import tokenize
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_BASE = ROOT / "src" / "byoo"
LICENCE_TEXT = (ROOT / "LICENSE").read_bytes()
"""The root licence: a byte-identical copy of it is not scanned (see the module note)."""

PAIRING_PACKAGES = frozenset(
    {"scat_tools", "ant_entry", "agentic_entry", "glossary_entry", "byoo_registry"}
)
"""The packages the base does not import: SCAT, which it is derived from, and the entries and the registry."""


class Hit:
    def __init__(self, path: Path, line: int, term: str, source: str, kind: str, text: str):
        self.path, self.line, self.term, self.source, self.kind = path, line, term, source, kind
        self.text = text.strip()[:100]

    def __str__(self) -> str:
        return f"{self.path}:{self.line}: {self.term!r} ({self.source}) in {self.kind}: {self.text}"


# ---- the terms ----


def build_terms(extra: Path | None = None) -> tuple[dict[str, str], frozenset[str]]:
    """Every term the scan uses (the words of the optional term file) and the ones that are ordinary words."""
    if extra is None:
        return {}, frozenset()
    words, ordinary = _term_file(extra)
    return {w: "term file" for w in words}, ordinary


def _term_groups(path: Path) -> dict[str, list[str]]:
    """The words of a term file by group: `distinctive`, `ordinary` and `allowed`.

    One term per line, `#` starts a comment; a `[ordinary]` line starts the ordinary English words (scanned in
    code only), `[distinctive]` returns to the others (scanned everywhere), and `[allowed]` starts names that
    hold a term and are allowed whole (read by the identifier check only). A term may be several words."""
    groups: dict[str, list[str]] = {"distinctive": [], "ordinary": [], "allowed": []}
    group = "distinctive"
    for raw in path.read_text().splitlines():
        word = " ".join(raw.split("#", 1)[0].split())
        if not word:
            continue
        if word.startswith("[") and word.endswith("]"):
            group = word[1:-1].strip().lower()
            if group not in groups:
                raise SystemExit(
                    f"{path}: unknown group {word!r} (use [distinctive], [ordinary] or [allowed])"
                )
            continue
        groups[group].append(word.lower())
    return groups


def _term_file(path: Path) -> tuple[list[str], frozenset[str]]:
    """The words of an extra term file: (every word, the ordinary ones); the `[allowed]` names are not words."""
    groups = _term_groups(path)
    return groups["distinctive"] + groups["ordinary"], frozenset(groups["ordinary"])


# ---- the scan ----


def _snake(text: str) -> str:
    return re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", text).lower()


def _word(term: str) -> re.Pattern[str]:
    """A whole-word pattern for a term, over text already lower-cased and split at capitals (`_snake`).

    A hyphen or an underscore in the term matches either; a space matches either or a space. The term is built
    one character at a time, so that no separator is rewritten after another has been."""
    body = "".join("[-_]" if c in "-_" else "[-_ ]" if c == " " else re.escape(c) for c in term)
    return re.compile(rf"(?<![a-z0-9]){body}(?![a-z0-9])")


def _ordinary_word(term: str) -> re.Pattern[str]:
    return re.compile(rf"(?<![\w-]){re.escape(term)}(?![\w-])")


def _declared(tree: ast.Module) -> dict[int, list[str]]:
    """The names the module declares (functions, classes, module-level and class-level names), by line."""
    out: dict[int, list[str]] = {}

    def targets(node: ast.AST) -> list[str]:
        if isinstance(node, ast.Name):
            return [node.id]
        if isinstance(node, ast.Tuple | ast.List):
            return [n for e in node.elts for n in targets(e)]
        return []

    def visit(body: list[ast.stmt]) -> None:
        for node in body:
            if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
                out.setdefault(node.lineno, []).append(node.name)
            elif isinstance(node, ast.ClassDef):
                out.setdefault(node.lineno, []).append(node.name)
                visit(node.body)
            elif isinstance(node, ast.Assign):
                names = [n for t in node.targets for n in targets(t)]
                out.setdefault(node.lineno, []).extend(names)
            elif isinstance(node, ast.AnnAssign):
                out.setdefault(node.lineno, []).extend(targets(node.target))
            elif isinstance(node, ast.If | ast.Try | ast.With | ast.For | ast.While):
                for field in ("body", "orelse", "finalbody", "handlers"):
                    for sub in getattr(node, field, []):
                        visit(sub.body if isinstance(sub, ast.ExceptHandler) else [sub])

    visit(tree.body)
    return out


def _docstring_starts(tree: ast.Module) -> set[tuple[int, int]]:
    starts = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Module | ast.ClassDef | ast.FunctionDef | ast.AsyncFunctionDef):
            first = node.body[0] if node.body else None
            if (
                isinstance(first, ast.Expr)
                and isinstance(first.value, ast.Constant)
                and isinstance(first.value.value, str)
            ):
                starts.add((first.value.lineno, first.value.col_offset))
    return starts


def scan_file(
    path: Path, rel: Path, terms: dict[str, str], ordinary_words: frozenset[str] = frozenset()
) -> list[Hit]:
    text = path.read_text(errors="replace")
    lines = text.splitlines()
    distinct = {t: s for t, s in terms.items() if t not in ordinary_words}
    ordinary = {t: s for t, s in terms.items() if t in ordinary_words}
    hits: list[Hit] = []
    seen: set[tuple[int, str, str]] = set()

    def add(line: int, term: str, source: str, kind: str) -> None:
        if (line, term, kind) not in seen:
            seen.add((line, term, kind))
            hits.append(
                Hit(rel, line, term, source, kind, lines[line - 1] if line <= len(lines) else "")
            )

    patterns = {t: _word(t) for t in distinct}
    for n, line in enumerate(lines, 1):
        norm = _snake(line)
        for t, source in distinct.items():
            if patterns[t].search(norm):
                add(n, t, source, "text")
    if path.suffix != ".py":
        return hits
    try:
        tree = ast.parse(text)
        tokens = list(tokenize.generate_tokens(io.StringIO(text).readline))
    except (SyntaxError, tokenize.TokenError):
        return hits
    docs = _docstring_starts(tree)
    for tok in tokens:
        is_string = tok.type == tokenize.STRING and tok.start not in docs
        if is_string or tok.type == tokenize.FSTRING_MIDDLE:
            low = tok.string.lower()
            for t, source in ordinary.items():
                if _ordinary_word(t).search(low):
                    add(tok.start[0], t, source, "string value")
    for line, names in _declared(tree).items():
        for name in names:
            words = set(_snake(name).split("_"))
            for t, source in ordinary.items():
                if t in words or t == name.lower():
                    add(line, t, source, "declared name")
    return hits


def _files(base: Path) -> list[Path]:
    """The files the scan reads under base: every file but a compiled one; none if base is absent."""
    if not base.is_dir():
        return []
    return [
        path
        for path in sorted(base.rglob("*"))
        if path.is_file()
        and "__pycache__" not in path.parts
        and path.suffix not in {".pyc", ".pyo"}
    ]


def scan_vocabulary(
    base: Path, terms: dict[str, str], ordinary_words: frozenset[str] = frozenset()
) -> list[Hit]:
    hits: list[Hit] = []
    for path in _files(base):
        if path.read_bytes() == LICENCE_TEXT:
            continue
        hits += scan_file(path, path.relative_to(base.parent), terms, ordinary_words)
    return hits


def _py_files(base: Path) -> list[Path]:
    """The `.py` files under base; none if base is absent."""
    return sorted(base.rglob("*.py")) if base.is_dir() else []


def scan_imports(base: Path) -> list[str]:
    problems: list[str] = []
    for path in _py_files(base):
        rel = path.relative_to(base.parent)
        in_process = "process" in path.relative_to(base).parts[:1]
        for node in ast.walk(ast.parse(path.read_text())):
            names: list[str] = []
            if isinstance(node, ast.Import):
                names = [a.name for a in node.names]
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                if node.level == 2 and in_process:  # `from ..domain import x` inside byoo.process
                    mod = f"byoo.{mod}"
                elif node.level:
                    mod = ""
                names = [mod] + ([f"{mod}.{a.name}" for a in node.names] if mod == "byoo" else [])
            for name in names:
                top = name.split(".")[0]
                if top in PAIRING_PACKAGES:
                    problems.append(
                        f"{rel}:{node.lineno}: imports {name} (the base imports no pairing)"
                    )
                elif in_process and (name == "byoo.domain" or name.startswith("byoo.domain.")):
                    problems.append(
                        f"{rel}:{node.lineno}: byoo.process imports {name} (byoo.domain)"
                    )
    return problems


# ---- the identifiers ----

_WORD = re.compile(r"[A-Z]+(?![a-z])|[A-Z]?[a-z]+|[0-9]+")
SCANNED = ("spec", "tests")
"""The roots the identifier check reads by default; the documentation's paths are added when they exist."""


def name_words(name: str) -> list[str]:
    """A name as lower-case words, split at underscores, capitals, digits and any other character."""
    return [w.lower() for w in _WORD.findall(name)]


def _strings(node: ast.AST) -> list[str]:
    """The string constants of a list or tuple (a parametrised case's ids), else none."""
    if not isinstance(node, ast.List | ast.Tuple):
        return []
    return [e.value for e in node.elts if isinstance(e, ast.Constant) and isinstance(e.value, str)]


def python_identifiers(text: str) -> list[tuple[int, str, str]]:
    """Every name a module's syntax tree holds, as (line, kind, name): see the module note for the kinds.

    String values, docstrings, comments and f-strings are not read, except a parametrised case's ids."""
    tree = ast.parse(text)
    fields = {
        id(st.target)
        for cls in ast.walk(tree)
        if isinstance(cls, ast.ClassDef)
        for st in cls.body
        if isinstance(st, ast.AnnAssign) and isinstance(st.target, ast.Name)
    }
    got: list[tuple[int, str, str]] = []

    def add(node: ast.AST, kind: str, name: str | None) -> None:
        if name:
            got.append((node.lineno, kind, name))

    for node in ast.walk(tree):
        match node:
            case ast.FunctionDef() | ast.AsyncFunctionDef():
                add(node, "test name" if node.name.startswith("test_") else "function", node.name)
            case ast.ClassDef():
                add(node, "class", node.name)
            case ast.arg():
                add(node, "parameter", node.arg)
            case ast.keyword():
                add(node, "keyword argument", node.arg)
            case ast.Attribute():
                add(node, "attribute", node.attr)
            case ast.Name():
                add(node, "field" if id(node) in fields else "name", node.id)
            case ast.ExceptHandler():
                add(node, "name", node.name)
            case ast.Import():
                for al in node.names:
                    add(node, "imported name", al.name)
                    add(node, "import alias", al.asname)
            case ast.ImportFrom():
                add(node, "import module", node.module)
                for al in node.names:
                    add(node, "imported name", al.name)
                    add(node, "import alias", al.asname)
            case ast.Global() | ast.Nonlocal():
                for n in node.names:
                    add(node, "global name", n)
            case ast.MatchAs() | ast.MatchStar():
                add(node, "match capture", node.name)
            case ast.MatchMapping():
                add(node, "match capture", node.rest)
            case ast.MatchClass():
                for n in node.kwd_attrs:
                    add(node, "attribute", n)
            case ast.TypeVar() | ast.ParamSpec() | ast.TypeVarTuple():
                add(node, "type parameter", node.name)
            case ast.Call():
                callee = node.func
                called = (
                    callee.attr if isinstance(callee, ast.Attribute) else getattr(callee, "id", "")
                )
                for kw in node.keywords:
                    if called == "parametrize" and kw.arg == "ids":
                        labels = _strings(kw.value)
                    elif called == "param" and kw.arg == "id":
                        labels = _strings(ast.Tuple(elts=[kw.value]))
                    else:
                        continue
                    for label in labels:
                        add(kw.value, "test id", label)
    return sorted(got)


def yaml_keys(text: str) -> list[tuple[int, str, str]]:
    """Every mapping key of a yaml text (every document, any depth), as (line, "yaml key", key)."""
    got: list[tuple[int, str, str]] = []
    seen: set[int] = set()

    def walk(node: yaml.Node) -> None:
        if id(node) in seen:
            return
        seen.add(id(node))
        if isinstance(node, yaml.MappingNode):
            for key, value in node.value:
                if isinstance(key, yaml.ScalarNode):
                    got.append((key.start_mark.line + 1, "yaml key", str(key.value)))
                walk(key)
                walk(value)
        elif isinstance(node, yaml.SequenceNode):
            for item in node.value:
                walk(item)

    for doc in yaml.compose_all(text, Loader=yaml.SafeLoader):
        walk(doc)
    return sorted(got)


def file_identifiers(path: Path, rel: Path) -> list[tuple[int, str, str]]:
    """The names of a file as (line, kind, name): its own name (line 0) and those its content holds."""
    got = [(0, "module name" if path.suffix == ".py" else "file name", path.stem)]
    try:
        if path.suffix == ".py":
            got += python_identifiers(path.read_text())
        elif path.suffix in {".yaml", ".yml"}:
            got += yaml_keys(path.read_text())
    except (SyntaxError, yaml.YAMLError, UnicodeDecodeError) as exc:
        raise SystemExit(f"cannot read the names of {rel}: {exc}") from None
    return got


def read_identifier_terms(path: Path) -> tuple[list[str], list[str]]:
    """The terms of the file and its `[allowed]` names, each as lower-case words joined by a space.

    A term written `kind: words` (`attribute: logging`) applies to names of that kind only; it keeps its
    prefix, which is how a hit and an allow row name it."""
    groups = _term_groups(path)

    def normal(term: str) -> str:
        kind, colon, words = term.partition(":")
        return (
            f"{kind.strip()}: {' '.join(name_words(words))}"
            if colon
            else " ".join(name_words(term))
        )

    return (
        [normal(t) for t in groups["distinctive"] + groups["ordinary"]],
        [normal(t) for t in groups["allowed"]],
    )


def _doubles(base: str) -> bool:
    """Whether a word may double its final consonant before `ed` or `ing` (`permit`, `step`, `plan`, `log`).

    The last letter is a consonant but not `w`, `x` or `y`, the letter before it is a vowel, and the one before
    that is no vowel or is the start: `open` and `visit` qualify by spelling, and so does the doubled
    `openned`, which is no word (spelling alone cannot tell the stress); the undoubled spelling stays a form
    too. No doubling after two vowels (`heat`) or a consonant cluster (`park`, `last`), and none after `w`, `x`
    or `y` (`show`, `relax`, `play`).
    """
    return (
        len(base) >= 2
        and base[-1] not in "aeiouwxy"
        and base[-2] in "aeiou"
        and (len(base) == 2 or base[-3] not in "aeiou")
    )


def _ends_in_consonant_y(base: str) -> bool:
    """Whether a base ends in `y` after a consonant (`policy`, `query`: `ies` and `ied` forms); a vowel before
    the `y` (`play`, `key`) or a lone `y` takes the plain `s`."""
    return len(base) >= 2 and base[-1] == "y" and base[-2] not in "aeiou"


def _inflects(word: str, base: str) -> bool:
    """Whether `word` is `base`, or `base` with `s`, `es`, `ed` or `ing`, with a final `e` dropped before `ed` or
    `ing`, with a doubled final consonant before `ed` or `ing` (`permit` -> `permitted`, `step` -> `stepping`),
    or, for a base that ends in a consonant and `y`, with the `y` made `ies` or `ied` (`policy` -> `policies`;
    the plain `s` stays a form too)."""
    forms = {base, base + "s", base + "es", base + "ed", base + "ing"}
    if base.endswith("e"):
        forms |= {base[:-1] + "ed", base[:-1] + "ing"}
    if _ends_in_consonant_y(base):
        forms |= {base[:-1] + "ies", base[:-1] + "ied"}
    if _doubles(base):
        forms |= {base + base[-1] + "ed", base + base[-1] + "ing"}
    return word in forms


def _runs(words: list[str], phrase: list[str], inflect: bool = False) -> list[range]:
    """The places a phrase is a run of the words; with `inflect`, its last word may be an inflection."""
    n = len(phrase)
    return [
        range(i, i + n)
        for i in range(len(words) - n + 1)
        if words[i : i + n - 1] == phrase[:-1]
        and (_inflects(words[i + n - 1], phrase[-1]) if inflect else words[i + n - 1] == phrase[-1])
    ]


def terms_in(name: str, terms: list[str], allowed: list[str] = (), kind: str = "") -> list[str]:
    """The terms a name of the given kind holds as a run of its words, outside the allowed names it sits in."""
    words = name_words(name)
    free = set(range(len(words)))
    for phrase in allowed:
        for run in _runs(words, phrase.split()):
            free -= set(run)
    found = []
    for term in terms:
        only, colon, body = term.partition(": ")
        if colon and only != kind:
            continue
        if any(set(r) <= free for r in _runs(words, (body if colon else term).split(), True)):
            found.append(term)
    return found


def _roots_files(roots: list[Path]) -> tuple[list[Path], list[Path]]:
    """The files and folders under the roots, not the compiled ones, sorted."""
    files: list[Path] = []
    dirs: list[Path] = []
    for root in roots:
        for path in sorted(root.rglob("*")):
            rel = path.relative_to(root).parts
            if "__pycache__" in rel or path.suffix in {
                ".pyc",
                ".pyo",
            }:
                continue
            (files if path.is_file() else dirs if path.is_dir() else []).append(path)
    return files, dirs


def scan_identifiers(
    roots: list[Path], rel_to: Path, terms: list[str], allowed: list[str] = ()
) -> list[Hit]:
    """A hit for each name under the roots that holds a term (the path in a hit is relative to `rel_to`)."""
    files, dirs = _roots_files(roots)
    named = [(d, [(0, "directory name", d.name)]) for d in dirs]
    named += [(f, file_identifiers(f, f.relative_to(rel_to))) for f in files]
    hits: list[Hit] = []
    for path, names in named:
        for line, kind, name in names:
            for term in terms_in(name, terms, allowed, kind):
                hits.append(Hit(path.relative_to(rel_to), line, term, "identifier", kind, name))
    return hits


def read_allow(path: Path) -> dict[tuple[str, str], tuple[int, str]]:
    """The allow table: `path|term|count|reason` per row, `#` lines and blank lines aside."""
    table: dict[tuple[str, str], tuple[int, str]] = {}
    for n, raw in enumerate(path.read_text().splitlines(), 1):
        if not raw.strip() or raw.startswith("#"):
            continue
        cells = [c.strip() for c in raw.split("|", 3)]
        where = f"the allow table {path}:{n}"
        if len(cells) != 4 or not all(cells) or not cells[2].isdigit():
            raise SystemExit(f"{where}: want path|term|count|reason, got {raw!r}")
        key = (cells[0], cells[1])
        if key in table:
            raise SystemExit(f"{where}: {key[0]} and {key[1]!r} twice")
        table[key] = (int(cells[2]), cells[3])
    return table


def check_allow(hits: list[Hit], allow: dict[tuple[str, str], tuple[int, str]]) -> list[str]:
    """What the hits and the allow table disagree on: an uncovered hit, a count over its entry's, a stale entry."""
    by_key: dict[tuple[str, str], list[Hit]] = {}
    for h in hits:
        by_key.setdefault((h.path.as_posix(), h.term), []).append(h)
    problems: list[str] = []
    for key, found in sorted(by_key.items()):
        cap = allow.get(key, (0, ""))[0]
        if cap == 0:
            problems += [str(h) for h in found]
        elif len(found) > cap:
            problems.append(
                f"{key[0]}: {key[1]!r}: {len(found)} hit(s), the allow table caps it at {cap}"
            )
            problems += [str(h) for h in found]
    for key, (cap, _reason) in sorted(allow.items()):
        got = len(by_key.get(key, []))
        if got < cap:
            problems.append(
                f"{key[0]}: {key[1]!r}: stale allow entry, {got} hit(s) in the tree and the table says {cap}"
            )
    return problems


def seed_allow(hits: list[Hit]) -> list[str]:
    """Allow rows for every (file, term) the hits hold, each transitional: a table to start from."""
    counts: dict[tuple[str, str], int] = {}
    for h in hits:
        key = (h.path.as_posix(), h.term)
        counts[key] = counts.get(key, 0) + 1
    return [
        f"{p}|{t}|{n}|transitional: rename of {t.split(': ')[-1]}"
        for (p, t), n in sorted(counts.items())
    ]


def identifiers_main(args: argparse.Namespace) -> int:
    for option in (args.terms, args.allow):
        if option is not None and not option.is_file():
            print(f"cannot read {option}", file=sys.stderr)
            return 2
    if args.terms is None:
        print("--identifiers needs --terms", file=sys.stderr)
        return 2
    roots = args.roots or [ROOT / name for name in SCANNED]
    terms, allowed = read_identifier_terms(args.terms)
    try:
        hits = scan_identifiers(roots, args.relative_to, terms, allowed)
        allow = read_allow(args.allow) if args.allow else {}
    except SystemExit as exc:
        print(exc, file=sys.stderr)
        return 2
    if args.seed_allow:
        print("\n".join(seed_allow(hits)))
        return 0
    problems = check_allow(hits, allow)
    for problem in problems:
        print(problem)
    where = ", ".join(str(r) for r in roots)
    if problems:
        print(f"identifiers: {len(problems)} problem(s) in {where}", file=sys.stderr)
        return 1
    print(f"identifiers: no retired name in {where} ({len(terms)} terms, {len(hits)} allowed hits)")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--base", type=Path, default=DEFAULT_BASE)
    ap.add_argument("--terms", type=Path, default=None, help="the words to scan for, one per line")
    ap.add_argument("--words", action="store_true", help="the vocabulary check only")
    ap.add_argument("--imports", action="store_true", help="the import rule only")
    ap.add_argument("--identifiers", action="store_true", help="the identifier check only")
    ap.add_argument("--allow", type=Path, default=None, help="the identifier check's allow table")
    ap.add_argument("--roots", type=Path, nargs="+", default=None, help="default: spec/ and tests/")
    ap.add_argument("--relative-to", type=Path, default=ROOT, help="the paths of hits start here")
    ap.add_argument("--seed-allow", action="store_true", help="print an allow table for the hits")
    args = ap.parse_args(argv)
    both = not (args.words or args.imports or args.identifiers)
    failed = False
    if args.identifiers:
        return identifiers_main(args)
    if args.words or both:
        if args.terms is not None and not args.terms.is_file():
            print(f"cannot read the term file {args.terms}", file=sys.stderr)
            return 2
        terms, ordinary = build_terms(args.terms)
        if not _files(args.base):
            print(f"vocabulary: no files to scan in {args.base}")
        else:
            hits = scan_vocabulary(args.base, terms, ordinary)
            for h in hits:
                print(h)
            if hits:
                print(
                    f"vocabulary: {len(hits)} hit(s) of listed words in {args.base}",
                    file=sys.stderr,
                )
                failed = True
            else:
                print(f"vocabulary: no listed word in {args.base} ({len(terms)} terms)")
    if args.imports or both:
        if not _py_files(args.base):
            print(f"imports: no files to scan in {args.base}")
        else:
            problems = scan_imports(args.base)
            for p in problems:
                print(p)
            if problems:
                print(
                    f"imports: {len(problems)} forbidden import(s) in {args.base}", file=sys.stderr
                )
                failed = True
            else:
                print(f"imports: none forbidden in {args.base}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
