"""The conformance suite's frame (WP41, D-5): the registry of every contract clause, and its checks.

``registry.yaml`` holds one entry per clause of the eighteen contracts. Each check here is a function shown failing on
a planted case, then run on the real registry:

- every clause has exactly one entry, at its contract's current Version (R-6);
- each status is well formed: passing names its tests, failing the package that closes it, not runnable here the
  phase that runs it and the reason, and every entry its subject (R-7); a passing entry against ``spec`` names the
  package that moves it to ``base``, and one against ``base`` names none (WP42, default 5);
- each named test is collected, a passing entry's test files cite its clause, and every failing clause with no test
  yet, and every clause not runnable here, has its placeholder (R-7, R-8);
- the strict-xfail marks already written agree with a failing entry, or with a passing ``base`` entry's
  ``spec_lag``, the ``spec/`` tests that stay strict-xfail as the record of ``spec/``'s lag (default 7).

The clause ids and Versions are read from the contracts with ``trade_study_checks``' ``contracts``, and a file's cited
ids with its ``expand``, so that ``C-K1.3 to C-K1.5`` cites C-K1.4.
"""

from __future__ import annotations

import ast
import importlib.util
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
REGISTRY = ROOT / "tests" / "conformance" / "registry.yaml"
PLACEHOLDERS = "tests/conformance/test_conformance_clauses.py"
PACKAGES = tuple(f"WP{n}" for n in range(42, 50))
PHASES = ("phase 5", "phase 6", "phase 7", "custodian")
SUBJECTS = ("spec", "base")
"""Every entry's subject at WP41 was ``spec`` (default 8); a package that builds a clause in ``src/byoo`` moves it to
``base`` (WP42, default 5)."""
COMMON = {"id", "version", "status", "subject", "n6"}
FIELDS = {"passing": {"tests"}, "failing": {"closes"}, "not runnable": {"phase", "reason"}}
OPTIONAL = {"failing": {"tests"}, "passing": {"closes", "spec_lag"}}
"""A passing entry's ``closes`` is its subject's: named against ``spec``, never against ``base`` (the rule by
subject, in ``status_problems``); ``spec_lag`` is ``base``'s only."""
XFAILED = (
    "tests/contract_examples/test_contract_potentials.py",
    "tests/physical/test_physical_staleness_limits.py",
)


