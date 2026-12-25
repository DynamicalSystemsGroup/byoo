"""The review's coverage table names every criterion and every success test, judged or relaxed as the scope says.

The review is the record the scope names in its D-5 row (the one scope whose D-5 names a review and "the
coverage table"). Each row of the table is one success test. Expected values come from the criteria
(`docs/user-testing/criteria.md`), the matrix of `scenarios.md` section 8.1, the scope's lists of judged and
relaxed criteria and the future-work list, never from the review, which gives only the rows checked. A relaxed
part (a part of a judged test that no user run tests) names an existing test node; a record bound as supporting
evidence only is cited by no judged row.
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
    """A count in words ('thirty-two') as an integer: the criteria state their count so."""
    return sum(TENS.get(w) or UNITS.split(" ").index(w) for w in words.split("-"))


def success_tests() -> list[str]:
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


def scope() -> tuple[Path, Path]:
    """The scope whose D-5 row names a review with the coverage table, and that review."""
    d5 = r"^\| D-5 \|.*?`([\w-]+-review\.md)`.*the coverage table"
    hits = ((s, re.search(d5, s.read_text(), M)) for s in RECORDS.glob("*-scope-of-work.md"))
    found = [(s, RECORDS / m[1]) for s, m in hits if m]
    assert len(found) == 1 and found[0][1].is_file(), f"one scope and its review expected: {found}"
    return found[0]


def scope_line(pattern: str) -> str:
    line = re.search(rf"^\*\*The \w+ {pattern}\*\*.*$", scope()[0].read_text(), M)
    assert line, f"the scope has no line '{pattern}'"
    return line[0]


def judged() -> set[str]:
    return ids(scope_line("criteria the finish line judges").split("):", 1)[1].split(". ", 1)[0])


def relaxed() -> dict[str, str]:
    pairs = re.findall(r"((?:UC-\d+(?: and |, )?)+) \((FW-\d+)\)", scope_line("relaxed criteria"))
    return {uc: fw for group, fw in pairs for uc in ids(group)}


def matrix() -> dict[str, set[str]]:
    body = (SOURCES / "scenarios.md").read_text().split("### 8.1", 1)[1].split("### 8.2", 1)[0]
    head, *rest = table(body, "| ")
    return {r[0]: {head[i] for i, c in enumerate(r) if c == "x"} for r in rest}


def section(heading: str) -> str:
    parts = re.split(rf"^## {heading}.*$", scope()[1].read_text(), flags=M)
    assert len(parts) == 2, f"the review has no section '{heading}'"
    return re.split(r"^## ", parts[1], flags=M)[0]


def rows() -> list[list[str]]:
    return table(section("The coverage table"), "| UC-")


def paths(text: str) -> list[str]:
    return re.findall(r"work-packages/[\w./-]+?\.md", text)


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
        test, cited = row[1].split()[0], paths(row[3])
        assert cited and all((ROOT / p).is_file() for p in cited), (test, cited)
        scenarios = {m[0] for p in cited if (m := re.match(r"SC-[\dF]+\.\d+", Path(p).name))}
        assert any(test.removeprefix("UC-") in carried.get(s, ()) for s in scenarios), row[:4]


def test_every_relaxed_part_names_existing_test_nodes_and_existing_supporting_records():
    parts = table(section("Relaxed parts"), "| RP-")
    assert parts, "the review lists no relaxed part"
    for part in parts:
        nodes = re.findall(r"([\w/.-]+\.py)::(\w+)", part[4])
        assert nodes, part[:2]
        for file, name in nodes:
            assert (ROOT / file).is_file(), (part[0], file)
            assert re.search(rf"^def {name}\(", (ROOT / file).read_text(), M), (part[0], file, name)
        assert all((ROOT / p).is_file() for p in paths(part[5])), part[:2]


def test_no_judged_row_cites_a_record_bound_as_supporting_only():
    supporting = set(paths(section("Records bound as supporting evidence only")))
    assert supporting and all((ROOT / p).is_file() for p in supporting), supporting
    for row in (r for r in rows() if r[0] in judged()):
        assert not supporting & set(paths(row[3])), row[:4]
