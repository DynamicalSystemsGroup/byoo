"""WP8 R-7 and mission R-16 (carried by WP7's U3: needs H-7 and H-18): the author's guide, `docs/guide/author.md`.

What the guide says is checked, not assumed:

- coverage: every element a declaration supplies is cited at least once. The contracts mark none of their elements
  as the base's alone, so this is read as every element of the process contract (`PC-n`) and of the domain contract
  (`DC-n`), which includes the attribute element PC-33 and the names and versions PC-34 and DC-14; and every
  assembly reason `RR-n` of the assembly checks is cited. The ids are read from the contracts, never from the guide;
  a planted missing id is shown to be caught;
- the worked entry: the commands of the guide are run as written in an empty folder (the same player as the
  getting-started paths), each with its stated exit status and result; the entry the guide writes assembles and
  is a bundle the surface installs; the two broken variants it shows print the reasons it states;
- registering: the entry-point declaration the guide gives resolves to the bundle, and a distribution that
  declares it is found by name by the command line;
- the guide's links resolve, it points to the operator's guide for a hosted service, and the user's set lists it.
"""

from __future__ import annotations

import re
import subprocess
import sys
import tomllib
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import pytest
import test_guide_getting_started as paths
import test_guide_links as links

from byoo.assembly import ConcreteTool, assemble

ROOT = Path(__file__).resolve().parents[2]
GUIDE = ROOT / "docs" / "guide"
CONTRACTS = ROOT / "docs" / "contracts"
FENCE = re.compile(r"^```(\w*)\n(.*?)^```", re.DOTALL | re.MULTILINE)


def guide_text() -> str:
    assert (GUIDE / "author.md").is_file(), "docs/guide/author.md does not exist"
    return (GUIDE / "author.md").read_text()


def contract_ids(prefix: str, document: str, section: str | None = None) -> list[str]:
    """The ids `prefix-n` that head a table row of `document`, in order of first appearance."""
    text = (CONTRACTS / document).read_text()
    if section:
        text = text.split(f"\n## {section}\n", 1)[1].split("\n## ", 1)[0]
    found = re.findall(rf"^\| ({prefix}-\d+) \|", text, re.MULTILINE)
    return list(dict.fromkeys(found))


def element_ids() -> list[str]:
    ids = contract_ids("PC", "process-contract.md") + contract_ids("DC", "domain-contract.md")
    assert len(ids) >= 50, len(ids)
    return ids


def reason_ids() -> list[str]:
    ids = contract_ids("RR", "assembly-checks.md", "The rejection reasons")
    assert len(ids) >= 90, len(ids)
    return ids


def uncited(text: str, ids: list[str]) -> list[str]:
    return [i for i in ids if not re.search(rf"\b{re.escape(i)}\b", text)]


# ---- coverage


def test_every_element_a_declaration_supplies_is_cited():
    assert uncited(guide_text(), element_ids()) == []


def test_the_named_elements_are_among_those_read_from_the_contracts():
    ids = element_ids()
    for named in ("PC-33", "PC-34", "DC-14"):
        assert named in ids


def test_every_assembly_reason_is_cited():
    assert uncited(guide_text(), reason_ids()) == []


def test_a_planted_missing_id_is_caught_and_a_shorter_id_is_not_a_citation():
    text = guide_text()
    assert uncited(text.replace("PC-17", "PC-x"), element_ids()) == ["PC-17"]
    assert uncited(text.replace("RR-17", "RR-x"), reason_ids()) == ["RR-17"]
    assert uncited("RR-17", ["RR-1"]) == ["RR-1"]


# ---- the worked entry


def blocks(lang: str) -> list[str]:
    return [body for tag, body in FENCE.findall(guide_text()) if tag == lang]


def entry_source() -> str:
    """The module the guide writes, from its `cat > notes_entry.py` block."""
    for body in blocks("sh"):
        m = re.search(r"cat > notes_entry\.py <<'EOF'\n(.*?)^EOF$", body, re.DOTALL | re.MULTILINE)
        if m:
            return m.group(1)
    raise AssertionError("the guide never writes notes_entry.py")


