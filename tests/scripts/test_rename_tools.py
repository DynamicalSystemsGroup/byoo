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
        (base / name).write_bytes(text if isinstance(text, bytes) else text.encode())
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
    maps = ("step=resolve", "land=actuate", "steps=keep", "landed=keep", "landing=keep")
    _, tree = rename(tmp_path, {"a.py": "steps, landed, landing = 1, 2, 3\n"}, *maps)
    assert (tree / "src/a.py").read_text() == "resolves, actuated, actuating = 1, 2, 3\n"
    _, tree = rename(
        tmp_path / "b", {"a.py": "ClassDecl = class_decl\n"}, "class decl=game_declaration"
    )
    assert (tree / "src/a.py").read_text() == "GameDeclaration = game_declaration\n"


def test_a_whole_name_entry_keeps_its_own_spelling_of_a_digit_glued_to_a_letter(tmp_path):
    source = (
        "def test_x_fa1_a_alpha(): pass\n"
        "def test_x_p1_a_alpha(): pass\n"
        "TestXFa1AAlpha = 1\n"
        "TEST_X_FA1_A_ALPHA = 1\n"
    )
    maps = (
        "test_x_fa1_a_alpha=test_x_fa1_a_beta",
        "test_x_p1_a_alpha=test_x_p1_a_beta",
        "alpha=beta",
    )
    res, tree = rename(tmp_path, {"a.py": source}, *maps)
    assert res.returncode == 0, res.stderr
    assert (tree / "src/a.py").read_text() == (
        "def test_x_fa1_a_beta(): pass\n"
        "def test_x_p1_a_beta(): pass\n"
        "TestXFa1ABeta = 1\n"
        "TEST_X_FA1_A_BETA = 1\n"
    )


def test_a_whole_name_entry_keeps_an_underscore_before_a_digit_where_the_entry_writes_one(tmp_path):
    source = (
        "def test_iso_8601_alpha(): pass\ndef test_exit_2_alpha(): pass\nTEST_ISO_8601_ALPHA = 1\n"
    )
    maps = (
        "test_iso_8601_alpha=test_iso_8601_beta",
        "test_exit_2_alpha=test_exit_2_beta",
        "alpha=beta",
    )
    res, tree = rename(tmp_path, {"a.py": source}, *maps)
    assert res.returncode == 0, res.stderr
    assert (tree / "src/a.py").read_text() == (
        "def test_iso_8601_beta(): pass\ndef test_exit_2_beta(): pass\nTEST_ISO_8601_BETA = 1\n"
    )


def test_a_whole_name_entry_that_changes_a_digit_word_follows_the_entry_s_spelling(tmp_path):
    maps = ("test_x_fa1_a_alpha=test_x_fa2_a_beta", "alpha=beta")
    _, tree = rename(tmp_path, {"a.py": "def test_x_fa1_a_alpha(): pass\n"}, *maps)
    assert (tree / "src/a.py").read_text() == "def test_x_fa2_a_beta(): pass\n"


def test_the_renamer_leaves_the_allowed_names_and_the_dunder_names(tmp_path):
    source = "planted = plant\n__step__ = 1\n"
    _, tree = rename(tmp_path, {"a.py": source}, "plant=world", "step=resolve")
    assert (tree / "src/a.py").read_text() == "planted = world\n__step__ = 1\n"


def test_the_renamer_agrees_with_the_vocabulary_check_on_which_names_hold_a_term():
    check = load(ROOT / "scripts" / "check_vocabulary.py")
    mod = load(RENAMER)
    rules, keeps = mod.parse_maps(["step=resolve"])
    namer = mod.Namer(rules, ["verbose store"], keeps)
    for name in ("step", "land_step", "Steps", "stepped", "steppe", "Stepford", "stepwise", "x"):
        assert (namer(name) != name) == bool(check.terms_in(name, ["step"], ["verbose store"])), (
            name
        )
    assert namer("verbose_store_step") == "verbose_store_resolve"


def test_the_renamer_refuses_a_collision_and_allows_one_by_name(tmp_path):
    files = {"a.py": "step = 1\nresolve = 2\n"}
    res, tree = rename(tmp_path, files, "step=resolve")
    assert res.returncode == 1
    assert "collision: src/a.py: resolve (from step) exists at 2 (name)" in res.stdout
    assert (tree / "src/a.py").read_text() == files["a.py"]
    res, _ = rename(tmp_path / "c", {"a.py": "step = 1\nx.resolve\n"}, "step=resolve")
    assert "exists at 2 (attribute)" in res.stdout
    res, tree = rename(
        tmp_path / "b", files, "step=resolve", extra=["--allow-collision", "src/a.py:resolve"]
    )
    assert res.returncode == 0
    assert (tree / "src/a.py").read_text() == "resolve = 1\nresolve = 2\n"


def test_the_renamer_refuses_two_old_names_that_become_one(tmp_path):
    res, tree = rename(tmp_path, {"a.py": "step = 1\nland = 2\n"}, "step=act", "land=act")
    assert res.returncode == 1
    assert "collision: src/a.py: act (from land, step)" in res.stdout
    assert (tree / "src/a.py").read_text() == "step = 1\nland = 2\n"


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


