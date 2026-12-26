"""Mission R-1: no SCAT, ANT or agentic-process word in the base, and (R-11) the base imports no pairing.

    uv run python scripts/check_vocabulary.py             both checks
    uv run python scripts/check_vocabulary.py --words     the vocabulary only
    uv run python scripts/check_vocabulary.py --imports   the import rule only
    options: --base DIR (default src/byoo), --ant-terms FILE (optional extra ANT words, default none),
             --agentic-terms FILE (optional extra agentic words, default none)

The vocabulary. SCAT's terms (its stage names, status values, record types, role names and action or tool
names, and the name of its guard) are read from SCAT's process instance, so the list cannot drift from it.
ANT's are read from ANT's entry (`ant_entry`): the names of its record types, fields, edge types, the
members of its value sets, its roles, actions, attachments and tiers, so the list cannot drift from the entry.
The script reads the entry; the base never imports it (`--imports` checks that). Words the entry declares that
the base is itself built of are the collisions of `ANT_COLLISIONS`, ruled in docs/ant/vocabulary.md. The agentic process's (byoo's own practice: decision, ADR, supervisor, work package, ACE, PM...) are read
from the agentic entry (`agentic_entry`) in the same way: its roles, actions, attachments, statuses, record types
and tiers, and the extra words and ordinary words it declares with a reason each (`agentic_entry.vocabulary`);
its collisions are `AGENTIC_COLLISIONS`, ruled in docs/agentic/vocabulary.md. The glossary's are read from the
glossary entry (`glossary_entry`): the names of its record types, fields, value-set members and tiers, and the
extra and ordinary words it declares (`glossary_entry.vocabulary`); its collisions are `GLOSSARY_COLLISIONS`,
ruled in docs/glossary/alignment.md. The base, `src/byoo/`, is scanned as whole words; a name is split at underscores and capitals, so
`coder_role` holds the word `coder`. Every hit is named with its file and line and the script exits 1.

Ordinary English words. Some terms are also ordinary words (`plan`, `done`, `report`, `index`...). The base
may write them in prose, so for those the scan reads code only: string values (not docstrings) and the names
the base declares (functions, classes, module-level and class-level names, split at underscores and
capitals like the others), and not comments, docstrings or
local variables and attributes. The list is `ORDINARY` below, with the `[ordinary]` words of the agentic file.

The base's own words. A few SCAT tool names are words the base itself is built of (`status` is PC-6,
`attribution` is PC-23, `check` is the assembly check). They are not policy and are not scanned
(`BASE_WORDS`). The list is short on purpose; adding to it needs a reason.

The repository's licence text. A file byte-identical to the root `LICENSE` (the Apache-2.0 text a package
carries as its licence file) is not scanned: it is legal text, not the scanned package's vocabulary. An edited
copy, or any other file of any name (a `NOTICE`), is scanned like the rest.

The import rule. `src/byoo/` imports nothing from a pairing (`scat_tools`), and `byoo.process` imports
nothing from `byoo.domain` (the process side is checked on its own, PH-1).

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

PAIRING_NAMES = ("scat", "scat-tools", "scat_tools")
"""The names of SCAT itself; the base does not name the pairing it is derived from."""

ANT_ENTRY_PACKAGE = "ant_entry"
"""The importable name of ANT's entry (`packages/ant-entry`): read by this script, imported by no part of the base."""

AGENTIC_ENTRY_PACKAGE = "agentic_entry"
"""The importable name of the agentic entry (`packages/agentic-entry`): read by this script, imported by no part of
the base."""

AGENTIC_COLLISIONS = {
    "justification": "declared",
    "expiry": "declared",
    "waive": "declared",
    "accepted": "declared",
    "accept": "surface",
    "block": "surface",
    "gap": "surface",
    "brief": "surface",
    "log entry": "surface",
}
"""Names the agentic entry declares that are also another package's own words, never scanned. `declared`: the
base's (the waiver contract PC-29: its justification, its expiry and the waive action; assembly's outcome, which
is `accepted` or refused). `surface`: the surface's (`packages/byoo-surface`: the HTTP `Accept` header and its
`Accept` intent, a block of a form, a gap between fetches, an intent's brief, a git reference log entry). Every
base is scanned with one term list, so a ruled word is free everywhere. The rulings are in
docs/agentic/vocabulary.md, and a test pins that list to this one."""

