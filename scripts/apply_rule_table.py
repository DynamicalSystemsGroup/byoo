"""The rule-table applier: a unit's strings, docstrings and comments, edited by sense from a counted rule table.

scaffold: removed by the package's last unit with the renamer and the proof, unless a standing check imports it.

    uv run python scripts/apply_rule_table.py RULEFILE [--roots PATH ...] [--dry-run] [--counts]

Run from the repository's top, after the renamer. It reads every tracked `.py` file under the roots (default `spec`
and `tests`) that the rule file does not exclude, takes the text of its STRING and COMMENT tokens (and the text of
an f-string outside its braces), masks the protected patterns, applies the ordered rules, and puts the protected
text back. It prints `N tokens edited in M files`; a second run prints `0 tokens edited in 0 files`.

The rule file is a Python file of the unit (its record lists it): it is run, and these names are read from it.
  RULES      required: an ordered list of `(regex, replacement)`, a string or a function of the match; each rule is
             applied to a line in order.
  PROTECTED  required (it may be empty): regexes whose matches are masked before the rules and restored after.
  EXCLUDED   required (it may be empty): files never read: a path, or a folder when it ends in `/`.
  MERMAID    optional: files of which only docstrings and comments are read (their strings are generated text).
  KEEP_LINES optional: `{path: {line numbers}}`, lines (numbered as in the file before the run) left as they are.
  PLANTED    optional: a regex masked, like PROTECTED, in a string that is not a docstring (planted source text).
  AFTER      optional: `(regex, replacement)` rules applied to a line only when RULES changed it.

Nothing is written unless everything can be written. The interpreter floor is said at the start
(`scaffold_safety.require`). Every file is read, rewritten in memory and checked before any file is written:
the file must decode, tokenize and parse before the rules (a file that begins with a byte-order mark does not,
and is refused, not edited); after them it must parse, and its other tokens (names, numbers, operators) must be
the tokens it had; a kept line must hold a string or a comment; each file to be written must be writable. A
tracked symbolic link is refused (a link is not rewritten, and its target is listed on its own). A path that
EXCLUDED, MERMAID or KEEP_LINES names and that is no listed file is a stale rule file: exit 2 before any file is
read. One fault in one file is named and changes no file (exit 1). Then each new text goes to a temporary file
beside its file, and only when every temporary file is written are they moved into place, so a failed write, or
an interrupt, leaves the tree as it was. The rule file is read first: an unreadable or ill-formed one, or a name
it does not know, is exit 2 and touches nothing.

Exit status: 0 done, 1 a file failed a check or cannot be written (nothing written), 2 a usage or rule-file error
(and a name in EXCLUDED, MERMAID or KEEP_LINES that is no listed file).
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scaffold_safety

scaffold_safety.require()  # the interpreter floor, before anything is read or written
import argparse
import ast
import io
import re
import runpy
import subprocess
import tokenize
from dataclasses import dataclass, field

REQUIRED = ("RULES", "PROTECTED", "EXCLUDED")
OPTIONAL = ("MERMAID", "KEEP_LINES", "PLANTED", "AFTER")
TEXT = (tokenize.STRING, tokenize.COMMENT, tokenize.FSTRING_MIDDLE)


def die(message: str, code: int = 2) -> None:
    print(message, file=sys.stderr)
    raise SystemExit(code)


@dataclass
class Table:
    rules: list
    protected: list
    excluded: tuple
    mermaid: frozenset
    keep: dict
    planted: object
    after: list
    counts: list = field(default_factory=list)


def _pattern(p):
    return re.compile(p) if isinstance(p, str) else p


def load_table(path: Path) -> Table:
    try:
        ns = runpy.run_path(str(path))
    except (
        BaseException
    ) as exc:  # the rule file is the unit's own code: any fault in it is a usage error
        if isinstance(exc, KeyboardInterrupt):
            raise
        die(f"cannot read the rule file {path}: {type(exc).__name__}: {exc}")
    known = {k for k in ns if k.isupper() and not k.startswith("_")}
    missing = [k for k in REQUIRED if k not in ns]
    unknown = sorted(known - set(REQUIRED) - set(OPTIONAL))
    if missing or unknown:
        die(f"the rule file {path} is ill-formed: missing {missing}, unknown {unknown}")
    try:
        rules = [(_pattern(p), r) for p, r in ns["RULES"]]
        after = [(_pattern(p), r) for p, r in ns.get("AFTER", [])]
        protected = [_pattern(p) for p in ns["PROTECTED"]]
        planted = _pattern(ns["PLANTED"]) if ns.get("PLANTED") else None
        for pat, _ in rules + after:
            pat.subn(
                "", ""
            )  # a pair whose first member is no pattern, or a bad replacement, fails here
        excluded = tuple(ns["EXCLUDED"])
        mermaid = frozenset(ns.get("MERMAID", ()))
        keep = {k: set(v) for k, v in ns.get("KEEP_LINES", {}).items()}
    except (TypeError, ValueError, re.error, AttributeError) as exc:
        die(f"the rule file {path} is ill-formed: a rule is not (regex, replacement): {exc}")
    return Table(rules, protected, excluded, mermaid, keep, planted, after, [0] * len(rules))


def is_excluded(table: Table, path: str) -> bool:
    return any(path.startswith(e) if e.endswith("/") else path == e for e in table.excluded)


def stale_entries(table: Table, files: list[str]) -> list[str]:
    """The rule file's paths that no listed file matches: a rule file that no longer describes the tree."""
    stale = [
        e
        for e in table.excluded
        if not any(f.startswith(e) if e.endswith("/") else f == e for f in files)
    ]
    stale += [p for p in sorted(table.mermaid) if p not in files]
    stale += [p for p in sorted(table.keep) if p not in files]
    return stale