def test_a_yaml_key_the_tool_cannot_edit_fails_with_exit_2(tmp_path):
    for n, source in enumerate(['"ste\\x70": 1\n', "!!str step: 1\n"]):
        res, tree = rename(tmp_path / str(n), {"k.yaml": source}, "step=resolve")
        assert res.returncode == 2
        assert "cannot edit the yaml key" in res.stderr
        assert (tree / "src/k.yaml").read_text() == source


def test_relative_imports_and_nested_moves_follow_a_file_move(tmp_path):
    files = {
        "pkg/step.py": "x = 1\n",
        "pkg/user.py": "from . import step\nfrom .step import x\n",
        "step_a/step_b/step_c.py": "y = 1\n",
    }
    res, tree = rename(tmp_path, files, "step=resolve")
    assert res.returncode == 0, res.stderr
    assert (
        tree / "src/pkg/user.py"
    ).read_text() == "from . import resolve\nfrom .resolve import x\n"
    assert (tree / "src/pkg/resolve.py").exists()
    assert (tree / "src/resolve_a/resolve_b/resolve_c.py").exists()
    assert "file moves: 4" in res.stdout


def test_a_standard_library_name_held_only_below_a_top_folder_is_outside(tmp_path):
    # spec/physical/trace.py is the real case: `import trace` there is still the standard library
    files = {"physical/trace.py": "step = 1\n", "a.py": "import trace\ntrace.step\n"}
    res, tree = rename(tmp_path, files, "step=resolve")
    assert (tree / "src/a.py").read_text() == "import trace\ntrace.step\n"
    assert "outside-module attributes skipped: 1" in res.stdout


def test_the_renamer_refuses_an_inflected_form_that_no_entry_covers(tmp_path):
    source = "observed = observing = observes = observe\n"
    res, tree = rename(tmp_path, {"a.py": source}, "observe=observation")
    assert res.returncode == 1
    for form in ("observed", "observing", "observes"):
        assert f"src/a.py:1 {form}" in res.stdout
    assert "forms needing an entry: observed, observes, observing" in res.stdout
    assert (tree / "src/a.py").read_text() == source


def test_the_renamer_refuses_a_doubled_form_that_no_entry_covers_and_keep_gives_the_plain_suffix(
    tmp_path,
):
    source = "stepped = stepping = step\n"
    res, tree = rename(tmp_path, {"a.py": source}, "step=resolve")
    assert res.returncode == 1
    for form in ("stepped", "stepping"):
        assert f"src/a.py:1 {form}" in res.stdout
    assert (tree / "src/a.py").read_text() == source
    res, tree = rename(
        tmp_path / "b", {"a.py": source}, "step=resolve", "stepped=keep", "stepping=resolving"
    )
    assert res.returncode == 0, res.stdout
    assert (tree / "src/a.py").read_text() == "resolved = resolving = resolve\n"


def test_the_renamer_refuses_an_ies_or_ied_form_that_no_entry_covers_and_keep_gives_the_plain_suffix(
    tmp_path,
):
    source = "studies = studied = study\n"
    res, tree = rename(tmp_path, {"a.py": source}, "study=lesson")
    assert res.returncode == 1
    for form in ("studies", "studied"):
        assert f"src/a.py:1 {form}" in res.stdout
    assert (tree / "src/a.py").read_text() == source
    res, tree = rename(
        tmp_path / "b", {"a.py": source}, "study=lesson", "studies=keep", "studied=taught"
    )
    assert res.returncode == 0, res.stdout
    assert (tree / "src/a.py").read_text() == "lessons = taught = lesson\n"
    res, tree = rename(
        tmp_path / "c",
        {"a.py": "carries = carry\nrole_carried = 1\n"},
        "carry=ferry",
        "carries=keep",
        "carried=keep",
    )
    assert res.returncode == 0, res.stdout
    assert (tree / "src/a.py").read_text() == "ferries = ferry\nrole_ferried = 1\n"


def test_the_renamer_reads_the_ies_of_a_word_with_a_vowel_before_y_as_no_form(tmp_path):
    res, tree = rename(tmp_path, {"a.py": "plays = playies = play\n"}, "play=act", "plays=keep")
    assert res.returncode == 0, res.stdout
    assert (tree / "src/a.py").read_text() == "acts = playies = act\n"


FORMS = ["observed=seen", "observing=seeing", "observes=keep", "observe=observation"]


@pytest.mark.parametrize("maps", [FORMS, FORMS[::-1]], ids=["forms first", "base first"])
def test_an_entry_for_a_form_beats_the_base_map_in_either_order(tmp_path, maps):
    source = "observed = observing = observes = observe\n"
    res, tree = rename(tmp_path, {"a.py": source}, *maps)
    assert res.returncode == 0, res.stdout
    assert (tree / "src/a.py").read_text() == "seen = seeing = observations = observation\n"


def test_keep_applies_the_plain_suffix_and_a_move_needs_an_entry_too(tmp_path):
    res, tree = rename(tmp_path, {"a.py": "steps = 1\n", "steps.py": "x = 1\n"}, "step=resolve")
    assert res.returncode == 1
    assert "src/steps.py" in res.stdout
    res, tree = rename(
        tmp_path / "b", {"a.py": "steps = 1\n", "steps.py": "x = 1\n"}, "step=resolve", "steps=keep"
    )
    assert res.returncode == 0, res.stdout
    assert (tree / "src/a.py").read_text() == "resolves = 1\n"
    assert (tree / "src/resolves.py").exists()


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


