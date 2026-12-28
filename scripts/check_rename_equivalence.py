"""The proof that a renaming changed names and nothing else: every definition equals its old self, renamed.

scaffold: removed by the package's last unit unless a standing check imports it.

    uv run python scripts/check_rename_equivalence.py --old-tree DIR_OR_REV --new-tree DIR
        --map old=new [--map ...] [--string-map old=new ...] [--roots spec tests] [--terms FILE] [--repo DIR]

The trees are read under the roots (default `spec` and `tests`), every `.py` file. The old tree is a folder or a
git revision (read in `--repo`, default the current folder); the new tree is a folder. The units are the module's
statements outside any definition (`<module>`), each class (its header and the statements of its body that are not
definitions) and each function or method (nested definitions inside a function are part of it), named by file and
qualified name. An old unit is matched to the new unit whose file path and qualified name are the old ones with the
maps applied (the renamer's `Namer`, so the same word-run rule, the same form, the same names left alone), and the
two syntax trees are compared with the maps applied to the old one's names: identifiers (functions, classes,
parameters, attributes, keywords, names, imports...), never to a string. A string constant is compared after the
`--string-map` is applied to the old one's text; a string that still differs is listed with its unit
(`path::qual: 'original' (mapped 'm') -> 'new'`, every occurrence, a count line per file: the "differs in a
listed way" of the unit's report) and does not fail the proof; a docstring is compared apart and a changed one is
listed the same way. Every other difference fails, with the unit named and the first lines of the difference: a changed
number, an extra or a removed statement, a swapped operand. A unit with no counterpart in the new tree (missing)
and a unit of the new tree that no old unit maps to (added) fail too, as does an inflected form of a map's term
that the maps give no entry (`steps=keep`, `observed=seen`: the renamer's rule, shared through `Namer`), and
two old units that map to one new unit (exit 2).

The maps are the renamer's, read by its `parse_maps`: an exact name kept beside the rename of its words
(`--map surface=adapter --map SURFACE=SURFACE`) is a keep, so a new tree that renamed `surface` and kept
`SURFACE` is equivalent and one that renamed `SURFACE` too differs; a real double mapping is exit 2. A limited
entry (`--map MEASURE=TAKE_READING@tests/logical/test_logical_time.py::Run`: the renamer's docstring gives the
syntax) is read in the unit being compared, so a name renamed where it is named and left elsewhere is equivalent,
and one renamed outside the place differs; where entries overlap the most specific wins (the renamer's docstring gives
the order), and two of one specificity are exit 2.

The names the renamer leaves alone (those an outside import binds, and their attributes)
are left alone here by the renamer's own analysis, so an outside attribute renamed in the new tree is a difference.

Exit status: 0 equivalent, 1 a difference, a missing or an added unit or a form without an entry, 2 a usage or a read
error (a file that cannot be read, nothing compared, two units onto one).
"""

from __future__ import annotations

import argparse
import ast
import copy
import difflib
import itertools
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scaffold_safety

scaffold_safety.require()  # the interpreter floor, before an import that an older Python cannot parse
import check_vocabulary as cv
import rename_identifiers as ri

DEFS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
NAMED = {  # the syntax nodes' fields that hold an identifier (a string or a list of strings)
    ast.FunctionDef: ("name",),
    ast.AsyncFunctionDef: ("name",),
    ast.ClassDef: ("name",),
    ast.arg: ("arg",),
    ast.keyword: ("arg",),
    ast.Attribute: ("attr",),
    ast.Name: ("id",),
    ast.ExceptHandler: ("name",),
    ast.alias: ("name", "asname"),
    ast.ImportFrom: ("module",),
    ast.Global: ("names",),
    ast.Nonlocal: ("names",),
    ast.MatchAs: ("name",),
    ast.MatchStar: ("name",),
    ast.MatchMapping: ("rest",),
    ast.MatchClass: ("kwd_attrs",),
    ast.TypeVar: ("name",),
    ast.ParamSpec: ("name",),
    ast.TypeVarTuple: ("name",),
}


def git(repo: Path, *args: str) -> str:
    done = subprocess.run(
        ["git", "-C", str(repo), *args], check=False, capture_output=True, text=True
    )
    if done.returncode:
        ri.die(f"git {' '.join(args)}: {done.stderr.strip()}")
    return done.stdout


