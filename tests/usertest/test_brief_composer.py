"""The brief composer builds each actor's brief exactly as the protocol composes it, from the frozen sources.

`docs/user-testing/protocol.md` section 4.1: the brief of a run is, for each actor, exactly (1) the persona
statement of the persona the actor plays (`personas.md` section 2), word for word, for a person; none for a
machine actor; for a product reader, the product reader's brief (protocol 4.5), used where the scenario gives
no brief of its own; (2) the scenario's Brief block for that actor (`scenarios.md`); (3) the standing part of
every brief (protocol 4.2); (4) the documents by kind the scenario names, in the versions recorded in E-2.
Nothing else: no evaluator's side, no criterion, no seeded condition.

The composer is `scripts/usertest/brief.py` (a module with a command line). Every expected brief here is
composed by this test from the frozen documents, read by its own means; the composer's code gives none of it.
The parts are joined by one blank line; a Brief block's choice of process kinds (`[heavy / light / agentic]`)
is the variant's word, in the block's own emphasis; a scenario's addition to a persona statement follows the
statement as a paragraph of its own; the documents follow the standing part as `Documents given, with their
versions:` and one line `- <document> (<version>)` each.
"""

from __future__ import annotations

import importlib.util
import inspect
import re
import subprocess
import sys
from pathlib import Path
from types import ModuleType

import pytest

ROOT = Path(__file__).resolve().parents[2]
COMPOSER = ROOT / "scripts" / "usertest" / "brief.py"
DOCS = ROOT / "docs" / "user-testing"
PROTOCOL, PERSONAS, SCENARIOS = (DOCS / n for n in ("protocol.md", "personas.md", "scenarios.md"))
DOCUMENTS = (("the onboarding (heavy-process path)", "abc1234"), ("the user guide", "abc1234"))
EVALUATORS_SIDE = ("UC-", "Seeded", "Start state", "Evaluator", "evaluator", "Carries", "withheld")