def docstring_lines(tree: ast.AST) -> set[int]:
    out = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Module | ast.ClassDef | ast.FunctionDef | ast.AsyncFunctionDef):
            b = node.body
            if (
                b
                and isinstance(b[0], ast.Expr)
                and isinstance(b[0].value, ast.Constant)
                and isinstance(b[0].value.value, str)
            ):
                out.add(b[0].lineno)
    return out


def convert(table: Table, line: str, planted: bool) -> str:
    masks: list[str] = []

    def keep(m: re.Match) -> str:
        masks.append(m.group())
        return f"\x00{len(masks) - 1}\x00"

    for pat in table.protected + ([table.planted] if planted and table.planted else []):
        line = pat.sub(keep, line)
    for i, (pat, new) in enumerate(table.rules):
        line, n = pat.subn(new, line)
        table.counts[i] += n
    return re.sub(r"\x00(\d+)\x00", lambda m: masks[int(m.group(1))], line)


def shape(text: str) -> list[tuple[int, str]]:
    """The tokens of a text with the text of strings and comments left out: the code as the rules must keep it."""
    return [
        (t.type, "" if t.type in TEXT else t.string)
        for t in tokenize.generate_tokens(io.StringIO(text).readline)
    ]


def rewrite(table: Table, path: str, text: str) -> tuple[str, int]:
    """The new text of a file and the number of tokens edited; a fault is a `ValueError` that says which and why."""
    try:
        tree = ast.parse(text)
        before = shape(text)
    except (SyntaxError, ValueError, tokenize.TokenError) as exc:
        raise ValueError(f"does not parse before the rules: {type(exc).__name__}: {exc}") from exc
    docs = docstring_lines(tree)
    keep = table.keep.get(path, set())
    lines = io.StringIO(text).readlines()
    starts = [0]
    for line in lines:
        starts.append(starts[-1] + len(line))
    edits = []
    seen: set[int] = set()
    for t in tokenize.generate_tokens(io.StringIO(text).readline):
        if t.type not in TEXT:
            continue
        seen.update(range(t.start[0], t.end[0] + 1))
        if t.type == tokenize.STRING and path in table.mermaid and t.start[0] not in docs:
            continue
        if t.type == tokenize.FSTRING_MIDDLE and (
            path in table.mermaid or "{" in t.string or "}" in t.string
        ):
            continue
        new = []
        for k, part in enumerate(t.string.split("\n")):
            if t.start[0] + k in keep:
                new.append(part)
                continue
            done = convert(table, part, t.type != tokenize.COMMENT and t.start[0] not in docs)
            if done != part:
                for pat, repl in table.after:
                    done = pat.sub(repl, done)
            new.append(done)
        joined = "\n".join(new)
        if joined != t.string:
            a, b = starts[t.start[0] - 1] + t.start[1], starts[t.end[0] - 1] + t.end[1]
            if text[a:b] != t.string:
                raise ValueError(
                    f"line {t.start[0]}: the token's text is not where the tokenizer says"
                )
            edits.append((a, b, joined))
    if keep - seen:
        raise ValueError(f"keeps line {sorted(keep - seen)}, which holds no string or comment")
    for a, b, joined in sorted(edits, reverse=True):
        text = text[:a] + joined + text[b:]
    try:
        ast.parse(text)
        after = shape(text)
    except (SyntaxError, ValueError, tokenize.TokenError) as exc:
        raise ValueError(f"does not parse after the rules: {type(exc).__name__}: {exc}") from exc
    if edits and after != before:
        raise ValueError("a rule changed a token that is not the text of a string or a comment")
    return text, len(edits)


