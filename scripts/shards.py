"""The test shards: the one list that the sharded gate (scripts/gate-shards.sh) and CI (.github/workflows/ci.yml) read.

Each shard is one pytest process: its paths, and the paths it leaves out (`--ignore`, which applies to
every path of the run). Every test file under tests/ is in exactly one shard; a new test file or
directory that no shard names fails `check`, so adding one means naming it here.

    python scripts/shards.py names               the shard names, one per line, in order
    python scripts/shards.py args NAME           the shard's pytest arguments, one per line
    python scripts/shards.py check               every test file in exactly one shard (paths only)
    python scripts/shards.py coverage [--omit N] the union of the shards' collected ids equals the whole
                                                 collection, duplicates counted (needs pytest)

Standard library only, so that `check`, `names` and `args` run under any python3.
"""

from __future__ import annotations

import argparse
import fnmatch
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

SHARDS: dict[str, dict[str, list[str]]] = {
    # About 40 tests that each fan out over a process pool.
    "s1-locality": {"paths": ["tests/domain/test_locality.py"], "ignore": []},
    "s2-domain": {
        "paths": ["tests/domain", "tests/ant", "tests/factors", "tests/coupling"],
        "ignore": ["tests/domain/test_locality.py"],
    },
    "s3-surface": {"paths": ["tests/surface"], "ignore": []},
    # Its own shard: the surface registers drivers and hostile values in the registry it reads, and
    # after tests/surface in one process it outgrew the memory watchdog (6 GB).
    "s3b-bounded": {"paths": ["tests/test_bounded_everywhere.py"], "ignore": []},
    "s4-rest": {
        "paths": [
            "tests/agentic",
            "tests/architecture",
            "tests/assembly",
            "tests/close",
            "tests/glossary",
            "tests/guide",
            "tests/mechanics",
            "tests/pairings",
            "tests/process",
            "tests/records",
            "tests/registry",
            "tests/release",
            "tests/scat_records",
            "tests/shown",
            "tests/step",
            "tests/support",
            "tests/tiers",
            "tests/use_path",
            "tests/user_testing",
            "tests/test_bounded_marker_pins.py",
            "tests/test_check_refs_sh.py",
            "tests/test_check_sh.py",
            "tests/test_check_sh_full_env.py",
            "tests/test_check_vocabulary.py",
            "tests/test_ci_shards.py",
            "tests/test_export_deterministic.py",
            "tests/test_gate_guard_lock.py",
            "tests/test_import_alone.py",
            "tests/test_module_state_given_back.py",
            "tests/test_root_missing_attribute_bounded.py",
            "tests/test_smoke.py",
            "tests/test_stakeholder_guard_data_files.py",
            "tests/test_unique_test_basenames.py",
        ],
        "ignore": [],
    },
}

TEST_FILE_PATTERNS = ("test_*.py", "*_test.py")  # pytest's default python_files
SKIP_DIRS = ("__pycache__", ".*", "build", "dist", "node_modules", "venv", "*.egg")  # norecursedirs


def names(table=SHARDS) -> list[str]:
    return list(table)


def args(name: str, table=SHARDS) -> list[str]:
    shard = table[name]
    return [f"--ignore={p}" for p in shard.get("ignore", [])] + list(shard["paths"])


def test_files(root) -> list[str]:
    """Every file under tests/ that pytest collects as a test module, as a path relative to root."""
    root = Path(root)
    found = []
    for p in sorted((root / "tests").rglob("*.py")):
        rel = p.relative_to(root)
        if any(fnmatch.fnmatch(part, pat) for part in rel.parts[:-1] for pat in SKIP_DIRS):
            continue
        if any(fnmatch.fnmatch(p.name, pat) for pat in TEST_FILE_PATTERNS):
            found.append(rel.as_posix())
    return found


def _under(rel: str, path: str) -> bool:
    return rel == path or rel.startswith(path.rstrip("/") + "/")


