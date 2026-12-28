"""The example cases' coverage matrix, read from the test design and checked against the cases (D-5, D-6).

The design's ``matrix:`` block says which of nineteen columns each example case exercises, and its ``cases:`` block
names each case's file. This file checks that every column has an executable case that covers it, that each case's
tests declare (``kit.covers``) exactly the columns the design marks true for it, that each case's file is under
``tests/physical/`` with a basename found nowhere else in ``tests/``, and that every example stays within the size
bound of the design's 5.1: at most four stages, six actions, three roles and about 100 lines of declarations,
counted by script. ``letters`` and ``traceability`` pass the bound (seven actions) and are scenario fixtures only.
"""

from __future__ import annotations

import ast
import importlib
import re
from pathlib import Path

import phys_kit as kit
import pytest
import yaml

TESTS = kit.PHYSICAL.parent
BOUND = {"stages": 4, "actions": 6, "roles": 3, "lines": 100}
BLOCKS = re.findall(r"```yaml\n(.*?)```", kit.DESIGN.read_text(encoding="utf-8"), re.DOTALL)
MATRIX = next(yaml.safe_load(b)["matrix"] for b in BLOCKS if b.startswith("matrix:"))
CASES = {
    c["id"]: c for c in next(yaml.safe_load(b)["cases"] for b in BLOCKS if b.startswith("cases:"))
}
COLUMNS, ROWS = MATRIX["columns"], MATRIX["rows"]
EXAMPLE_CASES = sorted(ROWS)
DECLARATIONS = {  # the class function of each example module
    "minimal": "review",
    "eligibility": "eligibility",
    "game": "work_queue",
    "sensing": "watch",
    "tuning": "tuning",
    "tank": "tank",
    "letters": "letters",
    "traceability": "trace",
    "jobdesk": "jobdesk",
}


def file_of(case: str) -> Path:
    return kit.PHYSICAL.parent.parent / CASES[case]["file"]


def declared_columns(case: str) -> list[frozenset[str]]:
    """The columns each test function of the case's file names in its ``covers`` decorator, read from the source."""
    found = []
    for node in ast.walk(ast.parse(file_of(case).read_text())):
        if isinstance(node, ast.FunctionDef) and node.name.startswith("test_"):
            marks = [
                frozenset(a.value for a in d.args)
                for d in node.decorator_list
                if isinstance(d, ast.Call) and getattr(d.func, "attr", None) == "covers"
            ]
            assert len(marks) == 1, f"{node.name} names the columns it covers exactly once"
            found.append(marks[0])
    return found


def true_columns(case: str) -> frozenset[str]:
    return frozenset(c for c, on in ROWS[case].items() if on)


def module_of(case: str) -> tuple[str, Path]:
    name = file_of(case).stem.removeprefix("test_phys_example_")
    return name, (file_of(case) if name == "jobdesk" else kit.SPEC_EXAMPLES / f"{name}.py")


def decl_of(name: str):
    if name == "jobdesk":
        module = importlib.import_module("test_phys_example_jobdesk")
    else:
        module = importlib.import_module(f"logical.examples.{name}")
    return getattr(module, DECLARATIONS[name])()


def test_the_matrix_has_nineteen_columns_and_the_seven_example_cases_each_with_every_cell():
    assert len(COLUMNS) == 19 and len(set(COLUMNS)) == 19
    assert EXAMPLE_CASES == [f"EX-{n}" for n in range(1, 8)]
    assert all(set(row) == set(COLUMNS) for row in ROWS.values())
    assert all(isinstance(v, bool) for row in ROWS.values() for v in row.values())
    # the binding column is named for what it is, a run bound over an emulated world (renamed in WP19-C6)
    assert "emulated_bound" in COLUMNS and "sim_bound" not in COLUMNS


@pytest.mark.parametrize("case", EXAMPLE_CASES)
def test_each_example_case_is_executable_in_a_file_under_tests_physical_with_a_basename_found_nowhere_else(
    case,
):
    entry = CASES[case]
    assert entry["status"] == "executable" and entry["level"] == "scenario"
    path = file_of(case)
    assert path.is_file() and path.parent == kit.PHYSICAL
    assert path.name.startswith("test_phys_example_")
    assert [p for p in TESTS.rglob(path.name) if "__pycache__" not in p.parts] == [path]


@pytest.mark.parametrize("column", COLUMNS)
def test_every_column_has_an_executable_example_case_that_covers_it(column):
    true_in = [c for c in EXAMPLE_CASES if ROWS[c][column]]
    assert true_in, f"no case of the matrix exercises {column}"
    covering = [
        c
        for c in true_in
        if CASES[c]["status"] == "executable"
        and any(column in cols for cols in declared_columns(c))
    ]
    assert covering == true_in, (column, "a case marked true has no test that covers it")


@pytest.mark.parametrize("case", EXAMPLE_CASES)
def test_the_columns_a_cases_tests_declare_are_exactly_those_the_design_marks_true(case):
    declared = declared_columns(case)
    assert declared, f"{case} has no test"
    assert frozenset().union(*declared) == true_columns(
        case
    )  # no column claimed that the design leaves false
    assert all(cols <= true_columns(case) for cols in declared)


def test_a_column_with_one_case_only_is_one_the_design_names_as_deliberate():
    """The design: read, considering, job, time, rebind and C-K6 each rest on one case; losing it loses the column."""
    single = {c for c in COLUMNS if sum(ROWS[e][c] for e in EXAMPLE_CASES) == 1}
    assert single == {
        "kind_read",
        "kind_considering",
        "kind_job",
        "time_salient",
        "rebound",
        "c_k6",
    }


@pytest.mark.parametrize("case", EXAMPLE_CASES)
def test_each_example_stays_within_the_size_bound_of_four_stages_six_actions_three_roles_and_100_lines(
    case,
):
    name, path = module_of(case)
    shape = kit.declared_shape(decl_of(name))
    lines = kit.declaration_lines(path)
    assert shape["stages"] <= BOUND["stages"], (case, name, shape)
    assert shape["actions"] <= BOUND["actions"], (case, name, shape)
    assert shape["roles"] <= BOUND["roles"], (case, name, shape)
    assert lines <= BOUND["lines"], (case, name, f"{lines} lines of declarations")


@pytest.mark.parametrize("name", ["letters", "traceability"])
def test_letters_and_traceability_pass_the_action_bound_so_they_are_scenario_fixtures_and_no_example_case(
    name,
):
    path = kit.SPEC_EXAMPLES / f"{name}.py"
    assert kit.declared_shape(decl_of(name))["actions"] > BOUND["actions"]
    assert name not in {module_of(c)[0] for c in EXAMPLE_CASES}
    assert (
        kit.declaration_lines(path) <= BOUND["lines"]
    )  # it is the action count alone that passes the bound
