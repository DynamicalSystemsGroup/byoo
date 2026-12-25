"""The review's coverage table names every criterion and every success test, judged or relaxed as the scope says.

The review is the one record under `work-packages/` named `*-review.md` with a section headed "The coverage
table"; its scope is the scope of work beside it. Each row of the table is one success test. Expected values come
from the criteria (`docs/user-testing/criteria.md`), the matrix of `scenarios.md` section 8.1, the scope's lists of
judged and relaxed criteria and the future-work list, never from the review, which gives only the rows checked.
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCES = ROOT / "docs" / "user-testing"
RECORDS = ROOT / "work-packages"
M = re.MULTILINE
UNITS = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen"
TENS = {"twenty": 20, "thirty": 30, "forty": 40, "fifty": 50}


def words_to_int(words: str) -> int:
    """'thirty-two' as 32 (the criteria state their count in words)."""
    return sum(TENS.get(w) or UNITS.split(" ").index(w) for w in words.split("-"))


def success_tests() -> list[str]:
    """Each success test's id, from the criteria's headings (UC-1 has one per act)."""
    tests = re.findall(r"^#### (UC-\d+[a-d]?) ", (SOURCES / "criteria.md").read_text(), M)
    assert tests, "no criterion heading in criteria.md"
    return tests


def criterion(test: str) -> str:
    return re.sub(r"[a-d]$", "", test)


def ids(text: str) -> set[str]:
    """The criteria named in a list, with 'UC-8 to UC-18' read as a range."""
    text = re.sub(
        r"UC-(\d+) to UC-(\d+)",
        lambda m: ", ".join(f"UC-{n}" for n in range(int(m[1]), int(m[2]) + 1)),
        text,
    )
    return set(re.findall(r"UC-\d+", text))


def table(body: str, first: str) -> list[list[str]]:
    lines = (ln.strip() for ln in body.splitlines())
    return [[c.strip() for c in ln.strip("|").split("|")] for ln in lines if ln.startswith(first)]


def review() -> Path:
    found = [p for p in RECORDS.glob("*-review.md") if "\n## The coverage table" in p.read_text()]
    assert len(found) == 1, f"one review with a coverage table expected, found {found}"
    return found[0]


def scope_line(pattern: str) -> str:
    path = review().with_name(review().name.replace("-review.md", "-scope-of-work.md"))
    line = re.search(rf"^\*\*The \w+ {pattern}\*\*.*$", path.read_text(), M)
    assert line, f"the scope has no line '{pattern}'"
    return line[0]


def judged() -> set[str]:
    return ids(scope_line("criteria the finish line judges").split("):", 1)[1].split(". ", 1)[0])


def relaxed() -> dict[str, str]:
    pairs = re.findall(r"((?:UC-\d+(?: and |, )?)+) \((FW-\d+)\)", scope_line("relaxed criteria"))
    return {uc: fw for group, fw in pairs for uc in ids(group)}


def matrix() -> dict[str, set[str]]:
    """scenarios.md 8.1: each scenario's marked columns ('1a', '2', ...)."""
    body = (SOURCES / "scenarios.md").read_text().split("### 8.1", 1)[1].split("### 8.2", 1)[0]
    head, *rest = table(body, "| ")
    return {r[0]: {head[i] for i, c in enumerate(r) if c == "x"} for r in rest}


def rows() -> list[list[str]]:
    body = re.split(r"^## The coverage table.*$", review().read_text(), flags=M)[1]
    return table(re.split(r"^## ", body, flags=M)[0], "| UC-")


def test_every_criterion_and_success_test_is_a_row():
    tests = success_tests()
    assert {criterion(t) for t in tests} == {r[0] for r in rows()}
    assert sorted(r[1].split()[0] for r in rows()) == sorted(tests)


def test_the_row_count_is_the_criteria_count_of_success_tests():
    stated = re.search(r"so ([a-z-]+) success tests", (SOURCES / "criteria.md").read_text())
    assert stated and words_to_int(stated[1]) == len(success_tests())
    assert len(rows()) == len(success_tests())


def test_judged_and_relaxed_as_the_scope_says():
    every = {criterion(t) for t in success_tests()}
    assert judged() | set(relaxed()) == every and not judged() & set(relaxed())
    for row in rows():
        assert row[2].split()[0] == ("judged" if row[0] in judged() else "relaxed"), row[:3]


def test_every_relaxed_row_names_its_future_work_row():
    issued = set(re.findall(r"^\| \[?(FW-\d+)", (RECORDS / "future-work.md").read_text(), M))
    for row in (r for r in rows() if r[0] in relaxed()):
        named = set(re.findall(r"FW-\d+", " ".join(row)))
        assert relaxed()[row[0]] in named and named <= issued, row[:4]


def test_every_judged_row_names_existing_records_of_scenarios_that_carry_it():
    carried = matrix()
    for row in (r for r in rows() if r[0] in judged()):
        test, paths = row[1].split()[0], re.findall(r"work-packages/[\w./-]+?\.md", row[3])
        assert paths and all((ROOT / p).is_file() for p in paths), (test, paths)
        scenarios = {m[0] for p in paths if (m := re.match(r"SC-[\dF]+\.\d+", Path(p).name))}
        assert any(test.removeprefix("UC-") in carried.get(s, ()) for s in scenarios), row[:4]
