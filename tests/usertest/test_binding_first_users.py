"""The first users' runs, SC-F.1/heavy and SC-F.1/light, are bound before they are run (protocol 5.1, section 8).

Each run's record, `work-packages/WP6e-runs/pass-1/SC-F.1-<variant>.md`, holds the binding: the pairing and its
versions, the form, the start state with its hashes, the start check, the test identity marked synthetic, the
documents given with their versions; and the user's brief is `briefs/SC-F.1-<variant>-U.txt` beside it. What
each is checked against, read here from its own source:

- the record is a complete run record by `test_record.py`'s check (the protocol's form);
- the documents given are the onboarding of the variant's kind (`docs/guide/<variant>.md`) and the documents it
  points to (its links), each at the recorded commit with the recorded blob, and nothing else (E-2; UC-5 iv),
  each given at the path the run harness lays it out at (`documents/<path from the folder they share>`);
- the brief is the protocol's composition (section 4.1) of the frozen texts: the persona statement of the
  variant's persona, word for word, then the scenario's addition to it (`with "<phrase>" added`), addressed to
  the user as every statement is (personas.md section 2), then SC-F.1's Brief block with the variant's kind, the
  standing part and the documents of E-2; and it is what the composer makes of them;
- the identity is a test identity marked synthetic in the disposable form's bindings, in the role E-1 states;
- on the hosted form (the disposable entries form, served to a client in another process, as
  `test_hosted_call.py` serves it), the entry the onboarding names answers with the versions E-1 records and the
  seed E-9 names, the identity is answered as a test identity, and no instance exists (E-4's start: none);
- every "tests only if" condition of scenarios.md section 8.5 that concerns a criterion SC-F.1 carries is in the
  start check (there are none, and the record says so).
No provider and no network beyond 127.0.0.1; no container image.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
from pathlib import Path, PurePosixPath

import pytest
from byoo_surface.mcp import settings as config
from test_brief_composer import composer, joined, scenario_block, standing, statement
from test_hosted_call import call, entries_env, served, stopped
from test_record import problems, table

ROOT = Path(__file__).resolve().parents[2]
PASS = ROOT / "work-packages" / "WP6e-runs" / "pass-1"
SCENARIOS = ROOT / "docs" / "user-testing" / "scenarios.md"
MATRIX = ROOT / "docs" / "registry" / "matrix.md"
BINDINGS = ROOT / "deploy" / "disposable" / "operator" / "bindings-entries.json"
VARIANTS = ("heavy", "light")
GIVEN = re.compile(
    r"^- (\S+) \(commit ([0-9a-f]+), blob ([0-9a-f]{40})\), given as `([^`]+)`: (.+)$"
)


def section_of_scenario() -> str:
    text = SCENARIOS.read_text()
    return text.split("### SC-F.1 ", 1)[1].split("\n## ", 1)[0]


def variant_line() -> str:
    return next(
        line
        for line in section_of_scenario().splitlines()
        if line.startswith("**Persona statement for each variant.**")
    )


def persona_of(variant: str) -> str:
    return {v: p for p, v in re.findall(r"(P\d+) \(/(\w+)\)", variant_line())}[variant]


def the_addition() -> str:
    """The scenario's addition, addressed to the user as each persona statement is (its "has" is "have")."""
    phrase = re.search(r'with "([^"]+)" added', variant_line()).group(1)
    verb, rest = phrase.split(" ", 1)
    assert verb == "has", phrase  # the third person the statement's address turns into the second
    return f"You have {rest}."


def record(variant: str) -> str:
    path = PASS / f"SC-F.1-{variant}.md"
    assert path.is_file(), f"{path.relative_to(ROOT)} is missing"
    return path.read_text()


def field(text: str, name: str) -> str:
    """The field's text under its heading line, up to the next heading."""
    body = text.split(f"## {name} ", 1)[1].split("\n", 1)[1]
    return re.split(r"^## ", body, flags=re.MULTILINE)[0]


def given(text: str) -> list[tuple[str, str, str, str, str]]:
    found = [m.groups() for line in field(text, "E-2").splitlines() if (m := GIVEN.match(line))]
    assert found, "E-2 lists no document given"
    return found


