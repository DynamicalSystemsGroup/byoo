"""The surface's tests hold no placeholder: no test function whose body, after its docstring, is only a
`pass`, a bare `return` or a `raise` of a "not reached" error, none that calls `pytest.skip` anywhere in its
body (a skip inside the test hides it whatever its condition: a test runs, or is marked `skipif` on a
condition pytest reports), and none marked skipped with no condition. A module skipped whole on a condition
(`pytest.skip(..., allow_module_level=True)`) is not a test function.
"""

from __future__ import annotations

import ast

from surface_kit import ROOT

TESTS = ROOT / "tests" / "surface"


def _is_skip_call(node: ast.AST) -> bool:
    return (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "skip"
        and isinstance(node.func.value, ast.Name)
        and node.func.value.id == "pytest"
    )


def _empty(fn: ast.FunctionDef) -> bool:
    body = list(fn.body)
    if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant):
        body = body[1:]  # the docstring
    if not body:
        return True
    first = body[0]
    if isinstance(first, ast.Pass) or (isinstance(first, ast.Return) and first.value is None):
        return True
    if isinstance(first, ast.Raise):
        return True
    return any(_is_skip_call(node) for node in ast.walk(fn))


def _skipped_unconditionally(fn: ast.FunctionDef) -> bool:
    for d in fn.decorator_list:
        target = d.func if isinstance(d, ast.Call) else d
        if isinstance(target, ast.Attribute) and target.attr == "skip":
            return True
    return False


def placeholders() -> list[str]:
    found = []
    for path in sorted(TESTS.glob("test_*.py")):
        for node in ast.parse(path.read_text()).body:
            test = isinstance(node, ast.FunctionDef) and node.name.startswith("test_")
            if test and (_empty(node) or _skipped_unconditionally(node)):
                found.append(f"{path.name}::{node.name}")
    return found


def test_no_surface_test_is_a_placeholder():
    assert placeholders() == []


def test_the_check_finds_a_placeholder():
    for body in (
        "def test_x():\n    pytest.skip('later')\n",
        "def test_x():\n    '''doc'''\n    return\n    assert 1\n",
        "def test_x():\n    raise AssertionError('not reached')\n",
        "@pytest.mark.skip(reason='later')\ndef test_x():\n    assert 1\n",
    ):
        (fn,) = ast.parse(body).body
        assert _empty(fn) or _skipped_unconditionally(fn), body
    (hidden,) = ast.parse(
        "def test_x():\n    if not ok:\n        pytest.skip('no')\n    assert 1\n"
    ).body
    assert _empty(hidden)  # a skip anywhere in the body
    (fine,) = ast.parse("@pytest.mark.skipif(slow, reason='r')\ndef test_x():\n    assert 1\n").body
    assert not _empty(fine) and not _skipped_unconditionally(fine)