def check(root, table=SHARDS) -> list[str]:
    """Every test file in exactly one shard, and every path a shard names exists. [] when it holds."""
    root = Path(root)
    problems = []
    for name, shard in table.items():
        for path in [*shard["paths"], *shard.get("ignore", [])]:
            if not (root / path).exists():
                problems.append(f"{name}: {path} does not exist")
    for rel in test_files(root):
        owners = [
            name
            for name, shard in table.items()
            if any(_under(rel, p) for p in shard["paths"])
            and not any(_under(rel, p) for p in shard.get("ignore", []))
        ]
        if not owners:
            problems.append(f"{rel}: in no shard (name it in scripts/shards.py)")
        elif len(owners) > 1:
            problems.append(f"{rel}: in {len(owners)} shards ({', '.join(owners)})")
    return problems


def collect(root, argv: list[str]) -> tuple[int, list[str], str]:
    """pytest --collect-only over argv from root: (exit status, the test ids, the whole output)."""
    r = subprocess.run(
        [sys.executable, "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider", *argv],
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
    )
    ids = []
    for line in r.stdout.splitlines():
        if not line.strip():
            break  # the ids end at the first blank line; warnings and the count follow
        if "::" in line and not line[0].isspace():
            ids.append(line)
    return r.returncode, ids, r.stdout + r.stderr


def coverage(root, table=SHARDS, omit=()) -> tuple[bool, list[str]]:
    """The union of the shards' collected ids (one collection per shard) equals the whole collection
    of tests/, each id exactly once. `omit` leaves shards out (the planted miss of the tests)."""
    report = []
    ok = True
    rc, whole, out = collect(root, ["tests"])
    if rc != 0:
        return False, [f"collecting tests/ failed (exit {rc}):", *out.splitlines()[-20:]]
    union: Counter[str] = Counter()
    for name in table:
        if name in omit:
            report.append(f"{name}: left out")
            continue
        rc, ids, out = collect(root, args(name, table))
        report.append(f"{name}: {len(ids)} ids (exit {rc})")
        if rc != 0:
            ok = False
            report.extend(out.splitlines()[-20:])
        union.update(ids)
    want = Counter(whole)
    missing = sorted((want - union).elements())
    extra = sorted((union - want).elements())
    if missing or extra:
        ok = False
        report.append(
            f"coverage: DIFFERS: {len(missing)} ids in no shard, {len(extra)} extra or twice"
        )
        report.extend(f"  in no shard: {i}" for i in missing[:50])
        report.extend(f"  extra or twice: {i}" for i in extra[:50])
    elif ok:
        report.append(f"coverage: the shards' test ids equal the whole tree's ({len(whole)} ids)")
    return ok, report


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("names")
    a = sub.add_parser("args")
    a.add_argument("name")
    sub.add_parser("check")
    c = sub.add_parser("coverage")
    c.add_argument("--omit", action="append", default=[], metavar="NAME")
    ns = ap.parse_args(argv)
    if ns.cmd == "names":
        print("\n".join(names()))
    elif ns.cmd == "args":
        if ns.name not in SHARDS:
            print(f"shards.py: no shard {ns.name!r} (shards: {' '.join(names())})", file=sys.stderr)
            return 2
        print("\n".join(args(ns.name)))
    elif ns.cmd == "check":
        problems = check(ROOT)
        for p in problems:
            print(p, file=sys.stderr)
        if problems:
            return 1
        print(f"shards: {len(test_files(ROOT))} test files, each in exactly one of {len(SHARDS)}")
    elif ns.cmd == "coverage":
        unknown = [n for n in ns.omit if n not in SHARDS]
        if unknown:
            print(f"shards.py: no shard {' '.join(unknown)}", file=sys.stderr)
            return 2
        problems = check(ROOT)
        for p in problems:
            print(p)
        ok, report = coverage(ROOT, omit=ns.omit)
        print("\n".join(report))
        return 0 if ok and not problems else 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