def rows(tmp_path: Path, old: str, new: str, *extra: str, maps=("--map", "step=resolve")):
    write(tmp_path, {"old.txt": old, "new.txt": new})
    return run(RENAMER, "--rows", "old.txt", "new.txt", "U1", *maps, *extra, cwd=tmp_path)


def test_a_renamed_id_is_a_row_and_an_unchanged_id_is_not(tmp_path):
    res = rows(tmp_path, OLD_IDS, NEW_IDS)
    assert res.returncode == 0, res.stderr
    assert res.stdout.splitlines() == [
        "| U1 | re-id'd | `tests/a/test_step.py::test_step_one` | `tests/a/test_resolve.py::test_resolve_one` |",
        "| U1 | re-id'd | `tests/a/test_step.py::test_keep[x-1]` | `tests/a/test_resolve.py::test_keep[x-1]` |",
    ]
    same = "tests/b/test_o.py::test_ok\n"
    assert rows(tmp_path, same, same).stdout == ""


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


def test_the_row_generator_needs_the_maps_and_fails_on_a_misaligned_collection(tmp_path):
    old = "tests/test_s_c.py::t1\ntests/test_step_b.py::t2\n"
    new = "tests/test_resolve_b.py::t3\ntests/test_s_c.py::t1\n"  # t2 is no longer collected: misaligned
    res = rows(tmp_path, old, new, maps=())
    assert res.returncode == 2
    assert "--map" in res.stderr
    assert res.stdout == ""
    res = rows(tmp_path, old, new)
    assert res.returncode == 1
    assert "misaligned" in res.stderr


def test_a_parametrised_id_list_that_the_rename_reorders_still_gives_the_one_row(tmp_path):
    old = "tests/t.py::test_x[a/slots.py]\ntests/t.py::test_x[a/step.py]\ntests/t.py::test_y\n"
    new = "tests/t.py::test_x[a/resolve.py]\ntests/t.py::test_x[a/slots.py]\ntests/t.py::test_y\n"
    res = rows(tmp_path, old, new)
    assert res.returncode == 0, res.stderr
    assert res.stdout.splitlines() == [
        "| U1 | re-id'd | `tests/t.py::test_x[a/step.py]` | `tests/t.py::test_x[a/resolve.py]` |"
    ]


def test_a_test_renamed_by_hand_is_refused_unless_a_pairs_file_gives_it(tmp_path):
    old = "tests/t.py::test_step_one\ntests/t.py::test_alpha\n"
    new = "tests/t.py::test_resolve_one\ntests/t.py::test_beta\n"
    res = rows(tmp_path, old, new)
    assert res.returncode == 1
    assert "misaligned: tests/t.py::test_alpha" in res.stderr
    assert res.stdout == ""
    write(tmp_path, {"pairs.txt": "tests/t.py::test_alpha\ttests/t.py::test_beta\n"})
    res = rows(tmp_path, old, new, "--pairs", "pairs.txt")
    assert res.returncode == 0, res.stderr
    assert res.stdout.splitlines() == [
        "| U1 | re-id'd | `tests/t.py::test_step_one` | `tests/t.py::test_resolve_one` |",
        "| U1 | re-id'd | `tests/t.py::test_alpha` | `tests/t.py::test_beta` |",
    ]


def test_two_ids_that_map_to_the_same_new_id_are_refused_as_misaligned_even_when_the_counts_agree(
    tmp_path,
):
    old = "tests/t.py::test_step_one\ntests/t.py::test_step_two\n"
    new = "tests/t.py::test_resolve_one\ntests/t.py::test_resolve_one\n"
    res = rows(tmp_path, old, new)
    assert res.returncode == 1
    assert "misaligned" in res.stderr
    assert res.stdout == ""


def test_renamed_parameters_of_a_reordered_list_pair_by_the_maps_not_by_position(tmp_path):
    old = "t.py::x[step-file]\nt.py::x[step-generated]\n"
    new = "t.py::x[resolution-generated]\nt.py::x[resolution-file]\n"
    res = rows(tmp_path, old, new, maps=("--map", "step=resolution"))
    assert res.returncode == 0, res.stderr
    assert res.stdout.splitlines() == [
        "| U1 | re-id'd | `t.py::x[step-file]` | `t.py::x[resolution-file]` |",
        "| U1 | re-id'd | `t.py::x[step-generated]` | `t.py::x[resolution-generated]` |",
    ]


def test_parameters_renamed_by_a_multi_word_entry_pair_by_the_maps_in_a_reordered_list(tmp_path):
    old = "t.py::x[the step-a]\nt.py::x[plant steps-b]\nt.py::x[the step-c]\n"
    new = "t.py::x[plant advances-b]\nt.py::x[the resolution-c]\nt.py::x[the resolution-a]\n"
    res = rows(
        tmp_path,
        old,
        new,
        maps=("--map", "step=resolution", "--map", "plant steps=plant advances"),
    )
    assert res.returncode == 0, res.stderr
    assert res.stdout.splitlines() == [
        "| U1 | re-id'd | `t.py::x[the step-a]` | `t.py::x[the resolution-a]` |",
        "| U1 | re-id'd | `t.py::x[plant steps-b]` | `t.py::x[plant advances-b]` |",
        "| U1 | re-id'd | `t.py::x[the step-c]` | `t.py::x[the resolution-c]` |",
    ]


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

