"""Count the core: its `.py` lines and its runtime dependencies, against R-12's limit.

    uv run python scripts/count_core.py [--ref REF] [--json] [--repo PATH]

Reads the working tree, or the tree of a git ref, of this repository or of `--repo`. A line is
a newline (what `wc -l` counts). Python 3.12 or later; standard library only; git is run for
`--ref`. The limit is R-12's: `LIMIT_LINES`, the lines in `src/byoo` at `5dc1b1a0`. With no
`src/byoo` (no `.py` under it) there is no core yet: it is reported, counted as zero lines, and
the exit status is 0.

`core_lines` is all of `src/byoo`. Beside it (WP41) are the thin core, `thin_core_lines`: all of
`src/byoo` less the outside-core parts (`OUTSIDE_CORE`, the import-graph test's data); and each
of those parts, `outside_core_lines`. Each is reported beside the limit; none is gated.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import stat
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CORE = "src/byoo"
NAME = re.compile(r"[A-Za-z0-9_.-]+")
OUTSIDE_CORE = ("adapters", "stores", "engines")
"""The outside-core parts under `src/byoo`, as `tests/physical/test_phys_unit_import_graph.py` has them."""
LIMIT_LINES = 14998
"""R-12's limit: the lines in `src/byoo` at `5dc1b1a0`, the core before the first mission was pruned."""


class Missing(Exception):
    """A ref or a path that is not there."""


class Malformed(Exception):
    """A file that cannot be read as what it should be, or a symbolic link where files are counted.

    The counted folder is `src/byoo`; a link at or under it is refused in the working tree and
    at a ref alike.
    """


class Unrunnable(Exception):
    """A program the script runs that cannot be started."""


def _is(path: Path, kind) -> bool:
    """Whether path is there as kind (`stat.S_ISDIR`, `stat.S_ISREG`).

    False only when it is not there; any other failure (a folder that cannot be entered, say)
    raises, where `Path.is_dir()` and `is_file()` would answer False from Python 3.14.
    """
    try:
        return kind(os.stat(path).st_mode)
    except (FileNotFoundError, NotADirectoryError):
        return False


class Tree:
    """The files of the working tree, or of a git ref, read as bytes.

    `reading` names what is being read, for the report of an error nothing else catches.
    """

    def __init__(self, ref: str | None, root: Path = ROOT):
        self.ref = ref
        self.root = root
        self.reading = "--repo"
        if not _is(root, stat.S_ISDIR):
            raise Missing(f"not found: {root}")
        if ref is None:
            os.listdir(root)  # an unreadable folder fails here, as --repo
        else:
            self._git("rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}", what=f"ref {ref}")

    def _git(self, *args: str, what: str) -> bytes:
        try:
            done = subprocess.run(["git", *args], cwd=self.root, check=False, capture_output=True)
        except OSError as e:
            if e.filename != "git":  # not git itself: the folder it runs in (--repo)
                raise
            raise Unrunnable(f"git: {e.strerror or e}") from e
        if done.returncode != 0:
            raise Missing(f"not found: {what}")
        return done.stdout

    def read(self, path: str) -> bytes:
        self.reading = path
        if self.ref is None:
            p = self.root / path
            if not _is(p, stat.S_ISREG):
                raise Missing(f"not found: {path}")
            return p.read_bytes()
        return self._git("show", f"{self.ref}:{path}", what=f"{path} at {self.ref}")

    def py_files(self, folder: str) -> list[str]:
        """The `.py` files under folder, as repository paths; a symbolic link there is refused.

        A folder with no `.py` under it is not found, in the working tree and at a ref alike.
        """
        self.reading = folder
        if self.ref is None:
            base = self.root / folder
            try:
                mode = os.lstat(base).st_mode
            except (FileNotFoundError, NotADirectoryError):
                raise Missing(f"not found: {folder}") from None
            if stat.S_ISLNK(mode):
                raise Malformed(f"symbolic link: {folder}")
            if not stat.S_ISDIR(mode):
                raise Missing(f"not found: {folder}")
            files = []
            # os.walk, not rglob: rglob skips a folder it cannot list, which would count it as 0.
            for here, dirs, names in os.walk(base, onerror=self._unlistable):
                rel = Path(here).relative_to(self.root)
                for n in dirs + names:  # a link to a folder is filed under dirs
                    self.reading = (rel / n).as_posix()  # a failing lstat names the entry
                    if stat.S_ISLNK(os.lstat(self.root / self.reading).st_mode):
                        raise Malformed(f"symbolic link: {self.reading}")
                files += [(rel / n).as_posix() for n in names if n.endswith(".py")]
            if not files:  # no .py under it: absent, as at a ref (git keeps no empty folder)
                raise Missing(f"not found: {folder}")
            return sorted(files)
        out = self._git(
            "ls-tree", "-r", "-z", self.ref, "--", folder, what=f"{folder} at {self.ref}"
        )
        files = []
        for entry in out.decode().split("\0")[:-1]:
            meta, path = entry.split("\t", 1)
            if meta.split(" ", 1)[0] == "120000":  # the mode git gives a symbolic link
                raise Malformed(f"symbolic link: {path}")
            if path.endswith(".py"):
                files.append(path)
        if not files:
            raise Missing(f"not found: {folder} at {self.ref}")
        return files

    def has(self, folder: str) -> bool:
        """Whether folder holds a `.py` file, in the working tree and at a ref alike.

        Git keeps no empty folder, so the script treats a folder with no `.py` under it as absent,
        in both modes; a folder that cannot be listed, or a symbolic link, still raises.
        """
        try:
            return bool(self.py_files(folder))
        except Missing:
            return False

    def _unlistable(self, e: OSError) -> None:
        """Stop the walk at a folder that cannot be listed, naming it."""
        self.reading = Path(e.filename).relative_to(self.root).as_posix()
        raise e


