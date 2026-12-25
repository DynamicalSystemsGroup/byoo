"""The test shards have one source, read by the sharded gate and by CI (unit WP8-CI1-S).

Requirements (ACE order 24 Dec 17:25 and 17:35; WP8-decisions 17:23):
* scripts/shards.py holds the selections: every test file under tests/ is in exactly one shard, and a
  new test file (or directory) that no shard names fails the check;
* its coverage check (the union of the shards' collected ids equals the whole collection, duplicates
  counted) fails when a shard is left out;
* scripts/gate-shards.sh reads the source, and with a shard list starts only those, in the full
  environment (BYOO_FULL=1 and the workers asked for); read here by its dry run, never run;
* scripts/check.sh has a tier for the non-test checks (--checks) and one for SCAT's suite and lint
  (--scat), run here with a stand-in `uv` that records its calls;
* .github/workflows/ci.yml runs one job per shard, its matrix equal to the source's names, plus the
  checks, SCAT and coverage jobs, in the gate's environment, and keeps the concurrency line.
"""

from __future__ import annotations

import importlib.util
import os
import platform
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
SHARDS_PY = ROOT / "scripts" / "shards.py"
GATE = ROOT / "scripts" / "gate-shards.sh"
CHECK = ROOT / "scripts" / "check.sh"
CI = ROOT / ".github" / "workflows" / "ci.yml"
GATE_STAGES = ["fast", "scat", "coverage"]  # the gate's stages besides the test shards


def _load():
    spec = importlib.util.spec_from_file_location("byoo_ci_shards", SHARDS_PY)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


shards = _load()


def _mirror(tmp_path: Path) -> Path:
    """A tree holding empty copies of the real tree's test files (the check reads paths only)."""
    for rel in shards.test_files(ROOT):
        p = tmp_path / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.touch()
    return tmp_path


# --- the source covers the tree exactly -------------------------------------------------------------


def test_names_are_the_gate_shards_in_order():
    assert shards.names()[:1] == ["s1-locality"]
    assert len(shards.names()) >= 5
    assert len(set(shards.names())) == len(shards.names())


def test_every_test_file_is_in_exactly_one_shard():
    assert len(shards.test_files(ROOT)) > 400
    assert shards.check(ROOT) == []


def _in_rest(rel: str, table=None) -> bool:
    """The file is run by s4-rest: under one of its paths and under none of its ignores."""
    table = table or shards.SHARDS
    under = shards._under
    return any(under(rel, p) for p in table["s4-rest"]["paths"]) and not any(
        under(rel, p) for p in table["s4-rest"].get("ignore", [])
    )


def test_planted_top_level_file_lands_in_s4_rest(tmp_path):
    tree = _mirror(tmp_path)
    assert shards.check(tree) == []
    (tree / "tests" / "test_planted_new_file.py").touch()
    assert shards.check(tree) == []
    resolved = shards._resolved(shards.SHARDS)
    assert _in_rest("tests/test_planted_new_file.py", resolved)


def test_planted_new_directory_lands_in_s4_rest(tmp_path):
    tree = _mirror(tmp_path)
    assert shards.check(tree) == []
    (tree / "tests" / "planted_dir").mkdir(parents=True)
    (tree / "tests" / "planted_dir" / "test_inside.py").touch()
    assert shards.check(tree) == []
    resolved = shards._resolved(shards.SHARDS)
    assert _in_rest("tests/planted_dir/test_inside.py", resolved)


def test_a_file_in_two_shards_fails(tmp_path):
    tree = _mirror(tmp_path)
    table = dict(shards.SHARDS)
    table["s9-twice"] = {"paths": ["tests/factors"], "ignore": []}
    problems = shards.check(tree, table)
    assert any("tests/factors/" in p and "2 shards" in p for p in problems), problems


def test_a_path_that_does_not_exist_fails(tmp_path):
    tree = _mirror(tmp_path)
    table = dict(shards.SHARDS)
    table["s9-gone"] = {"paths": ["tests/no_such_dir"], "ignore": []}
    problems = shards.check(tree, table)
    assert any("tests/no_such_dir" in p for p in problems), problems


