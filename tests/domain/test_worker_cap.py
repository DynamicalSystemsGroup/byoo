"""TI-1: the cap on the worker processes the tests fork (ACE, 22 Dec 2026).

`scripts/check.sh --full` once pushed the load to 33 on a 10-CPU machine: four places fork a
`multiprocessing` Pool of up to 8 workers. They now read one variable, `BYOO_TEST_WORKERS`: a positive
integer, default 4, clamped to 64. An unset, empty, non-integer, zero or negative value gives 4 and never an
exception. The text is read by `int()`, so ' 3 ' is 3 and '2.5' is not an integer (4). A gate that runs
alone may set BYOO_TEST_WORKERS=8.

TI-2 (ACE, 23 Dec 2026): gate g20 found a fifth site TI-1 had missed, `conform_all` in
`tests/domain/test_real_loader.py` (a pool of up to 8 workers of 2 to 3 GB each, whatever the variable said).
It is now the fifth entry of SITES, so every test below covers it too, and a static scan (section (d)) fails
on any file that forks processes and is not registered, so that a sixth cannot be missed the same way.

TI-3 (ACE, 23 Dec 2026): gate g21 found that the pools' workers grow with the items they take, and that a worker
killed from outside made `map()` wait for ever. The five sites no longer build a pool: each calls the one helper
`tests/support/pool_support.py` (`map_in_workers`, or `WorkerMap`), which sizes the pool by the same cap, recycles
its workers and fails (never hangs) when one is lost; section (e) below checks that statically.

Where the rule lives. The sites do not share a directory or an environment: three are test modules in
`tests/domain` and `tests/ant`, two are scripts that run in SCAT's environment (`scat_differential.py`,
`capture_findings.py`). All of them reach `tests/support` (pytest's `pythonpath`, or the scripts' own path line), so
each imports the helper's one `worker_cap` and holds no copy: `test_the_four_functions_are_the_same_text` and
`test_the_helper_reads_the_cap_with_the_same_text` check that. The pinning tests below create no real pool: the helper's `WorkerMap.__enter__`,
where a map starts its workers, is replaced by a recorder that notes the pool size it was given and stops
(TQ1-U1a: the helper no longer builds a `multiprocessing` pool, so the recorder sits where the size is used).
"""

import ast
import gzip
import importlib.util
import json
import os
import re
import signal
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SITES = {
    "locality": ROOT / "tests" / "domain" / "test_locality.py",
    "locality_ant": ROOT / "tests" / "ant" / "test_locality_ant.py",
    "differential": ROOT / "tests" / "domain" / "scat_differential.py",
    "capture": ROOT / "tests" / "coupling" / "capture_findings.py",
    "real_loader": ROOT / "tests" / "domain" / "test_real_loader.py",
}
SHAPES_FILE = ROOT / "packages" / "scat-tools" / "ontology" / "rules.shacl"
VAR = "BYOO_TEST_WORKERS"

import pool_support
from child import run_child
from platform_probes import processes_with
from support import budgets


@pytest.fixture(scope="module")
def modules():
    """The four files, each loaded under a private name (so pytest's own import of them is untouched)."""
    loaded, added = {}, []
    try:
        for key, path in SITES.items():
            name = f"_ti1_{key}"
            if str(path.parent) not in sys.path:
                sys.path.insert(0, str(path.parent))
                added.append(str(path.parent))
            spec = importlib.util.spec_from_file_location(name, path)
            mod = importlib.util.module_from_spec(spec)
            sys.modules[name] = mod  # dataclasses and annotations look the module up by name
            spec.loader.exec_module(mod)
            loaded[key] = mod
        yield loaded
    finally:
        for key in SITES:
            sys.modules.pop(f"_ti1_{key}", None)
        for p in added:
            sys.path.remove(p)


class Stop(Exception):
    """Raised by the recorder when a map starts its workers: nothing is forked."""


@pytest.fixture
def pools(monkeypatch):
    """The sizes of the pools asked for, in order; the CPU count is 16 unless a test says otherwise."""
    sizes = []

    def start(running):
        sizes.append(running.workers)  # the number of workers the map would run at once
        raise Stop

    monkeypatch.setattr(pool_support.WorkerMap, "__enter__", start)
    monkeypatch.setattr(os, "cpu_count", lambda: 16)
    return sizes


@pytest.fixture(autouse=True)
def unset(monkeypatch):
    monkeypatch.delenv(VAR, raising=False)