def listed(roots: list[str]) -> list[str]:
    """The tracked `.py` files under the roots, as `git ls-files -z` gives them (a name with a character git would
    quote, a non-ASCII one or one with a quote, is listed as it is spelt)."""
    done = subprocess.run(
        ["git", "ls-files", "-z", "--", *roots], check=False, capture_output=True, text=True
    )
    if done.returncode:
        die(f"git ls-files failed: {done.stderr.strip()}")
    return [f for f in done.stdout.split("\0") if f.endswith(".py")]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("rulefile", type=Path)
    ap.add_argument("--roots", nargs="+", default=["spec", "tests"])
    ap.add_argument("--dry-run", action="store_true", help="count and check; write nothing")
    ap.add_argument(
        "--counts", action="store_true", help="print the number of substitutions of each rule"
    )
    args = ap.parse_args(argv)
    table = load_table(args.rulefile)
    files = listed(args.roots)
    if stale := stale_entries(table, files):
        die(f"the rule file names what matches no listed file: {stale}")
    new_texts: dict[Path, bytes] = {}
    faults: list[str] = []
    total = 0
    for f in files:
        if is_excluded(table, f):
            continue
        if Path(f).is_symlink():
            faults.append(
                f"{f}: is a symbolic link: not edited (name it in EXCLUDED, or edit its target)"
            )
            continue
        try:
            text = Path(f).read_bytes().decode("utf-8")
            new, n = rewrite(table, f, text)
        except (OSError, UnicodeDecodeError, ValueError) as exc:
            faults.append(f"{f}: {exc}")
            continue
        if n:
            new_texts[Path(f)] = new.encode("utf-8")
            total += n
    if faults:
        print("\n".join(faults), file=sys.stderr)
        print(f"{len(faults)} files failed: no file was changed", file=sys.stderr)
        return 1
    if not args.dry_run:
        try:
            scaffold_safety.write_all(new_texts)
        except OSError as exc:
            print(f"cannot write: {exc}; no file was changed", file=sys.stderr)
            return 1
    print(f"{total} tokens edited in {len(new_texts)} files")
    if args.counts:
        for (pat, _), n in zip(table.rules, table.counts, strict=True):
            print(f"  {n:6d}  {pat.pattern}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
