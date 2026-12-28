"""The renaming tools: the identifier renamer, the test-id row generator and the body-equivalence proof.

Each tool is run on a small planted tree, and each way it can fail is planted once: the renamer on every kind of
name (and the places it must leave alone), the row generator on a rename and on lists it must refuse, the proof on
an identical-but-renamed tree and on each change of a body that it must find. The planted sources are strings.
"""

from __future__ import annotations

import importlib.util
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
RENAMER = ROOT / "scripts" / "rename_identifiers.py"
PROOF = ROOT / "scripts" / "check_rename_equivalence.py"
HANG = 60
TERMS = "step\nland\nclass decl\nplant\n[allowed]\nplanted\nplanting\n"


def load(path: Path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[path.stem] = mod
    spec.loader.exec_module(mod)
    return mod


def run(script: Path, *args: str, cwd: Path) -> subprocess.CompletedProcess:
    cmd = [sys.executable, str(script), *args]
    return subprocess.run(cmd, cwd=cwd, check=False, capture_output=True, text=True, timeout=HANG)


def write(base: Path, files: dict[str, str]) -> Path:
    for name, text in files.items():
        (base / name).parent.mkdir(parents=True, exist_ok=True)
        (base / name).write_text(text)
    return base


def rename(tmp_path: Path, files: dict[str, str], *maps: str, extra=()):
    """Run the renamer on `src/` of a planted tree; return (result, the tree)."""
    tree = write(tmp_path / "tree", {f"src/{n}": t for n, t in files.items()})
    (tmp_path / "terms.txt").write_text(TERMS)
    args = [f"--map={m}" for m in maps] + ["--roots", "src", "--terms", str(tmp_path / "terms.txt")]
    return run(RENAMER, *args, *extra, cwd=tree), tree


def line(out: str, start: str) -> str:
    return next(x for x in out.splitlines() if x.startswith(start))


# (a) the renamer: each kind of name

M = "from m import step\n"
KINDS = [
    ("def step(): pass\n", "def resolve(): pass\n"),
    ("class Step: pass\n", "class Resolve: pass\n"),
    ("def f(step): pass\n", "def f(resolve): pass\n"),
    ("x.step\n", "x.resolve\n"),
    ("f(step=1)\n", "f(resolve=1)\n"),
    ("STEP = 1\n", "RESOLVE = 1\n"),
    (M, "from m import resolve\n"),
    ("import m as step_m\n", "import m as resolve_m\n"),
]


@pytest.mark.parametrize(("source", "expected"), KINDS, ids=[s.strip()[:24] for s, _ in KINDS])
def test_the_renamer_renames_each_kind_of_name(tmp_path, source, expected):
    res, tree = rename(tmp_path, {"a.py": source, "m.py": "step = 1\n"}, "step=resolve")
    assert res.returncode == 0, res.stderr
    assert (tree / "src/a.py").read_text() == expected


def test_the_renamer_leaves_strings_docstrings_comments_and_fstring_text_alone(tmp_path):
    source = '"""A step."""\n# a step\nlabel = "step"\nmsg = f"step {step} done"\nstep = 1\n'
    res, tree = rename(tmp_path, {"a.py": source}, "step=resolve")
    assert (tree / "src/a.py").read_text() == (
        '"""A step."""\n# a step\nlabel = "step"\nmsg = f"step {resolve} done"\nresolve = 1\n'
    )
    assert "tokens renamed: 2" in res.stdout
    assert "left to the caller: 2 (docstrings: 1)" in line(res.stdout, "strings")


def test_the_renamer_keeps_a_longer_word_that_only_begins_with_the_term(tmp_path):
    _, tree = rename(tmp_path, {"a.py": "landscape = land\n"}, "land=actuate")
    assert (tree / "src/a.py").read_text() == "landscape = actuate\n"


def test_the_renamer_renames_a_name_that_holds_two_terms_under_two_maps(tmp_path):
    source = "land_step = LandStep(LAND_STEP)\n"
    _, tree = rename(tmp_path, {"a.py": source}, "land=actuate", "step=resolve")
    assert (tree / "src/a.py").read_text() == "actuate_resolve = ActuateResolve(ACTUATE_RESOLVE)\n"


def test_the_renamer_keeps_the_inflection_and_the_form(tmp_path):
    _, tree = rename(
        tmp_path, {"a.py": "steps, landed, landing = 1, 2, 3\n"}, "step=resolve", "land=actuate"
    )
    assert (tree / "src/a.py").read_text() == "resolves, actuated, actuating = 1, 2, 3\n"
    _, tree = rename(
        tmp_path / "b", {"a.py": "ClassDecl = class_decl\n"}, "class decl=game_declaration"
    )
    assert (tree / "src/a.py").read_text() == "GameDeclaration = game_declaration\n"


def test_the_renamer_leaves_the_allowed_names_and_the_dunder_names(tmp_path):
    source = "planted = plant\n__step__ = 1\n"
    _, tree = rename(tmp_path, {"a.py": source}, "plant=world", "step=resolve")
    assert (tree / "src/a.py").read_text() == "planted = world\n__step__ = 1\n"


def test_the_renamer_agrees_with_the_vocabulary_check_on_which_names_hold_a_term():
    check = load(ROOT / "scripts" / "check_vocabulary.py")
    namer = load(RENAMER).Namer(load(RENAMER).parse_maps(["step=resolve"]), ["verbose store"])
    for name in ("step", "land_step", "Steps", "stepped", "steppe", "Stepford", "stepwise", "x"):
        assert (namer(name) != name) == bool(check.terms_in(name, ["step"], ["verbose store"])), (
            name
        )
    assert namer("verbose_store_step") == "verbose_store_resolve"


def test_the_renamer_refuses_a_collision_and_allows_one_by_name(tmp_path):
    files = {"a.py": "step = 1\nresolve = 2\n"}
    res, tree = rename(tmp_path, files, "step=resolve")
    assert res.returncode == 1
    assert "collision: src/a.py: resolve (from step)" in res.stdout
    assert (tree / "src/a.py").read_text() == files["a.py"]
    res, tree = rename(
        tmp_path / "b", files, "step=resolve", extra=["--allow-collision", "src/a.py:resolve"]
    )
    assert res.returncode == 0
    assert (tree / "src/a.py").read_text() == "resolve = 1\nresolve = 2\n"


def test_the_renamer_skips_an_attribute_of_an_outside_module_and_renames_a_keyword(tmp_path):
    # a keyword of an outside call can build byoo's own field (`dataclasses.replace(x, step=1)`)
    source = "import os\nos.step\nx.step\nfrom dataclasses import replace\nreplace(x, step=1)\n"
    res, tree = rename(tmp_path, {"a.py": source}, "step=resolve")
    assert (tree / "src/a.py").read_text() == (
        "import os\nos.step\nx.resolve\nfrom dataclasses import replace\nreplace(x, resolve=1)\n"
    )
    assert "outside-module attributes skipped: 1" in res.stdout
    assert "src/a.py:2 step" in res.stdout


def test_the_renamer_keeps_a_name_that_an_outside_import_binds(tmp_path):
    source = "from os import step\nstep()\nimport step_lib\n"
    res, tree = rename(tmp_path, {"a.py": source}, "step=resolve")
    assert (tree / "src/a.py").read_text() == source
    assert res.returncode == 0


def test_a_dry_run_changes_nothing_and_the_report_is_written(tmp_path):
    files = {"a.py": "def step(): pass\n"}
    res, tree = rename(tmp_path, files, "step=resolve", extra=["--dry-run", "--report", "rep.txt"])
    assert res.returncode == 0
    assert (tree / "src/a.py").read_text() == files["a.py"]
    assert "tokens renamed: 1" in res.stdout
    assert "src/a.py" in (tree / "rep.txt").read_text()


def test_the_renamer_renames_a_yaml_key_and_not_its_value_or_comment(tmp_path):
    source = "step_id: step\nnested:\n  step: 1  # a step\n'step_q': 2\n"
    _, tree = rename(tmp_path, {"k.yaml": source}, "step=resolve")
    assert (tree / "src/k.yaml").read_text() == (
        "resolve_id: step\nnested:\n  resolve: 1  # a step\n'resolve_q': 2\n"
    )


def git(cwd: Path, *args: str) -> str:
    cmd = ["git", "-c", "user.name=t", "-c", "user.email=t@t", *args]
    return subprocess.run(cmd, cwd=cwd, check=True, capture_output=True, text=True).stdout


def planted_repo(tmp_path: Path) -> Path:
    tree = write(
        tmp_path / "tree",
        {
            "src/logical/step.py": "def step(): pass\n",
            "src/logical/test_step.py": "from logical.step import step\n",
            "src/step_pkg/__init__.py": "",
            "src/step_pkg/mod.py": "x = 1\n",
        },
    )
    (tmp_path / "terms.txt").write_text(TERMS)
    git(tree, "init", "-q")
    git(tree, "add", "src")
    git(tree, "commit", "-q", "-m", "x")
    return tree


def run_repo(tree: Path, tmp_path: Path, *extra: str):
    args = ["--map=step=resolve", "--roots", "src", "--terms", str(tmp_path / "terms.txt"), *extra]
    return run(RENAMER, *args, cwd=tree)


def test_the_renamer_moves_modules_and_folders_with_git_and_the_imports_follow(tmp_path):
    tree = planted_repo(tmp_path)
    res = run_repo(tree, tmp_path)
    assert res.returncode == 0, res.stderr
    assert sorted(p.relative_to(tree).as_posix() for p in (tree / "src").rglob("*.py")) == [
        "src/logical/resolve.py",
        "src/logical/test_resolve.py",
        "src/resolve_pkg/__init__.py",
        "src/resolve_pkg/mod.py",
    ]
    assert (
        tree / "src/logical/test_resolve.py"
    ).read_text() == "from logical.resolve import resolve\n"
    status = git(tree, "status", "--porcelain")
    assert sum(row.startswith("R") for row in status.splitlines()) == 4, status
    assert "file moves: 3" in res.stdout


def test_the_renamer_refuses_a_move_onto_a_file_that_exists(tmp_path):
    tree = write(tmp_path / "tree", {"src/step.py": "x = 1\n", "src/resolve.py": "y = 1\n"})
    (tmp_path / "terms.txt").write_text(TERMS)
    res = run_repo(tree, tmp_path)
    assert res.returncode == 1
    assert "collision: src/resolve.py" in res.stdout
    assert (tree / "src/step.py").exists()


def test_running_the_renamer_twice_changes_nothing_more(tmp_path):
    tree = planted_repo(tmp_path)
    assert run_repo(tree, tmp_path).returncode == 0
    after = (git(tree, "status", "--porcelain"), (tree / "src/logical/resolve.py").read_text())
    res = run_repo(tree, tmp_path)
    assert res.returncode == 0
    assert "tokens renamed: 0" in res.stdout
    assert "file moves: 0" in res.stdout
    assert (
        git(tree, "status", "--porcelain"),
        (tree / "src/logical/resolve.py").read_text(),
    ) == after


# (b) the test-id row generator

OLD_IDS = "tests/a/test_step.py::test_step_one\ntests/a/test_step.py::test_keep[x-1]\ntests/b/test_o.py::test_ok\n"
NEW_IDS = "tests/a/test_resolve.py::test_resolve_one\ntests/a/test_resolve.py::test_keep[x-1]\ntests/b/test_o.py::test_ok\n"


def rows(tmp_path: Path, old: str, new: str, *extra: str):
    write(tmp_path, {"old.txt": old, "new.txt": new})
    return run(RENAMER, "--rows", "old.txt", "new.txt", "U1", *extra, cwd=tmp_path)


def test_a_renamed_id_is_a_row_and_an_unchanged_id_is_not(tmp_path):
    res = rows(tmp_path, OLD_IDS, NEW_IDS)
    assert res.returncode == 0, res.stderr
    assert res.stdout.splitlines() == [
        "| U1 | re-id'd | `tests/a/test_step.py::test_step_one` | `tests/a/test_resolve.py::test_resolve_one` |",
        "| U1 | re-id'd | `tests/a/test_step.py::test_keep[x-1]` | `tests/a/test_resolve.py::test_keep[x-1]` |",
    ]
    assert rows(tmp_path, OLD_IDS, OLD_IDS).stdout == ""


def test_the_row_generator_fails_on_lists_of_different_length(tmp_path):
    res = rows(tmp_path, OLD_IDS, NEW_IDS + "tests/b/test_o.py::test_added\n")
    assert res.returncode == 1
    assert "3 old ids, 4 new ids" in res.stderr
    assert res.stdout == ""


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("tests/a.py::t1\ntests/a.py::t2\n", "tests/b.py::t1\ntests/c.py::t2\n"),
        ("tests/a.py::t1\ntests/b.py::t2\n", "tests/c.py::t1\ntests/c.py::t2\n"),
    ],
    ids=["one file to two", "two files to one"],
)
def test_the_row_generator_fails_when_the_file_mapping_is_not_one_to_one(tmp_path, old, new):
    res = rows(tmp_path, old, new)
    assert res.returncode == 1
    assert "not one to one" in res.stderr


