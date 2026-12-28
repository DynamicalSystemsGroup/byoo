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
`--string-map` is applied to the old one's text; a string that still differs is listed per file, sorted (the unit's
"differs in a listed way"), and does not fail the proof; a docstring is compared apart and a changed one is only
counted. Every other difference fails, with the unit named and the first lines of the difference: a changed
number, an extra or a removed statement, a swapped operand. A unit with no counterpart in the new tree (missing)
and a unit of the new tree that no old unit maps to (added) fail too.

The names the renamer leaves alone (those an outside import binds, and their attributes)
are left alone here by the renamer's own analysis, so an outside attribute renamed in the new tree is a difference.

Exit status: 0 equivalent, 1 a difference, a missing or an added unit, 2 a usage or a read error.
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
        found = (
            p
            for r in roots
            for p in sorted((base / r).rglob("*.py"))
            if "__pycache__" not in p.parts
        )
        return {p.relative_to(base).as_posix(): p.read_text() for p in found}
    names = git(repo, "ls-tree", "-r", "--name-only", where, "--", *roots).splitlines()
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
        self.namer, self.skips, self.strmap, self.strings = namer, skips, strmap, []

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
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            self.strings.append(self.strmap(node.value))
            return ast.Constant(value="<string>")
        return node


def prepare(node: ast.AST, namer, skips, strmap) -> tuple[ast.AST, list[str], str | None]:
    """The unit without its docstring, normalised: (the tree, its strings in order, its docstring)."""
    doc, body = None, node.body
    first = body[0].value if body and isinstance(body[0], ast.Expr) else None
    if isinstance(first, ast.Constant) and isinstance(first.value, str):
        doc, node.body = first.value, body[1:]
    walker = Normalise(namer, skips, strmap)
    return walker.visit(node), walker.strings, doc


def rename_path(namer: ri.Namer, text: str, sep: str) -> str:
    return sep.join(namer(part) for part in text.split(sep))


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
    namer, strmap = (
        ri.Namer(ri.parse_maps(args.map), allowed),
        ri.Namer(ri.parse_maps(args.string_map), allowed),
    )
    old_files = read_tree(args.old_tree, args.roots, args.repo)
    new_files = read_tree(str(args.new_tree), args.roots, args.repo)
    inside = ri.inside_names([Path(p).with_suffix("").parts[1:] for p in old_files])
    new_units = {}
    for path, text in new_files.items():
        for qual, node in units(ast.parse(text)).items():
            new_units[path, qual] = node
    out: list[str] = []
    counts = {"compared": 0, "differ": 0, "missing": 0, "added": 0, "docstrings changed": 0}
    unmapped: list[tuple[str, str, str]] = []
    matched = set()
    for path, text in old_files.items():
        tree = ast.parse(text)
        skips = ri.analyse(text, tree, inside)
        for qual, node in units(tree).items():
            key = (rename_path(namer, path, "/"), rename_path(namer, qual, "."))
            if key not in new_units:
                counts["missing"] += 1
                out.append(f"missing: {path}::{qual} (expected {key[0]}::{key[1]})")
                continue
            matched.add(key)
            counts["compared"] += 1
            old, old_strings, old_doc = prepare(node, namer, skips, strmap)
            new, new_strings, new_doc = prepare(new_units[key], None, None, ri.Namer([]))
            counts["docstrings changed"] += (
                None if old_doc is None else strmap(old_doc)
            ) != new_doc
            if ast.dump(old) != ast.dump(new):
                counts["differ"] += 1
                lines = (ast.dump(old, indent=1).splitlines(), ast.dump(new, indent=1).splitlines())
                diff = difflib.unified_diff(*lines, "old", "new", n=0, lineterm="")
                out += [
                    f"differs: {path}::{qual}",
                    *(f"    {x}" for x in itertools.islice(diff, 2, 12)),
                ]
            else:
                unmapped += [
                    (path, a, b) for a, b in zip(old_strings, new_strings, strict=True) if a != b
                ]
    for path, qual in sorted(set(new_units) - matched):
        counts["added"] += 1
        out.append(f"added: {path}::{qual}")
    out += [f"{path}: {a!r} -> {b!r}" for path, a, b in sorted(set(unmapped))]
    counts["unmapped string changes"] = len(set(unmapped))
    print(
        "\n".join(
            [
                *out,
                *(f"{k}: {v}" for k, v in counts.items()),
                f"seconds: {time.monotonic() - started:.1f}",
            ]
        )
    )
    return int(bool(counts["differ"] or counts["missing"] or counts["added"]))


if __name__ == "__main__":
    sys.exit(main())
