"""R-13 (WP14d, D-7): the logical requirements and glossary, and their generated Markdown.

Every logical requirement traces to a functional requirement that exists, to FA-1 or to a ruling time that a
decisions file records; ids are unique; a requirement marked tested names only tests that exist, and the planned
ones are counted. Every logical term is unique and clashes with no term, name or symbol of the functional
glossary, and says where it overlaps one. The records and the specification's docstrings use no symbol that the
two glossaries do not bind, and each `.md` equals its generated text.
"""

from __future__ import annotations

import ast
import copy
import os
import re
import subprocess
import sys

import pytest
from functional import glossary as fg
from logical import glossary as lg
from logical import requirements as rq

LOGICAL = rq.LOGICAL
SPEC_LOGICAL = rq.ROOT / "spec" / "logical"


@pytest.fixture(scope="module")
def data() -> dict:
    return rq.load()


@pytest.fixture(scope="module")
def terms() -> dict:
    return lg.load()


@pytest.fixture(scope="module")
def functional() -> dict:
    return fg.load()


def run_check(module: str) -> subprocess.CompletedProcess:
    env = {**os.environ, "PYTHONPATH": str(rq.ROOT / "spec")}
    return subprocess.run(
        [sys.executable, "-m", module, "--check"],
        cwd=rq.ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )


def mutated(data: dict, lid: str, **change) -> dict:
    out = copy.deepcopy(data)
    next(fr for fr in out["requirements"] if fr["id"] == lid).update(change)
    return out


# --- The requirements ---------------------------------------------------------------------------------


def test_the_requirements_source_passes_every_check(data):
    assert rq.check(data) == []


def test_each_requirement_has_exactly_the_schema_fields(data):
    for fr in data["requirements"]:
        assert tuple(fr) == rq.FIELDS, fr.get("id")
        assert isinstance(fr["traces_to"], list) and isinstance(fr["verified_by"], list), fr["id"]


def test_ids_are_unique_in_order_and_every_number_is_used(data):
    assert rq.check_ids(data) == []
    ids = [fr["id"] for fr in data["requirements"]]
    assert len(ids) == len(set(ids))
    broken = copy.deepcopy(data)
    broken["requirements"][1]["id"] = broken["requirements"][0]["id"]
    assert any("unique" in p for p in rq.check_ids(broken))
    gap = copy.deepcopy(data)
    del gap["requirements"][1]
    assert rq.check_ids(gap) != []


def test_every_requirement_traces_to_an_existing_functional_requirement_fa1_or_a_ruling_time(data):
    fr_ids, times = rq.functional_ids(), rq.ruling_times()
    assert {"17:27", "18:08", "18:38", "19:13", "19:45"} <= times
    for fr in data["requirements"]:
        assert fr["traces_to"], f"{fr['id']} traces to nothing"
        for t in fr["traces_to"]:
            ok = t in fr_ids or rq.FA1_TRACE.fullmatch(t) or (rq.TIME.fullmatch(t) and t in times)
            assert ok, (fr["id"], t)


@pytest.mark.parametrize(
    "bad", ["FR-999", "CON-5", "FA-2", "FA-1 I-9", "03:33", "mission R-3", "the chief engineer"]
)
def test_a_trace_that_resolves_to_nothing_is_found(data, bad):
    problems = rq.check(mutated(data, "LR-1", traces_to=[bad]))
    assert any("LR-1" in p and "traces to" in p for p in problems), bad


def test_a_requirement_with_no_trace_is_found(data):
    assert any("traces to nothing" in p for p in rq.check(mutated(data, "LR-1", traces_to=[])))


def test_a_requirement_marked_tested_names_only_existing_tests(data):
    nodes = rq.test_nodes()
    for fr in data["requirements"]:
        if fr["status"] == "tested":
            assert rq.tests_of(fr), fr["id"]
            assert [t for t in rq.tests_of(fr) if t not in nodes] == [], fr["id"]
    ghost = ["tests/logical/test_logical_core.py::test_no_such_test"]
    problems = rq.check(mutated(data, "LR-1", verified_by=ghost))
    assert any("LR-1: marked tested, but no test" in p for p in problems)


SUPPORT_TEST = "tests/support/test_support_world.py::test_the_fault_kinds_are_not_here"


