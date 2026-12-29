"""The rule-table applier and the scaffold's interpreter floor: a tool that writes nothing unless it can write all.

A unit's strings, docstrings and comments are edited by sense from a counted rule table. The first form of that
script wrote each file as it went and aborted at a file that did not parse, which left a half-edited tree, and a
rerun on that tree printed only the rest. These tests plant small git trees with several files, one of which fails,
and show that the applier changes no file; that it states the interpreter floor first (and that the renamer and the
proof do too, under an older interpreter); that the renamer writes all or nothing; and that the table works as
stated: the count line, a second run of zero, the protected patterns, the excluded files, the kept lines.

The planted sources are strings: the tools under test read them as files of a planted tree.
"""

from __future__ import annotations

import importlib.util
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "scripts"
APPLIER = SCRIPTS / "apply_rule_table.py"
RENAMER = SCRIPTS / "rename_identifiers.py"
PROOF = SCRIPTS / "check_rename_equivalence.py"
HANG = 60
RULES = 'RULES = [(r"\\bred\\b", "blue")]\nPROTECTED = []\nEXCLUDED = []\n'
OLD_PYTHON = next(
    (
        found
        for name in ("python3", "python3.9", "python3.10", "python3.11", "python")
        if (found := shutil.which(name))
        and subprocess.run(
            [
                found,
                "-c",
                (
                    f"import sys; sys.path.insert(0, {str(SCRIPTS)!r}); import scaffold_safety;"
                    " sys.exit(1 if scaffold_safety.problem() else 0)"
                ),
            ],
            check=False,
        ).returncode
        == 1
    ),
    None,
)
needs_old_python = pytest.mark.skipif(OLD_PYTHON is None, reason="no interpreter below 3.12 here")