def read_tree(where: str, roots: list[str], repo: Path) -> dict[str, str]:
    """The `.py` files under the roots of a folder or of a git revision, by their path from the tree's top."""
    base = Path(where)
    if base.is_dir():
        found = {}
        for p in (p for r in roots for p in sorted((base / r).rglob("*.py"))):
            try:
                found[p.relative_to(base).as_posix()] = p.read_text()
            except UnicodeDecodeError as exc:
                ri.die(f"cannot read {p}: {exc}")
        return found
    names = git(repo, "ls-tree", "-r", "--name-only", "-z", where, "--", *roots).split("\0")
    return {n: git(repo, "show", f"{where}:{n}") for n in names if n.endswith(".py")}


def units(tree: ast.Module) -> dict[str, ast.AST]:
    """The module's other statements, each class's header and plain statements, each function: by qualified name."""
    got: dict[str, ast.AST] = {}

    def put(name: str, node: ast.AST) -> None:
        key, n = name, 1
        while key in got:  # a name defined twice in a file keeps its order: `f`, `f#2`
            n += 1
            key = f"{name}#{n}"
        got[key] = node

    def walk(body: list[ast.stmt], prefix: str) -> None:
        for st in (s for s in body if isinstance(s, DEFS)):
            if isinstance(st, ast.ClassDef):
                shell = copy.copy(st)
                shell.body = [s for s in st.body if not isinstance(s, DEFS)]
                put(prefix + st.name, shell)
                walk(st.body, f"{prefix}{st.name}.")
            else:
                put(prefix + st.name, st)

    put(
        "<module>",
        ast.Module(body=[s for s in tree.body if not isinstance(s, DEFS)], type_ignores=[]),
    )
    walk(tree.body, "")
    return got


class Normalise(ast.NodeTransformer):
    """A unit with its identifiers renamed (the old tree) and its strings taken out in order, as placeholders."""

    def __init__(self, namer: ri.Namer | None, skips: ri.Skips | None, strmap: ri.Namer):
        self.namer, self.skips, self.strmap, self.strings = (
            namer,
            skips,
            strmap,
            [],
        )  # (text, mapped)

    def renamed(self, name: str) -> str:
        return name if name in self.skips.protected else self.namer(name)

    def visit(self, node: ast.AST) -> ast.AST:
        self.generic_visit(node)
        if self.namer and id(node) not in self.skips.nodes:
            for name in NAMED.get(type(node), ()):
                value = getattr(node, name)
                if isinstance(value, str):
                    setattr(node, name, self.renamed(value))
                elif isinstance(value, list):
                    setattr(node, name, [self.renamed(v) for v in value])
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            # the order of the names inside one import statement is not meaning (a sorted import list moves a
            # renamed name); the module, the level, each name and asname, and the statement stay compared
            node.names = sorted(node.names, key=lambda a: (a.name, a.asname or ""))
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            self.strings.append((node.value, self.strmap.get(node.value)[0]))
            return ast.Constant(value="<string>")
        return node


def prepare(
    node: ast.AST, namer, skips, strmap
) -> tuple[ast.AST, list[tuple[str, str]], str | None]:
    """The unit without its docstring, normalised: (the tree, its strings in order, its docstring)."""
    doc, body = None, node.body
    first = body[0].value if body and isinstance(body[0], ast.Expr) else None
    if isinstance(first, ast.Constant) and isinstance(first.value, str):
        doc, node.body = first.value, body[1:]
    walker = Normalise(namer, skips, strmap)
    return walker.visit(node), walker.strings, doc


def parse(path: str, text: str) -> ast.Module:
    try:
        return ast.parse(text)
    except SyntaxError as exc:
        ri.die(f"cannot read {path}: {exc}")


def rename_path(namer: ri.Namer, text: str, sep: str) -> str:
    namer.at(None)
    return sep.join(namer(part) for part in text.split(sep))


def rename_qual(namer: ri.Namer, path: str, qual: str) -> str:
    """A unit's qualified name with each part read as the name of its own unit (`Run`, then `Run.measure`)."""
    parts, out = qual.split("."), []
    for i, part in enumerate(parts):
        namer.at(path, ".".join(p.split("#")[0] for p in parts[: i + 1]))
        out.append(namer(part))
    namer.at(None)
    return ".".join(out)


