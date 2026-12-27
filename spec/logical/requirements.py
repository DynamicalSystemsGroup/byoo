"""The logical requirements of byoo's logical architecture (WP14d, D-7, R-13).

`notes/mission-2/logical/requirements.yaml` is the source of truth: each requirement is one "shall" statement
at the functional and logical level, traced to a functional requirement (`FR-n`), to FA-1 or to a ruling by
time; it serves a requirement of the scope, and is verified by a named test or by inspection. A requirement is
``tested`` when every test it names exists, ``planned`` when a later unit writes them, and ``inspection`` when
it rests on inspection alone. `requirements.md` beside it is generated and never edited by hand::

    PYTHONPATH=spec uv run --frozen python -m logical.requirements          # write it
    PYTHONPATH=spec uv run --frozen python -m logical.requirements --check  # compare it

The loading, the ruling times and the test discovery are those of :mod:`functional.requirements`.
"""

from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from collections.abc import Sequence
from pathlib import Path

if __package__ in (None, ""):  # run as a script path: put spec/ on the path for `functional`
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from functional import requirements as frq

ROOT = frq.ROOT
LOGICAL = ROOT / "notes" / "mission-2" / "logical"
SOURCE = LOGICAL / "requirements.yaml"
TARGET = SOURCE.with_suffix(".md")
FA1 = LOGICAL / "FA-1.md"
SCOPE = ROOT / "work-packages" / "WP14d-scope-of-work.md"
DECISIONS = (
    *frq.DECISIONS,
    ROOT / "work-packages" / "WP14d-decisions.md",
)
TESTS = (ROOT / "tests" / "logical", ROOT / "tests" / "functional")

FIELDS = ("id", "statement", "traces_to", "serves", "records", "verified_by", "status")
STATUSES = ("tested", "planned", "inspection")
INSPECTION = frq.INSPECTION
ID = re.compile(r"LR-(\d+)([a-z]?)")
FA1_TRACE = re.compile(r"FA-1(?: I-[1-5]| item [1-3])?")
TIME = re.compile(r"\d\d:\d\d")
NODE = re.compile(r"tests/(?:logical|functional)/test_\w+\.py::test_\w+")
# A statement states what the architecture does, not with what: these tools and formats are physical choices.
TOOLS = re.compile(
    r"\b(?:pytest|python|yaml|json|mermaid|gds-viz|mkdocs|ruff|docker|sql|sqlite|postgres|http|rest api|kafka)\b",
    flags=re.IGNORECASE,
)
INTRO = """\
Generated from `requirements.yaml` by `spec/logical/requirements.py`; do not edit by hand (WP14d, D-7, R-13).
Each requirement states what the logical architecture must do or refuse, at the functional and logical level,
and traces to a functional requirement (`FR-n` of `notes/mission-2/functional/requirements.yaml`), to FA-1 or
to a ruling of the chief engineer by time. It serves a requirement of the scope (`R-n`) and is verified by a
test or by inspection. Status: **tested**, every test it names exists; **planned**, a later unit writes the
tests it names, whose names are the intended ones; **inspection**, verified by inspection alone."""


def load(path: Path = SOURCE) -> dict:
    """Read the logical requirements.

    Parameters
    ----------
    path : Path
        The YAML source.

    Returns
    -------
    dict
        ``requirements`` (the LR entries, in order) and ``not_covered`` (scope requirements that state no
        behaviour of the architecture, each with its reason).
    """
    return frq.load(path)


def functional_ids() -> set[str]:
    """The functional requirements' ids."""
    return {fr["id"] for fr in frq.load()["requirements"]}


def scope_ids(path: Path = SCOPE) -> list[str]:
    """The scope's requirements, ``R-1`` to ``R-18``, in the order its table gives them."""
    text = path.read_text(encoding="utf-8")
    return re.findall(r"^\| (R-\d+) \|", text.split("## Requirements", 1)[1], flags=re.MULTILINE)


def ruling_times() -> set[str]:
    """The times of the decisions recorded on 26 Dec 2026 in the three decisions files."""
    return frq.ruling_times(DECISIONS)


def test_nodes() -> set[str]:
    """Every test function under ``tests/logical`` and ``tests/functional``, as a pytest node id."""
    return {node for folder in TESTS for node in frq.test_nodes(folder)}


def fa1_test_names(path: Path = FA1) -> list[str]:
    """The FA-1 tests of section 2, ``test_logical_fa1_*``, each once, in order."""
    return list(
        dict.fromkeys(re.findall(r"`(test_logical_fa1_\w+)`", path.read_text(encoding="utf-8")))
    )