def test_the_row_generator_fails_on_a_misaligned_collection_when_given_the_map(tmp_path):
    old = "tests/test_step_a.py::t1\ntests/test_step_b.py::t2\n"
    new = "tests/test_resolve_b.py::t2\ntests/test_resolve_a.py::t1\n"
    assert rows(tmp_path, old, new).returncode == 0
    res = rows(tmp_path, old, new, "--map", "step=resolve")
    assert res.returncode == 1
    assert "misaligned" in res.stderr


def test_the_collector_writes_the_collected_ids_less_the_packages_own(tmp_path):
    tree = write(
        tmp_path / "tree",
        {
            "tests/test_one.py": "def test_a(): pass\n\ndef test_b(): pass\n",
            "tests/scripts/test_rename_tools.py": "def test_own(): pass\n",
        },
    )
    res = run(RENAMER, "--collect", str(tree), str(tmp_path / "ids.txt"), cwd=tmp_path)
    assert res.returncode == 0, res.stderr
    assert (tmp_path / "ids.txt").read_text().splitlines() == [
        "tests/test_one.py::test_a",
        "tests/test_one.py::test_b",
    ]


# (c) the equivalence proof

OLD_SRC = '''\
import os


def step(x):
    """Run a step."""
    total = x + 1
    assert total > 0
    os.step
    return total


class Plan:
    limit = 3

    def run(self, step_count):
        return self.step(step_count) - 1
'''
NEW_SRC = OLD_SRC.replace("step", "resolve").replace("os.resolve", "os.step")