def test_args_put_the_ignores_first():
    assert shards.names(), "no shards"
    for name in shards.names():
        a = shards.args(name)
        assert a, name
        ignores = [x for x in a if x.startswith("--ignore=")]
        assert a[: len(ignores)] == ignores, a


def test_cli_prints_names_and_args():
    run = [sys.executable, str(SHARDS_PY)]
    out = subprocess.run([*run, "names"], capture_output=True, text=True, check=False, cwd=ROOT)
    assert out.returncode == 0, out.stderr
    assert out.stdout.split() == shards.names()
    assert len(shards.names()) >= 2, shards.names()
    name = shards.names()[1]
    out = subprocess.run(
        [*run, "args", name], capture_output=True, text=True, check=False, cwd=ROOT
    )
    assert out.stdout.split() == shards.args(name)
    out = subprocess.run([*run, "args", "nope"], capture_output=True, text=True, check=False)
    assert out.returncode == 2, out


# --- the coverage check fails when a shard is left out ----------------------------------------------

SMALL = {
    "a": {"paths": ["tests/a"], "ignore": []},
    "b": {"paths": ["tests/b", "tests/test_top.py"], "ignore": ["tests/b/test_skipped_here.py"]},
    "c": {"paths": ["tests/b/test_skipped_here.py"], "ignore": []},
}


def _small_tree(tmp_path: Path) -> Path:
    files = {
        "tests/a/test_one.py": "def test_x():\n    pass\n\n\ndef test_y():\n    pass\n",
        "tests/b/test_two.py": "import pytest\n\n\n@pytest.mark.parametrize('n', [1, 2])\ndef test_p(n):\n    pass\n",
        "tests/b/test_skipped_here.py": "def test_z():\n    pass\n",
        "tests/test_top.py": "def test_t():\n    pass\n",
    }
    for rel, text in files.items():
        p = tmp_path / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)
    return tmp_path


def test_coverage_holds_when_every_shard_is_in(tmp_path):
    tree = _small_tree(tmp_path)
    ok, report = shards.coverage(tree, SMALL)
    assert ok, report
    assert any("6 ids" in line for line in report), report


@pytest.mark.parametrize("left_out", ["a", "b", "c"])
def test_coverage_fails_on_a_planted_missing_shard(tmp_path, left_out):
    tree = _small_tree(tmp_path)
    ok, report = shards.coverage(tree, SMALL, omit=[left_out])
    assert not ok, report
    missing = {"a": "tests/a/test_one.py::test_x", "b": "tests/b/test_two.py::test_p[1]"}
    missing["c"] = "tests/b/test_skipped_here.py::test_z"
    assert any(missing[left_out] in line for line in report), report


def test_coverage_fails_on_a_test_in_two_shards(tmp_path):
    tree = _small_tree(tmp_path)
    table = {**SMALL, "d": {"paths": ["tests/test_top.py"], "ignore": []}}
    ok, report = shards.coverage(tree, table)
    assert not ok, report
    assert any("tests/test_top.py::test_t" in line for line in report), report


@pytest.mark.skipif(
    os.environ.get("BYOO_FULL") != "1" or os.environ.get("CI") == "true",
    reason="collects the whole tree six times (about a minute); CI's coverage job checks the real tree",
)
def test_coverage_of_the_real_tree_fails_without_a_shard():
    ok, report = shards.coverage(ROOT, shards.SHARDS, omit=["s3b-bounded"])
    assert not ok
    assert any("tests/test_bounded_everywhere.py::" in line for line in report), report[:5]


# --- the gate reads the source: a shard list runs only those, in the full environment ---------------


def _gate(tmp_path, *argv, quick=False):
    """A dry run of a COPY of the gate under another name: the gate guard recognised a gate by the
    script's name in a command line, so no test command line holds `gate-shards.sh`."""
    text = GATE.read_text() if GATE.exists() else ""
    # Never start a gate from a test: only a script with the dry run is run, and only in it.
    assert "GATE_DRY_RUN" in text, "scripts/gate-shards.sh has no dry run"
    copy = tmp_path / "gate_dry_copy.sh"
    copy.write_text(text)
    logs = tmp_path / "S"
    logs.mkdir(exist_ok=True)
    env = {k: v for k, v in os.environ.items() if not k.startswith("BYOO_")}
    env.update({"GATE_DRY_RUN": "1", "S": str(logs), "GATE_LOCK": str(tmp_path / "gate.lock")})
    env["BYOO_FORM_LOCK"] = str(tmp_path / "no-form.lock")
    if quick:
        env["QUICK"] = "1"
    return subprocess.run(
        ["bash", str(copy), str(ROOT), "lbl", *argv],
        capture_output=True,
        text=True,
        check=False,
        env=env,
        timeout=60,
    )