LIMIT = 10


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


def test_the_proof_reads_a_file_of_a_git_revision_whose_name_git_would_quote(tmp_path):
    write(tmp_path / "old", {"tests/test_\u00e9_step.py": OLD_SRC})
    git(tmp_path / "old", "init", "-q")
    git(tmp_path / "old", "add", "tests")
    git(tmp_path / "old", "commit", "-q", "-m", "x")
    write(tmp_path / "new", {"tests/test_\u00e9_resolve.py": NEW_SRC})
    (tmp_path / "terms.txt").write_text(TERMS)
    args = ["--old-tree", "HEAD", "--new-tree", str(tmp_path / "new"), "--map", "step=resolve"]
    res = run(PROOF, *args, "--terms", str(tmp_path / "terms.txt"), cwd=tmp_path / "old")
    assert res.returncode == 0, res.stdout + res.stderr
    assert "compared: 4" in res.stdout


CHANGES = {
    "an altered literal": ("x + 1", "x + 2"),
    "an extra statement": ("    return total\n", "    print(total)\n    return total\n"),
    "a swapped operand": ("self.resolve(resolve_count) - 1", "1 - self.resolve(resolve_count)"),
    "a removed assert": ("    assert total > 0\n", ""),
    "an altered class attribute": ("limit = 3", "limit = 4"),
    "an altered module constant": ("LIMIT = 10", "LIMIT = 11"),
    "an outside attribute renamed": ("os.step", "os.resolve"),
}


@pytest.mark.parametrize(("old", "new"), CHANGES.values(), ids=list(CHANGES))
def test_the_proof_fails_on_a_changed_body(tmp_path, old, new):
    assert old in NEW_SRC
    res = proof(tmp_path, {"tests/t.py": OLD_SRC}, {"tests/t.py": NEW_SRC.replace(old, new)})
    assert res.returncode == 1
    assert "differ: 1" in res.stdout
    assert "differs: tests/t.py::" in res.stdout


IMPORT_OLD = (
    "import os, sys\nfrom pkg import step, zeta as z, alpha\n\n\n"
    "def use():\n    return step, z, alpha, os, sys\n"
)
IMPORT_NEW = IMPORT_OLD.replace("step", "resolve")
PKG_OLD = "def step():\n    return 0\n\n\nzeta = 1\nalpha = 2\nbeta = 3\ngamma = 4\n"
PKG_NEW = PKG_OLD.replace(
    "step", "resolve"
)  # the imported module is in the tree, so its names are renamed


def import_proof(tmp_path: Path, new_source: str):
    return proof(
        tmp_path,
        {"spec/pkg.py": PKG_OLD, "spec/t.py": IMPORT_OLD},
        {"spec/pkg.py": PKG_NEW, "spec/t.py": new_source},
    )


def test_the_proof_passes_when_only_the_order_of_the_names_in_an_import_differs(tmp_path):
    new = IMPORT_NEW.replace("resolve, zeta as z, alpha", "alpha, resolve, zeta as z").replace(
        "import os, sys", "import sys, os"
    )
    res = import_proof(tmp_path, new)
    assert res.returncode == 0, res.stdout
    assert "differ: 0" in res.stdout


IMPORT_CHANGES = {
    "a different imported name": ("resolve, zeta as z, alpha", "resolve, zeta as z, beta"),
    "a different module": ("from pkg import", "from other import"),
    "a different asname": ("zeta as z", "zeta as y"),
    "an added alias": ("alpha\n", "alpha, gamma\n"),
    "a removed alias": ("resolve, zeta as z, alpha", "resolve, zeta as z"),
    "a removed asname": ("zeta as z", "zeta"),
    "a changed level": ("from pkg import", "from .pkg import"),
    "a moved statement": (
        "import os, sys\nfrom pkg import resolve, zeta as z, alpha\n",
        "from pkg import resolve, zeta as z, alpha\nimport os, sys\n",
    ),
    "an added statement": ("import os, sys\n", "import os, sys\nimport re\n"),
}


@pytest.mark.parametrize(("old", "new"), IMPORT_CHANGES.values(), ids=list(IMPORT_CHANGES))
def test_the_proof_still_fails_on_any_other_change_to_an_import(tmp_path, old, new):
    assert old in IMPORT_NEW
    res = import_proof(tmp_path, IMPORT_NEW.replace(old, new))
    assert res.returncode == 1, res.stdout
    assert "differs: spec/t.py::" in res.stdout


def test_the_proof_fails_on_a_changed_body_under_the_default_root_spec(tmp_path):
    res = proof(
        tmp_path,
        {"spec/s.py": OLD_SRC},
        {"spec/s.py": NEW_SRC.replace("x + 1", "x + 2")},
    )
    assert res.returncode == 1
    assert "differs: spec/s.py::step" in res.stdout