def proof(tmp_path: Path, old: dict[str, str], new: dict[str, str], *extra: str, old_tree=None):
    write(tmp_path / "old", old)
    write(tmp_path / "new", new)
    (tmp_path / "terms.txt").write_text(TERMS)
    args = ["--old-tree", old_tree or str(tmp_path / "old"), "--new-tree", str(tmp_path / "new")]
    args += ["--map", "step=resolve", "--terms", str(tmp_path / "terms.txt"), *extra]
    return run(PROOF, *args, cwd=tmp_path)


def test_the_proof_passes_an_identical_but_renamed_tree_with_a_renamed_file(tmp_path):
    res = proof(tmp_path, {"tests/test_step.py": OLD_SRC}, {"tests/test_resolve.py": NEW_SRC})
    assert res.returncode == 0, res.stdout
    assert "differ: 0" in res.stdout
    assert (
        "compared: 4" in res.stdout
    )  # the module's statements, the function, the class, the method


def test_the_proof_takes_the_old_tree_from_a_git_revision(tmp_path):
    write(tmp_path / "old", {"tests/test_step.py": OLD_SRC})
    git(tmp_path / "old", "init", "-q")
    git(tmp_path / "old", "add", "tests")
    git(tmp_path / "old", "commit", "-q", "-m", "x")
    write(tmp_path / "new", {"tests/test_resolve.py": NEW_SRC})
    (tmp_path / "terms.txt").write_text(TERMS)
    args = ["--old-tree", "HEAD", "--new-tree", str(tmp_path / "new"), "--map", "step=resolve"]
    res = run(PROOF, *args, "--terms", str(tmp_path / "terms.txt"), cwd=tmp_path / "old")
    assert res.returncode == 0, res.stdout + res.stderr


