"""R-15: every element in scope and every assembly reason in scope is named by a test, and each module of
`src/byoo/process/` states the elements it holds. The element list is read from the scope of work
("Process elements in scope", and the parenthesis of R-10), never copied here; a missing id fails.

A test names an element in its function name (`test_pc7_...`, `test_rr12_...`) or in its docstring.
An assembly reason must be named by a function name, as the scope says ("named by its RR id").
"""

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCOPE = ROOT / "work-packages" / "WP5a-scope-of-work.md"
PROCESS = ROOT / "src" / "byoo" / "process"
TESTS = Path(__file__).resolve().parent


def _scope_text() -> str:
    return SCOPE.read_text()


def elements() -> set[str]:
    """The PC ids in the table under "Process elements in scope" (up to the "Not in scope" line)."""
    text = _scope_text()
    start = text.index("## Process elements in scope")
    table = text[start : text.index("**Not in scope**", start)]
    return set(re.findall(r"\bPC-\d+\b", table))


def reasons() -> set[str]:
    """The RR ids R-10 puts in scope: its parenthesis, with ranges ("RR-1 to RR-10") expanded."""
    row = next(line for line in _scope_text().splitlines() if line.startswith("| R-10 "))
    inside = re.search(r"The process half of assembly \(([^)]*)\)", row).group(1)
    ids: set[str] = set()
    for lo, hi in re.findall(r"RR-(\d+)(?: to RR-(\d+))?", inside):
        ids |= {f"RR-{n}" for n in range(int(lo), int(hi or lo) + 1)}
    return ids


def _tests() -> list[tuple[str, str]]:
    """(function name, docstring) of every test function in tests/process, this file excepted."""
    found = []
    for path in sorted(TESTS.glob("test_*.py")):
        if path == Path(__file__).resolve():
            continue
        for node in ast.walk(ast.parse(path.read_text())):
            if isinstance(node, ast.FunctionDef) and node.name.startswith("test"):
                found.append((node.name, ast.get_docstring(node) or ""))
    return found


def _named(ident: str, text: str) -> bool:
    """Whether `text` names `ident` (PC-7 or RR-12), written with or without the hyphen, any case."""
    prefix, number = ident.split("-")
    return re.search(rf"(?<![a-z]){prefix}-?{number}(?!\d)", text, re.IGNORECASE) is not None


def test_trace_the_lists_are_read_from_the_scope():
    assert {"PC-3", "PC-25"} <= elements() and "PC-19" not in elements()
    assert "RR-1" in reasons() and "RR-12" in reasons() and "RR-25" in reasons()
    assert not reasons() & {"RR-11", "RR-23", "RR-26", "RR-28"}
    assert len(reasons()) == 23 and "RR-24" in reasons()


def test_trace_every_element_in_scope_is_named_by_a_test():
    tests = _tests()
    missing = sorted(
        (e for e in elements() if not any(_named(e, f"{n} {d}") for n, d in tests)),
        key=lambda e: int(e.split("-")[1]),
    )
    assert not missing, f"no test names {missing}"


def test_trace_every_assembly_reason_in_scope_is_named_by_a_test_function():
    names = [n for n, _ in _tests()]
    missing = sorted(
        (r for r in reasons() if not any(_named(r, n) for n in names)),
        key=lambda r: int(r.split("-")[1]),
    )
    assert not missing, f"no test function is named for {missing}"


def test_trace_a_missing_id_is_seen():
    """The check is live: an id that no test names is reported as missing."""
    assert not any(_named("PC-99", f"{n} {d}") for n, d in _tests())
    assert not any(_named("RR-99", n) for n, _ in _tests())


def test_trace_each_module_of_the_process_package_states_its_elements():
    for path in sorted(PROCESS.glob("*.py")):
        if path.name == "__init__.py":
            continue
        doc = ast.get_docstring(ast.parse(path.read_text())) or ""
        assert re.search(r"\b(PC|RR)-\d+\b", doc), f"{path.name}: the docstring names no element"


def test_trace_the_module_docstrings_only_name_elements_the_contract_has():
    known = set(
        re.findall(
            r"^\| (PC-\d+) \|",
            (ROOT / "docs/contracts/process-contract.md").read_text(),
            re.MULTILINE,
        )
    )
    for path in sorted(PROCESS.glob("*.py")):
        doc = ast.get_docstring(ast.parse(path.read_text())) or ""
        for ident in re.findall(r"\bPC-\d+\b", doc):
            assert ident in known, (
                f"{path.name} names {ident}, which the process contract does not have"
            )