GLOSSARY_ENTRY_PACKAGE = "glossary_entry"
"""The importable name of the glossary entry (`packages/glossary-entry`): read by this script, imported by no part
of the base."""

GLOSSARY_COLLISIONS = {
    "name": "declared",
    "term": "declared",
    "source": "declared",
    "uses": "declared",
    "definition": "declared",
    "bounded by": "declared",
    "problem": "declared",
    "warning": "declared",
    "url": "declared",
    "audience": "declared",
    "provenance": "declared",
    "explicit": "declared",
    "sign-off": "base word",
}
"""Words of the glossary that are also the base's own, with the kind of collision. `declared`: the entry declares
the name (a record type, a field or a tier) and the base uses the same word for its own (a record's name, an RDF
term, a status or actor source, a type's uses of a scope dimension, a definition the loader reads, a bounded text,
the store's problems, the engine's warning; in the surface, a service's URL, a token's audience, a product's
provenance, an explicit key of YAML): never scanned. `base word`: the glossary has the word and the entry
does not list it, since it is the base's own (the records' `SignOff`, PC-26). The rulings are in
docs/glossary/alignment.md (`## Vocabulary collisions`), and a test pins that list to this one."""

REGISTRY_PACKAGE = "byoo_registry"
"""The importable name of the registry (`packages/byoo-registry`), which ships the pairing `agentic-glossary`:
imported by no part of the base. Its own words are the entries' and DCAT's; it declares none to scan."""

ANT_COLLISIONS = {
    "label": "declared",
    "description": "declared",
    "source": "declared",
    "opposes": "declared",
    "query": "declared",
    "verify": "declared",
    "compile": "declared",
    "justification": "declared",
    "expiry": "declared",
    "waive": "declared",
    "remove record": "declared",
    "scope": "not carried",
}
"""Words of ANT that are also the base's own, with the kind of collision. `declared`: the entry declares the name
(a field, an edge type, an action or an attachment) and the base uses the same word for its own (the domain
loader's label and description, a status read's source, an edge's `opposes`, the store's and ledger's reading
verbs, the waiver contract PC-29, the step state's `remove_record`): never scanned. `not carried`: ant-rdf has
the term and the entry does not carry it (`ant:Scope`, a stub the entry leaves out), so no entry name is excluded, and the
base's DC-7 word stays free. The rulings are in docs/ant/vocabulary.md, and a test pins that list to this one."""

BASE_WORDS = frozenset({"status", "check", "attribution"})
"""SCAT tool names that are also the base's own words (PC-6, the assembly check, PC-23): never scanned."""

BASE_NAMES = frozenset({"PLAN_WITHOUT_PERSON"})
"""Declared names of the base that hold the ordinary word `plan` and are not SCAT's stage: the refusal kind of
PC-30 plan mode (`PLAN_WITHOUT_PERSON`), named after the contract's own word. (`MovePlan` and `plan_move` were
renamed `ResolvedMove` and `resolve_move` in WP5a-U7 and left this list.) Exact names only; a new one needs a reason."""

ORDINARY = frozenset(
    {
        # SCAT stages, statuses and the unrecorded stage
        "plan", "capture", "code", "synthesise", "analyse", "report", "validate", "unknown",
        "stub", "draft", "done",
        # SCAT record types
        "concern", "technology", "narrative",
        # SCAT tool names
        "find", "item", "index", "follow", "plot", "trace", "evidence", "review", "overview",
        "statements", "merge", "rename", "layered", "link", "fingerprint", "recurrence",
    }
)  # fmt: skip
"""SCAT's terms that are ordinary English words: scanned in string values and declared names, not in prose.
ANT's ordinary words are declared by the entry (`ant_entry.vocabulary.ORDINARY`), not here."""


