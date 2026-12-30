"""A line anchor in the examples record names the symbol it points into, and the line lies inside that symbol.

An anchor is a ``spec/...py:N`` (or ``:N-M``) in backticks, written ``spec/x.py:N`` (``Symbol``), the symbol a
class, a function, or ``Class.method``. Units edit spec/ files in parallel and shift lines, so the check finds the
symbol by ``ast`` and asks that the line lie within its span (decorators included). A bare file path is not an
anchor and is left alone. The check reads every anchor in the index and the five entries, in a table or in prose.
"""

from __future__ import annotations

import ast
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
EXAMPLES = ROOT / "notes" / "mission-3" / "examples"
RECORD = [
    "README.md",
    "fishery.md",
    "review_desk.md",
    "dock_gate.md",
    "route_choice.md",
    "tender.md",
]
ANCHOR = re.compile(r"`(spec/[\w/]+\.py):(\d+)(?:-(\d+))?`(?:\s*\(`([\w.]+)`\))?")


def span_of(tree: ast.Module, symbol: str) -> tuple[int, int] | None:
    """The first and last line of a class or function ``symbol`` (``Class.method`` for a method), or None."""
    body: list[ast.stmt] = tree.body
    node: ast.AST | None = None
    for name in symbol.split("."):
        node = next(
            (
                n
                for n in body
                if isinstance(n, ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef)
                and n.name == name
            ),
            None,
        )
        if node is None:
            return None
        body = node.body
    first = min([node.lineno, *(d.lineno for d in node.decorator_list)])
    return first, node.end_lineno or node.lineno


BARE = re.compile(r"(?<![`\w/])spec/[\w/]+\.py:\d+(?:-\d+)?")


def anchor_problems(text: str, root: Path, where: str) -> list[str]:
    """What is wrong with the anchors in `text` (from the file `where`): no symbol, no such symbol, or a line outside it."""
    problems: list[str] = []
    for number, line in enumerate(text.splitlines(), 1):
        row = plain_id(line) if line.lstrip().startswith("|") else f"line {number}"
        for bare in BARE.finditer(line):
            problems.append(
                f"{where} {row}: anchor {bare.group(0)} is not in backticks; "
                f"write it in backticks with its symbol, `{bare.group(0)}` (`Symbol`)"
            )
        for m in ANCHOR.finditer(line):
            path, first, last, symbol = m.group(1), int(m.group(2)), m.group(3), m.group(4)
            anchor = m.group(0).split("`")[1]
            who = f"{where} {row}: anchor {anchor}"
            if not (root / path).is_file():
                problems.append(f"{who}: no such file")
            elif symbol is None:
                problems.append(f"{who}: names no symbol; write `{anchor}` (`Symbol`)")
            elif (span := span_of(ast.parse((root / path).read_text("utf-8")), symbol)) is None:
                problems.append(f"{who}: no symbol {symbol} in {path}")
            else:
                lines = [first, int(last)] if last else [first]
                if not all(span[0] <= n <= span[1] for n in lines):
                    problems.append(
                        f"{who}: outside {symbol}, which spans lines {span[0]} to {span[1]}"
                    )
    return problems


def plain_id(line: str) -> str:
    """The first cell of a table row, without its marks."""
    return line.strip().strip("|").split("|")[0].replace("`", "").replace("*", "").strip()


# --- planted cases, on a synthetic spec file and table -----------------------------------------------

SOURCE = """\
X = 1


@decorated
def alpha():
    '''Doc.'''
    return 1


class Box:
    def method(self):
        return 2
"""


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    (tmp_path / "spec").mkdir()
    (tmp_path / "spec" / "m.py").write_text(SOURCE, encoding="utf-8")
    return tmp_path


def table(cell: str) -> str:
    return f"| id | contract path |\n|---|---|\n| F3 | {cell} |\n"


@pytest.mark.parametrize(
    "cell",
    [
        "`spec/m.py:4` (`alpha`)",  # the decorator line
        "`spec/m.py:7` (`alpha`)",  # a return inside the function
        "`spec/m.py:6` (`alpha`)",  # the docstring
        "`spec/m.py:11` (`Box.method`), `spec/m.py:10` (`Box`)",
        "`spec/m.py:5-7` (`alpha`)",
        "`spec/m.py`",  # a bare file is not an anchor
    ],
)
def test_a_right_anchor_holds(cell, repo):
    assert anchor_problems(table(cell), repo, "x.md") == []


def test_a_line_one_past_the_symbols_end_fails_naming_the_span(repo):
    (problem,) = anchor_problems(table("`spec/m.py:8` (`alpha`)"), repo, "x.md")
    assert "x.md F3: anchor spec/m.py:8: outside alpha, which spans lines 4 to 7" == problem


def test_a_line_one_before_the_symbols_start_fails(repo):
    assert anchor_problems(table("`spec/m.py:3` (`alpha`)"), repo, "x.md")


def test_a_range_that_leaves_the_symbol_fails(repo):
    assert anchor_problems(table("`spec/m.py:105-96` (`alpha`)"), repo, "x.md")


def test_a_symbol_that_is_not_in_the_file_fails_naming_it(repo):
    (problem,) = anchor_problems(table("`spec/m.py:5` (`beta`)"), repo, "x.md")
    assert "no symbol beta in spec/m.py" in problem


def test_a_method_is_found_only_under_its_class(repo):
    assert anchor_problems(table("`spec/m.py:11` (`method`)"), repo, "x.md")


def test_an_anchor_with_no_symbol_fails(repo):
    (problem,) = anchor_problems(table("`spec/m.py:5`"), repo, "x.md")
    assert "names no symbol" in problem


@pytest.mark.parametrize(
    "text", [table("spec/m.py:5"), "A claim at spec/m.py:5 (`alpha`).", "see spec/m.py:5-7"]
)
def test_a_bare_anchor_outside_backticks_fails_naming_the_text(text, repo):
    problems = anchor_problems(text, repo, "x.md")
    assert any("spec/m.py:5" in p and "not in backticks" in p for p in problems)


def test_the_same_anchor_in_backticks_with_its_symbol_holds(repo):
    assert anchor_problems("A claim at `spec/m.py:5` (`alpha`).", repo, "x.md") == []


def test_an_anchor_in_prose_is_read_too(repo):
    assert anchor_problems("A claim (`spec/m.py:9`, `x`).", repo, "x.md")


# --- the record ------------------------------------------------------------------------------------


@pytest.mark.parametrize("name", RECORD)
def test_every_anchor_in_the_record_names_the_symbol_it_lies_in(name):
    text = (EXAMPLES / name).read_text(encoding="utf-8")
    assert anchor_problems(text, ROOT, name) == []