def _started(out: str) -> dict[str, str]:
    lines = [ln for ln in out.splitlines() if ln.startswith("start ")]
    return {ln.split()[1].rstrip(":"): ln for ln in lines}


def test_gate_with_a_shard_list_starts_only_those_in_the_full_environment(tmp_path):
    assert len(shards.names()) >= 2, shards.names()
    a, b = shards.names()[0], shards.names()[-1]
    r = _gate(tmp_path, "2", a, b)
    assert r.returncode == 0, r.stderr
    started = _started(r.stdout)
    assert sorted(started) == sorted([a, b]), r.stdout
    for name, line in started.items():
        assert "BYOO_FULL=1 BYOO_TEST_WORKERS=2 " in line, line
        assert line.endswith(" ".join(shards.args(name))), line
    assert list((tmp_path / "S").iterdir()) == [], "a dry run writes no log"


def test_gate_without_a_list_starts_every_shard_and_stage(tmp_path):
    r = _gate(tmp_path, "2")
    assert r.returncode == 0, r.stderr
    started = _started(r.stdout)
    assert sorted(started) == sorted(shards.names() + GATE_STAGES), r.stdout
    assert all("BYOO_FULL=1 BYOO_TEST_WORKERS=2 " in ln for ln in started.values()), r.stdout


def test_gate_workers_default_and_partial_equal_the_full_run(tmp_path):
    full = _started(_gate(tmp_path, "2").stdout)
    part = _started(_gate(tmp_path, "2", "s4-rest").stdout)
    assert part["s4-rest"] == full["s4-rest"]
    dflt = _started(_gate(tmp_path).stdout)
    assert "BYOO_TEST_WORKERS=2 " in dflt["s4-rest"], dflt


def test_gate_refuses_an_unknown_shard(tmp_path):
    r = _gate(tmp_path, "2", "s1-locality", "no-such-shard")
    assert r.returncode == 2, r.stdout
    assert "no-such-shard" in r.stderr
    assert _started(r.stdout) == {}


def test_gate_quick_tier_has_no_byoo_full_and_no_scat(tmp_path):
    started = _started(_gate(tmp_path, "2", quick=True).stdout)
    assert "scat" not in started, started
    assert all("BYOO_FULL=<unset>" in ln for ln in started.values()), started


def test_the_old_gate_path_points_at_the_new_one():
    old = ROOT / "work-packages" / "briefs" / "gate-shards.sh"
    assert "scripts/gate-shards.sh" in old.read_text()
    assert len([ln for ln in old.read_text().splitlines() if ln and not ln.startswith("#")]) == 1


# --- check.sh: the non-test checks and SCAT's suite as tiers of their own ---------------------------


def _baseline(key):
    for line in (ROOT / "baselines" / "scat-tools.md").read_text().splitlines():
        if line.startswith(f"{key}: "):
            return int(line.split(": ")[1])
    raise KeyError(key)


def _check(tmp_path, tier):
    """check.sh with a stand-in `uv` that logs each call and answers SCAT's suite with the baseline."""
    skips = _baseline("Skipped")
    if platform.system() == "Linux":
        skips += _baseline("Environment-skips")
    log = tmp_path / "uv.log"
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    uv = bin_dir / "uv"
    uv.write_text(
        "#!/bin/sh\n"
        f'echo "$*" >> "{log}"\n'
        'case "$*" in *scat-tools*pytest*) '
        f'echo "{_baseline("Total") - skips} passed, {skips} skipped in 1.00s";; esac\n'
        "exit 0\n"
    )
    uv.chmod(0o755)
    env = {**os.environ, "PATH": f"{bin_dir}:{os.environ['PATH']}"}
    env.pop("BYOO_FULL", None)
    r = subprocess.run(
        [str(CHECK), *tier], capture_output=True, text=True, check=False, env=env, cwd=ROOT
    )
    calls = log.read_text().splitlines() if log.exists() else []
    return r, calls