class Hit:
    def __init__(self, path: Path, line: int, term: str, source: str, kind: str, text: str):
        self.path, self.line, self.term, self.source, self.kind = path, line, term, source, kind
        self.text = text.strip()[:100]

    def __str__(self) -> str:
        return f"{self.path}:{self.line}: {self.term!r} ({self.source}) in {self.kind}: {self.text}"


# ---- the terms ----


def _import_scat():
    try:
        from scat_tools.process import instance, status
    except ImportError:
        sys.path.insert(0, str(ROOT / "packages" / "scat-tools" / "src"))
        try:
            from scat_tools.process import instance, status
        except ImportError as err:
            raise SystemExit(
                f"cannot read SCAT's process instance ({err}); run with uv run --all-packages"
            ) from err
    return instance, status


def scat_terms() -> dict[str, str]:
    """SCAT's terms, read from its process instance: term -> where it comes from."""
    instance, status = _import_scat()
    onto = instance.ontology()
    got: dict[str, str] = {}

    def add(words, what: str) -> None:
        for w in words:
            if w and w.lower() not in BASE_WORDS:
                got.setdefault(w.lower(), f"SCAT {what}")

    add(onto.stages, "stage")
    add([onto.unrecorded], "stage")
    add(status.STATUS_SCHEME.values, "status")
    add(status.STATUS_SCHEME.record_types, "record type")
    add(status.NO_STATUS_TYPES, "record type")
    add((r.name for r in onto.roles), "role")
    add((a.name for a in onto.actions), "tool")
    add([instance.DONE_CHECK], "guard")
    add(PAIRING_NAMES, "pairing name")
    return got


def _import_ant():
    try:
        from ant_entry import domain, process, vocabulary
    except ImportError:
        sys.path[:0] = [str(ROOT / "src"), str(ROOT / "packages" / "ant-entry" / "src")]
        try:
            from ant_entry import domain, process, vocabulary
        except ImportError as err:
            raise SystemExit(
                f"cannot read ANT's entry ({err}); run with uv run --all-packages"
            ) from err
    return domain, process, vocabulary


def _canon(name: str) -> str:
    """A declared name as words: `hasMoment`, `has-moment` and `has_moment` are all `has moment`."""
    return _snake(name).replace("-", " ").replace("_", " ")


def ant_entry_names() -> dict[str, list[str]]:
    """What ANT's entry declares, by kind: kind -> names as the entry spells them (not yet normalised)."""
    domain, process, vocabulary = _import_ant()
    dom = domain.DOMAIN
    onto = process.ONTOLOGY
    return {
        "extra": list(vocabulary.EXTRAS),
        "record type": list(dom.record_types),
        "field": [f.key for rt in dom.record_types.values() for f in rt.fields],
        "edge type": list(dom.edge_types),
        "value": [v.rsplit("#", 1)[-1] for vs in dom.value_sets().values() for v in vs],
        "role": [r.name for r in onto.roles],
        "action": [a.name for a in onto.actions],
        "attachment": [at.name for a in onto.actions for at in a.attachments],
        "tier": [t.name for t in process.TIERS.tiers],
    }


PLURAL_KINDS = ("record type", "role")
"""The kinds whose names are nouns for things: their plurals (`actants`, `ethnographers`) are terms too."""


def ant_terms(extra: Path | None = None) -> dict[str, str]:
    """ANT's terms, read from ANT's entry: term -> where it comes from.

    The names of its record types, fields, edge types, value-set members, roles, actions, attachments and tiers,
    as words (`ANT_COLLISIONS` left out), the plurals of its record types and roles, the extra words the entry
    declares (`ant_entry.vocabulary.EXTRAS`), and the words of the optional `extra` file (one per line, `#` starts a comment)."""
    got: dict[str, str] = {}
    for kind, names in ant_entry_names().items():
        for name in names:
            word = name.lower() if kind == "extra" else _canon(name)
            if word and ANT_COLLISIONS.get(word) != "declared":
                got.setdefault(word, f"ANT {kind}")
                if kind in PLURAL_KINDS and not word.endswith("s"):
                    got.setdefault(word + "s", f"ANT {kind}")
    if extra is not None:
        for raw in extra.read_text().splitlines():
            word = raw.split("#", 1)[0].strip()
            if word:
                got.setdefault(word.lower(), "ANT term file")
    return got


