"""WP6b-2 R-11 (G4, D-5): the agentic getting-started path, `docs/guide/agentic.md`, is run as written.

It is played as the heavy and light pages are, by `test_guide_getting_started.play`: each `byoo-surface` command
in order in an empty folder, with the exit status and the result lines the page states. Then the path's own
claims: the pairing's attribute keys are named in the page; the agent's sign-off is the one refusal, and the
person's lands; the product the page names exists and says who did what with what words. It is the same walk
as the record of the finish line, `docs/agentic/use-path.md`, so the page and the record give the same commands
in the same order (the page is cut from the record); and the user's set links the page.
"""

from __future__ import annotations

import json

import pytest
import test_guide_getting_started as paths

PAGE = "agentic.md"
RECORD = "../agentic/use-path.md"
"""The record of the finish line, read by the same parser, relative to the guide's folder."""


@pytest.fixture(scope="module")
def agentic(tmp_path_factory):
    return paths.play(PAGE, tmp_path_factory.mktemp("agentic"))


def commands(name: str) -> list[list[str]]:
    return [item.argv for item in paths.parse(name) if isinstance(item, paths.Step)]


def test_the_agentic_path_runs_as_written_and_shows_the_results_it_states(agentic):
    assert len(agentic.steps) >= 12
    assert sum(1 for s in agentic.steps if s.shown) >= 10


def test_the_agentic_path_reads_the_attributes_and_names_every_key(agentic):
    text = (paths.GUIDE / PAGE).read_text()
    keys = paths.attribute_keys(agentic, "agentic-glossary")
    assert len(keys) == 4
    for key in keys:
        assert key in text, key
    assert "cite" in text


def test_only_the_person_signs_off_and_the_agent_is_refused(agentic):
    # the deciders are enforced, so the agent's move is refused as another role's (`docs/registry/registry.md`; the
    # kind as `docs/guide/user.md`'s table names it)
    assert paths.kinds(agentic) == ["decider-not-allowed"]
    signers = [s.argv for s in agentic.steps if "signoff" in s.argv]
    # the agent first, then the person with `--actor chief`
    assert [("--actor" in argv) for argv in signers] == [False, True]


def test_the_agentic_path_exports_a_product_that_says_who_did_what_with_what_words(agentic):
    folder = paths.product_of(agentic)
    md = (folder / "product.md").read_text()
    for action in ('"@start"', '"add_entry"', '"waive"', '"accept"', '"revise_entry"'):
        assert action in md, action
    assert '- actor: "Agent"' in md and '- role: "ace"' in md
    assert '- actor: "Chief"' in md and '- role: "chief-engineer"' in md
    assert "I read the handbook on mantle: this is the makers canonical definition" in md
    assert "the handbook gives mantle on p. 52; a page lets a reader check it" in md
    manifest = json.loads((folder / "manifest.json").read_text())
    assert manifest["pairing"]["entry"] == "agentic-glossary"


def test_the_page_and_the_record_of_the_finish_line_give_the_same_walk():
    page, record = commands(PAGE), commands(RECORD)
    assert len(page) >= 12
    assert page == record


def test_the_users_set_links_the_agentic_path():
    readme = (paths.GUIDE / "README.md").read_text()
    assert "(agentic.md)" in readme
