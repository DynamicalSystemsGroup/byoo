"""WP47: the contradictions settled. One answer to who sets status, whether `stub` makes a contributor page, where
`architecture.md` lives, where the assistant's rules live and what the word `kind` names; the word "authority" is
retired for the actant types."""

import re
import shutil
from pathlib import Path

import pytest

import scat_tools
from scat_tools.mcp_server import prompts

ROOT = Path(__file__).resolve().parents[2]
EXAMPLES = ROOT / "contracts" / "examples"
ASSISTANT = (ROOT / "contracts" / "assistant.md").read_text(encoding="utf-8")


def flat(text: str) -> str:
    return " ".join(text.split())


def tracked(*parts: str) -> list[Path]:
    """The files under the named folders or files, as paths."""
    out = []
    for part in parts:
        p = ROOT / part
        out += [f for f in p.rglob("*") if f.is_file()] if p.is_dir() else [p]
    return out


# R1 (and D-249): the word "authority" is gone from the places that state who may do what.
RETIRED_IN = ("contracts", "skills", "docs/architecture.md", "docs/coding.md", "docs/chat-path.md", "docs/norms.md",
              "docs/roles.md", "docs/reference/mcp.md", "docs/reference/terms.md", "glossary.yml", "GLOSSARY.md",
              "src/scat_tools/mcp_server", "src/scat_tools/cli.py")  # fmt: skip


def test_the_word_authority_is_retired_for_the_actant_types():
    found = []
    for f in tracked(*RETIRED_IN):
        if f.suffix in {".pyc"}:
            continue
        for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            if re.search(r"\bauthorit(y|ies)\b", line, re.IGNORECASE):
                found.append(f"{f.relative_to(ROOT)}:{n}")
    assert not found, found


def test_actant_has_a_glossary_entry_and_the_tables_name_the_three_types():
    assert "| **actant** |" in (ROOT / "GLOSSARY.md").read_text(encoding="utf-8")
    for path in ("contracts/assistant.md", "docs/architecture.md"):
        text = (ROOT / path).read_text(encoding="utf-8")
        for cell in ("Human user", "CLI tools", "AI assistant"):
            assert f"{cell}**|" in text.replace("| ", "|") or f"| {cell} |" in text, (path, cell)
        assert "roles.md" in text, path
        assert "organiser" in text, path


# R2: one answer on status. The assistant may set `stub` or `draft`, never `done`.
def test_the_contract_the_prompts_and_the_server_give_one_answer_on_status():
    a3 = re.search(r"^- \*\*A3\.\*\* (.*?)(?=^- \*\*A)", ASSISTANT, re.DOTALL | re.MULTILINE).group(
        1
    )
    assert "set status to `stub` or `draft` (never `done`" in flat(a3)
    assert "set a page's status to `stub` or `draft` (`set_status`), never `done`" in flat(
        prompts.RULES
    )
    skill = (ROOT / "skills" / "scat-coding" / "SKILL.md").read_text(encoding="utf-8")
    assert "set status to `stub` or `draft` (never `done`" in flat(skill)


def test_the_server_sets_stub_and_draft_and_refuses_done(tmp_path):
    sys_path = str(ROOT / "tests" / "mcp_server")
    import sys

    sys.path.insert(0, sys_path)
    from mcputil import call, copy_vault, serve

    vault = copy_vault(tmp_path / "v")
    with serve(vault) as url:
        for status in ("stub", "draft"):
            doc = call(url, "set_status", {"page": "funders-meeting", "status": status})
            assert doc["ok"] is True, status
        doc = call(url, "set_status", {"page": "funders-meeting", "status": "done"})
        assert doc["ok"] is False and doc["refused"]


# R3: `kind` is a filter (marks.py); a plot prints it as a label beside a narrative's name (plots.py).
def test_src_reads_a_narratives_kind_only_in_the_filter():
    readers = []
    for f in (ROOT / "src" / "scat_tools").rglob("*.py"):
        if re.search(r"\b(nar|narrative|n)\.kind\b", f.read_text(encoding="utf-8")):
            readers.append(f.name)
    assert sorted(readers) == ["marks.py", "plots.py"]