def load_entry(folder: Path):
    path = folder / "notes_entry.py"
    path.write_text(entry_source())
    spec = spec_from_file_location("notes_entry_of_the_guide", path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def played(tmp_path_factory):
    assert (GUIDE / "author.md").is_file(), "docs/guide/author.md does not exist"
    return paths.play("author.md", tmp_path_factory.mktemp("author"))


def test_the_commands_of_the_guide_run_as_written_and_show_the_results_it_states(played):
    assert len(played.steps) >= 5
    assert sum(1 for s in played.steps if s.shown) >= 4
    refused = [s for s in played.steps if s.exits == 3]
    assert refused, "the guide shows no refusal of the worked entry"


def test_the_entry_the_guide_writes_assembles_and_is_a_bundle_the_surface_installs(tmp_path):
    from byoo_surface.layer.bundle import installed_of
    from byoo_surface.layer.refusals import SurfaceError

    module = load_entry(tmp_path)
    assert isinstance(assemble(module.PAIRING), ConcreteTool)
    assert not isinstance(installed_of(module.BUNDLE), SurfaceError)


def test_the_broken_variants_print_the_reasons_the_guide_states(tmp_path):
    load_entry(tmp_path)
    snippets = blocks("python")
    shown = blocks("output")
    assert len(snippets) == len(shown) >= 1
    env = {**paths.clean_env(), "PYTHONPATH": "."}
    for code, stated in zip(snippets, shown, strict=True):
        done = subprocess.run(
            [sys.executable, "-c", code],
            cwd=tmp_path,
            env=env,
            capture_output=True,
            text=True,
            timeout=120,
            check=False,
        )
        assert done.returncode == 0, done.stderr
        assert done.stdout.strip() == stated.strip()


def test_assemble_raises_the_reasons_check_prints_as_the_guide_says(tmp_path):
    from dataclasses import replace

    from byoo.assembly import AssemblyError, check

    module = load_entry(tmp_path)
    process = module.PAIRING.process
    broken = replace(module.PAIRING, process=replace(process, attributes=process.attributes[:3]))
    with pytest.raises(AssemblyError) as raised:
        assemble(broken)
    assert str(raised.value) == str(check(broken))
    assert "assemble" in guide_text() and "AssemblyError" in guide_text()


# ---- registering


def test_the_entry_point_the_guide_gives_resolves_and_a_distribution_declaring_it_is_found_by_name(
    tmp_path,
):
    from byoo_surface.layer.discover import GROUP, resolve

    declared = [tomllib.loads(b) for b in blocks("toml")]
    assert declared, "the guide shows no pyproject"
    project = declared[0]["project"]
    assert "byoo>=0.1.0,<0.2" in project["dependencies"]
    ((name, reference),) = project["entry-points"][GROUP].items()
    module = load_entry(tmp_path)
    sys.path.insert(0, str(tmp_path))
    try:
        sys.modules.pop("notes_entry", None)
        assert resolve(reference).name == module.BUNDLE.name
    finally:
        sys.path.remove(str(tmp_path))
        sys.modules.pop("notes_entry", None)
    # a distribution that declares it: its metadata on the path is all the command line reads
    info = tmp_path / "byoo_notes-0.1.0.dist-info"
    info.mkdir()
    (info / "METADATA").write_text("Metadata-Version: 2.1\nName: byoo-notes\nVersion: 0.1.0\n")
    (info / "entry_points.txt").write_text(f"[{GROUP}]\n{name} = {reference}\n")
    done = subprocess.run(
        [str(paths.BIN / paths.PROGRAM), "--installed", name, "entries"],
        cwd=tmp_path,
        env={**paths.clean_env(), "PYTHONPATH": str(tmp_path)},
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    assert done.returncode == 0, done.stdout + done.stderr
    assert f"name: {module.BUNDLE.name}" in done.stdout and "accepted: true" in done.stdout


# ---- the set


def test_the_guide_sends_a_hosted_service_to_the_operators_guide():
    text = guide_text()
    assert "(operator.md#how-an-authors-entry-reaches-a-hosted-service)" in text
    assert "BYOO_SURFACE_INSTALLED" in text


def test_the_guides_links_resolve_and_the_users_set_lists_it():
    guide_text()
    assert [f for f in links.problems(ROOT) if "author.md" in f] == []
    readme = (GUIDE / "README.md").read_text()
    assert "(author.md)" in readme
    assert not re.search(r"author guide[^\n]*coming", readme, re.IGNORECASE)


# ---- what a first-time author is told before it is used


def prose_of(text: str) -> str:
    """The text with the fenced blocks blanked (same length), so positions in it are positions in the page."""
    return FENCE.sub(lambda m: " " * len(m.group(0)), text)


def explained_before_use(text: str, name: str) -> bool:
    """The name is first met in prose, which says what it is, and not first inside a command or snippet."""
    first = text.find(name)
    return first != -1 and prose_of(text)[first : first + len(name)] == name


@pytest.mark.parametrize("name", ["BYOO_SURFACE_INSTANCE", "BYOO_ACTOR", "--mode land"])
def test_each_setting_and_flag_is_explained_where_it_is_first_used(name):
    assert explained_before_use(guide_text(), name)


def test_a_planted_unexplained_name_is_caught():
    assert not explained_before_use(
        "```sh\nexport BYOO_ACTOR=ana\n```\nBYOO_ACTOR is you.", "BYOO_ACTOR"
    )
    assert explained_before_use(
        "BYOO_ACTOR is you.\n```sh\nexport BYOO_ACTOR=ana\n```", "BYOO_ACTOR"
    )


def test_the_guide_says_the_snippets_run_in_one_shell_with_the_path_set_and_byoo_installed():
    text = guide_text()
    prose = prose_of(text)
    before = prose[: text.index("cat > notes_entry.py")]
    for needed in ("one shell", "PYTHONPATH", "virtual environment"):
        assert needed in before, needed


def test_the_entry_gives_finding_and_tierdecl_by_keyword():
    import ast

    tree = ast.parse(entry_source())
    calls = {
        c.func.id: c
        for c in ast.walk(tree)
        if isinstance(c, ast.Call) and isinstance(c.func, ast.Name)
    }
    for name in ("Finding", "TierDecl"):
        assert name in calls, name
        assert calls[name].args == [] and calls[name].keywords, f"{name} is not given by keyword"
    keys = {k.arg for k in calls["TierDecl"].keywords}
    assert keys == {"name", "blocks", "waivable", "advisory"}
    keys = {k.arg for k in calls["Finding"].keywords}
    assert {"kind", "id", "record", "tier", "sense", "message", "place"} <= keys