FA1_IMPLEMENTED = {
    "test_logical_fa1_an_execute_never_writes_y_or_the_domain": (
        "test_logical_fa1_an_execute_never_writes_y_or_the_domain_in_letters",
        "test_logical_fa1_an_execute_never_writes_y_or_the_domain_in_each_reduced_example",
    ),
    "test_logical_fa1_the_estimate_is_computed_for_any_considered_action": (
        "test_logical_fa1_considering_one_candidate_returns_its_estimate_alone",
        "test_logical_fa1_considering_several_returns_one_finding_per_candidate_in_order",
    ),
    "test_logical_fa1_the_loop_closes_through_the_crew": (
        "test_each_cycle_shows_the_order_interval_read_consider_land_measure",
        "test_the_listing_the_operator_reads_is_its_own_the_result_returns_on_reply_and_the_loop_feeds_back",
    ),
}
"""FA-1 section 2's tests that exist under other names: the intended name, to the tests that carry it out.

A requirement that names one of the carrying tests names the FA-1 test. The records of FA-1 keep the intended
names until a later revision of FA-1.md renames them; then this table is empty."""


def tests_of(fr: dict) -> list[str]:
    """The tests a requirement names, without its inspections."""
    return [v for v in fr["verified_by"] if not v.startswith(INSPECTION)]


def ready_to_flip(data: dict, nodes: set[str] | None = None) -> list[str]:
    """The planned requirements all of whose tests exist, which a final unit may flip to ``tested``."""
    nodes = test_nodes() if nodes is None else nodes
    return [
        fr["id"]
        for fr in data["requirements"]
        if fr["status"] == "planned" and all(t in nodes for t in tests_of(fr))
    ]


def planned_tests(data: dict, nodes: set[str] | None = None) -> dict[str, list[str]]:
    """The planned tests that do not exist yet, each with the requirements that name it."""
    nodes = test_nodes() if nodes is None else nodes
    out: dict[str, list[str]] = {}
    for fr in data["requirements"]:
        if fr["status"] == "planned":
            for t in tests_of(fr):
                if t not in nodes:
                    out.setdefault(t, []).append(fr["id"])
    return out


def status_counts(data: dict) -> Counter:
    """How many requirements are tested, planned and inspection."""
    return Counter(fr["status"] for fr in data["requirements"])


# --- Checks ------------------------------------------------------------------------------------------


def check(data: dict) -> list[str]:
    """Name every problem in the requirements: schema, ids, traces, tests and the scope's coverage.

    A requirement marked ``tested`` that names a test that does not exist is a problem; one marked
    ``planned`` may name tests that do not exist yet, which :func:`planned_tests` lists.

    Parameters
    ----------
    data : dict
        What :func:`load` returns.

    Returns
    -------
    list of str
        The problems, each naming its requirement; empty when there are none.
    """
    frs, times, fr_ids, nodes = data["requirements"], ruling_times(), functional_ids(), test_nodes()
    problems = check_ids(data)
    scope = scope_ids()
    served: set[str] = set()
    for n, fr in enumerate(frs, start=1):
        lid = fr.get("id", f"entry {n}")
        if tuple(fr) != FIELDS:
            problems.append(f"{lid}: fields are not {FIELDS}")
            continue
        if not re.search(r"\bshall\b", fr["statement"]):
            problems.append(f"{lid}: the statement has no 'shall'")
        for tool in TOOLS.findall(fr["statement"]):
            problems.append(f"{lid}: the statement names a tool or format, {tool!r}")
        problems += _traces(lid, fr["traces_to"], fr_ids, times)
        for s in fr["serves"]:
            if s not in scope:
                problems.append(f"{lid}: serves {s}, which is no requirement of the scope")
        served |= set(fr["serves"])
        if not fr["serves"]:
            problems.append(f"{lid}: serves no requirement of the scope")
        for rec in fr["records"]:
            if not (LOGICAL / rec).is_file():
                problems.append(f"{lid}: no record {rec}")
        problems += _verification(lid, fr, nodes)
    for entry in data["not_covered"]:
        if entry["id"] not in scope or not entry["reason"].strip():
            problems.append(f"not covered {entry['id']}: not a scope requirement, or no reason")
        if entry["id"] in served:
            problems.append(f"not covered {entry['id']}: a requirement serves it")
    excused = {e["id"] for e in data["not_covered"]}
    problems += [
        f"{r}: served by no requirement and not excused" for r in scope if r not in served | excused
    ]
    named = {t.split("::")[-1] for fr in frs for t in tests_of(fr)}
    named |= {k for k, carried in FA1_IMPLEMENTED.items() if set(carried) <= named}
    problems += [
        f"FA-1 test {t}: no requirement names it" for t in fa1_test_names() if t not in named
    ]
    return problems


def _traces(lid: str, traces: list, fr_ids: set[str], times: set[str]) -> list[str]:
    problems = [] if traces else [f"{lid}: traces to nothing"]
    for t in traces:
        if frq.ID.fullmatch(t):
            if t not in fr_ids:
                problems.append(f"{lid}: traces to {t}, which is no functional requirement")
        elif FA1_TRACE.fullmatch(t):
            continue
        elif TIME.fullmatch(t):
            if t not in times:
                problems.append(
                    f"{lid}: traces to the ruling of {t}, which no decisions file records"
                )
        else:
            problems.append(f"{lid}: traces to {t!r}: not an FR id, FA-1 or a ruling time")
    return problems