def test_the_proof_tells_a_name_defined_twice_by_its_order(tmp_path):
    old = "def f():\n    return 1\n\n\ndef f():\n    return 2\n"
    res = proof(tmp_path, {"tests/t.py": old}, {"tests/t.py": old.replace("2", "3")})
    assert res.returncode == 1
    assert "differs: tests/t.py::f#2" in res.stdout


def test_the_proof_refuses_to_pass_when_it_compared_nothing(tmp_path):
    res = proof(tmp_path, {"tests/t.py": OLD_SRC}, {"tests/t.py": NEW_SRC}, "--roots", "nowhere")
    assert res.returncode == 2
    assert "no definitions compared" in res.stderr


@pytest.mark.parametrize("bad", ["def (:\n", b"x = '\xff'\n"], ids=["syntax", "not utf-8"])
def test_the_proof_fails_with_exit_2_on_a_file_it_cannot_read(tmp_path, bad):
    res = proof(tmp_path, {"tests/t.py": OLD_SRC}, {"tests/t.py": bad})
    assert res.returncode == 2
    assert "cannot read" in res.stderr


def test_the_proof_refuses_two_old_definitions_that_map_to_one(tmp_path):
    old = {"tests/t.py": "def step(): return 1\n\n\ndef land(): return 1\n"}
    res = proof(tmp_path, old, {"tests/t.py": "def resolve(): return 1\n"}, "--map", "land=resolve")
    assert res.returncode == 2
    assert "both map to" in res.stderr


def test_the_proof_fails_on_an_inflected_form_that_no_entry_covers(tmp_path):
    old, new = {"tests/t.py": "def steps(): pass\n"}, {"tests/t.py": "def resolves(): pass\n"}
    res = proof(tmp_path, old, new)
    assert res.returncode == 1
    assert "forms needing an entry: steps" in res.stdout
    assert proof(tmp_path / "b", old, new, "--map", "steps=keep").returncode == 0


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


def test_the_proof_names_each_string_change_the_string_map_does_not_cover(tmp_path):
    old = {"tests/t.py": 'a = "step ok"\nb = "step failed"\n'}
    new = {"tests/t.py": 'a = "resolve ok"\nb = "resolve failed!"\n'}
    res = proof(tmp_path, old, new, "--string-map", "step=resolve")
    assert res.returncode == 0, res.stdout
    assert "unmapped string changes: 1" in res.stdout
    assert "tests/t.py::<module>: 'step failed' (mapped 'resolve failed') -> 'resolve failed!'" in (
        res.stdout
    )
    assert "tests/t.py: 1 string changes, 0 docstring changes" in res.stdout
    assert "resolve ok" not in res.stdout


def test_the_proof_lists_every_occurrence_of_a_string_change(tmp_path):
    old = {"tests/t.py": 'def f():\n    return "x"\n\n\ndef g():\n    return "x"\n'}
    res = proof(tmp_path, old, {"tests/t.py": old["tests/t.py"].replace('"x"', '"y"')})
    assert res.returncode == 0, res.stdout
    assert "unmapped string changes: 2" in res.stdout
    assert "tests/t.py::f: 'x' -> 'y'" in res.stdout
    assert "tests/t.py::g: 'x' -> 'y'" in res.stdout


def test_the_proof_names_a_changed_docstring_and_does_not_fail_on_it(tmp_path):
    new = NEW_SRC.replace("Run a resolve.", "Run it.")
    res = proof(tmp_path, {"tests/t.py": OLD_SRC}, {"tests/t.py": new})
    assert res.returncode == 0, res.stdout
    assert "docstrings changed: 1" in res.stdout
    assert "tests/t.py::step: docstring 'Run a step.' -> 'Run it.'" in res.stdout


def test_an_inflected_yaml_key_is_refused_like_a_name(tmp_path):
    res, tree = rename(tmp_path, {"k.yaml": "steps: 1\n"}, "step=resolve")
    assert res.returncode == 1
    assert "src/k.yaml:1 steps" in res.stdout
    assert (tree / "src/k.yaml").read_text() == "steps: 1\n"


def test_an_inflected_form_in_a_string_a_docstring_or_a_comment_is_left_and_not_refused(tmp_path):
    source = '"""The steps."""\n# the steps\nlabel = "steps"\n'
    res, tree = rename(tmp_path, {"a.py": source}, "step=resolve")
    assert res.returncode == 0, res.stdout
    assert (tree / "src/a.py").read_text() == source
    assert "inflected forms without an entry: 0" in res.stdout


def test_the_longest_run_wins_whatever_the_order_of_the_maps(tmp_path):
    # `ClassDecl` holds both `class` and `class decl`: the real tree has it
    _, tree = rename(
        tmp_path, {"a.py": "ClassDecl = 1\n"}, "class=game", "class decl=game_declaration"
    )
    assert (tree / "src/a.py").read_text() == "GameDeclaration = 1\n"


# An exact name kept beside the rename of its words (`SURFACE=SURFACE` beside `surface=adapter`).