def laid_out(documents) -> dict[str, str]:
    """Where the run harness puts each given document: under `documents/`, at its path from the folder all the
    given documents share (so that links between them resolve)."""
    paths = [PurePosixPath(d[0]) for d in documents]
    shared = PurePosixPath(os.path.commonpath([str(p.parent) for p in paths]))
    return {str(p): f"documents/{p.relative_to(shared)}" for p in paths}


def git(*args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(ROOT), *args], check=True, capture_output=True, text=True
    ).stdout.strip()


def entry_of(variant: str) -> str:
    """The entry the onboarding of the variant's kind names."""
    onboarding = (ROOT / "docs" / "guide" / f"{variant}.md").read_text()
    return re.search(r"with the entry named `([a-z-]+)`", onboarding).group(1)


def identities(text: str) -> list[dict[str, str]]:
    return table(field(text, "E-1"), "id", "kind", "role", "class")


@pytest.mark.parametrize("variant", VARIANTS)
def test_each_record_is_a_complete_run_record_of_a_hosted_synthetic_run(variant):
    text = record(variant)
    assert problems(text) == []
    e1 = field(text, "E-1")
    assert re.search(r"^- Form: hosted\b", e1, re.MULTILINE), e1
    assert re.search(r"^- Real or synthetic run: synthetic\b", e1, re.MULTILINE), e1
    assert f"scenario SC-F.1/{variant} " in e1 and f"persona {persona_of(variant)} " in e1, e1


@pytest.mark.parametrize("variant", VARIANTS)
def test_the_documents_given_are_the_onboarding_and_the_documents_it_points_to(variant):
    documents = given(record(variant))
    onboarding, commit = documents[0][0], documents[0][1]
    assert onboarding == f"docs/guide/{variant}.md", documents
    text = git("show", f"{commit}:{onboarding}")
    links = {
        (Path(onboarding).parent / target.split("#")[0]).resolve().relative_to(ROOT).as_posix()
        for target in re.findall(r"\]\(([^)]+\.md(?:#[^)]*)?)\)", text)
    } - {onboarding}
    assert {d[0] for d in documents[1:]} == links, documents
    assert len(documents) == len({d[0] for d in documents}), documents
    for path, at, blob, name, _kind in documents:
        assert git("rev-parse", f"{at}:{path}") == blob, path
        assert (
            subprocess.run(
                ["git", "-C", str(ROOT), "merge-base", "--is-ancestor", at, "HEAD"], check=False
            ).returncode
            == 0
        ), (path, at)
        assert name == laid_out(documents)[path], (path, name)


@pytest.mark.parametrize("variant", VARIANTS)
def test_the_brief_is_the_protocols_composition_of_its_sources(variant):
    path = PASS / "briefs" / f"SC-F.1-{variant}-U.txt"
    assert path.is_file(), f"{path.relative_to(ROOT)} is missing"
    brief = path.read_text()
    persona, addition = persona_of(variant), the_addition()
    choice = re.search(r"\*\*\[[a-z]+(?: / [a-z]+)+\]\*\*", scenario_block("SC-F.1", "given to"))
    assert choice and variant in choice.group(0), choice
    block = scenario_block("SC-F.1", "given to").replace(choice.group(0), f"**{variant}**")
    documents = [
        (f"{name}: {kind}", f"commit {at}") for _p, at, _b, name, kind in given(record(variant))
    ]
    listed = "Documents given, with their versions:\n" + "\n".join(
        f"- {name} ({version})" for name, version in documents
    )
    assert brief == joined(statement(persona), addition, block, standing(), listed)
    made = composer().compose(
        "SC-F.1",
        "the user",
        kind="person",
        persona=persona,
        variant=variant,
        addition=addition,
        documents=documents,
    )
    assert brief == made