def test_the_page_contract_says_a_mark_is_a_filter():
    text = flat((ROOT / "contracts" / "page-contracts.md").read_text(encoding="utf-8"))
    assert "A mark is a filter and nothing more: `kind` has no other effect" in text


# R4: `stub` makes a contributor page where the mode is required or optional, and refuses it where disallowed.
def test_the_three_texts_agree_on_the_contributor_stub():
    page = flat((ROOT / "contracts" / "page-contracts.md").read_text(encoding="utf-8"))
    cat = flat((ROOT / "contracts" / "rule-catalogue.md").read_text(encoding="utf-8"))
    cli = flat((ROOT / "docs" / "reference" / "cli.md").read_text(encoding="utf-8"))
    assert "`contributor` where the vault's attribution mode is `required` or `optional`" in page
    assert "refuses `contributor` where the mode is `disallowed`" in page
    assert (
        "`contributor` where the attribution mode is `required` or `optional` (it refuses it where the mode is `disallowed`)"
        in cat
    )
    assert "a contributor page (refused where the mode is disallowed)" in cli
    assert "a contributor page is made by hand" not in page


@pytest.mark.parametrize(
    "mode, made", [("required", True), ("optional", True), ("disallowed", False)]
)
def test_stub_makes_a_contributor_page_by_mode(tmp_path, mode, made):
    root = tmp_path / "v"
    shutil.copytree(EXAMPLES, root)
    (root / "scat.toml").write_text(f'attribution = "{mode}"\n\n[caps]\nstakeholder = 3\n', "utf-8")
    result = scat_tools.stub("ada-quill", type="contributor", root=root)
    assert result.ok is made
    assert (root / "contributor" / "ada-quill.md").is_file() is made


# R6: one architecture.md.
def test_exactly_one_file_is_named_architecture_md():
    found = [p for d in ("contracts", "docs") for p in (ROOT / d).rglob("architecture.md")]
    assert [p.relative_to(ROOT).as_posix() for p in found] == ["docs/architecture.md"]
    assert not (ROOT / "docs" / "architecture.md").is_symlink()
    for f in tracked("contracts", "docs", "skills", "mkdocs.yml", "src"):
        if f.suffix in {".md", ".yml", ".py", ".toml"}:
            assert "contracts/architecture.md" not in f.read_text(encoding="utf-8"), f


# R7: one source for the assistant's rules.
def test_the_sync_script_passes_on_the_repository():
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "sync_assistant", ROOT / "scripts" / "sync_assistant.py"
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert mod.problems() == []
    assert mod.main(["--check"]) == 0


def test_the_sync_script_catches_a_drifted_skill_and_a_lost_prompt_rule(tmp_path, monkeypatch):
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "sync_assistant2", ROOT / "scripts" / "sync_assistant.py"
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    skill = tmp_path / "SKILL.md"
    skill.write_text(
        mod.SKILL.read_text(encoding="utf-8").replace("**A11.**", "**A11x.**", 1), encoding="utf-8"
    )
    monkeypatch.setattr(mod, "SKILL", skill)
    got = mod.problems(skill=skill)
    assert any("differs" in p for p in got)
    prompts_py = tmp_path / "prompts.py"
    prompts_py.write_text(
        mod.PROMPTS.read_text(encoding="utf-8").replace(
            "correct because the check passed", "fine because it passed", 1
        ),
        encoding="utf-8",
    )
    got = mod.problems(prompts=prompts_py)
    assert any(p.startswith("A11 is not carried") for p in got)


# R8: the four uses of `kind` are in one table.
def test_the_kind_table_names_all_four_meanings():
    text = (ROOT / "contracts" / "machine-interface.md").read_text(encoding="utf-8")
    section = text.split("## The word `kind`", 1)[1].split("\n## ", 1)[0]
    for meaning in ("A narrative's kind", "A result's kind", "A fix's kind", "A predicate's kind"):
        assert f"| {meaning} |" in section, meaning