def main(argv: list[str] | None = None) -> int:
    started = time.monotonic()
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--old-tree", required=True)
    ap.add_argument("--new-tree", required=True, type=Path)
    ap.add_argument("--map", action="append", default=[], metavar="OLD=NEW", required=True)
    ap.add_argument("--string-map", action="append", default=[], metavar="OLD=NEW")
    ap.add_argument("--roots", nargs="+", default=["spec", "tests"])
    ap.add_argument("--terms", type=Path, default=ri.TERMS)
    ap.add_argument("--repo", type=Path, default=Path())
    args = ap.parse_args(argv)
    allowed = cv.read_identifier_terms(args.terms)[1] if args.terms.is_file() else []
    rules, keeps = ri.parse_maps(args.map)
    namer = ri.Namer(rules, allowed, keeps)
    string_rules, string_keeps = ri.parse_maps(args.string_map)
    strmap = ri.Namer(string_rules, allowed, string_keeps)
    old_files = read_tree(args.old_tree, args.roots, args.repo)
    new_files = read_tree(str(args.new_tree), args.roots, args.repo)
    inside = ri.inside_names([Path(p).with_suffix("").parts[1:] for p in old_files])
    new_units = {}
    for path, text in new_files.items():
        for qual, node in units(parse(path, text)).items():
            new_units[path, qual] = node
    out: list[str] = []
    counts = {"compared": 0, "differ": 0, "missing": 0, "added": 0, "docstrings changed": 0}
    changes: list[tuple[str, str, str, str | None, str | None, str | None]] = []
    owner: dict[tuple[str, str], str] = {}
    for path, text in old_files.items():
        tree = parse(path, text)
        skips = ri.analyse(text, tree, inside)
        for qual, node in units(tree).items():
            key = (rename_path(namer, path, "/"), rename_qual(namer, path, qual))
            if key not in new_units:
                counts["missing"] += 1
                out.append(f"missing: {path}::{qual} (expected {key[0]}::{key[1]})")
                continue
            if key in owner:
                ri.die(f"{owner[key]} and {path}::{qual} both map to {key[0]}::{key[1]}")
            owner[key] = f"{path}::{qual}"
            counts["compared"] += 1
            namer.at(path, qual.split("#")[0])  # a limited entry reads names where it names them
            old, old_strings, old_doc = prepare(node, namer, skips, strmap)
            namer.at(None)
            new, new_strings, new_doc = prepare(new_units[key], None, None, ri.Namer([]))
            mapped = None if old_doc is None else strmap.get(old_doc)[0]
            if mapped != new_doc:
                counts["docstrings changed"] += 1
                changes.append((path, qual, "docstring", old_doc, mapped, new_doc))
            if ast.dump(old) != ast.dump(new):
                counts["differ"] += 1
                lines = (ast.dump(old, indent=1).splitlines(), ast.dump(new, indent=1).splitlines())
                diff = difflib.unified_diff(*lines, "old", "new", n=0, lineterm="")
                out += [
                    f"differs: {path}::{qual}",
                    *(f"    {x}" for x in itertools.islice(diff, 2, 12)),
                ]
            else:
                changes += [
                    (path, qual, "string", o, m, n)
                    for (o, m), (n, _) in zip(old_strings, new_strings, strict=True)
                    if m != n
                ]
    if not counts["compared"]:
        ri.die(
            f"no definitions compared: nothing of {args.old_tree} under {args.roots} has a counterpart"
        )
    for path, qual in sorted(set(new_units) - set(owner)):
        counts["added"] += 1
        out.append(f"added: {path}::{qual}")
    for path in sorted({c[0] for c in changes}):
        mine = [c for c in changes if c[0] == path]
        kinds = [c[2] for c in mine]
        out.append(
            f"{path}: {kinds.count('string')} string changes, {kinds.count('docstring')} docstring changes"
        )
        for _, qual, kind, o, m, n in sorted(mine, key=lambda c: (c[1], c[2])):
            mid = f" (mapped {m!r})" if m != o else ""
            out.append(
                f"{path}::{qual}: {'docstring ' if kind == 'docstring' else ''}{o!r}{mid} -> {n!r}"
            )
    counts["unmapped string changes"] = sum(c[2] == "string" for c in changes)
    if namer.refusals:
        forms = sorted({f for fs in namer.refusals.values() for f in fs})
        out += [
            f"inflected form without an entry: {n} ({', '.join(f)})"
            for n, f in sorted(namer.refusals.items())
        ]
        out.append(f"forms needing an entry: {', '.join(forms)}")
    print(
        "\n".join(
            [
                *out,
                *(f"{k}: {v}" for k, v in counts.items()),
                f"seconds: {time.monotonic() - started:.1f}",
            ]
        )
    )
    return int(bool(counts["differ"] or counts["missing"] or counts["added"] or namer.refusals))


if __name__ == "__main__":
    sys.exit(main())