def load_safety():
    spec = importlib.util.spec_from_file_location("scaffold_safety", SCRIPTS / "scaffold_safety.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def git(tree: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=tree, check=True, capture_output=True, text=True)


def make_tree(tmp_path: Path, files: dict, rules: str = RULES) -> Path:
    """A git tree of `files` (name -> text or bytes), every file tracked, and the rule file beside it."""
    tree = tmp_path / "tree"
    for name, text in files.items():
        (tree / name).parent.mkdir(parents=True, exist_ok=True)
        (tree / name).write_bytes(text if isinstance(text, bytes) else text.encode())
    git(tree, "init", "-q")
    git(tree, "add", "--", *files)
    (tmp_path / "rules.py").write_text(rules)
    return tree


def snapshot(tree: Path) -> dict:
    return {
        p.relative_to(tree).as_posix(): p.read_bytes()
        for p in sorted(tree.rglob("*"))
        if p.is_file() and ".git" not in p.parts
    }


def apply(tree: Path, *args: str, python: str = sys.executable):
    cmd = [python, str(APPLIER), str(tree.parent / "rules.py"), *args]
    return subprocess.run(cmd, cwd=tree, check=False, capture_output=True, text=True, timeout=HANG)


def refused(tree: Path, before: dict, done, name: str, code: int = 1) -> None:
    """The run was refused: the tree is as it was (said first), the exit status and the file named."""
    assert snapshot(tree) == before, "the tree was changed: " + done.stdout + done.stderr
    assert done.returncode == code, done.stdout + done.stderr
    assert name in done.stderr
    assert "Traceback" not in done.stderr


# the fixtures: three files that the rule edits, and one whose edit breaks it, sorted so the broken one is last
THREE = {
    "spec/a.py": '"""A red door."""\nx = "red"\n',
    "spec/b.py": "# a red wall\ny = 1\n",
    "tests/c.py": 'def test_it():\n    assert "red" and "red"\n',
}
BREAKS = 'z = "a red box"\n'
BREAKING = 'RULES = [(r"\\bred\\b", "blue\\"")]\nPROTECTED = []\nEXCLUDED = []\n'


# (a) the interpreter floor


@pytest.mark.parametrize("version", [(3, 11, 9), (3, 9, 6), (3, 0, 0), (2, 7, 18)])
def test_an_interpreter_below_the_floor_is_named_with_both_versions(version):
    message = load_safety().problem(version)
    assert message is not None
    assert "Python 3.12 or later" in message
    assert ".".join(map(str, version)) in message
    assert "nothing was read or written" in message


@pytest.mark.parametrize("version", [(3, 12, 0), (3, 12, 12), (3, 13, 1), (3, 14, 7), (4, 0, 0)])
def test_an_interpreter_at_or_above_the_floor_passes(version):
    assert load_safety().problem(version) is None


def test_require_exits_2_below_the_floor_and_says_why(capsys):
    with pytest.raises(SystemExit) as stop:
        load_safety().require((3, 11, 4))
    assert stop.value.code == 2
    assert "Python 3.12 or later (this is 3.11.4)" in capsys.readouterr().err
    load_safety().require((3, 12, 0))


@needs_old_python
@pytest.mark.parametrize("script", [APPLIER, RENAMER, PROOF], ids=lambda p: p.name)
def test_each_tool_states_the_floor_first_under_an_older_interpreter(tmp_path, script):
    tree = make_tree(tmp_path, {"spec/m.py": "match 1:\n    case 1:\n        x = 'red'\n"})
    before = snapshot(tree)
    cmd = (
        [OLD_PYTHON, str(script), "--help"]
        if script != APPLIER
        else [OLD_PYTHON, str(script), str(tmp_path / "rules.py")]
    )
    done = subprocess.run(cmd, cwd=tree, check=False, capture_output=True, text=True, timeout=HANG)
    assert done.returncode == 2
    assert "needs Python 3.12 or later" in done.stderr
    assert "Traceback" not in done.stderr
    assert snapshot(tree) == before


@needs_old_python
def test_the_applier_under_an_older_interpreter_reads_and_writes_nothing_of_a_tree_it_could_not_parse(
    tmp_path,
):
    # the first form of the script, under the system Python 3.9, wrote the files before the first one with a
    # `match` statement and stopped there with a SyntaxError
    files = {
        "spec/a.py": '"""A red door."""\n',
        "spec/b.py": "match 1:\n    case 1:\n        x = 'red'\n",
    }
    tree = make_tree(tmp_path, files)
    before = snapshot(tree)
    done = apply(tree, python=OLD_PYTHON)
    assert done.returncode == 2
    assert "needs Python 3.12 or later" in done.stderr
    assert snapshot(tree) == before


@pytest.mark.parametrize("script", [APPLIER, RENAMER, PROOF], ids=lambda p: p.name)
def test_each_tool_states_the_floor_before_it_imports_or_reads_anything_here_too(
    monkeypatch, capsys, script
):
    # the same plant without an older interpreter (a CI image has none): the version is patched, and the tool
    # must stop at its first lines, before it imports what an older Python could not parse
    for name in ("check_vocabulary", "rename_identifiers"):
        monkeypatch.delitem(sys.modules, name, raising=False)
    monkeypatch.setattr(sys, "version_info", (3, 11, 4, "final", 0))
    spec = importlib.util.spec_from_file_location("tool_under_the_floor", script)
    module = importlib.util.module_from_spec(spec)
    with pytest.raises(SystemExit) as stop:
        spec.loader.exec_module(module)
    assert stop.value.code == 2
    err = capsys.readouterr().err
    assert "Python 3.12 or later (this is 3.11.4)" in err
    assert "nothing was read or written" in err
    assert "check_vocabulary" not in sys.modules
    assert "rename_identifiers" not in sys.modules


# (b) the applier writes nothing unless it can write everything


def test_a_file_that_fails_to_parse_after_the_rules_changes_no_file(tmp_path):
    tree = make_tree(tmp_path, {**THREE, "tests/z.py": BREAKS}, BREAKING)
    before = snapshot(tree)
    done = apply(tree)
    refused(tree, before, done, "tests/z.py", 1)
    assert "tokens edited" not in done.stdout


def test_a_file_that_does_not_parse_before_the_rules_changes_no_file(tmp_path):
    tree = make_tree(tmp_path, {**THREE, "tests/z.py": "def broken(:\n    pass\n"})
    before = snapshot(tree)
    done = apply(tree)
    refused(tree, before, done, "tests/z.py", 1)


def test_a_file_that_does_not_decode_changes_no_file(tmp_path):
    tree = make_tree(tmp_path, {**THREE, "tests/z.py": b"x = '\xff'\n"})
    before = snapshot(tree)
    done = apply(tree)
    refused(tree, before, done, "tests/z.py", 1)


def test_a_tracked_file_that_is_missing_changes_no_file(tmp_path):
    tree = make_tree(tmp_path, {**THREE, "tests/z.py": "x = 1\n"})
    (tree / "tests/z.py").unlink()
    before = snapshot(tree)
    done = apply(tree)
    refused(tree, before, done, "tests/z.py", 1)


def test_every_failing_file_is_named_not_only_the_first(tmp_path):
    tree = make_tree(tmp_path, {**THREE, "tests/y.py": BREAKS, "tests/z.py": BREAKS}, BREAKING)
    done = apply(tree)
    assert done.returncode == 1
    assert "tests/y.py" in done.stderr and "tests/z.py" in done.stderr


def test_a_rewrite_that_changes_a_token_beside_the_strings_changes_no_file(tmp_path):
    # the edit closes the string and opens another: the file still parses, but it is not the same code
    rules = 'RULES = [(r"\\bred\\b", "x\' + \'y")]\nPROTECTED = []\nEXCLUDED = []\n'
    tree = make_tree(tmp_path, {**THREE, "tests/z.py": "z = 'a \"red\" box'\n"}, rules)
    before = snapshot(tree)
    done = apply(tree)
    refused(tree, before, done, "tests/z.py", 1)


@pytest.mark.skipif(os.geteuid() == 0, reason="root writes anywhere")
def test_a_file_that_cannot_be_written_changes_no_file(tmp_path):
    tree = make_tree(tmp_path, THREE)
    before = snapshot(tree)
    (tree / "tests/c.py").chmod(0o444)
    try:
        done = apply(tree)
    finally:
        (tree / "tests/c.py").chmod(0o644)
    refused(tree, before, done, "tests/c.py", 1)


@pytest.mark.skipif(os.geteuid() == 0, reason="root writes anywhere")
def test_a_folder_that_cannot_take_a_new_file_changes_no_file_and_leaves_no_temporary_file(
    tmp_path,
):
    tree = make_tree(tmp_path, THREE)
    before = snapshot(tree)
    (tree / "tests").chmod(0o555)
    try:
        done = apply(tree)
    finally:
        (tree / "tests").chmod(0o755)
    assert snapshot(tree) == before
    assert done.returncode == 1, done.stdout + done.stderr


def test_write_all_puts_back_what_it_moved_when_a_later_move_fails(tmp_path, monkeypatch):
    safety = load_safety()
    a, b = tmp_path / "a.txt", tmp_path / "b.txt"
    a.write_text("a0")
    b.write_text("b0")
    real = os.replace
    calls = []

    def failing(src, dst):
        calls.append(dst)
        if len(calls) == 2:
            raise OSError("disk went away")
        return real(src, dst)

    monkeypatch.setattr(safety.os, "replace", failing)
    with pytest.raises(OSError):
        safety.write_all({a: b"a1", b: b"b1"})
    assert (a.read_text(), b.read_text()) == ("a0", "b0")
    assert sorted(p.name for p in tmp_path.iterdir()) == ["a.txt", "b.txt"]


def test_write_all_writes_every_file_and_keeps_the_mode(tmp_path):
    safety = load_safety()
    a, b = tmp_path / "a.txt", tmp_path / "b.txt"
    a.write_text("a0")
    b.write_text("b0")
    a.chmod(0o755)
    safety.write_all({a: b"a1", b: b"b1"})
    assert (a.read_text(), b.read_text()) == ("a1", "b1")
    assert a.stat().st_mode & 0o777 == 0o755
    assert sorted(p.name for p in tmp_path.iterdir()) == ["a.txt", "b.txt"]


# (c) what the applier does when it can write


def test_the_count_line_names_the_tokens_and_the_files_and_a_second_run_is_zero(tmp_path):
    tree = make_tree(tmp_path, THREE)
    first = apply(tree)
    assert first.returncode == 0, first.stderr
    # a.py: the docstring and the string; b.py: the comment; c.py: the two strings
    assert first.stdout.strip() == "5 tokens edited in 3 files"
    assert (tree / "spec/a.py").read_text() == '"""A blue door."""\nx = "blue"\n'
    assert (tree / "spec/b.py").read_text() == "# a blue wall\ny = 1\n"
    assert (tree / "tests/c.py").read_text() == 'def test_it():\n    assert "blue" and "blue"\n'
    after = snapshot(tree)
    second = apply(tree)
    assert second.returncode == 0
    assert second.stdout.strip() == "0 tokens edited in 0 files"
    assert snapshot(tree) == after


def test_a_dry_run_counts_and_writes_nothing(tmp_path):
    tree = make_tree(tmp_path, THREE)
    before = snapshot(tree)
    done = apply(tree, "--dry-run")
    assert done.returncode == 0
    assert done.stdout.strip() == "5 tokens edited in 3 files"
    assert snapshot(tree) == before


def test_only_the_text_of_strings_and_comments_is_read_never_a_name(tmp_path):
    tree = make_tree(
        tmp_path, {"spec/a.py": 'red = "red"  # red\n\n\ndef red_door(red=1):\n    return red\n'}
    )
    apply(tree)
    assert (
        tree / "spec/a.py"
    ).read_text() == 'red = "blue"  # blue\n\n\ndef red_door(red=1):\n    return red\n'


def test_the_rules_apply_in_order_and_the_counts_are_per_rule(tmp_path):
    rules = 'RULES = [(r"red apple", "green fruit"), (r"\\bred\\b", "blue")]\nPROTECTED = []\nEXCLUDED = []\n'
    tree = make_tree(tmp_path, {"spec/a.py": 'x = "red apple, red"\n'}, rules)
    done = apply(tree, "--counts")
    assert (tree / "spec/a.py").read_text() == 'x = "green fruit, blue"\n'
    assert done.stdout.splitlines()[0] == "1 tokens edited in 1 files"
    assert [line.split() for line in done.stdout.splitlines()[1:]] == [
        ["1", "red", "apple"],
        ["1", "\\bred\\b"],
    ]


def test_a_function_as_a_replacement_and_the_after_rules_run_on_changed_lines_only(tmp_path):
    rules = (
        "RULES = [(r'\\bred\\b', lambda m: m.group().upper())]\nPROTECTED = []\nEXCLUDED = []\n"
        "AFTER = [(r' \\(note\\)', '')]\n"
    )
    tree = make_tree(tmp_path, {"spec/a.py": 'x = "red (note)"\ny = "plain (note)"\n'}, rules)
    apply(tree)
    assert (tree / "spec/a.py").read_text() == 'x = "RED"\ny = "plain (note)"\n'


def test_a_protected_pattern_is_masked_from_every_rule_and_put_back(tmp_path):
    rules = 'RULES = [(r"red", "blue")]\nPROTECTED = [r"red-line"]\nEXCLUDED = []\n'
    tree = make_tree(tmp_path, {"spec/a.py": 'x = "red red-line red"\n'}, rules)
    apply(tree)
    assert (tree / "spec/a.py").read_text() == 'x = "blue red-line blue"\n'


def test_a_planted_source_pattern_is_masked_in_a_string_but_not_in_a_docstring_or_comment(tmp_path):
    rules = RULES + 'PLANTED = r"red = \\d"\n'
    source = '"""red = 1 and red."""\nx = "red = 1 and red"\n# red = 1 and red\n'
    tree = make_tree(tmp_path, {"spec/a.py": source}, rules)
    apply(tree)
    assert (tree / "spec/a.py").read_text() == (
        '"""blue = 1 and blue."""\nx = "red = 1 and blue"\n# blue = 1 and blue\n'
    )


def test_an_excluded_file_and_an_excluded_folder_are_not_read_and_not_listed_as_edited(tmp_path):
    rules = 'RULES = [(r"\\bred\\b", "blue")]\nPROTECTED = []\nEXCLUDED = ["spec/keep.py", "tests/frozen/"]\n'
    files = {
        "spec/a.py": 'x = "red"\n',
        "spec/keep.py": 'x = "red"\n',
        "tests/frozen/f.py": 'x = "red"\n',
        "tests/frozen/broken.py": "def broken(:\n",
        "tests/g.py": 'x = "red"\n',
    }
    tree = make_tree(tmp_path, files, rules)
    done = apply(tree)
    assert done.returncode == 0, done.stderr
    assert done.stdout.strip() == "2 tokens edited in 2 files"
    assert (tree / "spec/keep.py").read_text() == 'x = "red"\n'
    assert (tree / "tests/frozen/f.py").read_text() == 'x = "red"\n'


@pytest.mark.parametrize(
    "extra",
    [
        'EXCLUDED = ["spec/nothing.py"]\n',
        'EXCLUDED = ["nothing/"]\n',
        'MERMAID = {"spec/nothing.py"}\n',
        'KEEP_LINES = {"spec/nothing.py": {1}}\n',
    ],
)
def test_an_entry_that_matches_no_listed_file_is_refused_and_nothing_is_written(tmp_path, extra):
    rules = 'RULES = [(r"\\bred\\b", "blue")]\nPROTECTED = []\n' + (
        extra if "EXCLUDED" in extra else "EXCLUDED = []\n" + extra
    )
    tree = make_tree(tmp_path, THREE, rules)
    before = snapshot(tree)
    done = apply(tree)
    refused(tree, before, done, "nothing", 2)


def test_a_kept_line_stays_and_one_that_holds_no_string_or_comment_is_refused(tmp_path):
    source = 'x = "red"\ny = "red"\n'
    rules = RULES + 'KEEP_LINES = {"spec/a.py": {2}}\n'
    tree = make_tree(tmp_path, {"spec/a.py": source}, rules)
    apply(tree)
    assert (tree / "spec/a.py").read_text() == 'x = "blue"\ny = "red"\n'
    rules = RULES + 'KEEP_LINES = {"spec/a.py": {3}}\n'
    tree2 = make_tree(tmp_path / "two", {"spec/a.py": source + "z = 1\n"}, rules)
    before = snapshot(tree2)
    done = apply(tree2)
    assert snapshot(tree2) == before
    assert done.returncode == 1, done.stdout + done.stderr
    assert "spec/a.py" in done.stderr and "3" in done.stderr


def test_a_mermaid_file_reads_its_docstrings_and_comments_only(tmp_path):
    rules = RULES + 'MERMAID = {"spec/m.py"}\n'
    source = '"""A red door."""\nx = "red"  # red\ny = f"red {x}"\n'
    tree = make_tree(tmp_path, {"spec/m.py": source, "spec/n.py": source}, rules)
    apply(tree)
    assert (
        tree / "spec/m.py"
    ).read_text() == '"""A blue door."""\nx = "red"  # blue\ny = f"red {x}"\n'
    assert (
        tree / "spec/n.py"
    ).read_text() == '"""A blue door."""\nx = "blue"  # blue\ny = f"blue {x}"\n'


def test_the_text_of_an_fstring_is_edited_outside_its_braces_and_a_middle_holding_a_brace_is_left(
    tmp_path,
):
    source = 'y = f"red {y}"\nz = f"red {{y}}"\n'
    tree = make_tree(tmp_path, {"spec/a.py": source})
    apply(tree)
    assert (tree / "spec/a.py").read_text() == 'y = f"blue {y}"\nz = f"red {{y}}"\n'


def test_line_endings_and_the_encoding_of_a_file_are_kept(tmp_path):
    source = '"""A red door."""\r\nx = "red é"\r\n'.encode()
    tree = make_tree(tmp_path, {"spec/a.py": source})
    apply(tree)
    assert (tree / "spec/a.py").read_bytes() == '"""A blue door."""\r\nx = "blue é"\r\n'.encode()


def test_only_the_python_files_under_the_roots_are_read(tmp_path):
    files = {"spec/a.py": 'x = "red"\n', "spec/notes.md": "red\n", "other/b.py": 'x = "red"\n'}
    tree = make_tree(tmp_path, files)
    done = apply(tree)
    assert done.stdout.strip() == "1 tokens edited in 1 files"
    assert (tree / "other/b.py").read_text() == 'x = "red"\n'
    done = apply(tree, "--roots", "other")
    assert done.stdout.strip() == "1 tokens edited in 1 files"
    assert (tree / "other/b.py").read_text() == 'x = "blue"\n'


@pytest.mark.parametrize(
    "rules",
    [
        "RULES = [\n",
        "PROTECTED = []\nEXCLUDED = []\n",
        RULES + "KEEP_LINE = {}\n",
        'RULES = [(r"(", "x")]\nPROTECTED = []\nEXCLUDED = []\n',
        'RULES = ["red"]\nPROTECTED = []\nEXCLUDED = []\n',
        "raise RuntimeError('no')\n",
    ],
    ids=["syntax", "missing-name", "unknown-name", "bad-regex", "bad-rule", "raises"],
)
def test_a_rule_file_that_is_ill_formed_is_exit_2_and_touches_nothing(tmp_path, rules):
    tree = make_tree(tmp_path, THREE, rules)
    before = snapshot(tree)
    done = apply(tree)
    assert done.returncode == 2, done.stdout + done.stderr
    assert "rule file" in done.stderr
    assert "Traceback" not in done.stderr
    assert snapshot(tree) == before


def test_a_missing_rule_file_is_exit_2(tmp_path):
    tree = make_tree(tmp_path, THREE)
    (tmp_path / "rules.py").unlink()
    done = apply(tree)
    assert done.returncode == 2
    assert "rule file" in done.stderr


# (d) the other writing tools


@pytest.mark.skipif(os.geteuid() == 0, reason="root writes anywhere")
def test_the_renamer_writes_every_file_or_none_when_a_write_fails_halfway(tmp_path):
    files = {"src/a.py": "def red():\n    pass\n", "src/z/b.py": "def red():\n    pass\n"}
    tree = make_tree(tmp_path, files)
    (tmp_path / "terms.txt").write_text("red\n")
    before = snapshot(tree)
    (tree / "src/z/b.py").chmod(0o444)
    try:
        cmd = [
            sys.executable,
            str(RENAMER),
            "--map=red=blue",
            "--roots",
            "src",
            "--terms",
            str(tmp_path / "terms.txt"),
        ]
        done = subprocess.run(
            cmd, cwd=tree, check=False, capture_output=True, text=True, timeout=HANG
        )
    finally:
        (tree / "src/z/b.py").chmod(0o644)
    assert snapshot(tree) == before, "the tree was changed: " + done.stdout + done.stderr
    assert done.returncode == 2, done.stdout + done.stderr
    assert "src/z/b.py" in done.stderr
    assert "Traceback" not in done.stderr


def test_the_renamer_plans_before_it_writes_and_a_file_it_cannot_read_stops_the_run(tmp_path):
    files = {"src/a.py": "def red():\n    pass\n", "src/z.py": "def broken(:\n"}
    tree = make_tree(tmp_path, files)
    (tmp_path / "terms.txt").write_text("red\n")
    before = snapshot(tree)
    cmd = [
        sys.executable,
        str(RENAMER),
        "--map=red=blue",
        "--roots",
        "src",
        "--terms",
        str(tmp_path / "terms.txt"),
    ]
    done = subprocess.run(cmd, cwd=tree, check=False, capture_output=True, text=True, timeout=HANG)
    assert done.returncode == 2
    assert "src/z.py" in done.stderr
    assert snapshot(tree) == before


# (e) a move that fails, an interrupt, a name that git quotes, a link, a byte-order mark


def run_renamer(tree: Path, terms: Path, *extra: str):
    cmd = [sys.executable, str(RENAMER), "--map=red=blue", "--roots", "src", "--terms", str(terms)]
    return subprocess.run(
        [*cmd, *extra], cwd=tree, check=False, capture_output=True, text=True, timeout=HANG
    )


def status(tree: Path) -> str:
    return subprocess.run(
        ["git", "status", "--porcelain", "-uall"],
        cwd=tree,
        check=True,
        capture_output=True,
        text=True,
    ).stdout


def test_the_renamer_changes_no_file_when_git_cannot_move_one(tmp_path):
    files = {"src/red_x.py": "def red_x():\n    pass\n", "src/b.py": "from red_x import red_x\n"}
    tree = make_tree(tmp_path, files)
    (tmp_path / "terms.txt").write_text("red\n")
    (tree / ".git" / "index.lock").write_text("")  # git mv cannot take the index
    before = snapshot(tree)
    done = run_renamer(tree, tmp_path / "terms.txt")
    assert snapshot(tree) == before, "the tree was changed: " + done.stdout + done.stderr
    assert done.returncode == 2, done.stdout + done.stderr
    assert "no file was changed" in done.stderr
    assert "src/red_x.py" in done.stderr
    assert "Traceback" not in done.stderr


def load_renamer(monkeypatch):
    spec = importlib.util.spec_from_file_location("rename_identifiers", RENAMER)
    module = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, "rename_identifiers", module)
    spec.loader.exec_module(module)
    return module


