"""count_core.py reproduces the M3 simplicity figures and runs on the tree and on a ref."""

from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "count_core.py"
M3 = "5dc1b1a0"


def _process_modules() -> dict[str, str]:
    """The script's one table of process modules, read from the script itself."""
    spec = importlib.util.spec_from_file_location("count_core", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.PROCESS_MODULES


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
    assert {k: v["lines"] for k, v in data["process_modules"].items()} == {
        "agentic": 258,
        "light": 255,
        "heavy": 358,
    }
    assert data["process_modules"]["heavy"]["path"] == (
        "packages/scat-tools/src/scat_tools/process/instance.py"
    )
    assert set(data["packages"]) >= {"agentic-entry", "ant-entry", "scat-tools"}


@needs_m3
def test_m3_figures_in_plain_lines():
    done = _run("--ref", M3)
    assert done.returncode == 0, done.stderr
    lines = done.stdout.splitlines()
    assert "core_lines 14998" in lines
    assert "dependencies pyshacl rdflib" in lines
    assert any(l.startswith("process agentic 258 ") for l in lines)
    assert any(l.startswith("process light 255 ") for l in lines)
    assert any(l.startswith("process heavy 358 ") for l in lines)


def test_working_tree_by_default():
    done = _run("--json")
    assert done.returncode == 0, done.stderr
    data = json.loads(done.stdout)
    assert data["ref"] is None
    assert data["core_lines"] > 0
    assert "pyshacl" in data["dependencies"]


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
        **{path: "x = 1\n" for path in _process_modules().values()},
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


def test_repo_without_packages_fails_with_message(tmp_path):
    repo = tmp_path / "repo"
    files = {
        "pyproject.toml": '[project]\nname = "x"\ndependencies = ["rdflib>=7"]\n',
        "src/byoo/core.py": "a = 1\n",
    }
    for path, text in files.items():
        (repo / path).parent.mkdir(parents=True, exist_ok=True)
        (repo / path).write_text(text)
    done = _run("--repo", str(repo))
    assert "Traceback" not in done.stderr
    assert done.stderr == "count_core: not found: packages\n"
    assert done.returncode == 1


def _bare_repo(repo: Path, pyproject: str) -> None:
    """A folder with a pyproject.toml, a one-line core and an empty packages/."""
    (repo / "src/byoo").mkdir(parents=True)
    (repo / "src/byoo/core.py").write_text("a = 1\n")
    (repo / "packages").mkdir()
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


def _package_loop(tmp: Path, locked: list[Path]) -> list[str]:
    _bare_repo(tmp / "repo", _DEPS.format('["rdflib"]'))
    os.symlink("loopy", tmp / "repo/packages/loopy")
    return ["--repo", str(tmp / "repo")]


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
    ("package-symlink-loop", _package_loop, "packages"),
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
    """A folder the script counts with exit 0: a core, the process modules and one more package."""
    files = {
        "pyproject.toml": '[project]\nname = "x"\ndependencies = ["rdflib>=7"]\n',
        "src/byoo/core.py": "a = 1\n",
        "src/byoo/inner/deep.py": "b = 2\n",
        "packages/other/src/other/mod.py": "c = 3\n",
        **{path: "x = 1\n" for path in _process_modules().values()},
    }
    for path, text in files.items():
        (repo / path).parent.mkdir(parents=True, exist_ok=True)
        (repo / path).write_text(text)


UNLISTABLE = ["src/byoo", "src/byoo/inner", "packages/other/src", "packages/other/src/other"]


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
    ("packages/other", 0o000),
    ("packages/other", 0o644),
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


def test_dangling_py_link_in_a_package_fails_with_one_line(tmp_path):
    repo = tmp_path / "repo"
    _full_repo(repo)
    link = "packages/other/src/other/dangling.py"
    os.symlink("no-such-target.py", repo / link)
    done = _run("--repo", str(repo))
    assert "Traceback" not in done.stderr
    assert done.stdout == ""
    assert len(done.stderr.splitlines()) == 1
    assert done.stderr.startswith("count_core: ")
    assert link in done.stderr
    assert done.returncode == 1


SRC_WITHOUT_PY = [
    ("empty-src-tree", {}, []),
    ("non-py-src-tree", {"notes.txt": "one\ntwo\n"}, []),
    ("non-py-src-ref", {"notes.txt": "one\ntwo\n"}, ["--ref", "HEAD"]),
]


@pytest.mark.parametrize(
    ("files", "ref"), [c[1:] for c in SRC_WITHOUT_PY], ids=[c[0] for c in SRC_WITHOUT_PY]
)
def test_package_whose_src_holds_no_py_is_not_reported(tmp_path, files, ref):
    """A package is reported only when its src holds a `.py` file, in the tree and at a ref alike."""
    repo = tmp_path / "repo"
    _full_repo(repo)
    src = repo / "packages/bare/src"
    src.mkdir(parents=True)
    for name, text in files.items():
        (src / name).write_text(text)
    if ref:
        _git(repo, "init", "-q")
        _git(repo, "add", "-A")
        _git(repo, "commit", "-q", "-m", "fixture")
    expected = {"other", "scat-tools", "agentic-entry", "ant-entry"}
    plain = _run("--repo", str(repo), *ref)
    assert plain.returncode == 0, plain.stderr
    named = {l.split()[1] for l in plain.stdout.splitlines() if l.startswith("package ")}
    assert named == expected
    done = _run("--repo", str(repo), *ref, "--json")
    assert done.returncode == 0, done.stderr
    assert set(json.loads(done.stdout)["packages"]) == expected


CORE_WITHOUT_PY = [
    ("empty-core-tree", {}, []),
    ("non-py-core-tree", {"shapes.ttl": "one\ntwo\n"}, []),
    ("empty-core-ref", {}, ["--ref", "HEAD"]),  # git keeps no empty folder: absent at the ref
    ("non-py-core-ref", {"shapes.ttl": "one\ntwo\n"}, ["--ref", "HEAD"]),
]


@pytest.mark.parametrize("output", [[], ["--json"]], ids=["text", "json"])
@pytest.mark.parametrize(
    ("files", "ref"), [c[1:] for c in CORE_WITHOUT_PY], ids=[c[0] for c in CORE_WITHOUT_PY]
)
def test_core_that_holds_no_py_is_not_found(tmp_path, files, ref, output):
    """A core with no `.py` under it cannot be measured: not found, in the tree and at a ref alike."""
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
    done = _run("--repo", str(repo), *ref, *output)
    assert "Traceback" not in done.stderr
    assert done.stdout == ""
    assert done.stderr == "count_core: not found: src/byoo" + (" at HEAD" if ref else "") + "\n"
    assert done.returncode == 1


def _link_to_folder(repo: Path) -> str:
    (repo / "packages/bare/notes").mkdir(parents=True)
    (repo / "packages/bare/notes/readme.txt").write_text("one\n")
    (repo / "packages/bare/src").mkdir()
    os.symlink("../notes", repo / "packages/bare/src/sd.py")
    return "packages/bare/src/sd.py"


def _live_py_link(repo: Path) -> str:
    os.symlink("mod.py", repo / "packages/other/src/other/alias.py")
    return "packages/other/src/other/alias.py"


def _dangling_py_link(repo: Path) -> str:
    os.symlink("no-such-target.py", repo / "packages/other/src/other/dangling.py")
    return "packages/other/src/other/dangling.py"


def _src_is_a_link(repo: Path) -> str:
    (repo / "packages/bare/real").mkdir(parents=True)
    (repo / "packages/bare/real/mod.py").write_text("d = 4\n")
    os.symlink("real", repo / "packages/bare/src")
    return "packages/bare/src"


def _core_link(repo: Path) -> str:
    os.symlink("core.py", repo / "src/byoo/alias.py")
    return "src/byoo/alias.py"


LINKS = [
    ("link-to-folder-named-py", _link_to_folder),
    ("live-py-link", _live_py_link),
    ("dangling-py-link", _dangling_py_link),
    ("src-is-a-link", _src_is_a_link),
    ("core-py-link", _core_link),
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