@pytest.mark.parametrize("variant", VARIANTS)
def test_the_identity_is_a_test_identity_marked_synthetic(variant):
    rows = identities(record(variant))
    assert [(r["kind"], r["class"]) for r in rows] == [("person", "synthetic person")], rows
    bindings = json.loads(BINDINGS.read_text())["bindings"]
    (row,) = rows
    bound = [
        b
        for b in bindings
        if b["instance"] == f"{entry_of(variant)}-1" and b["subject"] == row["id"]
    ]
    assert [(b["role"], b["test"]) for b in bound] == [(row["role"], True)], (row, bound)


@pytest.mark.parametrize("variant", VARIANTS)
def test_the_hosted_form_answers_with_the_bound_versions_seed_identity_and_no_instance(
    variant, tmp_path
):
    text = record(variant)
    entry = entry_of(variant)
    (row,) = identities(text)
    resource = entries_env([entry])[config.RESOURCE_VARIABLE]
    child, address, bearers = served(tmp_path, [entry])
    try:
        (listed,) = call(address, resource, bearers[row["id"]], "surface.entries", {})["value"]
        state = call(address, resource, bearers[row["id"]], "surface.state", {})
        who = call(address, resource, bearers[row["id"]], "surface.whoami", {})["value"]
    finally:
        stopped(child)
    pairing = re.search(r"^- Pairing: (.*)$", field(text, "E-1"), re.MULTILINE).group(1)
    assert listed["name"] == entry and listed["accepted"] is True, listed
    assert f"entry `{entry}`" in pairing, pairing
    for side in ("process", "domain"):  # the instance's own report, beside the matrix's version
        reported = re.escape(listed["versions"][side])
        clause = rf"{side} \S+ \([^;]+ at start / [^;]+; the instance reports [^;]*{reported}"
        assert re.search(clause, pairing), (side, pairing)
    seeds = [s for s in listed["seeds"] if f"seed `{s}`" in field(text, "E-9")]
    assert len(seeds) == 1, (listed["seeds"], field(text, "E-9"))
    assert state["outcome"] == "error" and state["kind"] == "surface:unknown-instance", state
    assert re.match(r"\s*State none ", field(text, "E-4")) and "trajectory none" in field(
        text, "E-4"
    )
    assert (who["test"], who["role"], who["subject"]) == (True, row["role"], row["id"]), who
    assert who["actor"].startswith("synthetic:"), who


@pytest.mark.parametrize("variant", VARIANTS)
def test_the_start_check_names_every_condition_that_concerns_a_carried_criterion(variant):
    carries = re.search(r"^\| \*\*Carries\*\* \| (.*) \|$", section_of_scenario(), re.MULTILINE)
    carried = set(re.findall(r"UC-\d+[a-z]?", carries.group(1)))
    conditions = SCENARIOS.read_text().split("### 8.5 ", 1)[1].split("\n### ", 1)[0]
    concerning = [
        criterion
        for criterion in re.findall(r"^\| (UC-\d+[a-z]?)\b", conditions, re.MULTILINE)
        if criterion in carried
    ]
    check = re.search(r"^- Start check .*$", field(record(variant), "E-1"), re.MULTILINE)
    assert check, "E-1 records no start check"
    if concerning:
        for criterion in concerning:
            assert re.search(rf"{criterion}\b.*\b(met|not met)\b", check.group(0)), criterion
    else:
        assert "none to check" in check.group(0), check.group(0)
        for criterion in sorted(carried):
            assert criterion in check.group(0), criterion


@pytest.mark.parametrize("variant", VARIANTS)
def test_the_pairing_carries_the_versions_the_matrix_lists(variant):
    entry = entry_of(variant)
    row = re.search(
        rf"^Process `([a-z]+)` (\S+), domain `([a-z]+)` (\S+); tried as the listed pairing `{entry}`",
        MATRIX.read_text(),
        re.MULTILINE,
    )
    assert row, entry
    process, process_version, domain, domain_version = row.groups()
    pairing = re.search(r"^- Pairing: (.*)$", field(record(variant), "E-1"), re.MULTILINE).group(1)
    assert f"process {process} ({process_version} at start / " in pairing, pairing
    assert f"domain {domain} ({domain_version} at start / " in pairing, pairing