def test_the_moves_already_made_are_undone_when_a_later_one_fails(tmp_path, monkeypatch):
    files = {
        "src/red_a.py": "x = 1\n",
        "src/red_b.py": "y = 1\n",
        "src/c.py": "import red_a\nimport red_b\n",
    }
    tree = make_tree(tmp_path, files)
    (tmp_path / "terms.txt").write_text("red\n")
    before, listed = snapshot(tree), status(tree)
    module = load_renamer(monkeypatch)
    real, moves = subprocess.run, []

    def fail_the_second_move(cmd, *args, **kwargs):
        if list(cmd[:2]) == ["git", "mv"]:
            moves.append(list(cmd))
            if len(moves) == 2:
                raise subprocess.CalledProcessError(128, cmd, stderr=b"fatal: planted")
        return real(cmd, *args, **kwargs)

    monkeypatch.setattr(module.subprocess, "run", fail_the_second_move)
    monkeypatch.chdir(tree)
    argv = ["--map=red=blue", "--roots", "src", "--terms", str(tmp_path / "terms.txt")]
    with pytest.raises(SystemExit) as stop:
        module.main(argv)
    assert stop.value.code == 2
    assert len(moves) >= 3, moves  # the first move, the failed one, and the first one undone
    assert snapshot(tree) == before
    assert status(tree) == listed