def tiny_corpus(tmp_path) -> Path:
    path = tmp_path / "corpus.json.gz"
    path.write_bytes(gzip.compress(json.dumps({"blobs": {}, "calls": []}).encode()))
    return path


def ask(key, mod, tmp_path, monkeypatch) -> None:
    """Run the site's pool-making code until it asks for a pool (which stops it)."""
    if key in ("locality", "locality_ant"):
        with pytest.raises(Stop):
            mod.pmap(lambda x: x, range(10))
    elif key == "differential":
        with pytest.raises(Stop):
            mod.main(
                tiny_corpus(tmp_path),
                SHAPES_FILE,
                tmp_path / "out.json",
                scratch=tmp_path / "vaults",
            )
    elif key == "real_loader":
        with pytest.raises(Stop):
            mod.conform_all({}, None)  # no graphs, so no jobs: it still asks for its pool
    else:
        monkeypatch.setattr(mod, "CORPUS", tiny_corpus(tmp_path))
        with pytest.raises(Stop):
            mod.capture()


# (a) the rule


CASES = [
    (None, 4),
    ("2", 2),
    ("1", 1),
    ("8", 8),
    ("64", 64),
    ("65", 64),
    (str(10**9), 64),
    ("", 4),
    ("abc", 4),
    ("0", 4),
    ("-3", 4),
    ("2.5", 4),
    (" 3 ", 3),  # int() strips the white space
    ("+5", 5),
    ("1_0", 10),  # int() accepts underscores between digits: accepted, and so documented
    ("9" * 5000, 64),  # int() raises ValueError above 4300 digits: a huge number still clamps
    (" " + "9" * 5000 + " ", 64),
    ("0" * 5000, 4),  # a huge zero is zero
    ("9" * 5000 + "x", 4),
    ("-" + "9" * 5000, 4),
    ("\u0663" * 5000, 4),  # not ASCII digits, and int() refuses the length
]


@pytest.mark.parametrize("key", SITES)
@pytest.mark.parametrize(("value", "expected"), CASES)
def test_the_cap(modules, monkeypatch, key, value, expected):
    if value is not None:
        monkeypatch.setenv(VAR, value)
    assert modules[key].worker_cap() == expected


@pytest.mark.parametrize("key", SITES)
def test_underscore_digits_are_read_by_int(modules, monkeypatch, key):
    monkeypatch.setenv(VAR, "1_0")
    assert modules[key].worker_cap() == 10


@pytest.mark.parametrize("key", SITES)
def test_a_huge_digit_string_clamps(modules, monkeypatch, key):
    monkeypatch.setenv(VAR, "9" * 5000)  # int() raises ValueError above 4300 digits
    assert modules[key].worker_cap() == 64


# (b) the four sites use it


@pytest.mark.parametrize("key", SITES)
def test_a_site_makes_a_pool_of_the_default_size(modules, pools, tmp_path, monkeypatch, key):
    ask(key, modules[key], tmp_path, monkeypatch)
    assert pools == [4]


@pytest.mark.parametrize("key", SITES)
def test_a_site_makes_a_pool_of_the_size_asked_for(modules, pools, tmp_path, monkeypatch, key):
    monkeypatch.setenv(VAR, "2")
    ask(key, modules[key], tmp_path, monkeypatch)
    assert pools == [2]
    assert pools[0] <= 2


@pytest.mark.parametrize("key", SITES)
def test_a_site_ignores_a_bad_value(modules, pools, tmp_path, monkeypatch, key):
    monkeypatch.setenv(VAR, "many")
    ask(key, modules[key], tmp_path, monkeypatch)
    assert pools == [4]


@pytest.mark.parametrize("key", ["locality", "locality_ant", "differential", "real_loader"])
def test_the_cpu_count_still_limits_the_pool(modules, pools, tmp_path, monkeypatch, key):
    monkeypatch.setenv(VAR, "8")
    monkeypatch.setattr(os, "cpu_count", lambda: 3)
    ask(key, modules[key], tmp_path, monkeypatch)
    assert pools == [3]


@pytest.mark.parametrize("key", ["locality", "locality_ant"])
def test_the_number_of_items_still_limits_the_pool(modules, pools, key):
    items = list(range(3))
    with pytest.raises(Stop):
        modules[key].pmap(lambda x: x, items)
    assert pools == [3]  # default cap 4, 16 CPUs, three items