def _steps(r):
    return [ln[4:] for ln in r.stdout.splitlines() if ln.startswith("==> ")]


@pytest.mark.skipif(platform.system() not in ("Darwin", "Linux"), reason="the baseline's platforms")
def test_check_tiers(tmp_path):
    (tmp_path / "checks").mkdir()
    r, calls = _check(tmp_path / "checks", ["--checks"])
    assert r.returncode == 0, r.stdout + r.stderr
    assert "tests" not in _steps(r) and not any("pytest" in c for c in calls), calls
    assert "lint" in _steps(r) and "attribution" in _steps(r), _steps(r)
    assert any("check_vocabulary.py" in c for c in calls), calls
    assert not any("scat-tools" in s for s in _steps(r)), _steps(r)

    (tmp_path / "scat").mkdir()
    r, calls = _check(tmp_path / "scat", ["--scat"])
    assert r.returncode == 0, r.stdout + r.stderr
    assert all("scat-tools" in s for s in _steps(r)) and len(_steps(r)) == 3, _steps(r)
    assert not any("--all-packages pytest" in c for c in calls), calls

    (tmp_path / "full").mkdir()
    r, calls = _check(tmp_path / "full", ["--full"])
    assert r.returncode == 0, r.stdout + r.stderr
    steps = _steps(r)
    assert steps[0] == "tests" and steps[1] == "lint" and len(steps) == 11, steps


# --- ci.yml: one job per shard, plus the checks, SCAT and coverage ----------------------------------


def _ci():
    return yaml.safe_load(CI.read_text())


def test_ci_matrix_equals_the_source_names():
    jobs = _ci()["jobs"]
    assert "shard" in jobs, list(jobs)
    assert jobs["shard"]["strategy"]["matrix"]["shard"] == shards.names()
    assert jobs["shard"]["strategy"]["fail-fast"] is False
    run = " ".join(s.get("run", "") for s in jobs["shard"]["steps"])
    assert "scripts/shards.py args" in run and "matrix.shard" in run, run


def test_ci_jobs_and_environment():
    ci = _ci()
    jobs = ci["jobs"]
    assert set(jobs) == {"shard", "checks", "scat", "coverage"}, list(jobs)
    assert ci["env"]["BYOO_FULL"] == "1"
    assert int(ci["env"]["BYOO_TEST_WORKERS"]) >= 2
    runs = {j: " ".join(s.get("run", "") for s in jobs[j]["steps"]) for j in jobs}
    assert "scripts/check.sh --checks" in runs["checks"], runs
    assert "scripts/check.sh --scat" in runs["scat"], runs
    assert "scripts/shards.py coverage" in runs["coverage"], runs
    assert ci["concurrency"] == {"group": "ci-${{ github.ref }}", "cancel-in-progress": False}
    for name, job in jobs.items():
        assert job["runs-on"] == "ubuntu-latest", name
        uses = [s["uses"].split("@")[0] for s in job["steps"] if "uses" in s]
        assert set(uses) <= {"actions/checkout", "astral-sh/setup-uv"}, (name, uses)


def test_ci_triggers_and_permissions_unchanged():
    ci = _ci()
    on = ci.get(True, ci.get("on"))  # YAML 1.1 reads the bare key `on` as true
    assert on == {"pull_request": {"branches": ["main"]}, "push": {"branches": ["dev", "ci/**"]}}
    assert ci["permissions"] == {"contents": "read"}


def test_ci_jobs_that_run_or_collect_tests_check_out_the_whole_history():
    """The old single job checked out with fetch-depth 0; with depth 1, tests that read git history
    skip (test_export_deterministic's `git show <commit>:`, test_d8_close_lists' diff since the import)."""
    jobs = _ci()["jobs"]
    for name in ("shard", "scat", "coverage", "checks"):
        checkout = [
            s for s in jobs[name]["steps"] if s.get("uses", "").startswith("actions/checkout")
        ]
        assert len(checkout) == 1, (name, checkout)
        assert checkout[0].get("with", {}).get("fetch-depth") == 0, (name, checkout[0])