CHANGES = {
    "an altered literal": ("x + 1", "x + 2"),
    "an extra statement": ("    return total\n", "    print(total)\n    return total\n"),
    "a swapped operand": ("self.resolve(resolve_count) - 1", "1 - self.resolve(resolve_count)"),
    "a removed assert": ("    assert total > 0\n", ""),
    "an altered class attribute": ("limit = 3", "limit = 4"),
    "an outside attribute renamed": ("os.step", "os.resolve"),
}


@pytest.mark.parametrize(("old", "new"), CHANGES.values(), ids=list(CHANGES))
def test_the_proof_fails_on_a_changed_body(tmp_path, old, new):
    assert old in NEW_SRC
    res = proof(tmp_path, {"tests/t.py": OLD_SRC}, {"tests/t.py": NEW_SRC.replace(old, new)})
    assert res.returncode == 1
    assert "differ: 1" in res.stdout
    assert "differs: tests/t.py::" in res.stdout


def test_the_proof_fails_on_a_missing_definition_and_on_an_added_one(tmp_path):
    cut = NEW_SRC.split("class Plan")[0]
    res = proof(tmp_path, {"tests/t.py": OLD_SRC}, {"tests/t.py": cut})
    assert res.returncode == 1
    assert "missing: tests/t.py::Plan.run (expected tests/t.py::Plan.run)" in res.stdout
    res = proof(
        tmp_path / "b", {"tests/t.py": OLD_SRC}, {"tests/t.py": NEW_SRC + "\n\ndef extra(): pass\n"}
    )
    assert res.returncode == 1
    assert "added: tests/t.py::extra" in res.stdout


def test_the_proof_lists_a_string_change_that_the_string_map_does_not_cover(tmp_path):
    old = {"tests/t.py": 'a = "step ok"\nb = "step failed"\n'}
    new = {"tests/t.py": 'a = "resolve ok"\nb = "resolve failed!"\n'}
    res = proof(tmp_path, old, new, "--string-map", "step=resolve")
    assert res.returncode == 0, res.stdout
    assert "unmapped string changes: 1" in res.stdout
    assert "tests/t.py: 'resolve failed' -> 'resolve failed!'" in res.stdout
    assert "resolve ok" not in res.stdout


def test_the_proof_counts_a_changed_docstring_and_does_not_fail_on_it(tmp_path):
    new = NEW_SRC.replace("Run a resolve.", "Run it.")
    res = proof(tmp_path, {"tests/t.py": OLD_SRC}, {"tests/t.py": new})
    assert res.returncode == 0, res.stdout
    assert "docstrings changed: 1" in res.stdout