def test_a_requirement_may_cite_a_test_of_the_emulated_world_under_tests_support(data):
    existing = "tests/support/test_support_faults.py::test_the_fault_kinds"
    assert existing in rq.test_nodes()
    assert rq.check(mutated(data, "LR-1", verified_by=[existing])) == []
    problems = rq.check(mutated(data, "LR-1", verified_by=[SUPPORT_TEST]))
    assert any("LR-1: marked tested, but no test" in p and SUPPORT_TEST in p for p in problems)


@pytest.mark.parametrize(
    "outside",
    [
        "tests/physical/test_phys_unit_emulated_bind.py::test_x",
        "tests/scripts/test_carve_list.py::test_x",
        "tests/other/test_support_world.py::test_x",
    ],
)
def test_a_test_under_any_other_folder_is_refused_and_the_message_names_the_three_places(
    data, outside
):
    problems = rq.check(mutated(data, "LR-1", verified_by=[outside], status="planned"))
    assert any(
        outside in p and "tests/logical, tests/functional or tests/support" in p for p in problems
    ), problems


def test_a_planned_requirement_may_name_a_test_that_does_not_exist_yet(data):
    ghost = ["tests/logical/test_logical_core.py::test_no_such_test"]
    assert rq.check(mutated(data, "LR-1", verified_by=ghost, status="planned")) == []


def test_a_status_must_agree_with_what_the_requirement_names(data):
    for change in (
        {"status": "done"},
        {"status": "inspection"},  # LR-1 names tests
        {"verified_by": ["inspection: look"], "status": "tested"},
        {"verified_by": ["tests/logical/not_a_test.py::test_x"], "status": "planned"},
        {"verified_by": ["tests/logical/test_core.py::test_x"], "status": "planned"},
    ):
        assert rq.check(mutated(data, "LR-1", **change)) != [], change


def test_the_planned_tests_are_counted_and_their_requirements_named(data, capsys):
    counts = rq.status_counts(data)
    assert sum(counts.values()) == len(data["requirements"])
    assert set(counts) <= set(rq.STATUSES)
    todo = rq.planned_tests(data)
    planned = {fr["id"] for fr in data["requirements"] if fr["status"] == "planned"}
    assert {
        i for ids in todo.values() for i in ids
    } <= planned  # none are planned once every test exists
    assert all(t.startswith("tests/logical/test_logical_") for t in todo)
    flip = rq.ready_to_flip(data)
    with capsys.disabled():
        print(
            f"\nR-13: {counts['tested']} tested, {counts['planned']} planned ({len(todo)} tests to write), "
            f"{counts['inspection']} by inspection; planned and ready to flip: {flip or 'none'}"
        )


def test_every_scope_requirement_is_served_or_excused_with_a_reason(data):
    scope = rq.scope_ids()
    assert scope == [f"R-{n}" for n in range(1, 19)]
    served = {s for fr in data["requirements"] for s in fr["serves"]}
    excused = {e["id"] for e in data["not_covered"]}
    assert set(scope) == served | excused and not served & excused
    assert all(e["reason"].strip() for e in data["not_covered"])
    for r in (
        "R-1",
        "R-2",
        "R-3",
        "R-4",
        "R-5",
        "R-6",
        "R-7",
        "R-8",
        "R-9",
        "R-10",
        "R-11",
        "R-12",
    ):
        assert r in served, r
    for r in ("R-13", "R-16", "R-17", "R-18"):
        assert r in served, r
    unserved = [fr for fr in data["requirements"] if fr["id"] == "LR-49"]
    assert unserved[0]["serves"] == ["R-13"]


def test_every_fa1_test_of_the_records_is_named_by_a_requirement(data):
    names = rq.fa1_test_names()
    assert len(names) == 21, names
    named = {t.split("::")[-1] for fr in data["requirements"] for t in rq.tests_of(fr)}
    assert [n for n in names if n not in named] == []


def test_every_test_that_fa1_names_in_any_section_exists():
    nodes = {n.split("::")[-1] for n in rq.test_nodes()}
    assert len(rq.fa1_test_names(whole=True)) >= len(rq.fa1_test_names())
    assert [n for n in rq.fa1_test_names(whole=True) if n not in nodes] == []


def test_a_statement_that_names_a_tool_or_has_no_shall_is_found(data):
    assert any(
        "tool or format" in p for p in rq.check(mutated(data, "LR-1", statement="pytest shall run"))
    )
    assert any(
        "no 'shall'" in p
        for p in rq.check(mutated(data, "LR-1", statement="The board classifies."))
    )


