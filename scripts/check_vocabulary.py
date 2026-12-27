"""The vocabulary check: a word list scanned for in the base by whole words, and the import rule.

    uv run python scripts/check_vocabulary.py             both checks
    uv run python scripts/check_vocabulary.py --words     the vocabulary only
    uv run python scripts/check_vocabulary.py --imports   the import rule only
    options: --base DIR (default src/byoo), --terms FILE (the words to scan for, default none)

The vocabulary. The first mission's word lists (SCAT's, ANT's, the agentic process's and the glossary's, read
from the entry packages) are dropped, and with them the reading of `packages/*`; the check that fails on
retired code identifiers is WP20's. What stays is the machinery. The words come from an optional `--terms`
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


def _term_file(path: Path) -> tuple[list[str], frozenset[str]]:
    """The words of an extra term file: (every word, the ordinary ones).

    One term per line, `#` starts a comment; a `[ordinary]` line starts the ordinary English words (scanned in
    code only), a `[distinctive]` line returns to the others (scanned everywhere). A term may be several words."""
    got: list[str] = []
    ordinary: set[str] = set()
    group = "distinctive"
    for raw in path.read_text().splitlines():
        word = " ".join(raw.split("#", 1)[0].split())
        if not word:
            continue
        if word.startswith("[") and word.endswith("]"):
            group = word[1:-1].strip().lower()
            if group not in {"distinctive", "ordinary"}:
                raise SystemExit(
                    f"{path}: unknown group {word!r} (use [distinctive] or [ordinary])"
                )
            continue
        got.append(word.lower())
        if group == "ordinary":
            ordinary.add(word.lower())
    return got, frozenset(ordinary)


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


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--base", type=Path, default=DEFAULT_BASE)
    ap.add_argument("--terms", type=Path, default=None, help="the words to scan for, one per line")
    ap.add_argument("--words", action="store_true", help="the vocabulary check only")
    ap.add_argument("--imports", action="store_true", help="the import rule only")
    args = ap.parse_args(argv)
    both = not (args.words or args.imports)
    failed = False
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
