"""R-25: every element WP5c builds or checks is named by a test, and each new module of WP5c states in its
docstring the elements it holds. The element list is read from the row R-25 of the scope of work, never
copied here; a missing id fails.

A test names an element in its function name (`test_cc3_...`, `test_rr48_...`) or in its docstring (a line
`Elements: CC-3, CC-4`). A range written in a docstring ("AX-8 to AX-14") names the ends only. Every test
file under `tests/` counts, this one excepted. Reasons of assembly (RR) must be named by a function name:
R-17 and R-18 say "one test per RR".

What the module check can say, and what it cannot. The scope lists elements per module nowhere: the blast
radius table names paths and what they hold in words. So each new module is held only to this: its docstring
names at least one element, and each id it names exists in `docs/contracts`. The one place the scope does
list ids against files is the row of unit U2 of the unit split (the form and evaluator of coupling, four
modules): there the docstrings of those modules together must name every id of that row, read from the row.
SCAT's `coupling.py` and `pairing.py` are held to the first rule too. `scat_tools/tiers.py` is not a module
of WP5c (it is SCAT's own, older, and unrelated to PC-28).

CC-7 is named by the tests with the part of it each exercises: (a) reading the status on each check, (b) under
a substituted status, (d) the report of a finding. CC-7 (c), the trial copy of an action, belongs to PC-30 and
PC-31 (WP5f, `WP5c-scope-of-work.md` OD4): no test here exercises it and none claims it.
"""

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCOPE = ROOT / "work-packages" / "WP5c-scope-of-work.md"
TESTS = ROOT / "tests"
SRC = ROOT / "src" / "byoo"
MODULES = [
    *sorted((SRC / "coupling").glob("*.py")),
    *sorted((SRC / "tiers").glob("*.py")),
    *sorted((SRC / "assembly").glob("*.py")),
    SRC / "domain" / "completeness.py",
    ROOT / "packages" / "scat-tools" / "src" / "scat_tools" / "coupling.py",
    ROOT / "packages" / "scat-tools" / "src" / "scat_tools" / "pairing.py",
]

_ID = re.compile(r"\b(CC|PC|DC|AX|RR)-(\d+)(?: to (?:(?:CC|PC|DC|AX|RR)-)?(\d+))?")


def _row(name: str) -> str:
    text = SCOPE.read_text()
    return next(line for line in text.splitlines() if line.startswith(f"| {name} "))


def _expand(text: str) -> set[str]:
    """The ids `text` names, with ranges ("CC-1 to CC-5") expanded."""
    ids: set[str] = set()
    for prefix, lo, hi in _ID.findall(text):
        ids |= {f"{prefix}-{n}" for n in range(int(lo), int(hi or lo) + 1)}
    return ids


def elements() -> set[str]:
    """The ids of the parenthesis of R-25, ranges ("AX-7 to AX-20") expanded, the ids after "except" removed."""
    inside = re.search(
        r"Every element built or checked here \((.*?)\) is named by", _row("R-25")
    ).group(1)
    wanted, _, excepted = inside.partition(" except ")
    ids: set[str] = set()
    for prefix, lo, hi in _ID.findall(wanted):
        ids |= {f"{prefix}-{n}" for n in range(int(lo), int(hi or lo) + 1)}
    for prefix, lo, hi in _ID.findall(excepted):
        ids -= {f"{prefix}-{n}" for n in range(int(lo), int(hi or lo) + 1)}
    return ids


def _order(ident: str) -> tuple[str, int]:
    prefix, number = ident.split("-")
    return prefix, int(number)


def _tests() -> list[tuple[str, str]]:
    """(function name, docstring) of every test function under `tests/`, this file excepted."""
    found = []
    for path in sorted(TESTS.rglob("*.py")):
        if path == Path(__file__).resolve():
            continue
        for node in ast.walk(ast.parse(path.read_text())):
            if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef) and node.name.startswith(
                "test"
            ):
                found.append((node.name, ast.get_docstring(node) or ""))
    return found