def test_a_record_that_does_not_exist_is_found(data):
    assert any("no record" in p for p in rq.check(mutated(data, "LR-1", records=["nothing.md"])))


def test_a_scope_requirement_served_by_none_is_found(data):
    gone = copy.deepcopy(data)
    for fr in gone["requirements"]:
        fr["serves"] = [s for s in fr["serves"] if s != "R-18"] or ["R-1"]
    assert any("R-18: served by no requirement" in p for p in rq.check(gone))


def test_the_requirements_markdown_equals_the_generated_text(data):
    assert rq.TARGET.read_text(encoding="utf-8") == rq.render(data)
    done = run_check("logical.requirements")
    assert done.returncode == 0, done.stderr


def test_a_stale_requirements_file_fails_the_check_mode(data, tmp_path):
    stale = tmp_path / "requirements.md"
    stale.write_text(rq.render(data) + "an edit\n", encoding="utf-8")
    assert rq.main(["--check"], target=stale) == 1
    stale.write_text(rq.render(data), encoding="utf-8")
    assert rq.main(["--check"], target=stale) == 0


def test_the_requirements_markdown_does_not_depend_on_which_tests_exist(data):
    assert rq.render(data) == rq.render(copy.deepcopy(data))
    assert (
        "tests/" not in rq.render(data).split("## Tests named by the planned requirements")[0]
    )  # tests appear by name, not by path


# --- The glossary -------------------------------------------------------------------------------------


def test_the_glossary_source_passes_every_check(terms, functional):
    assert lg.check(terms, functional) == []


def test_each_term_has_exactly_the_schema_fields(terms):
    for t in terms["terms"]:
        assert tuple(t) == lg.FIELDS, t.get("id")
        assert t["sources"] and t["meaning"].strip() and t["section"] in terms["sections"], t["id"]
        assert all(set(o) == {"with", "how"} for o in t["overlaps"]), t["id"]


def test_every_term_is_unique_and_clashes_with_no_functional_term_or_symbol(terms, functional):
    names = lg.functional_names(functional)
    own: list[str] = []
    for t in terms["terms"]:
        for name in (t["term"], *t["aka"]):
            assert lg.norm(name) not in names, (t["id"], name)
            own.append(lg.norm(name))
    assert len(own) == len(set(own)), sorted({n for n in own if own.count(n) > 1})
    ids = [t["id"] for t in terms["terms"]]
    assert len(ids) == len(set(ids))
    f_symbols = {fg.canonical(t["symbol"]) for t in functional["terms"] if t["symbol"]}
    mine = [fg.canonical(t["symbol"]) for t in terms["terms"] if t["symbol"]]
    assert mine and len(mine) == len(set(mine)) and not set(mine) & f_symbols


def test_a_clash_with_the_functional_glossary_is_found(terms, functional):
    def add(**entry):
        out = copy.deepcopy(terms)
        base = copy.deepcopy(out["terms"][0])
        base.update({"id": "x-new", "term": "novel", "symbol": "", "aka": [], "overlaps": []})
        base.update(entry)
        out["terms"].append(base)
        return lg.check(out, functional)

    assert any("clashes" in p for p in add(term="listing"))
    assert any("clashes" in p for p in add(aka=["move"]))
    assert any("clashes" in p for p in add(term="Listing Evaluation"))
    assert any("already bound" in p for p in add(symbol="n"))
    assert any("already bound" in p for p in add(symbol="\\Gamma^{\\ast}"))
    assert any("already the name" in p for p in add(term="role at a stage"))
    assert any("overlaps the functional" in p for p in add(term="state machine"))
    assert any("no source" in p for p in add(sources=[]))
    assert any("not declared" in p for p in add(section="nowhere"))
    assert add() == []