def test_the_fifth_site_no_longer_forks_eight(modules, pools, tmp_path, monkeypatch):
    """TI-2: `conform_all` took `min(8, cpu_count)` whatever the variable said (16 CPUs here)."""
    mod = modules["real_loader"]
    monkeypatch.setenv(VAR, "2")
    ask("real_loader", mod, tmp_path, monkeypatch)
    monkeypatch.delenv(VAR)
    ask("real_loader", mod, tmp_path, monkeypatch)
    monkeypatch.setenv(VAR, "0")
    ask("real_loader", mod, tmp_path, monkeypatch)
    monkeypatch.setenv(VAR, "-7")
    ask("real_loader", mod, tmp_path, monkeypatch)
    assert pools == [2, 4, 4, 4]


# (c) the source


def source(key) -> str:
    return SITES[key].read_text()


@pytest.mark.parametrize("key", SITES)
def test_no_literal_eight_is_left(key):
    text = source(key)
    assert not re.search(r"Pool\(\s*8\s*\)", text)
    assert not re.search(r"min\(\s*8\s*,", text)


def test_the_four_functions_are_the_same_text():
    """One text for every site: each imports the helper's `worker_cap` and writes no copy of its own, and the
    helper's reads the variable from the environment."""
    for key in SITES:
        body = ast.parse(source(key)).body
        copies = [n for n in body if isinstance(n, ast.FunctionDef) and n.name == "worker_cap"]
        assert not copies, key
        assert [
            n
            for n in body
            if isinstance(n, ast.ImportFrom)
            and n.module == "pool_support"
            and "worker_cap" in {a.name for a in n.names}
        ], key
    text = HELPER.read_text()
    node = next(
        n for n in ast.parse(text).body if isinstance(n, ast.FunctionDef) and n.name == "worker_cap"
    )
    assert "os.environ" in ast.get_source_segment(text, node)


# (d) the guard against a sixth site (TI-2)

# What the scan looks for: the ways a test or a script fans work out to other processes (or reads the CPU count
# to size such a fan-out). A file that matches one must be registered below, with the reason it is fine.
FAN_OUT = re.compile(
    r"\bPool\(|ProcessPoolExecutor|ThreadPool|\bprocesses\s*=|cpu_count|\bos\.fork\b|\bos\.forkpty\b"
    r"|\bmap_in_workers\b|\bWorkerMap\b"  # TI-3: a call of the one helper is a fan-out too
)
SCAN_GLOBS = [
    "tests/**/*.py",
    "src/**/*.py",
    "scripts/**/*.py",
    "packages/*/src/**/*.py",
    "packages/*/tests/**/*.py",
]
SKIP_DIRS = {".venv", "__pycache__", "node_modules", ".git"}

# A process pool, sized by `worker_cap()` (BYOO_TEST_WORKERS): each of these is also a SITES entry above.
CAPPED = {
    "tests/domain/test_locality.py",
    "tests/ant/test_locality_ant.py",
    "tests/domain/scat_differential.py",
    "tests/coupling/capture_findings.py",
    "tests/domain/test_real_loader.py",
}
# A fan-out only through the helper, with no `worker_cap` of its own: `WorkerMap` sizes the pool by the helper's
# `worker_cap()` and clamps any `workers=` asked for to it, so the cap holds (checked in section (e)).
HELPER_ONLY = {
    "tests/glossary/test_glossary_locality.py",
    "tests/glossary/test_glossary_faceshape.py",
}
# Not a process fan-out, and why it is fine.
# The one file that builds the process pool the five sites use (TI-3).
POOL_SITE = {"tests/support/pool_support.py"}
NOT_A_FAN_OUT = {
    "tests/domain/test_worker_cap.py": "this file: it stubs `get_context` and `cpu_count`, forks nothing, and names the patterns",
    "tests/support/test_pool_recycling_held.py": "tests the helper (recycle by held counts and pids): its work runs in children of subprocesses and in the helper's own workers; it builds no pool itself",
    "tests/support/test_pool_no_fork_with_threads.py": "tests the helper (no fork while a thread runs): its work runs in the child of a subprocess and in the helper's own workers; it builds no pool itself",
    "tests/support/test_pool_support.py": "tests the helper: its work runs in children of subprocesses and in the helper's own workers; it builds no pool itself",
    "tests/surface/test_review_probes_store.py": "ThreadPoolExecutor(max_workers=6): six threads of one process, each lands one small record in a temporary store (about 10 ms of work); no fork, no extra memory",
    "tests/surface/test_operator.py": "ThreadPoolExecutor(100): 100 threads of one process posting to a local server that is made to wait; they hold sockets, not memory",
    "tests/surface/test_operator_hostile.py": "ThreadPoolExecutor(1): one helper thread, to time a call that is expected to hang",
    "packages/byoo-surface/src/byoo_surface/mcp/oidc.py": "ThreadPoolExecutor(max_workers=1): the one fetch thread of the verifier (product code, not a test pool)",
    "packages/scat-tools/tests/deploy/conftest.py": "ThreadPoolExecutor(1): one helper thread of the deploy fixtures",
}