def test_a_move_that_cannot_be_undone_is_said_with_the_tree_half_applied_and_the_files_put_back(
    tmp_path, monkeypatch, capsys
):
    files = {
        "src/red_a.py": "x = 1\n",
        "src/red_b.py": "y = 1\n",
        "src/c.py": "import red_a\nimport red_b\n",
    }
    tree = make_tree(tmp_path, files)
    (tmp_path / "terms.txt").write_text("red\n")
    before = snapshot(tree)
    module = load_renamer(monkeypatch)
    real, moves = subprocess.run, []

    def fail_the_second_move_and_the_undoing_of_the_first(cmd, *args, **kwargs):
        if list(cmd[:2]) == ["git", "mv"]:
            moves.append(list(cmd))
            if len(moves) in (2, 3):
                raise subprocess.CalledProcessError(128, cmd, stderr=b"fatal: planted")
        return real(cmd, *args, **kwargs)

    monkeypatch.setattr(module.subprocess, "run", fail_the_second_move_and_the_undoing_of_the_first)
    monkeypatch.chdir(tree)
    argv = ["--map=red=blue", "--roots", "src", "--terms", str(tmp_path / "terms.txt")]
    with pytest.raises(SystemExit) as stop:
        module.main(argv)
    assert stop.value.code == 2
    err = capsys.readouterr().err
    assert "half applied" in err
    first_old, first_new = moves[0][2], moves[0][3]
    assert f"{first_new} -> {first_old}" in err  # the move that could not be made back is named
    # the files are put back as they were; only the move that could not be made back stays made
    expected = {k: v for k, v in before.items() if k != first_old} | {first_new: before[first_old]}
    assert snapshot(tree) == expected