def _verification(lid: str, fr: dict, nodes: set[str]) -> list[str]:
    problems = []
    status, tests = fr["status"], tests_of(fr)
    if status not in STATUSES:
        return [f"{lid}: status {status!r} is not one of {STATUSES}"]
    if not fr["verified_by"]:
        problems.append(f"{lid}: verified by nothing")
    for t in tests:
        if not NODE.fullmatch(t):
            problems.append(
                f"{lid}: {t!r} is not a test node id of tests/logical or tests/functional"
            )
        elif t.startswith("tests/logical/") and not Path(t).name.startswith("test_logical_"):
            problems.append(f"{lid}: {t}: test files of tests/logical are named test_logical_*")
    if status == "inspection" and tests:
        problems.append(f"{lid}: marked inspection but names tests")
    if status in ("tested", "planned") and not tests:
        problems.append(f"{lid}: marked {status} but names no test")
    if status == "tested":
        problems += [f"{lid}: marked tested, but no test {t}" for t in tests if t not in nodes]
    return problems


def check_ids(data: dict) -> list[str]:
    """Ids: LR-n or LR-n with a letter, unique, in order; every number used."""
    problems, keys = [], []
    for lid in (fr.get("id", "") for fr in data["requirements"]):
        m = ID.fullmatch(lid)
        if not m:
            problems.append(f"{lid!r}: not an id of the form LR-n or LR-na")
            continue
        keys.append((int(m[1]), m[2]))
    if keys != sorted(keys) or len(set(keys)) != len(keys):
        problems.append("the ids are not unique and in ascending order")
    used = {n for n, _ in keys}
    problems += [
        f"LR-{n}: no requirement has this number"
        for n in sorted(set(range(1, max(used, default=0) + 1)) - used)
    ]
    return problems


# --- Rendering ---------------------------------------------------------------------------------------


def _cell(text: object) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ").strip()


def render(data: dict) -> str:
    """Render the requirements as Markdown: the table, the scope's coverage and the planned tests.

    The text depends on the YAML alone, not on which tests exist, so that a unit that writes a planned test
    does not make the file stale; a final unit flips the status.

    Parameters
    ----------
    data : dict
        What :func:`load` returns.

    Returns
    -------
    str
        The text of ``requirements.md``.
    """
    frs, counts = data["requirements"], status_counts(data)
    todo: dict[str, list[str]] = {}
    for fr in frs:
        if fr["status"] == "planned":
            for t in tests_of(fr):
                todo.setdefault(t, []).append(fr["id"])
    head = (
        f"{len(frs)} requirements: {counts['tested']} tested, {counts['planned']} planned, "
        f"{counts['inspection']} by inspection."
    )
    if todo:
        head += f" The planned ones name {len(todo)} tests, some of which exist."
    lines = [
        "# The logical requirements",
        "",
        INTRO,
        "",
        head,
        "",
        "## Requirements",
        "",
        "| Id | Requirement | Traces to | Serves | Verified by | Status |",
        "|---|---|---|---|---|---|",
    ]
    for fr in frs:
        verified = "; ".join(
            v if v.startswith(INSPECTION) else f"`{v.split('::')[-1]}`" for v in fr["verified_by"]
        )
        cells = (
            fr["id"],
            fr["statement"],
            ", ".join(fr["traces_to"]),
            ", ".join(fr["serves"]),
            verified,
            fr["status"],
        )
        lines.append("| " + " | ".join(_cell(c) for c in cells) + " |")
    lines += [
        "",
        "## The scope's requirements",
        "",
        "| Scope | Logical requirements | Count |",
        "|---|---|---|",
    ]
    excused = {e["id"] for e in data["not_covered"]}
    for r in scope_ids():
        ids = [fr["id"] for fr in frs if r in fr["serves"]]
        shown = ", ".join(ids) if ids else ("not covered" if r in excused else "**none**")
        lines.append(f"| {r} | {shown} | {len(ids)} |")
    lines += [
        "",
        "## Scope requirements with no logical requirement",
        "",
        "| Scope | Reason |",
        "|---|---|",
    ]
    lines += [f"| {e['id']} | {_cell(e['reason'])} |" for e in data["not_covered"]]
    if todo:
        lines += [
            "",
            "## Tests named by the planned requirements",
            "",
            "| Test | Requirements |",
            "|---|---|",
        ]
        lines += [f"| `{t}` | {', '.join(todo[t])} |" for t in sorted(todo)]
    return "\n".join(lines) + "\n"


def main(argv: Sequence[str] | None = None, target: Path = TARGET) -> int:
    """Check the requirements, then write ``requirements.md``, or with ``--check`` compare it.

    Parameters
    ----------
    argv : sequence of str, optional
        The command line's arguments; ``sys.argv[1:]`` when omitted.
    target : Path
        The Markdown file.

    Returns
    -------
    int
        0 on success; 1 when the requirements have problems or, with ``--check``, the file differs.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="compare with the file on disk")
    args = parser.parse_args(argv)
    data = load()
    problems = check(data)
    if problems:
        print("\n".join(problems), file=sys.stderr)
        return 1
    text = render(data)
    if args.check:
        current = target.read_text(encoding="utf-8") if target.exists() else ""
        if current != text:
            print(f"{target.name} is stale: run without --check", file=sys.stderr)
            return 1
        return 0
    target.write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
