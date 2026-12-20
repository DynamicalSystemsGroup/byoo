"""WP24-R8, WP44: the schema validates a real merge document, a plan, a refusal, a rename and where-used; each says what it adds."""

import json
import shutil
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

import scat_tools

ROOT = Path(__file__).resolve().parents[2]
SCHEMA = json.loads((ROOT / "contracts" / "machine-interface.schema.json").read_text())
PAGE = (ROOT / "contracts" / "machine-interface.md").read_text()
V = Draft202012Validator(SCHEMA)
SOURCE = ROOT / "research" / "node-pages" / "vault" / "required"


@pytest.fixture
def vault(tmp_path):
    shutil.copytree(SOURCE, tmp_path / "v")
    return tmp_path / "v"


def test_the_schema_says_version_3_and_names_the_operations():
    assert SCHEMA["$defs"]["SchemaVersion"]["const"] == 3
    desc = SCHEMA["$defs"]["OperationName"]["description"]
    assert "merge" in desc and "where-used" in desc


def test_a_plan_and_a_real_merge_validate(vault):
    plan = scat_tools.merge(
        "right-to-be-forgotten", "data-retention", plan=True, root=vault
    ).to_dict()
    V.validate(plan)
    assert plan["plan"] is True and plan["mode"] == "required" and plan["done_narratives"]
    done = scat_tools.merge("right-to-be-forgotten", "data-retention", root=vault).to_dict()
    V.validate(done)
    assert done["plan"] is False and done["removed"] == ["concern/right-to-be-forgotten.md"]
    assert done["links_rewritten"] and done["changed"]


def test_rows_joined_by_a_merge_validate(vault):
    V.validate(scat_tools.merge("weekly-digest", "digest-email", root=vault).to_dict())


def test_a_refusal_validates(vault):
    d = scat_tools.merge("weekly-digest", "members-lose-the-thread", root=vault).to_dict()
    V.validate(d)
    assert d["ok"] is False and d["refused"] and "plan" not in d


def test_a_where_used_validates(vault):
    d = scat_tools.where_used("community-members", root=vault).to_dict()
    V.validate(d)
    assert d["operation"] == "where-used" and len(d["pages"]) == 6
    refused = scat_tools.where_used("nobody", root=vault).to_dict()
    V.validate(refused)


def test_a_rename_validates_and_a_document_that_leaves_out_what_it_adds_is_rejected(vault):
    d = scat_tools.rename("data-retention", "record-keeping", plan=True, root=vault).to_dict()
    V.validate(d)
    assert d["operation"] == "rename" and d["moved"]["to"] == "concern/record-keeping.md"
    for key in ("plan", "moved", "done_narratives", "links_rewritten"):
        assert not V.is_valid({k: v for k, v in d.items() if k != key}), key
    V.validate(scat_tools.rename("data-retention", "scheduler", root=vault).to_dict())  # a refusal


def test_recurrence_and_review_documents_validate(vault):
    for d in (scat_tools.recurrence(root=vault).to_dict(), scat_tools.review(root=vault).to_dict()):
        V.validate(d)
    r = scat_tools.recurrence(root=vault).to_dict()
    assert r["nodes"] and r["edges"]
    broken = {**r, "nodes": [{k: v for k, v in r["nodes"][0].items() if k != "narrative_count"}]}
    assert not V.is_valid(broken)


def test_a_document_that_leaves_out_what_merge_adds_is_rejected(vault):
    d = scat_tools.merge("right-to-be-forgotten", "data-retention", plan=True, root=vault).to_dict()
    for key in ("plan", "removed", "done_narratives", "links_rewritten"):
        assert not V.is_valid({k: v for k, v in d.items() if k != key}), key
    s = scat_tools.where_used("community-members", root=vault).to_dict()
    for key in ("node", "node_type", "pages"):
        assert not V.is_valid({k: v for k, v in s.items() if k != key}), key


def test_the_page_names_every_field_the_schema_adds():
    row = next(r for r in PAGE.splitlines() if r.startswith("| merge, rename, where-used result"))
    for key in (
        "plan",
        "removed",
        "done_narratives",
        "links_rewritten",
        "node",
        "node_type",
        "pages",
        "moved",
    ):
        assert f"`{key}`" in row
        assert key in SCHEMA["$defs"]["OperationResult"]["properties"]