def test_an_interrupt_while_the_files_are_moved_into_place_puts_every_file_back(
    tmp_path, monkeypatch
):
    safety = load_safety()
    paths = [tmp_path / name for name in ("a.txt", "b.txt", "c.txt")]
    for path in paths:
        path.write_bytes(b"old")
    real, calls = os.replace, []

    def interrupt_the_second(src, dst):
        calls.append(dst)
        if len(calls) == 2:
            raise KeyboardInterrupt
        real(src, dst)

    monkeypatch.setattr(safety.os, "replace", interrupt_the_second)
    with pytest.raises(KeyboardInterrupt):
        safety.write_all({path: b"new" for path in paths})
    assert [path.read_bytes() for path in paths] == [b"old"] * 3
    assert sorted(p.name for p in tmp_path.iterdir()) == ["a.txt", "b.txt", "c.txt"]


@pytest.mark.parametrize("name", ["spec/\u00e9.py", 'spec/q"uote.py', "spec/tab\there.py"])
def test_a_tracked_file_whose_name_git_quotes_is_listed_and_edited(tmp_path, name):
    tree = make_tree(tmp_path, {"spec/a.py": "x = 1\n", name: 'x = "red"\n'})
    done = apply(tree)
    assert done.returncode == 0, done.stdout + done.stderr
    assert done.stdout.startswith("1 tokens edited in 1 files")
    assert (tree / name).read_text() == 'x = "blue"\n'


def test_a_tracked_link_to_a_python_file_is_refused_and_nothing_is_edited_twice(tmp_path):
    tree = make_tree(tmp_path, {"spec/a.py": 'x = "red"\n'})
    (tree / "spec" / "link.py").symlink_to("a.py")
    git(tree, "add", "--", "spec/link.py")
    before = snapshot(tree)
    done = apply(tree)
    refused(tree, before, done, "spec/link.py")
    assert "symbolic link" in done.stderr
    assert (tree / "spec" / "link.py").is_symlink()


def test_a_file_with_a_byte_order_mark_is_refused_not_edited(tmp_path):
    tree = make_tree(
        tmp_path, {"spec/a.py": b'\xef\xbb\xbfx = "red"\n', "spec/b.py": 'y = "red"\n'}
    )
    before = snapshot(tree)
    done = apply(tree)
    refused(tree, before, done, "spec/a.py")