KEEP = ("surface=adapter", "SURFACE=SURFACE", "SURFACE_CONFTEST=SURFACE_CONFTEST")
SURFACE_OLD = (
    "SURFACE = 1\nSURFACE_CONFTEST = 2\nSURFACE_LAST = 3\n\n\n"
    "def surface_lines():\n    return SURFACE\n"
)
SURFACE_NEW = (
    "SURFACE = 1\nSURFACE_CONFTEST = 2\nADAPTER_LAST = 3\n\n\n"
    "def adapter_lines():\n    return SURFACE\n"
)


def test_the_renamer_keeps_an_exact_name_beside_the_rename_of_its_words(tmp_path):
    res, tree = rename(tmp_path, {"a.py": SURFACE_OLD}, *KEEP)
    assert res.returncode == 0, res.stderr
    assert (tree / "src/a.py").read_text() == SURFACE_NEW
    _, tree = rename(tmp_path / "b", {"a.py": SURFACE_OLD}, "surface=adapter")
    assert (tree / "src/a.py").read_text().startswith("ADAPTER = 1\nADAPTER_CONFTEST = 2\n")


def test_the_exact_keep_holds_for_the_whole_name_and_by_case(tmp_path):
    mod = load(RENAMER)
    rules, keeps = mod.parse_maps(["surface=adapter", "SURFACE=SURFACE"])
    namer = mod.Namer(rules, [], keeps)
    assert namer("SURFACE") == "SURFACE"
    names = ("surface", "Surface", "SURFACE_X", "surface_lines")
    assert [namer(n) for n in names] == ["adapter", "Adapter", "ADAPTER_X", "adapter_lines"]


def test_the_proof_passes_an_exact_name_kept_and_fails_one_renamed_with_its_words(tmp_path):
    flags = [f"--map={m}" for m in KEEP]
    old = {"tests/t.py": SURFACE_OLD}
    res = proof(tmp_path, old, {"tests/t.py": SURFACE_NEW}, *flags)
    assert res.returncode == 0, res.stdout + res.stderr
    assert "differ: 0" in res.stdout
    renamed = SURFACE_NEW.replace("SURFACE = 1", "ADAPTER = 1")
    res = proof(tmp_path / "b", old, {"tests/t.py": renamed}, *flags)
    assert res.returncode == 1
    assert "differs: tests/t.py::<module>" in res.stdout
    res = proof(tmp_path / "c", old, {"tests/t.py": SURFACE_NEW}, "--map=surface=adapter")
    assert res.returncode == 1  # without the keep, SURFACE is renamed and the new tree differs


@pytest.mark.parametrize(
    "maps",
    [
        ("surface=adapter", "surface=area"),
        ("SURFACE=SURFACE", "SURFACE=ADAPTER"),
        ("SURFACE=ADAPTER", "SURFACE=SURFACE", "surface=area"),
    ],
    ids=["two renames", "a keep and a rename of the same name", "all three"],
)
def test_a_real_double_mapping_is_still_refused_by_both_tools(tmp_path, maps):
    res, _ = rename(tmp_path, {"a.py": SURFACE_OLD}, *maps)
    assert res.returncode == 2
    assert "mapped twice" in res.stderr
    new = {"tests/t.py": SURFACE_OLD}
    res = proof(tmp_path / "b", new, new, *(f"--map={m}" for m in maps))
    assert res.returncode == 2
    assert "mapped twice" in res.stderr


def test_an_exact_keep_that_matches_no_name_is_not_an_error(tmp_path):
    res, tree = rename(tmp_path, {"a.py": "surface = 1\n"}, "surface=adapter", "NOWHERE=NOWHERE")
    assert res.returncode == 0, res.stderr
    assert (tree / "src/a.py").read_text() == "adapter = 1\n"
    old, new = {"tests/t.py": "surface = 1\n"}, {"tests/t.py": "adapter = 1\n"}
    res = proof(tmp_path / "b", old, new, "--map=surface=adapter", "--map=NOWHERE=NOWHERE")
    assert res.returncode == 0, res.stdout + res.stderr


def test_the_row_generator_reads_the_exact_keep_as_the_renamer_does(tmp_path):
    (tmp_path / "old.txt").write_text("t/a.py::SURFACE::test_x\nt/a.py::surface_y::test_x\n")
    (tmp_path / "new.txt").write_text("t/a.py::SURFACE::test_x\nt/a.py::adapter_y::test_x\n")
    maps = [f"--map={m}" for m in ("surface=adapter", "SURFACE=SURFACE")]
    res = run(RENAMER, "--rows", "old.txt", "new.txt", "U", *maps, cwd=tmp_path)
    assert res.returncode == 0, res.stderr
    assert "surface_y" in res.stdout
    assert "::SURFACE::" not in res.stdout


# An exact name renamed only where it is named: `OLD=NEW@PATH[::SCOPE][@PATH...]`.