def build_terms(
    extra_ant: Path | None = None, extra_agentic: Path | None = None
) -> tuple[dict[str, str], frozenset[str]]:
    """Every term the scan uses (SCAT's, ANT's, the agentic process's, the glossary's) and the ones that are
    ordinary words."""
    agentic = agentic_terms(extra_agentic)
    ant = ant_terms(extra_ant)
    glossary = glossary_terms()
    terms = {**glossary, **agentic, **ant, **scat_terms()}
    glossary_ordinary = {
        t
        for t in glossary
        if t in _import_glossary()[1].ORDINARY
        or t.removesuffix("s") in _import_glossary()[1].ORDINARY
    }
    entry_ordinary = _import_ant()[2].ORDINARY
    ant_ordinary = {t for t in ant if t in entry_ordinary or t.removesuffix("s") in entry_ordinary}
    agentic_ordinary = set(_import_agentic()[1].ORDINARY)
    if extra_agentic is not None:
        agentic_ordinary |= _term_file(extra_agentic)[1]
    agentic_ordinary = {
        t for t in agentic if t in agentic_ordinary or t.removesuffix("s") in agentic_ordinary
    }
    return terms, ORDINARY | ant_ordinary | frozenset(agentic_ordinary) | frozenset(
        glossary_ordinary
    )


def _import_glossary():
    try:
        from glossary_entry import domain, vocabulary
    except ImportError:
        sys.path[:0] = [str(ROOT / "src"), str(ROOT / "packages" / "glossary-entry" / "src")]
        try:
            from glossary_entry import domain, vocabulary
        except ImportError as err:
            raise SystemExit(
                f"cannot read the glossary entry ({err}); run with uv run --all-packages"
            ) from err
    return domain, vocabulary


def glossary_entry_names() -> dict[str, list[str]]:
    """What the glossary entry declares, by kind: kind -> names as the entry spells them (not yet normalised)."""
    domain, vocabulary = _import_glossary()
    dom = domain.DOMAIN
    return {
        "extra": list(vocabulary.EXTRAS),
        "record type": list(dom.record_types),
        "field": [f.key for rt in dom.record_types.values() for f in rt.fields],
        "value": [v for vs in dom.value_sets().values() for v in vs],
        "tier": list(domain.TIERS),
    }


def glossary_terms() -> dict[str, str]:
    """The glossary's terms, read from the glossary entry: term -> where it comes from.

    Its declared names as words (`GLOSSARY_COLLISIONS` left out), the plurals of its record types and the extra
    words it declares (`glossary_entry.vocabulary.EXTRAS`)."""
    got: dict[str, str] = {}
    for kind, names in glossary_entry_names().items():
        for name in names:
            word = name.lower() if kind == "extra" else _canon(name)
            if word and GLOSSARY_COLLISIONS.get(word) != "declared":
                got.setdefault(word, f"glossary {kind}")
                if kind in PLURAL_KINDS and not word.endswith("s"):
                    got.setdefault(word + "s", f"glossary {kind}")
    return got


def _import_agentic():
    try:
        from agentic_entry import process, vocabulary
    except ImportError:
        sys.path[:0] = [str(ROOT / "src"), str(ROOT / "packages" / "agentic-entry" / "src")]
        try:
            from agentic_entry import process, vocabulary
        except ImportError as err:
            raise SystemExit(
                f"cannot read the agentic entry ({err}); run with uv run --all-packages"
            ) from err
    return process, vocabulary


def agentic_entry_names() -> dict[str, list[str]]:
    """What the agentic entry declares, by kind: kind -> names as the entry spells them (not yet normalised)."""
    process, vocabulary = _import_agentic()
    onto = process.ONTOLOGY
    return {
        "extra": list(vocabulary.EXTRAS),
        "role": [r.name for r in onto.roles],
        "action": [a.name for a in onto.actions],
        "attachment": [at.name for a in onto.actions for at in a.attachments],
        "status": [v for s in onto.status_schemes for v in s.values],
        "record type": [t for a in onto.actions for t in a.writes],
        "tier": [t.name for t in process.TIERS.tiers],
    }