def _trade_study_checks():
    path = ROOT / "tests" / "scripts" / "trade_study_checks.py"
    spec = importlib.util.spec_from_file_location("trade_study_checks", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


CHECKS = _trade_study_checks()


def entries() -> list[dict]:
    return yaml.safe_load(REGISTRY.read_text(encoding="utf-8"))["clauses"]


def clause_problems(rows: list[dict], have: dict[str, dict]) -> list[str]:
    """R-6: exactly one entry per clause id of the contracts, each at its contract's current Version."""
    versions = {i: c["version"] for c in have.values() for i in c["invariants"]}
    count = Counter(r.get("id") for r in rows)
    problems = [f"{i}: no entry" for i in sorted(set(versions) - set(count))]
    problems += [f"{i}: not a clause" for i in sorted(set(count) - set(versions), key=str)]
    problems += [f"{i}: {n} entries" for i, n in sorted(count.items(), key=str) if n > 1]
    return problems + [
        f"{r['id']}: at Version {r.get('version')!r}, its contract at {versions[r['id']]!r}"
        for r in rows
        if r.get("id") in versions and r.get("version") != versions[r["id"]]
    ]


def status_problems(row: dict) -> list[str]:
    """R-7: the status is one of three, with its own fields and no other status's, and the subject is named."""
    cid, status = row.get("id"), row.get("status")
    if status not in FIELDS:
        return [f"{cid}: status {status!r} is none of {sorted(FIELDS)}"]
    keys, own = set(row), COMMON | FIELDS[status]
    problems = [f"{cid}: {status} with no {k}" for k in sorted(own - keys)]
    problems += [
        f"{cid}: {status} with {k}" for k in sorted(keys - own - OPTIONAL.get(status, set()))
    ]
    tests = row.get("tests") or []
    if status == "passing" and not tests:
        problems.append(f"{cid}: passing names no test")
    problems += [
        f"{cid}: {t!r} is not a test under tests/"
        for t in [*tests, *(row.get("spec_lag") or [])]
        if not re.fullmatch(r"tests/[\w/]+\.py::\w+", str(t))
    ]
    closed = status == "failing" or (status == "passing" and row.get("subject") == "spec")
    if closed and row.get("closes") not in PACKAGES:
        problems.append(f"{cid}: closed by {row.get('closes')!r}, not one of WP42 to WP49")
    if status == "passing" and row.get("subject") == "base":
        problems += [f"{cid}: passing against base with closes"] * ("closes" in row)
    elif status == "passing":
        problems += [f"{cid}: passing against {row.get('subject')!r} with spec_lag"] * (
            "spec_lag" in row
        )
    if status == "not runnable" and row.get("phase") not in PHASES:
        problems.append(f"{cid}: run by {row.get('phase')!r}, none of {PHASES}")
    if status == "not runnable" and not str(row.get("reason") or "").strip():
        problems.append(f"{cid}: not runnable with no reason")
    if row.get("subject") not in SUBJECTS:
        problems.append(f"{cid}: subject {row.get('subject')!r}, not one of {SUBJECTS}")
    return problems


def placeheld(rows: list[dict]) -> set[str]:
    """The clauses a placeholder stands for: each failing with no test yet, and each not runnable here."""
    return {
        r["id"]
        for r in rows
        if r.get("status") == "not runnable"
        or (r.get("status") == "failing" and not r.get("tests"))
    }


def uncollected(rows: list[dict], found: set[str]) -> list[str]:
    """R-7, R-8: each named test, and each clause's placeholder, is among the collected node ids."""
    bare = {n.split("[")[0] for n in found}
    problems = [
        f"{r['id']}: {t} not collected" for r in rows for t in r.get("tests", []) if t not in bare
    ]
    return problems + [
        f"{i}: no placeholder"
        for i in sorted(placeheld(rows))
        if f"{PLACEHOLDERS}::test_clause[{i}]" not in found
    ]


def collected(rows: list[dict]) -> set[str]:
    files = sorted({t.split("::")[0] for r in rows for t in r.get("tests", [])} | {PLACEHOLDERS})
    run = [sys.executable, "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider", *files]
    out = subprocess.run(run, cwd=ROOT, capture_output=True, text=True, check=False)
    return {line for line in out.stdout.splitlines() if line.startswith("tests/") and "::" in line}


def uncited(rows: list[dict], read=lambda f: (ROOT / f).read_text(encoding="utf-8")) -> list[str]:
    """R-8's aid: each file a passing entry's tests are in cites the clause, a run of ids read as ``expand`` reads it."""
    return [
        f"{r['id']}: {f} does not cite it"
        for r in rows
        if r.get("status") == "passing"
        for f in sorted({t.split("::")[0] for t in r["tests"]})
        if r["id"] not in CHECKS.expand(read(f))
    ]


def strict_xfails(path: str, text: str) -> set[str]:
    """The tests of a file marked ``xfail(strict=True)``, directly or through a module-level name bound to the mark."""

    def strict(node) -> bool:
        return (
            isinstance(node, ast.Call)
            and ast.unparse(node.func).endswith("xfail")
            and any(
                k.arg == "strict" and getattr(k.value, "value", None) is True for k in node.keywords
            )
        )

    tree = ast.parse(text)
    names = {
        t.id
        for n in tree.body
        if isinstance(n, ast.Assign) and strict(n.value)
        for t in n.targets
        if isinstance(t, ast.Name)
    }
    return {
        f"{path}::{n.name}"
        for n in tree.body
        if isinstance(n, ast.FunctionDef)
        and any(strict(d) or (isinstance(d, ast.Name) and d.id in names) for d in n.decorator_list)
    }


def disagreements(rows: list[dict], marked: set[str]) -> list[str]:
    """Default 7: every strict-xfail mark already written is on a test a failing entry names, or a passing ``base``
    entry names in its ``spec_lag`` (WP42, default 5)."""
    failing = {t for r in rows if r.get("status") == "failing" for t in r.get("tests", [])}
    lag = {
        t
        for r in rows
        if r.get("status") == "passing" and r.get("subject") == "base"
        for t in r.get("spec_lag", [])
    }
    return [
        f"{t}: strict-xfail, and no failing entry names it" for t in sorted(marked - failing - lag)
    ] + [f"{t}: in spec_lag, and not strict-xfail" for t in sorted(lag - marked)]


# --- R-6 -------------------------------------------------------------------------------------------------------

HAVE = {"C-P1": {"version": "0.8", "invariants": {"C-P1.1", "C-P1.2"}}}
ONE = {"version": "0.8", "status": "failing", "closes": "WP42", "subject": "spec", "n6": None}
GOOD = [{"id": "C-P1.1", **ONE}, {"id": "C-P1.2", **ONE}]


@pytest.mark.parametrize(
    "rows, found",
    [
        (GOOD[:1], "C-P1.2: no entry"),
        ([*GOOD, {"id": "C-P1.3", **ONE}], "C-P1.3: not a clause"),
        ([*GOOD, GOOD[1]], "C-P1.2: 2 entries"),
        (
            [GOOD[0], {**GOOD[1], "version": "0.7"}],
            "C-P1.2: at Version '0.7', its contract at '0.8'",
        ),
    ],
    ids=["missing", "extra", "twice", "stale Version"],
)
def test_a_planted_missing_extra_repeated_or_stale_entry_fails(rows, found):
    assert clause_problems(GOOD, HAVE) == []
    assert clause_problems(rows, HAVE) == [found]


def test_the_registry_holds_every_clause_once_at_its_contracts_version():
    assert clause_problems(entries(), CHECKS.contracts(ROOT)) == []


# --- R-7 -------------------------------------------------------------------------------------------------------

T = "tests/logical/test_logical_core.py::test_x"
PASSING = {
    "id": "C-P1.1",
    "version": "0.8",
    "status": "passing",
    "tests": [T],
    "subject": "base",
    "n6": None,
}
PASSING_SPEC = {**PASSING, "subject": "spec", "closes": "WP45"}
NOT_RUN = {**PASSING, "status": "not runnable", "phase": "phase 5", "reason": "why"}
del NOT_RUN["tests"]


@pytest.mark.parametrize(
    "row",
    [
        {**ONE, "status": "passed"},
        {**PASSING, "tests": []},
        {**PASSING, "tests": ["src/byoo/x.py::test_x"]},
        {**PASSING, "closes": "WP42"},
        {**PASSING, "spec_lag": ["src/byoo/x.py::test_x"]},
        {**PASSING, "subject": "spec"},
        {**PASSING_SPEC, "closes": "WP41"},
        {**PASSING_SPEC, "spec_lag": [T]},
        {k: v for k, v in ONE.items() if k != "closes"},
        {**ONE, "closes": "WP41"},
        {**ONE, "phase": "phase 5"},
        {k: v for k, v in NOT_RUN.items() if k != "phase"},
        {**NOT_RUN, "phase": "phase 4"},
        {**NOT_RUN, "reason": " "},
        {**ONE, "subject": "src"},
        {k: v for k, v in ONE.items() if k != "n6"},
    ],
    ids=[
        "unknown status",
        "passing with no test",
        "passing with a test outside tests",
        "passing against base with a closing package",
        "passing against base with a lag outside tests",
        "passing against spec with no closing package",
        "passing against spec closed outside phase 4",
        "passing against spec with a lag",
        "failing with no package",
        "failing closed outside phase 4",
        "failing with a phase",
        "not runnable with no phase",
        "not runnable in phase 4",
        "not runnable with no reason",
        "an unknown subject",
        "no N6 field",
    ],
)
def test_a_planted_malformed_entry_of_each_kind_fails(row):
    goods = (
        PASSING,
        {**PASSING, "spec_lag": [T]},
        PASSING_SPEC,
        {"id": "C-P1.1", **ONE, "tests": [T]},
    )
    for good in (*goods, NOT_RUN):
        assert status_problems(good) == []
    assert status_problems(row)


def test_each_status_in_the_registry_is_well_formed():
    assert [p for r in entries() for p in status_problems(r)] == []


# --- R-7, R-8: collected, cited, placeheld ---------------------------------------------------------------------


def test_a_planted_test_not_collected_and_a_clause_with_no_placeholder_each_fail():
    found = {T, f"{PLACEHOLDERS}::test_clause[C-P1.1]"}
    assert uncollected([PASSING, {"id": "C-P1.1", **ONE}], found) == []
    assert uncollected([{**PASSING, "tests": [T + "y"]}], found) == [f"C-P1.1: {T}y not collected"]
    assert uncollected([{"id": "C-P1.2", **ONE}], found) == ["C-P1.2: no placeholder"]


def test_each_named_test_and_each_placeholder_is_collected():
    rows = entries()
    assert uncollected(rows, collected(rows)) == []


def test_a_planted_passing_entry_whose_file_does_not_cite_its_clause_fails():
    assert uncited([PASSING], lambda f: "C-P1.1 to C-P1.3") == []
    assert uncited([PASSING], lambda f: "C-P1.2 to C-P1.3, C-P1.10") == [
        f"C-P1.1: {T.split('::')[0]} does not cite it"
    ]


def test_each_passing_entrys_test_files_cite_its_clause():
    assert uncited(entries()) == []


# --- default 7 -------------------------------------------------------------------------------------------------

PLANTED = """
import pytest
LATER = pytest.mark.xfail(strict=True, reason="x")
@LATER
def test_a(): ...
@pytest.mark.xfail(strict=True, raises=TypeError)
def test_b(): ...
@pytest.mark.xfail(reason="not strict")
def test_c(): ...
"""


def test_a_planted_strict_xfail_with_no_failing_entry_fails():
    marked = strict_xfails("tests/x.py", PLANTED)
    assert marked == {"tests/x.py::test_a", "tests/x.py::test_b"}
    named = {**ONE, "id": "C-P1.1", "tests": ["tests/x.py::test_a", "tests/x.py::test_b"]}
    assert disagreements([named], marked) == []
    assert disagreements([{**named, "tests": ["tests/x.py::test_a"]}], marked) == [
        "tests/x.py::test_b: strict-xfail, and no failing entry names it"
    ]
    lag = {**PASSING, "spec_lag": ["tests/x.py::test_b"]}
    assert disagreements([{**named, "tests": ["tests/x.py::test_a"]}, lag], marked) == []
    assert disagreements([named, {**PASSING, "spec_lag": ["tests/x.py::test_c"]}], marked) == [
        "tests/x.py::test_c: in spec_lag, and not strict-xfail"
    ]
    assert disagreements(
        [{**named, "tests": ["tests/x.py::test_a"]}, {**lag, "subject": "spec"}], marked
    )


def test_each_strict_xfail_already_written_agrees_with_a_failing_entry():
    marked = set().union(
        *(strict_xfails(f, (ROOT / f).read_text(encoding="utf-8")) for f in XFAILED)
    )
    assert len(marked) == 8
    assert disagreements(entries(), marked) == []


SHARED = """clauses:
  - {id: C-K7.4, status: failing, closes: WP45, tests: [tests/test_shared.py::test_shared], subject: spec}
  - {id: C-K7.6, status: passing, tests: [tests/test_shared.py::test_shared], subject: spec}
"""


def test_a_planted_passing_test_a_failing_entry_also_names_runs_strict_xfail_and_turns_the_run_red(
    tmp_path,
):
    (tmp_path / "tests" / "conformance").mkdir(parents=True)
    (tmp_path / "tests" / "conftest.py").write_text(
        (ROOT / "tests" / "conftest.py").read_text(encoding="utf-8"), encoding="utf-8"
    )
    (tmp_path / "tests" / "conformance" / "registry.yaml").write_text(SHARED, encoding="utf-8")
    (tmp_path / "tests" / "test_shared.py").write_text("def test_shared():\n    pass\n")
    run = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-m", "conformance"]
    done = subprocess.run(
        [*run, "--rootdir", tmp_path, "tests"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )
    assert done.returncode == 1 and "[XPASS(strict)]" in done.stdout, done.stdout[-2000:]