def scan(root: Path) -> dict[str, set[str]]:
    """The files (as POSIX paths from `root`) that match FAN_OUT, with what they match."""
    found: dict[str, set[str]] = {}
    for glob in SCAN_GLOBS:
        for path in root.glob(glob):
            if SKIP_DIRS & set(path.relative_to(root).parts) or not path.is_file():
                continue
            hits = set(FAN_OUT.findall(path.read_text(errors="replace")))
            if hits:
                found[path.relative_to(root).as_posix()] = hits
    return found


def test_the_scan_finds_each_way_to_fan_out(tmp_path):
    ways = {
        "pool.py": "ctx.Pool(3)",
        "executor.py": "from concurrent.futures import ProcessPoolExecutor",
        "threads.py": "ThreadPoolExecutor(2)",
        "kw.py": "run(processes=4)",
        "cpus.py": "n = os.cpu_count()",
        "fork.py": "pid = os.fork()",
        "helper.py": "out = map_in_workers(fn, items)",
        "helper2.py": "with WorkerMap(fn, items) as m: pass",
        "quiet.py": "x = 1  # no pool here",
    }
    (tmp_path / "tests").mkdir()
    for name, text in ways.items():
        (tmp_path / "tests" / name).write_text(text)
    (tmp_path / "tests" / ".venv").mkdir()
    (tmp_path / "tests" / ".venv" / "skipped.py").write_text("ctx.Pool(3)")
    found = scan(tmp_path)
    assert sorted(found) == sorted(f"tests/{n}" for n in ways if n != "quiet.py")


def test_every_fan_out_in_the_repository_is_registered():
    found = scan(ROOT)
    registered = CAPPED | HELPER_ONLY | POOL_SITE | set(NOT_A_FAN_OUT)
    assert sorted(set(found) - registered) == [], (
        "a file fans out to processes (or reads the CPU count) and is not registered in test_worker_cap.py: "
        "read the cap through `worker_cap()` and add it to SITES and CAPPED, or fan out only through the helper "
        "and add it to HELPER_ONLY, or say in NOT_A_FAN_OUT why it is fine"
    )


def test_no_registration_is_stale():
    found = scan(ROOT)
    assert sorted((CAPPED | HELPER_ONLY | POOL_SITE | set(NOT_A_FAN_OUT)) - set(found)) == []


def test_the_registered_sites_agree_with_the_site_table():
    on_disk = {p.relative_to(ROOT).as_posix() for p in SITES.values()}
    assert on_disk == CAPPED


@pytest.mark.parametrize("path", sorted(CAPPED))
def test_a_capped_file_sizes_its_pool_by_the_cap(path):
    tree = ast.parse((ROOT / path).read_text())
    calls = [
        n
        for n in ast.walk(tree)
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "worker_cap"
    ]
    assert calls, f"{path} forks a pool and never calls worker_cap()"


# (e) the five sites call the one helper (TI-3)

HELPER = ROOT / "tests" / "support" / "pool_support.py"
BUILDS_A_POOL = re.compile(r"\bPool\(|ProcessPoolExecutor|\bThreadPool\(|get_context\(")