def test_a_word_shared_with_a_functional_term_is_disambiguated(terms):
    by = {t["term"]: {lg.norm(o["with"]): o["how"] for o in t["overlaps"]} for t in terms["terms"]}
    assert by["function slot"].get("computation slot") == "specialises"
    assert by["function slot"].get("slot") == "specialises"
    assert "policy" not in by["function slot"]
    assert by["base component"]["component"] == "distinct"
    assert by["slot"].get("computation slot") == "specialises"
    assert by["slot"].get("data flow slot") == "distinct"
    assert by["plugin"].get("binding") == "specialises"
    assert by["plugin"].get("adapter") == "specialises"
    assert by["simulator binding"].get("binding") == "specialises"
    assert (
        by["bind"].get("binding") == "distinct"
    )  # the call that makes a binding is no kind of binding
    assert by["execute-declared resolution"].get("resolution map") == "specialises"
    assert "step" not in by["execute-declared resolution"]
    for adapter in (
        "adapter outcomes",
        "how an adapter reports a change",
        "read through a domain adapter",
    ):
        assert by["adapter"].get(adapter) == "distinct"
    assert by["read action"]["action"] == "specialises"
    broken = copy.deepcopy(terms)
    next(t for t in broken["terms"] if t["term"] == "base component")["overlaps"] = []
    assert any("component" in p and "overlaps" in p for p in lg.check(broken))
    meaning = {t["term"]: t["meaning"] for t in terms["terms"]}["function slot"]
    assert "roles slot" in meaning and "ledger slot" in meaning and "computation slot" in meaning


def test_a_stale_citation_of_the_functional_wording_is_corrected(terms):
    meaning = {t["term"]: t["meaning"] for t in terms["terms"]}
    assert (
        "raw measure output" in meaning["widened type"]
        and "raw output" not in meaning["widened type"]
    )
    declaration = next(t for t in terms["terms"] if t["term"] == "declaration")
    assert "game declaration" in declaration["aka"]
    for term in ("bind", "adapter"):
        assert term in meaning


def test_each_new_term_of_fa1_section_5_is_in_the_glossary(terms, functional):
    section = (LOGICAL / "FA-1.md").read_text(encoding="utf-8").split("## 5. New terms", 1)[1]
    section = section.split("## 6.", 1)[0]
    cells = re.findall(r"^\| ([^|]+?) \|", section, flags=re.MULTILINE)[2:]
    assert len(cells) == 19, cells
    mine = {lg.norm(n) for t in terms["terms"] for n in (t["term"], *t["aka"])}
    theirs = set(lg.functional_names(functional))
    for cell in cells:
        key = lg.norm(re.sub(r"\(.*?\)", "", cell.split(":")[0]))
        assert key in mine or key in theirs, cell


@pytest.mark.parametrize(
    "name",
    [
        "declaration", "pre-soldered", "slot content", "assembly function", "widened type",
        "execute-declared resolution", "LoopBinding", "boundary", "plugin", "role at a stage", "granted action",
        "role's listing", "listed variables", "guard on a live action", "procedure", "live action", "consider",
        "soldered", "base component", "oracle pattern", "processor",
        "function slot", "slot kinds",
        # FA-1 section 7's new terms for D-7, and the terms of the review round
        "hooks", "scoped items", "answer", "candidate", "process hook", "latency",
        "emulated world", "battery", "board configuration option", "declared reads",
        "assembling function",
    ],
)  # fmt: skip
def test_each_term_the_units_reported_is_a_term_or_a_name_of_one(terms, name):
    mine = {lg.norm(n) for t in terms["terms"] for n in (t["term"], *t["aka"])}
    assert lg.norm(name) in mine


def test_the_retired_names_are_no_term_of_the_glossary(terms):
    """seat, seat view, knob, live knob, instrument, panel, interlock, finding, processor pattern and the
    expected-loss and step entries are named by the glossary's words; `processor` stays an aka of the oracle
    pattern, nothing else, and no retired name is an aka of another term."""
    terms_only = {lg.norm(t["term"]): t["id"] for t in terms["terms"]}
    gone = ("seat", "seat view", "knob", "live knob", "instrument", "panel", "interlock", "finding", "processor",
            "processor pattern", "expected loss impact", "execute declared step")  # fmt: skip
    for name in gone:
        assert lg.norm(name) not in terms_only, name
    akas = {lg.norm(a): t["id"] for t in terms["terms"] for a in t["aka"]}
    assert {a: i for a, i in akas.items() if a in set(map(lg.norm, gone)) - {"processor"}} == {}
    pattern = next(t for t in terms["terms"] if t["term"] == "oracle pattern")
    assert pattern["aka"] == ["processor"]
    ids = {t["id"] for t in terms["terms"]}
    assert not ids & {"seat", "knob", "live-knob", "instrument", "panel", "interlock", "seat-view",
                      "finding", "processor", "processor-pattern", "expected-loss-impact",
                      "execute-declared-step"}  # fmt: skip
    assert {"answer", "granted-action", "guard-on-live-action", "listed-variables", "live-action", "oracle-pattern",
            "role-at-stage", "role-listing", "expected-metric-impact", "execute-declared-resolution"} <= ids  # fmt: skip