def agentic_terms(extra: Path | None = None) -> dict[str, str]:
    """The agentic process's terms, read from the agentic entry: term -> where it comes from.

    Its declared names as words (`AGENTIC_COLLISIONS` left out), the plurals of its record types and roles, the
    extra words it declares (`agentic_entry.vocabulary.EXTRAS`), and the words of the optional `extra` file."""
    got: dict[str, str] = {}
    for kind, names in agentic_entry_names().items():
        for name in names:
            word = name.lower() if kind == "extra" else _canon(name)
            if word and word not in AGENTIC_COLLISIONS:
                got.setdefault(word, f"agentic {kind}")
                if kind in PLURAL_KINDS and not word.endswith("s"):
                    got.setdefault(word + "s", f"agentic {kind}")
    if extra is not None:
        for word in _term_file(extra)[0]:
            got.setdefault(word, "agentic term file")
    return got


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
    path: Path, rel: Path, terms: dict[str, str], ordinary_words: frozenset[str] = ORDINARY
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
            if name in BASE_NAMES:
                continue
            words = set(_snake(name).split("_"))
            for t, source in ordinary.items():
                if t in words or t == name.lower():
                    add(line, t, source, "declared name")
    return hits


def scan_vocabulary(
    base: Path, terms: dict[str, str], ordinary_words: frozenset[str] = ORDINARY
) -> list[Hit]:
    hits: list[Hit] = []
    for path in sorted(base.rglob("*")):
        if not path.is_file() or "__pycache__" in path.parts or path.suffix in {".pyc", ".pyo"}:
            continue
        if path.read_bytes() == LICENCE_TEXT:
            continue
        hits += scan_file(path, path.relative_to(base.parent), terms, ordinary_words)
    return hits


def scan_imports(base: Path) -> list[str]:
    problems: list[str] = []
    for path in sorted(base.rglob("*.py")):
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
                if top in {
                    "scat_tools",
                    ANT_ENTRY_PACKAGE,
                    AGENTIC_ENTRY_PACKAGE,
                    GLOSSARY_ENTRY_PACKAGE,
                    REGISTRY_PACKAGE,
                }:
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
    ap.add_argument("--ant-terms", type=Path, default=None, help="extra ANT words, one per line")
    ap.add_argument(
        "--agentic-terms", type=Path, default=None, help="extra agentic words, one per line"
    )
    ap.add_argument("--words", action="store_true", help="the vocabulary check only")
    ap.add_argument("--imports", action="store_true", help="the import rule only")
    args = ap.parse_args(argv)
    both = not (args.words or args.imports)
    failed = False
    if args.words or both:
        if args.ant_terms is not None and not args.ant_terms.is_file():
            print(f"cannot read the ANT term file {args.ant_terms}", file=sys.stderr)
            return 2
        if args.agentic_terms is not None and not args.agentic_terms.is_file():
            print(f"cannot read the agentic term file {args.agentic_terms}", file=sys.stderr)
            return 2
        terms, ordinary = build_terms(args.ant_terms, args.agentic_terms)
        hits = scan_vocabulary(args.base, terms, ordinary)
        for h in hits:
            print(h)
        if hits:
            print(
                f"vocabulary: {len(hits)} hit(s) of SCAT, ANT, agentic or glossary words in {args.base}",
                file=sys.stderr,
            )
            failed = True
        else:
            print(
                f"vocabulary: no SCAT, ANT or agentic word and no glossary word in {args.base} "
                f"({len(terms)} terms)"
            )
    if args.imports or both:
        problems = scan_imports(args.base)
        for p in problems:
            print(p)
        if problems:
            print(f"imports: {len(problems)} forbidden import(s) in {args.base}", file=sys.stderr)
            failed = True
        else:
            print(f"imports: none forbidden in {args.base}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
