"""count_core.py counts the core and states R-12's limit; it runs on the tree and on a ref, with or without a core.

The first mission's entry-package figures (process modules, per-package lines) are no longer read (WP18 R-7).
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "count_core.py"
M3 = "5dc1b1a0"
LIMIT = 14998  # R-12: the lines in src/byoo at 5dc1b1a0


def _has_ref(ref: str) -> bool:
    done = subprocess.run(
        ["git", "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}"],
        cwd=ROOT,
        check=False,
        capture_output=True,
    )
    return done.returncode == 0


needs_m3 = pytest.mark.skipif(
    not _has_ref(M3), reason=f"commit {M3} is not in this clone (a shallow clone)"
)


def _run(*args: str, env: dict[str, str] | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
        env=env,
    )


@needs_m3
def test_m3_figures_in_json():
    done = _run("--ref", M3, "--json")
    assert done.returncode == 0, done.stderr
    data = json.loads(done.stdout)
    assert data["core_lines"] == 14998
    assert sorted(data["dependencies"]) == ["pyshacl", "rdflib"]
    assert data["limit_lines"] == LIMIT
    assert data["core_present"] is True


@needs_m3
def test_m3_figures_in_plain_lines():
    done = _run("--ref", M3)
    assert done.returncode == 0, done.stderr
    lines = done.stdout.splitlines()
    assert "core_lines 14998" in lines
    assert "dependencies pyshacl rdflib" in lines
    assert f"limit_lines {LIMIT}" in lines


def test_working_tree_by_default():
    done = _run("--json")
    assert done.returncode == 0, done.stderr
    data = json.loads(done.stdout)
    assert data["ref"] is None
    has_core = any((ROOT / "src/byoo").rglob("*.py"))
    assert data["core_present"] == has_core
    assert (data["core_lines"] > 0) == has_core
    assert data["limit_lines"] == LIMIT
    assert isinstance(data["dependencies"], list)


def test_missing_ref_fails_with_message():
    done = _run("--ref", "no-such-ref-anywhere")
    assert done.returncode != 0
    assert "no-such-ref-anywhere" in done.stderr


def _git(repo: Path, *args: str) -> None:
    subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", *args],
        cwd=repo,
        check=True,
        capture_output=True,
    )


def test_ref_counts_only_py_files(tmp_path):
    repo = tmp_path / "repo"
    files = {
        "pyproject.toml": '[project]\nname = "x"\ndependencies = ["rdflib>=7"]\n',
        "src/byoo/core.py": "a = 1\nb = 2\nc = 3\n",
        "src/byoo/shapes.ttl": "one\ntwo\nthree\nfour\nfive\n",
    }
    for path, text in files.items():
        (repo / path).parent.mkdir(parents=True, exist_ok=True)
        (repo / path).write_text(text)
    _git(repo, "init", "-q")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "fixture")
    done = _run("--repo", str(repo), "--ref", "HEAD", "--json")
    assert done.returncode == 0, done.stderr
    assert json.loads(done.stdout)["core_lines"] == 3


def test_repo_without_packages_is_counted(tmp_path):
    """packages/ is not read: a repo with none is counted, exit 0 (it failed 'not found: packages' before R-7)."""
    repo = tmp_path / "repo"
    files = {
        "pyproject.toml": '[project]\nname = "x"\ndependencies = ["rdflib>=7"]\n',
        "src/byoo/core.py": "a = 1\n",
    }
    for path, text in files.items():
        (repo / path).parent.mkdir(parents=True, exist_ok=True)
        (repo / path).write_text(text)
    done = _run("--repo", str(repo), "--json")
    assert done.returncode == 0, done.stderr
    assert json.loads(done.stdout)["core_lines"] == 1


def _bare_repo(repo: Path, pyproject: str) -> None:
    """A folder with a pyproject.toml and a one-line core."""
    (repo / "src/byoo").mkdir(parents=True)
    (repo / "src/byoo/core.py").write_text("a = 1\n")
    (repo / "pyproject.toml").write_text(pyproject)


@pytest.mark.parametrize("ref", [[], ["--ref", "HEAD"]], ids=["tree", "ref"])
def test_missing_repo_fails_with_message(tmp_path, ref):
    repo = tmp_path / "no-such-repo"
    done = _run("--repo", str(repo), *ref)
    assert "Traceback" not in done.stderr
    assert done.stderr == f"count_core: not found: {repo.resolve()}\n"
    assert done.returncode == 1


@pytest.mark.parametrize("ref", [[], ["--ref", "HEAD"]], ids=["tree", "ref"])
def test_repo_that_is_a_file_fails_with_message(tmp_path, ref):
    repo = tmp_path / "a-file"
    repo.write_text("not a folder\n")
    done = _run("--repo", str(repo), *ref)
    assert "Traceback" not in done.stderr
    assert done.stderr == f"count_core: not found: {repo.resolve()}\n"
    assert done.returncode == 1


def test_pyproject_without_project_table_fails_with_message(tmp_path):
    _bare_repo(tmp_path / "repo", '[tool.x]\nname = "x"\n')
    done = _run("--repo", str(tmp_path / "repo"))
    assert "Traceback" not in done.stderr
    assert done.stderr == "count_core: not found: [project] in pyproject.toml\n"
    assert done.returncode == 1


def test_malformed_pyproject_fails_with_message(tmp_path):
    _bare_repo(tmp_path / "repo", "[project\n")
    done = _run("--repo", str(tmp_path / "repo"))
    assert "Traceback" not in done.stderr
    assert done.stderr.startswith("count_core: malformed: pyproject.toml: ")
    assert len(done.stderr.splitlines()) == 1
    assert done.returncode == 1


_DEPS = '[project]\nname = "x"\ndependencies = {}\n'


def _locked(path: Path, locked: list[Path]) -> None:
    """Deny every access to path; the fixture gives it back after the test."""
    if os.geteuid() == 0:
        pytest.skip("running as root, which chmod 000 does not keep out")
    path.chmod(0)
    locked.append(path)


def _unreadable_py(tmp: Path, locked: list[Path]) -> list[str]:
    _bare_repo(tmp / "repo", _DEPS.format('["rdflib"]'))
    (tmp / "repo/src/byoo/locked.py").write_text("b = 2\n")
    _locked(tmp / "repo/src/byoo/locked.py", locked)
    return ["--repo", str(tmp / "repo")]


def _unreadable_pyproject(tmp: Path, locked: list[Path]) -> list[str]:
    _bare_repo(tmp / "repo", _DEPS.format('["rdflib"]'))
    _locked(tmp / "repo/pyproject.toml", locked)
    return ["--repo", str(tmp / "repo")]


def _unreadable_repo(tmp: Path, locked: list[Path]) -> list[str]:
    _bare_repo(tmp / "repo", _DEPS.format('["rdflib"]'))
    _locked(tmp / "repo", locked)
    return ["--repo", str(tmp / "repo")]


def _symlink_loop(tmp: Path, locked: list[Path]) -> list[str]:
    os.symlink("loop", tmp / "loop")
    return ["--repo", str(tmp / "loop")]


def _pyproject(text: str):
    def setup(tmp: Path, locked: list[Path]) -> list[str]:
        _bare_repo(tmp / "repo", text)
        return ["--repo", str(tmp / "repo")]

    return setup


UNREADABLE = [
    ("unreadable-py", _unreadable_py, "src/byoo/locked.py"),
    ("unreadable-pyproject", _unreadable_pyproject, "pyproject.toml"),
    ("unreadable-repo", _unreadable_repo, "--repo"),
    ("repo-too-long", lambda t, _: ["--repo", str(t / "/".join(["d" * 200] * 30))], "--repo"),
    ("repo-long-component", lambda t, _: ["--repo", str(t / ("c" * 300))], "--repo"),
    ("repo-symlink-loop", _symlink_loop, "--repo"),
    ("deps-string", _pyproject(_DEPS.format('"foo bar"')), "pyproject.toml"),
    ("deps-empty-name", _pyproject(_DEPS.format('[""]')), "pyproject.toml"),
    ("deps-no-name", _pyproject(_DEPS.format('[">=1"]')), "pyproject.toml"),
    ("deps-not-strings", _pyproject(_DEPS.format("[1, 2]")), "pyproject.toml"),
    ("project-string", _pyproject('project = "x"\n'), "pyproject.toml"),
    ("project-array", _pyproject('[[project]]\nname = "x"\n'), "pyproject.toml"),
    ("project-integer", _pyproject("project = 3\n"), "pyproject.toml"),
]


@pytest.fixture
def locked():
    """Paths a test made unreadable, given back their permissions afterwards."""
    paths: list[Path] = []
    yield paths
    for path in reversed(paths):
        path.chmod(0o755)


@pytest.mark.parametrize(
    ("setup", "part"), [c[1:] for c in UNREADABLE], ids=[c[0] for c in UNREADABLE]
)
def test_unreadable_input_fails_with_one_line(tmp_path, locked, setup, part):
    done = _run(*setup(tmp_path, locked))
    assert "Traceback" not in done.stderr
    assert done.stderr.startswith("count_core: ")
    assert len(done.stderr.splitlines()) == 1
    assert part in done.stderr
    assert done.returncode == 1


def _full_repo(repo: Path) -> None:
    """A folder the script counts with exit 0: a core of two files, one of them below a folder."""
    files = {
        "pyproject.toml": '[project]\nname = "x"\ndependencies = ["rdflib>=7"]\n',
        "src/byoo/core.py": "a = 1\n",
        "src/byoo/inner/deep.py": "b = 2\n",
    }
    for path, text in files.items():
        (repo / path).parent.mkdir(parents=True, exist_ok=True)
        (repo / path).write_text(text)


UNLISTABLE = ["src/byoo", "src/byoo/inner"]


@pytest.mark.parametrize("folder", UNLISTABLE)
def test_unlistable_folder_fails_with_one_line(tmp_path, locked, folder):
    repo = tmp_path / "repo"
    _full_repo(repo)
    assert _run("--repo", str(repo)).returncode == 0
    _locked(repo / folder, locked)
    try:
        os.listdir(repo / folder)
    except PermissionError:
        pass
    else:
        pytest.skip("chmod 000 does not deny listing a folder on this platform")
    done = _run("--repo", str(repo))
    assert "Traceback" not in done.stderr
    assert done.stdout == ""
    assert done.stderr.startswith("count_core: ")
    assert len(done.stderr.splitlines()) == 1
    assert folder in done.stderr
    assert str(repo / folder) not in done.stderr
    assert done.returncode == 1


@pytest.mark.parametrize("unrunnable", [False, True], ids=["absent", "not-executable"])
def test_ref_without_runnable_vcs_names_it(tmp_path, unrunnable):
    _bare_repo(tmp_path / "repo", _DEPS.format('["rdflib"]'))
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    if unrunnable:
        (bin_dir / "git").write_text("")
        (bin_dir / "git").chmod(0o644)
    env = {**os.environ, "PATH": str(bin_dir)}
    done = _run("--repo", str(tmp_path / "repo"), "--ref", "HEAD", env=env)
    assert "Traceback" not in done.stderr
    assert done.stdout == ""
    assert len(done.stderr.splitlines()) == 1
    assert done.stderr.startswith("count_core: git: ") or done.stderr == (
        "count_core: not found: git\n"
    )
    assert "--repo" not in done.stderr
    assert done.returncode == 1


def _denied(path: Path, mode: int, locked: list[Path]) -> None:
    """Set path to mode; skip when that leaves the folder enterable (as root, or on this platform)."""
    path.chmod(mode)
    locked.append(path)
    if os.access(path, os.X_OK):
        pytest.skip(f"mode {mode:o} does not deny entering a folder here (root, or this platform)")


@pytest.mark.parametrize("mode", [0o000, 0o644], ids=["000", "644"])
def test_ref_with_unenterable_repo_names_repo(tmp_path, locked, mode):
    repo = tmp_path / "repo"
    _bare_repo(repo, _DEPS.format('["rdflib"]'))
    _denied(repo, mode, locked)
    done = _run("--repo", str(repo), "--ref", "HEAD")
    assert "Traceback" not in done.stderr
    assert done.stdout == ""
    assert len(done.stderr.splitlines()) == 1
    assert done.stderr.startswith("count_core: --repo: ")
    assert "git" not in done.stderr.removeprefix("count_core: --repo: ")
    assert done.returncode == 1


DENIED = [
    ("src/byoo/inner", 0o000),
    ("src/byoo/inner", 0o644),
]


@pytest.mark.parametrize(
    ("folder", "mode"), DENIED, ids=[f"{folder}-{mode:03o}" for folder, mode in DENIED]
)
def test_unenterable_folder_fails_with_one_line(tmp_path, locked, folder, mode):
    repo = tmp_path / "repo"
    _full_repo(repo)
    assert _run("--repo", str(repo)).returncode == 0
    _denied(repo / folder, mode, locked)
    done = _run("--repo", str(repo))
    assert "Traceback" not in done.stderr
    assert done.stdout == ""
    assert done.stderr.startswith("count_core: ")
    assert len(done.stderr.splitlines()) == 1
    assert folder in done.stderr
    assert "not found" not in done.stderr
    assert done.returncode == 1


def test_dangling_py_link_in_the_core_fails_with_one_line(tmp_path):
    repo = tmp_path / "repo"
    _full_repo(repo)
    link = "src/byoo/inner/dangling.py"
    os.symlink("no-such-target.py", repo / link)
    done = _run("--repo", str(repo))
    assert "Traceback" not in done.stderr
    assert done.stdout == ""
    assert len(done.stderr.splitlines()) == 1
    assert done.stderr.startswith("count_core: ")
    assert link in done.stderr
    assert done.returncode == 1


CORE_WITHOUT_PY = [
    ("empty-core-tree", {}, []),
    ("non-py-core-tree", {"shapes.ttl": "one\ntwo\n"}, []),
    ("empty-core-ref", {}, ["--ref", "HEAD"]),  # git keeps no empty folder: absent at the ref
    ("non-py-core-ref", {"shapes.ttl": "one\ntwo\n"}, ["--ref", "HEAD"]),
]


@pytest.mark.parametrize(
    ("files", "ref"), [c[1:] for c in CORE_WITHOUT_PY], ids=[c[0] for c in CORE_WITHOUT_PY]
)
def test_core_that_holds_no_py_is_no_core_yet(tmp_path, files, ref):
    """A core with no `.py` under it is no core: reported as such, counted zero, exit 0, tree and ref alike."""
    repo = tmp_path / "repo"
    _full_repo(repo)
    (repo / "src/byoo/core.py").unlink()
    (repo / "src/byoo/inner/deep.py").unlink()
    (repo / "src/byoo/inner").rmdir()
    for name, text in files.items():
        (repo / "src/byoo" / name).write_text(text)
    if ref:
        _git(repo, "init", "-q")
        _git(repo, "add", "-A")
        _git(repo, "commit", "-q", "-m", "fixture")
    done = _run("--repo", str(repo), *ref)
    assert done.returncode == 0, done.stderr
    assert done.stderr == ""
    assert "core_lines 0" in done.stdout.splitlines()
    assert "no core yet" in done.stdout
    data = json.loads(_run("--repo", str(repo), *ref, "--json").stdout)
    assert data["core_lines"] == 0 and data["core_present"] is False


def _link_to_folder(repo: Path) -> str:
    (repo / "notes").mkdir()
    (repo / "notes/readme.txt").write_text("one\n")
    os.symlink("../../notes", repo / "src/byoo/sd.py")
    return "src/byoo/sd.py"


def _live_py_link(repo: Path) -> str:
    os.symlink("core.py", repo / "src/byoo/inner/alias.py")
    return "src/byoo/inner/alias.py"


def _dangling_py_link(repo: Path) -> str:
    os.symlink("no-such-target.py", repo / "src/byoo/inner/dangling.py")
    return "src/byoo/inner/dangling.py"


def _core_is_a_link(repo: Path) -> str:
    (repo / "real").mkdir()
    (repo / "src/byoo/core.py").rename(repo / "real/core.py")
    (repo / "src/byoo/inner/deep.py").rename(repo / "real/deep.py")
    (repo / "src/byoo/inner").rmdir()
    (repo / "src/byoo").rmdir()
    os.symlink("../real", repo / "src/byoo")
    return "src/byoo"


def _core_py_link(repo: Path) -> str:
    os.symlink("core.py", repo / "src/byoo/alias.py")
    return "src/byoo/alias.py"


LINKS = [
    ("link-to-folder-named-py", _link_to_folder),
    ("live-py-link", _live_py_link),
    ("dangling-py-link", _dangling_py_link),
    ("core-is-a-link", _core_is_a_link),
    ("core-py-link", _core_py_link),
]


@pytest.mark.parametrize("ref", [[], ["--ref", "HEAD"]], ids=["tree", "ref"])
@pytest.mark.parametrize("setup", [c[1] for c in LINKS], ids=[c[0] for c in LINKS])
def test_symlink_in_a_counted_folder_is_refused(tmp_path, setup, ref):
    """A symbolic link at or under a counted folder is refused, naming it, in the tree and at a ref."""
    repo = tmp_path / "repo"
    _full_repo(repo)
    link = setup(repo)
    if ref:
        _git(repo, "init", "-q")
        _git(repo, "add", "-A")
        _git(repo, "commit", "-q", "-m", "fixture")
    done = _run("--repo", str(repo), *ref)
    assert "Traceback" not in done.stderr
    assert done.stdout == ""
    assert done.stderr.startswith("count_core: ")
    assert len(done.stderr.splitlines()) == 1
    assert link in done.stderr
    assert str(repo / link) not in done.stderr
    assert done.returncode == 1


def _bare_tree(repo: Path) -> None:
    """The tree after the pruning: a pyproject.toml and nothing else (no src/, packages/ or docs/)."""
    repo.mkdir()
    (repo / "pyproject.toml").write_text('[project]\nname = "x"\ndependencies = ["rdflib>=7"]\n')


@pytest.mark.parametrize("ref", [[], ["--ref", "HEAD"]], ids=["tree", "ref"])
def test_tree_without_a_core_reports_no_core_yet_and_exits_0(tmp_path, ref):
    repo = tmp_path / "repo"
    _bare_tree(repo)
    if ref:
        _git(repo, "init", "-q")
        _git(repo, "add", "-A")
        _git(repo, "commit", "-q", "-m", "fixture")
    for absent in ("src", "packages", "docs"):
        assert not (repo / absent).exists()
    done = _run("--repo", str(repo), *ref)
    assert done.returncode == 0, done.stderr
    assert done.stderr == ""
    lines = done.stdout.splitlines()
    assert "core_lines 0" in lines
    assert "dependencies rdflib" in lines
    assert f"limit_lines {LIMIT}" in lines
    assert any("no core yet" in line for line in lines)
    data = json.loads(_run("--repo", str(repo), *ref, "--json").stdout)
    assert data["core_lines"] == 0 and data["core_present"] is False
    assert data["limit_lines"] == LIMIT


def test_a_present_core_is_counted_and_not_reported_as_missing(tmp_path):
    repo = tmp_path / "repo"
    _full_repo(repo)
    done = _run("--repo", str(repo))
    assert done.returncode == 0, done.stderr
    assert "core_lines 2" in done.stdout.splitlines()
    assert "no core yet" not in done.stdout
    assert json.loads(_run("--repo", str(repo), "--json").stdout)["core_present"] is True


@pytest.mark.parametrize("ref", [[], ["--ref", "HEAD"]], ids=["tree", "ref"])
def test_no_entry_package_figure_is_read_or_reported(tmp_path, ref):
    """packages/ is not read, so a package under it is neither counted nor able to break the count."""
    repo = tmp_path / "repo"
    _full_repo(repo)
    for path in (
        "packages/scat-tools/src/scat_tools/process/instance.py",
        "packages/other/src/other/mod.py",
    ):
        (repo / path).parent.mkdir(parents=True, exist_ok=True)
        (repo / path).write_text("x = 1\n")
    os.symlink("loopy", repo / "packages/loopy")
    if ref:
        _git(repo, "init", "-q")
        _git(repo, "add", "-A")
        _git(repo, "commit", "-q", "-m", "fixture")
    done = _run("--repo", str(repo), *ref, "--json")
    assert done.returncode == 0, done.stderr
    data = json.loads(done.stdout)
    assert not {"packages", "process_modules"} & set(data)
    plain = _run("--repo", str(repo), *ref)
    assert not [l for l in plain.stdout.splitlines() if l.startswith(("package ", "process "))]
    assert "PROCESS_MODULES" not in SCRIPT.read_text()


# ---- WP41: the thin core and the outside-core parts, each beside the limit ----

PARTS = {"src/byoo/adapters/a.py": 4, "src/byoo/stores/s.py": 3, "src/byoo/engines/e.py": 5}


@pytest.mark.parametrize("ref", [[], ["--ref", "HEAD"]], ids=["tree", "ref"])
def test_the_thin_core_and_each_outside_part_are_counted_beside_the_limit(tmp_path, ref):
    """All of src/byoo keeps its key; the core is src/byoo less the outside-core parts."""
    repo = tmp_path / "repo"
    _full_repo(repo)  # two core lines
    for path, n in PARTS.items():
        (repo / path).parent.mkdir(parents=True)
        (repo / path).write_text("x = 1\n" * n)
    if ref:
        _git(repo, "init", "-q")
        _git(repo, "add", "-A")
        _git(repo, "commit", "-q", "-m", "fixture")
    data = json.loads(_run("--repo", str(repo), *ref, "--json").stdout)
    assert data["core_lines"] == 14
    assert data["thin_core_lines"] == 2
    assert data["outside_core_lines"] == {"adapters": 4, "stores": 3, "engines": 5}
    lines = _run("--repo", str(repo), *ref).stdout.splitlines()
    assert "core_lines 14" in lines
    assert f"thin_core_lines 2 of {LIMIT}" in lines
    for part, n in (("adapters", 4), ("stores", 3), ("engines", 5)):
        assert f"outside_core_lines {part} {n} of {LIMIT}" in lines


def test_no_core_yet_counts_the_thin_core_and_the_parts_as_zero(tmp_path):
    _bare_tree(tmp_path / "repo")
    data = json.loads(_run("--repo", str(tmp_path / "repo"), "--json").stdout)
    assert data["thin_core_lines"] == 0
    assert set(data["outside_core_lines"].values()) == {0}


def test_the_outside_core_parts_are_the_import_graphs():
    """The parts the count leaves out of the core are the import-graph test's data, in one order."""
    import ast

    graph = ROOT / "tests" / "physical" / "test_phys_unit_import_graph.py"
    found = [
        ast.literal_eval(node.value)
        for node in ast.parse(graph.read_text()).body
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "OUTSIDE_CORE"
    ]
    data = json.loads(_run("--json").stdout)
    assert found and list(data["outside_core_lines"]) == list(found[0])


def test_check_sh_prints_the_count_in_every_tier():
    text = (ROOT / "scripts" / "check.sh").read_text()
    line = 'step "count (scripts/count_core.py)" uv run --frozen python scripts/count_core.py'
    assert line in text
    assert text.index("phase=checks") < text.index(line)