def test_the_new_terms_of_fa1_section_7_and_the_option_names_are_defined(terms):
    section = (LOGICAL / "FA-1.md").read_text(encoding="utf-8").split("## 7. ", 1)[1]
    line = next(ln for ln in section.splitlines() if ln.startswith("- **New terms for D-7:**"))
    mine = {lg.norm(n) for t in terms["terms"] for n in (t["term"], *t["aka"])}
    listed = re.sub(r"\(.*?\)", "", line.split(":**", 1)[1]).rstrip(". \n")
    for item in listed.split(","):
        name = {"cost": "latency"}.get(item.strip(), item.strip())
        assert lg.norm(name) in mine or lg.norm(name.rstrip("s")) in mine, name
    option = next(t for t in terms["terms"] if t["term"] == "board configuration option")
    for name in ("rule_reads", "role_reads", "token_reads", "not_evaluated", "assessment_case"):
        assert f"`{name}`" in option["meaning"], name
    assert "`records`" in option["meaning"] and "`sensed_for`" in option["meaning"]
    latency = next(t for t in terms["terms"] if t["term"] == "latency")
    assert "Hooks.latency" in latency["meaning"] and "cost" not in latency["term"]


def test_the_glossary_markdown_equals_the_generated_text(terms):
    assert lg.TARGET.read_text(encoding="utf-8") == lg.render(terms)
    done = run_check("logical.glossary")
    assert done.returncode == 0, done.stderr


def test_a_stale_glossary_file_fails_the_check_mode(terms, tmp_path):
    stale = tmp_path / "glossary.md"
    stale.write_text(lg.render(terms).replace("role at a stage", "chair", 1), encoding="utf-8")
    assert lg.main(["--check"], target=stale) == 1
    stale.write_text(lg.render(terms), encoding="utf-8")
    assert lg.main(["--check"], target=stale) == 0


# --- The symbols of the records and the docstrings -----------------------------------------------------


def docstrings() -> str:
    out = []
    for path in sorted(SPEC_LOGICAL.rglob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                doc = ast.get_docstring(node)
                if doc:
                    out.append(doc)
    return "\n\n".join(out)


@pytest.mark.parametrize(
    "record",
    [
        "FA-1.md",
        "board.md",
        "boundaries.md",
        "crew-stations.md",
        "requirements.md",
        "glossary.md",
    ],
)
def test_the_logical_records_use_no_symbol_that_the_glossaries_do_not_bind(record):
    text = (LOGICAL / record).read_text(encoding="utf-8")
    assert fg.unbound_in_text(text, lg.merged()) == []


def test_the_new_symbols_are_what_the_records_need():
    text = (LOGICAL / "FA-1.md").read_text(encoding="utf-8")
    assert (
        fg.unbound_in_text(text, fg.load()) != []
    )  # without the logical terms, the records are not covered
    assert fg.unbound_in_text(text, lg.merged()) == []


def test_the_specifications_docstrings_use_no_unbound_symbol():
    text = docstrings()
    assert "functional" in text
    assert fg.unbound_in_text(text, lg.merged()) == []
    assert fg.unbound_in_text("The map $zz$ and $\\mathrm{Rel}_a$.", lg.merged()) == ["zz"]


def test_every_public_declaration_field_is_named_in_the_records() -> None:
    """Each public field of the declaration classes is named, as a word, in FA-1, the glossary, the board or the contracts."""
    import dataclasses

    from logical import declarations as dc

    contracts = LOGICAL.parent / "architecture" / "contracts"
    text = "\n".join(
        [
            *(
                (LOGICAL / name).read_text(encoding="utf-8")
                for name in ("FA-1.md", "glossary.yaml", "board.md")
            ),
            *(p.read_text(encoding="utf-8") for p in sorted(contracts.glob("*.md"))),
        ]
    )
    unnamed = [
        f"{cls}.{f.name}"
        for cls in (
            "GameDeclaration",
            "Action",
            "Hooks",
            "Condition",
            "Roles",
            "Metrics",
            "Metric",
            "Rule",
            "EventKind",
            "LogRule",
        )
        for f in dataclasses.fields(getattr(dc, cls))
        if not f.name.startswith("_") and not re.search(rf"\b{re.escape(f.name)}\b", text)
    ]
    print("unnamed:", unnamed)
    assert not unnamed