SCOPED_OLD = (
    "def measure():\n    return 1\n\n\nclass Run:\n    def measure(self):\n        return measure()\n\n"
    "    def again(self):\n        return measure()\n\n\n"
    "def other():\n    measure = 2\n    return measure\n"
)
IN_FILE = SCOPED_OLD.replace("measure", "take_reading")
IN_CLASS = SCOPED_OLD.replace("def measure(self)", "def take_reading(self)").replace(
    "return measure()", "return take_reading()"
)
IN_FUNCTION = SCOPED_OLD.replace(
    "    measure = 2\n    return measure", "    take_reading = 2\n    return take_reading"
)
IN_METHOD = SCOPED_OLD.replace("def measure(self)", "def take_reading(self)").replace(
    "return measure()", "return take_reading()", 1
)
SCOPES = {
    "a file": ("src/a.py", IN_FILE),
    "a glob of files": ("src/*.py", IN_FILE),
    "a class": ("src/a.py::Run", IN_CLASS),
    "a function": ("src/a.py::other", IN_FUNCTION),
    "a method": ("src/a.py::Run.measure", IN_METHOD),
}


@pytest.mark.parametrize(("where", "expected"), SCOPES.values(), ids=list(SCOPES))
def test_the_renamer_renames_an_exact_name_only_where_it_is_named(tmp_path, where, expected):
    files = {"a.py": SCOPED_OLD, "b.py": SCOPED_OLD}
    res, tree = rename(tmp_path, files, f"measure=take_reading@{where}")
    assert res.returncode == 0, res.stderr
    assert (tree / "src/a.py").read_text() == expected
    # the same word in another file is untouched, unless the glob names it
    other = expected if where == "src/*.py" else SCOPED_OLD
    assert (tree / "src/b.py").read_text() == other


@pytest.mark.parametrize(("where", "expected"), SCOPES.values(), ids=list(SCOPES))
def test_the_proof_passes_a_scoped_rename_and_fails_one_made_elsewhere_too(
    tmp_path, where, expected
):
    where = where.replace("src/", "tests/")
    flag = f"--map=measure=take_reading@{where}"
    old = {"tests/a.py": SCOPED_OLD}
    res = proof(tmp_path, old, {"tests/a.py": expected}, flag)
    assert res.returncode == 0, res.stdout + res.stderr
    assert "differ: 0" in res.stdout
    wider = IN_FILE if expected != IN_FILE else SCOPED_OLD.replace("measure", "take_reading_x")
    res = proof(tmp_path / "b", old, {"tests/a.py": wider}, flag)
    assert res.returncode == 1
    assert "differs: tests/a.py::" in res.stdout
    res = proof(tmp_path / "c", old, {"tests/a.py": SCOPED_OLD}, flag)
    assert res.returncode == 1  # the rename that was named is missing


def test_a_scoped_rename_beside_the_words_rename_and_the_exact_keep_of_other_names(tmp_path):
    source = SCOPED_OLD + "SURFACE = 1\nsurface = 2\n"
    maps = ("surface=adapter", "SURFACE=SURFACE", "measure=take_reading@src/a.py::other")
    res, tree = rename(tmp_path, {"a.py": source}, *maps)
    assert res.returncode == 0, res.stderr
    assert (tree / "src/a.py").read_text() == IN_FUNCTION + "SURFACE = 1\nadapter = 2\n"


OVERLAPS = {
    "two globs that both match the file": (
        ("measure=a@src/*.py", "measure=b@src/a*.py"),
        "overlapping",
    ),
    "two globs of a class that both match": (
        ("measure=a@src/*.py::Run", "measure=b@src/a*.py::Run"),
        "overlapping",
    ),
    "the same limit twice": (("measure=a@src/a.py", "measure=b@src/a.py"), "mapped twice"),
    "the same class twice": (
        ("measure=a@src/a.py::Run", "measure=b@src/a.py::Run"),
        "mapped twice",
    ),
}


@pytest.mark.parametrize(("maps", "message"), OVERLAPS.values(), ids=list(OVERLAPS))
def test_two_entries_of_one_specificity_for_one_name_are_an_error_in_both_tools(
    tmp_path, maps, message
):
    source = SCOPED_OLD + "MEASURE = 3\n"
    res, tree = rename(tmp_path, {"a.py": source}, *maps)
    assert res.returncode == 2
    assert message in res.stderr
    assert (tree / "src/a.py").read_text() == source  # nothing written
    both = {"tests/a.py": source}
    res = proof(tmp_path / "b", both, both, *(f"--map={m.replace('src/', 'tests/')}" for m in maps))
    assert res.returncode == 2
    assert message in res.stderr


def named(text: str, **by: str) -> str:
    """`SCOPED_OLD` with `measure` renamed in the head and in the function `other`, by name."""
    head, _, tail = text.partition("def other()")
    return head.replace("measure", by["head"]) + "def other()" + tail.replace("measure", by["tail"])


def cls_named(cls: str, method: str) -> str:
    """`SCOPED_OLD` with `measure` renamed inside the class `Run` only; its first method takes `method`."""
    head, _, rest = SCOPED_OLD.partition("class Run:")
    body, _, tail = rest.partition("def other()")
    first, _, again = body.partition("    def again")
    return (
        head
        + "class Run:"
        + first.replace("measure", method)
        + "    def again"
        + again.replace("measure", cls)
        + "def other()"
        + tail
    )