def composer() -> ModuleType:
    assert COMPOSER.is_file(), f"{COMPOSER.relative_to(ROOT)} is missing"
    spec = importlib.util.spec_from_file_location("usertest_brief", COMPOSER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def routing_composer() -> ModuleType:
    """The composer, offering the routed brief of an assistant with no Brief block (`routed=True`)."""
    module = composer()
    assert "routed" in inspect.signature(module.compose).parameters, "compose takes no `routed`"
    return module


# ---- the sources, read by this test ---------------------------------------------------------------------


def between(text: str, start: str, stop: str = r"^#{2,3} |^---$") -> str:
    """The lines after the line starting with `start`, up to the next heading or rule."""
    lines = text.splitlines()
    first = next(i for i, line in enumerate(lines) if line.startswith(start)) + 1
    rest = []
    for line in lines[first:]:
        if re.match(stop, line):
            break
        rest.append(line)
    return "\n".join(rest)


def quoted(block: str) -> str:
    """The first blockquote of `block`, its markers taken off, its paragraphs kept."""
    lines, started = [], False
    for line in block.splitlines():
        if line.startswith(">"):
            started = True
            lines.append(line[2:] if line.startswith("> ") else "")
        elif started:
            break
    return "\n".join(lines)


def paragraphs(block: str) -> str:
    return "\n\n".join(p.strip() for p in block.strip().split("\n\n") if p.strip())


def standing() -> str:
    return quoted(between(PROTOCOL.read_text(), "### 4.2 The standing part"))


def readers_brief() -> str:
    return quoted(between(PROTOCOL.read_text(), "### 4.5 The product reader's brief"))


def statement(persona: str) -> str:
    return paragraphs(between(PERSONAS.read_text(), f"### {persona} The statement"))


def scenario_block(scenario: str, heading: str) -> str:
    """The Brief block under the line `**Brief (<heading>).**` of the scenario's section."""
    body = between(SCENARIOS.read_text(), f"### {scenario} ", r"^#{2,3} ")
    return quoted(between(body, f"**Brief ({heading}", r"^\*\*Brief |^#{2,3} "))


def documents_part(documents=DOCUMENTS) -> str:
    return "Documents given, with their versions:\n" + "\n".join(
        f"- {name} ({version})" for name, version in documents
    )


def joined(*parts: str) -> str:
    return "\n\n".join(parts) + "\n"


# ---- the briefs -----------------------------------------------------------------------------------------


def test_a_persons_brief_is_the_statement_the_block_the_standing_part_and_the_documents():
    addition = "You have not used byoo before."
    got = composer().compose(
        "SC-F.1",
        "the user",
        kind="person",
        persona="P1",
        variant="heavy",
        addition=addition,
        documents=DOCUMENTS,
    )
    block = scenario_block("SC-F.1", "given to the user")
    assert "**[heavy / light / agentic]**" in block  # the source offers the three kinds
    block = block.replace("**[heavy / light / agentic]**", "**heavy**")
    assert got == joined(statement("P1"), addition, block, standing(), documents_part())


def test_a_persons_brief_without_an_addition_or_a_variant():
    got = composer().compose("SC-3.2", "R2", kind="person", persona="P3", documents=DOCUMENTS)
    block = scenario_block("SC-3.2", "given to the co-maintainer R2")
    assert got == joined(statement("P3"), block, standing(), documents_part())


def test_a_machine_actors_brief_has_no_persona_statement():
    got = composer().compose("SC-3.2", "A1", kind="machine", documents=DOCUMENTS)
    block = scenario_block("SC-3.2", "given to the curator agent A1")
    assert got == joined(block, standing(), documents_part())
    for persona in ("P1", "P2", "P3", "P4", "P5"):
        assert statement(persona).split(".")[0] not in got, persona


def test_a_product_reader_gets_the_protocols_brief_where_the_scenario_gives_none():
    product = (("the exported product", "state version 7"),)
    got = composer().compose("SC-3.1", None, kind="reader", documents=product)
    assert got == joined(readers_brief(), standing(), documents_part(product))


def test_a_product_reader_gets_the_scenarios_own_brief_where_it_gives_one():
    got = composer().compose("SC-3.2", "PR2", kind="reader", documents=DOCUMENTS)
    block = scenario_block("SC-3.2", "given to the product reader PR2")
    assert got == joined(block, standing(), documents_part())
    assert readers_brief() not in got


@pytest.mark.parametrize(
    ("scenario", "heading", "kind", "persona"),
    [
        ("SC-2.1", "session 1", "person", "P2"),
        ("SC-2.1", "fresh user", "person", "P2"),
        ("SC-3.1", "session 1", "person", "P3"),
        ("SC-3.1", "fresh user", "person", "P3"),
        ("SC-3.2", "R1", "person", "P3"),
        ("SC-3.3", "the user", "person", "P3"),
        ("SC-4.1", "the operator", "person", "P4"),
        ("SC-4.1", "A1, A2", "machine", None),
        ("SC-5.1", "the user", "person", "P5"),
    ],
)
def test_no_brief_carries_the_evaluators_side(scenario, heading, kind, persona):
    got = composer().compose(scenario, heading, kind=kind, persona=persona)
    for word in EVALUATORS_SIDE:
        assert word not in got, (scenario, heading, word)
    assert standing() in got


@pytest.mark.parametrize("scenario", ["SC-2.1", "SC-3.1", "SC-3.3"])
def test_an_assistant_with_no_brief_block_gets_the_standing_part_and_its_routed_documents(scenario):
    routed = (("the reference", "abc1234"),)
    got = routing_composer().compose(scenario, "A1", kind="machine", routed=True, documents=routed)
    assert got == joined(standing(), documents_part(routed))


@pytest.mark.parametrize(
    ("scenario", "heading", "kind", "why"),
    [
        ("SC-3.1", "A1", "machine", "a machine actor with no block, not asked for as routed"),
    ],
)
def test_an_assistant_with_no_block_is_refused_unless_asked_for_as_routed(
    scenario, heading, kind, why
):
    with pytest.raises(ValueError):
        composer().compose(scenario, heading, kind=kind)


@pytest.mark.parametrize(
    ("scenario", "heading", "kind", "why"),
    [
        ("SC-3.2", "A1", "machine", "a machine actor that has a Brief block"),
        ("SC-4.1", "A1", "machine", "a machine actor named in a block's heading"),
        ("SC-3.1", "A9", "machine", "an actor the scenario does not list"),
        ("SC-3.1", None, "machine", "no actor named"),
        ("SC-3.1", "R1", "person", "a person asked for as routed"),
        ("SC-3.1", "PR", "reader", "a reader asked for as routed"),
    ],
)
def test_a_routed_brief_is_refused_where_the_actor_has_a_block_or_is_no_assistant(
    scenario, heading, kind, why
):
    persona = "P3" if kind == "person" else None
    module = routing_composer()
    with pytest.raises(ValueError):
        module.compose(scenario, heading, kind=kind, persona=persona, routed=True)


# ---- what the composer refuses ----------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("scenario", "heading", "kind", "persona", "variant", "why"),
    [
        ("SC-3.1", "user", "person", "P3", None, "two Brief blocks match"),
        ("SC-3.1", "R9", "person", "P3", None, "no Brief block matches"),
        ("SC-9.9", "user", "person", "P3", None, "no such scenario"),
        ("SC-F.1", "user", "person", "P1", None, "the block offers kinds and no variant is given"),
        ("SC-3.2", "R2", "person", "P3", "heavy", "a variant where the block offers none"),
        ("SC-F.1", "user", "person", "P1", "local", "a variant the block does not offer"),
        ("SC-3.2", "R2", "person", None, None, "a person with no persona"),
        ("SC-3.2", "A1", "machine", "P3", None, "a machine actor with a persona"),
        ("SC-3.2", "R2", "someone", "P3", None, "an unknown kind"),
        ("SC-3.2", "R2", "person", "P9", None, "an unknown persona"),
        ("SC-4.2", "agent A1", "machine", None, None, "a brief given by reference"),
        ("SC-3.1", None, "person", "P3", None, "no Brief block named for a person"),
        (
            "SC-3.2",
            None,
            "reader",
            None,
            None,
            "the protocol's reader brief where the scenario gives one",
        ),
        ("SC-9.9", None, "reader", None, None, "a reader of no such scenario"),
    ],
)
def test_the_composer_refuses_what_the_sources_do_not_settle(
    scenario, heading, kind, persona, variant, why
):
    module = composer()
    with pytest.raises(ValueError):
        module.compose(scenario, heading, kind=kind, persona=persona, variant=variant)


def test_the_command_line_prints_what_compose_returns(tmp_path):
    module = composer()
    expected = module.compose(
        "SC-F.1", "the user", kind="person", persona="P2", variant="light", documents=DOCUMENTS
    )
    argv = [sys.executable, str(COMPOSER), "SC-F.1", "--brief", "the user", "--kind", "person"]
    argv += ["--persona", "P2", "--variant", "light"]
    for name, version in DOCUMENTS:
        argv += ["--document", name, version]
    done = subprocess.run(argv, check=False, capture_output=True, text=True, timeout=60)
    assert done.returncode == 0, done.stderr[-800:]
    assert done.stdout == expected
    refused = subprocess.run(
        [sys.executable, str(COMPOSER), "SC-3.1", "--brief", "user", "--kind", "person"],
        check=False,
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert refused.returncode == 2 and refused.stdout == "", refused.returncode