def calls_of(path: Path) -> set[str]:
    tree = ast.parse(path.read_text())
    names = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Call):
            f = n.func
            names.add(f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", ""))
    return names


def test_the_helper_is_the_only_file_that_builds_a_process_pool():
    builders = sorted(
        p
        for p, hits in scan(ROOT).items()
        if p.startswith("tests/") and BUILDS_A_POOL.search((ROOT / p).read_text())
    )
    allowed = sorted(
        POOL_SITE | {"tests/domain/test_worker_cap.py"}
    )  # this file names the patterns
    assert builders == allowed, builders


@pytest.mark.parametrize("key", SITES)
def test_a_site_runs_its_work_through_the_helper(key):
    text = source(key)
    assert not BUILDS_A_POOL.search(text), f"{key} still builds a pool itself"
    assert calls_of(SITES[key]) & {"map_in_workers", "WorkerMap"}, f"{key} never calls the helper"
    imports = {
        a.name
        for n in ast.walk(ast.parse(text))
        if isinstance(n, ast.Import | ast.ImportFrom)
        for a in n.names
    } | {n.module for n in ast.walk(ast.parse(text)) if isinstance(n, ast.ImportFrom)}
    assert "pool_support" in imports, f"{key} does not import pool_support"


@pytest.mark.parametrize("path", sorted(HELPER_ONLY))
def test_a_helper_only_file_fans_out_through_the_helper_alone(path):
    """It imports the helper and calls it, builds no pool, and never reads the CPU count itself."""
    text = (ROOT / path).read_text()
    assert not BUILDS_A_POOL.search(text), f"{path} builds a pool itself"
    assert "cpu_count" not in text, f"{path} reads the CPU count itself"
    assert calls_of(ROOT / path) & {"map_in_workers", "WorkerMap"}, f"{path} never calls the helper"
    imported = {
        a.name
        for n in ast.walk(ast.parse(text))
        if isinstance(n, ast.Import | ast.ImportFrom)
        for a in n.names
    }
    assert "pool_support" in imported | {
        n.module for n in ast.walk(ast.parse(text)) if isinstance(n, ast.ImportFrom)
    }, f"{path} does not import pool_support"


def test_the_helper_reads_the_cap_with_the_same_text(modules):
    """The cap each site reads is the helper's own function, not a copy of its text."""
    assert {key: modules[key].worker_cap for key in SITES} == dict.fromkeys(
        SITES, pool_support.worker_cap
    )


LOST_CHILD = """
# {root}
import importlib.util, json, os, signal, sys, time
spec = importlib.util.spec_from_file_location("site", {path!r})
mod = importlib.util.module_from_spec(spec)
sys.modules["site"] = mod
spec.loader.exec_module(mod)
def killed(i):
    with open({pids!r}, "a") as f:
        f.write(f"{{os.getpid()}}\\n")
    if i == 2:
        os.kill(os.getpid(), signal.SIGKILL)
    time.sleep(0.05)
    return i
t = time.time()
try:
    mod.pmap(killed, list(range(6)))
    out = {{"raised": None}}
except BaseException as e:
    out = {{"raised": type(e).__name__, "message": str(e), "assertion": isinstance(e, AssertionError)}}
out["elapsed"] = time.time() - t
print(json.dumps(out))
"""


@pytest.mark.parametrize("key", ["locality", "locality_ant"])
def test_pmap_computes_through_the_helper(modules, monkeypatch, key):
    monkeypatch.setenv(VAR, "2")
    mod = modules[key]
    assert mod.pmap(abs, [-3, -2, -1]) == [3, 2, 1]
    assert mod.pmap(abs, []) == []


LOST = 60
"""The base in seconds of the time `pmap` may take to fail on a lost worker (`budgets.seconds`); the child is killed
at twice it (a base too), so that the kill sits above the bound at every factor."""


@pytest.mark.parametrize("key", ["locality", "locality_ant"])
def test_pmap_fails_on_a_lost_worker_and_never_hangs(tmp_path, key):
    """A worker killed from outside fails `pmap`, in a child killed on a time limit (the old pool hung for ever)."""
    pids = tmp_path / "pids"
    path = SITES[key]
    code = LOST_CHILD.format(root=ROOT, path=str(path), pids=str(pids))
    env = {**os.environ, VAR: "2"}
    done = run_child(code, timeout=2 * LOST, paths=[path.parent], env=env)
    if done.outcome == "timed out":
        if pids.exists():
            # only the workers this child recorded, if still ours
            recorded = {int(text) for text in pids.read_text().split()}
            for pid in recorded & set(processes_with(str(ROOT))):
                os.kill(pid, signal.SIGKILL)
        pytest.fail("pmap hung after a worker was killed (the child was killed on its time limit)")
    assert done.outcome == "ok", done.stderr[-3000:]
    out = done.data
    assert out["raised"] == "WorkerLost", out
    assert out["assertion"]
    assert "a worker process was lost" in out["message"], out
    assert out["elapsed"] < budgets.seconds(LOST), out