def dependencies(tree: Tree) -> list[str]:
    """Names in [project].dependencies of the root pyproject.toml, without version specifiers."""
    try:
        toml = tomllib.loads(tree.read("pyproject.toml").decode())
    except (UnicodeDecodeError, tomllib.TOMLDecodeError) as e:
        raise Malformed(f"malformed: pyproject.toml: {e}") from e
    if "project" not in toml:
        raise Missing("not found: [project] in pyproject.toml")
    project = toml["project"]
    if not isinstance(project, dict):
        raise Malformed("malformed: pyproject.toml: [project] is not a table")
    deps = project.get("dependencies", [])
    if not isinstance(deps, list) or not all(isinstance(d, str) for d in deps):
        raise Malformed(
            "malformed: pyproject.toml: [project].dependencies is not a list of strings"
        )
    names = []
    for d in deps:
        name = NAME.match(d)
        if name is None:
            raise Malformed(
                f"malformed: pyproject.toml: dependency {d!r} does not begin with a name"
            )
        names.append(name.group(0))
    return names


def part(path: str) -> str | None:
    """The outside-core part a `.py` file of the core folder is in (a folder or a module), else None."""
    first = path.removeprefix(f"{CORE}/").split("/")[0].removesuffix(".py")
    return first if first in OUTSIDE_CORE else None


def count(tree: Tree) -> dict:
    present = tree.has(CORE)  # no `.py` under it: no core yet, at a ref as in the tree
    lines = {f: tree.read(f).count(b"\n") for f in tree.py_files(CORE)} if present else {}
    parts = {p: sum(n for f, n in lines.items() if part(f) == p) for p in OUTSIDE_CORE}
    return {
        "ref": tree.ref,
        "core_present": present,
        "core_lines": sum(lines.values()),
        "thin_core_lines": sum(lines.values()) - sum(parts.values()),
        "outside_core_lines": parts,
        "limit_lines": LIMIT_LINES,
        "dependencies": dependencies(tree),
    }


def render(data: dict) -> str:
    out = [
        f"ref {data['ref'] or 'working tree'}",
        f"core_lines {data['core_lines']}",
        f"thin_core_lines {data['thin_core_lines']} of {data['limit_lines']}",
        *(
            f"outside_core_lines {name} {n} of {data['limit_lines']}"
            for name, n in data["outside_core_lines"].items()
        ),
        f"limit_lines {data['limit_lines']}",
        "dependencies " + " ".join(data["dependencies"]),
    ]
    if not data["core_present"]:
        out.append(f"no core yet: no .py under {CORE}")
    return "\n".join(out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--ref", help="a git ref to read instead of the working tree")
    ap.add_argument("--json", action="store_true", help="print JSON")
    ap.add_argument("--repo", type=Path, default=ROOT, help="the repository (default: this one)")
    ns = ap.parse_args(argv)
    tree = None
    try:
        tree = Tree(ns.ref, ns.repo.resolve())
        data = count(tree)
    except (Missing, Malformed, Unrunnable) as e:
        print(f"count_core: {e}", file=sys.stderr)
        return 1
    except (OSError, RuntimeError, ValueError, TypeError, AttributeError) as e:
        # The backstop: no input prints a traceback.
        part = tree.reading if tree is not None else "--repo"
        message = (e.strerror if isinstance(e, OSError) else None) or str(e) or type(e).__name__
        print(f"count_core: {part}: {message}", file=sys.stderr)
        return 1
    print(json.dumps(data, indent=2) if ns.json else render(data))
    return 0


if __name__ == "__main__":
    sys.exit(main())