PRECEDENCE = {
    "an unlimited default and a file": (
        ("measure=dflt", "measure=exc@src/a.py"),
        SCOPED_OLD.replace("measure", "exc"),
        SCOPED_OLD.replace("measure", "dflt"),
    ),
    "a glob and a file": (
        ("measure=g@src/*.py", "measure=p@src/a.py"),
        SCOPED_OLD.replace("measure", "p"),
        SCOPED_OLD.replace("measure", "g"),
    ),
    "a file and a function": (
        ("measure=filed@src/a.py", "measure=local@src/a.py::other"),
        named(SCOPED_OLD, head="filed", tail="local"),
        SCOPED_OLD,
    ),
    "a file and the keep of a name in a function": (
        ("measure=filed@src/a.py", "measure=measure@src/a.py::other"),
        named(SCOPED_OLD, head="filed", tail="measure"),
        SCOPED_OLD,
    ),
    "a class and a method": (
        ("measure=cls@src/a.py::Run", "measure=meth@src/a.py::Run.measure"),
        cls_named("cls", "meth"),
        SCOPED_OLD,
    ),
    "one entry with a glob and a unit of a path, beside a file entry": (
        ("measure=e1@src/*.py@src/a.py::other", "measure=e2@src/a.py"),
        named(SCOPED_OLD, head="e2", tail="e1"),
        SCOPED_OLD.replace("measure", "e1"),
    ),
    "a file and a function of every file by a glob": (
        ("measure=p@src/a.py", "measure=u@src/*.py::other"),
        named(SCOPED_OLD, head="p", tail="u"),
        named(SCOPED_OLD, head="measure", tail="u"),
    ),
}


@pytest.mark.parametrize(("maps", "in_a", "in_b"), PRECEDENCE.values(), ids=list(PRECEDENCE))
def test_the_renamer_takes_the_most_specific_entry_for_a_name(tmp_path, maps, in_a, in_b):
    res, tree = rename(tmp_path, {"a.py": SCOPED_OLD, "b.py": SCOPED_OLD}, *maps)
    assert res.returncode == 0, res.stderr
    assert (tree / "src/a.py").read_text() == in_a
    assert (tree / "src/b.py").read_text() == in_b


@pytest.mark.parametrize(("maps", "in_a", "in_b"), PRECEDENCE.values(), ids=list(PRECEDENCE))
def test_the_proof_compares_each_name_with_the_entry_that_is_most_specific_for_it(
    tmp_path, maps, in_a, in_b
):
    flags = [f"--map={m.replace('src/', 'tests/')}" for m in maps]
    old = {"tests/a.py": SCOPED_OLD, "tests/b.py": SCOPED_OLD}
    res = proof(tmp_path, old, {"tests/a.py": in_a, "tests/b.py": in_b}, *flags)
    assert res.returncode == 0, res.stdout + res.stderr
    assert "differ: 0" in res.stdout
    # a new tree that took the other file's answer: an exception not honoured, or one honoured in the wrong place
    res = proof(tmp_path / "b", old, {"tests/a.py": in_b, "tests/b.py": in_a}, *flags)
    assert res.returncode == 1
    assert "differ: " in res.stdout
    assert "differ: 0" not in res.stdout


def test_an_exception_that_the_new_tree_does_not_honour_differs(tmp_path):
    maps = ("--map=measure=filed@tests/a.py", "--map=measure=local@tests/a.py::other")
    old = {"tests/a.py": SCOPED_OLD}
    broad = {"tests/a.py": SCOPED_OLD.replace("measure", "filed")}
    res = proof(tmp_path, old, broad, *maps)
    assert res.returncode == 1
    assert "differs: tests/a.py::other" in res.stdout
    assert "differs: tests/a.py::Run" not in res.stdout


def test_a_limited_rename_wins_over_the_exact_keep_of_the_same_name_in_its_place(tmp_path):
    source = "SURFACE = 1\n\n\ndef f():\n    return SURFACE\n"
    maps = ("SURFACE=SURFACE", "SURFACE=ADAPTER@src/a.py::f")
    res, tree = rename(tmp_path, {"a.py": source, "b.py": source}, *maps)
    assert res.returncode == 0, res.stderr
    assert (tree / "src/a.py").read_text() == "SURFACE = 1\n\n\ndef f():\n    return ADAPTER\n"
    assert (tree / "src/b.py").read_text() == source


def test_a_limit_that_matches_nothing_is_not_an_error(tmp_path):
    res, tree = rename(
        tmp_path, {"a.py": SCOPED_OLD}, "measure=x@src/nowhere.py", "measure=y@src/a.py::missing"
    )
    assert res.returncode == 0, res.stderr
    assert (tree / "src/a.py").read_text() == SCOPED_OLD


def test_the_row_generator_reads_a_limit_by_the_file_and_the_names_of_the_id(tmp_path):
    ids = "t/a.py::Run::measure\nt/b.py::Run::measure\n"
    (tmp_path / "old.txt").write_text(ids)
    (tmp_path / "new.txt").write_text(
        ids.replace("t/a.py::Run::measure", "t/a.py::Run::take_reading")
    )
    res = run(
        RENAMER,
        "--rows",
        "old.txt",
        "new.txt",
        "U",
        "--map=measure=take_reading@t/a.py::Run",
        cwd=tmp_path,
    )
    assert res.returncode == 0, res.stderr
    assert res.stdout.count("\n") == 1
    assert "`t/a.py::Run::measure` | `t/a.py::Run::take_reading`" in res.stdout