def _named(ident: str, text: str) -> bool:
    """Whether `text` names `ident` (CC-3 or RR-48), written with or without the hyphen, any case."""
    prefix, number = ident.split("-")
    return re.search(rf"(?<![a-z]){prefix}-?{number}(?!\d)", text, re.IGNORECASE) is not None


def test_trace_the_list_is_read_from_the_scope():
    ids = elements()
    # WP5c is approved and landed, so its element list is frozen: the literals below are its R-25 row (no ledger line).
    assert {f"CC-{n}" for n in range(1, 11)} <= ids
    assert {"PC-19", "PC-28", "PC-29", "DC-11"} <= ids
    assert {f"AX-{n}" for n in range(7, 21)} <= ids
    assert {f"RR-{n}" for n in range(26, 71)} - {"RR-23"} == {i for i in ids if i.startswith("RR-")}
    assert "RR-23" not in ids and "PC-26" not in ids and "AX-6" not in ids
    assert len(ids) == 10 + 4 + 14 + 45


def test_trace_every_element_is_named_by_a_test():
    tests = _tests()
    missing = sorted(
        (e for e in elements() if not any(_named(e, f"{n} {d}") for n, d in tests)), key=_order
    )
    assert not missing, f"no test names {missing}"


def test_trace_every_assembly_reason_is_named_by_a_test_function():
    names = [n for n, _ in _tests()]
    missing = sorted(
        (e for e in elements() if e.startswith("RR-") and not any(_named(e, n) for n in names)),
        key=_order,
    )
    assert not missing, f"no test function is named for {missing}"


def test_trace_a_missing_id_is_seen():
    """The check is live: an id that no test names is reported as missing."""
    assert not any(_named("CC-99", f"{n} {d}") for n, d in _tests())
    assert not any(_named("RR-99", n) for n, _ in _tests())
    assert _named("CC-3", "test_cc3_x") and not _named("CC-3", "test_cc30_x")
    assert _named("PC-28", "Elements: PC-28") and not _named("PC-28", "SPC-28")


def test_trace_each_new_module_states_its_elements():
    bare = [
        str(path.relative_to(ROOT))
        for path in MODULES
        if not _ID.search(ast.get_docstring(ast.parse(path.read_text())) or "")
    ]
    assert not bare, f"the docstring names no element: {bare}"


def test_trace_the_module_docstrings_name_only_elements_of_the_list_or_the_contracts():
    """An id in a module docstring is an id of the contracts, not a typo."""
    known = set()
    for contract in (ROOT / "docs" / "contracts").glob("*.md"):
        known |= {
            f"{p}-{n}" for p, n in re.findall(r"\b(CC|PC|DC|AX|RR)-(\d+)\b", contract.read_text())
        }
    assert known, "no element ids read from docs/contracts"
    for path in MODULES:
        doc = ast.get_docstring(ast.parse(path.read_text())) or ""
        for prefix, lo, hi in _ID.findall(doc):
            for n in range(int(lo), int(hi or lo) + 1):
                assert f"{prefix}-{n}" in known, (
                    f"{path.name} names {prefix}-{n}, which no contract has"
                )


def test_trace_the_modules_of_unit_u2_together_name_the_ids_of_its_row():
    """The one row of the scope that lists ids against modules: U2, the coupling form and evaluator."""
    cells = [c.strip() for c in _row("U2").split("|")]
    wanted = _expand(cells[3])
    files = re.search(r"`(src/byoo/coupling/)\{([^}]*)\}\.py`", cells[4])
    paths = [ROOT / f"{files.group(1)}{name}.py" for name in files.group(2).split(",")]
    assert wanted == {f"CC-{n}" for n in (1, 2, 3, 4, 5, 7, 8, 9)}
    assert [p.stem for p in paths] == ["declaration", "evaluate", "validate", "hypothetical"]
    held: set[str] = set()
    for path in paths:
        held |= _expand(ast.get_docstring(ast.parse(path.read_text())) or "")
    assert not wanted - held, (
        f"no docstring of {[p.name for p in paths]} names {sorted(wanted - held)}"
    )
