"""The parent differential: the tool a unit that judges the KIND of what a public entry is handed uses BEFORE
it writes its fix (PM rule, 23 Dec: four units narrowed legitimate input; the parent is the oracle).

    python differential.py --repo <git repo> --parent <rev> --head <worktree> --python <venv python> --cases cases.py

`cases.py` (run with the head's worktree as the working directory) defines `CASES: dict[str, callable]`: each callable runs one public call with one shape of value and
returns its result (or raises). The child's path holds, after the sources, the cases file's own folder and the
folders the head's pyproject.toml names in pytest's `pythonpath` (a kit beside the cases file is imported by its
plain name, and no test module edits sys.path at import). A cases file that reads files of its own defines
`write_scratch(folder)` and `SCRATCH`: the child gives it a temporary folder of its own before any case runs. The tool runs the same cases twice, each in its own process: once on a REAL scratch
copy of the parent (`git archive <rev> src packages`, PYTHONPATH on it) and once on the head's `src` (PYTHONPATH),
checks that `byoo` was imported from the intended place (a worktree venv has an EDITABLE install of its own tree:
an unchecked PYTHONPATH can silently run the head twice), and prints every case whose outcome differs.

An outcome is `("ok", <repr of a plain result>)` or `("raised", <class name>)`; a refusal object is written by its
`kind` and `cause` (see `outcome` in `cases.py` of the example). Write the shape matrix FIRST: every kind of value
the entry could be handed by an honest caller (the parent's accepted shapes: iterables, duck objects with
instance-attribute methods, pairs, falsy values, str kinds, subclasses of the standard kinds) and the hostile ones;
the accept-tests of the unit are the cases the parent ACCEPTED, and they must fail at the head before the fix.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

RUNNER = r"""
import importlib.util, json, pathlib, sys, tempfile
spec = importlib.util.spec_from_file_location("cases", sys.argv[1]); m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
import byoo
out = {"__byoo_file__": byoo.__file__}
with tempfile.TemporaryDirectory() as scratch:
    if hasattr(m, "write_scratch"):
        m.write_scratch(pathlib.Path(scratch))
        m.SCRATCH = pathlib.Path(scratch)
    for name, call in m.CASES.items():
        try:
            out[name] = ["ok", repr(call())]
        except BaseException as e:
            out[name] = ["raised", type(e).__name__]
json.dump(out, sys.stdout)
"""


def child_folders(cases: str, cwd: str) -> list[str]:
    """The cases file's folder, then the folders of pytest's `pythonpath` in `cwd`'s pyproject.toml."""
    project = Path(cwd, "pyproject.toml")
    named = []
    if project.is_file():
        ini = tomllib.loads(project.read_text(encoding="utf-8")).get("tool", {}).get("pytest", {})
        named = ini.get("ini_options", {}).get("pythonpath", [])
    return [str(Path(cases).resolve().parent), *(str(Path(cwd, folder)) for folder in named)]


def run_side(python: str, paths: list[str], cases: str, cwd: str) -> dict:
    path = os.pathsep.join([*paths, *child_folders(cases, cwd)])
    env = dict(os.environ, PYTHONPATH=path, PYTHONDONTWRITEBYTECODE="1")
    done = subprocess.run(
        [python, "-c", RUNNER, cases],
        env=env,
        capture_output=True,
        text=True,
        timeout=600,
        cwd=cwd,
        check=False,
    )
    if done.returncode != 0:
        sys.exit(f"a side failed: {done.stderr[-800:]}")
    return json.loads(done.stdout)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--parent", required=True)
    ap.add_argument("--head", required=True, help="the head's worktree")
    ap.add_argument("--python", required=True)
    ap.add_argument("--cases", required=True)
    a = ap.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        arc = subprocess.run(
            ["git", "-C", a.repo, "archive", a.parent, "src", "packages"],
            capture_output=True,
            check=True,
        )
        subprocess.run(["tar", "-x", "-C", tmp], input=arc.stdout, check=True)
        parent_paths = [f"{tmp}/src", *sorted(str(p) for p in Path(tmp, "packages").glob("*/src"))]
        head_paths = [
            f"{a.head}/src",
            *sorted(str(p) for p in Path(a.head, "packages").glob("*/src")),
        ]
        cases = str(Path(a.cases).resolve())
        parent = run_side(a.python, parent_paths, cases, a.head)
        head = run_side(a.python, head_paths, cases, a.head)
    if not parent["__byoo_file__"].startswith(tmp) or not head["__byoo_file__"].startswith(a.head):
        sys.exit(f"wrong import: parent {parent['__byoo_file__']} head {head['__byoo_file__']}")
    diff = [
        (k, parent[k], head[k]) for k in parent if k != "__byoo_file__" and parent[k] != head.get(k)
    ]
    print(f"{len(parent) - 1} cases, {len(diff)} differ")
    for k, p, h in diff:
        print(f"  {k}: parent {p} -> head {h}")


if __name__ == "__main__":
    main()
