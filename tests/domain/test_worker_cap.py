"""TI-1: the cap on the worker processes the tests fork (ACE, 22 Dec 2026).

`scripts/check.sh --full` once pushed the load to 33 on a 10-CPU machine: four places fork a
`multiprocessing` Pool of up to 8 workers. They now read one variable, `BYOO_TEST_WORKERS`: a positive
integer, default 4, clamped to 64. An unset, empty, non-integer, zero or negative value gives 4 and never an
exception. The text is read by `int()`, so ' 3 ' is 3 and '2.5' is not an integer (4). A gate that runs
alone may set BYOO_TEST_WORKERS=8.

Where the rule lives. The four places do not share a directory or an environment: two are test modules in
`tests/domain` and `tests/ant`, two are scripts that run in SCAT's environment (`scat_differential.py`,
`capture_findings.py`) and `tests/` is not a package, so a shared module would not import from all four. Each
file therefore holds the same short function `worker_cap`, and `test_the_four_functions_are_the_same_text`
proves they are identical. The pinning tests below create no real pool: `multiprocessing.get_context` is
replaced by a recorder that notes the pool size and stops.
"""

import ast
import gzip
import importlib.util
import json
import multiprocessing
import os
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SITES = {
    "locality": ROOT / "tests" / "domain" / "test_locality.py",
    "locality_ant": ROOT / "tests" / "ant" / "test_locality_ant.py",
    "differential": ROOT / "tests" / "domain" / "scat_differential.py",
    "capture": ROOT / "tests" / "coupling" / "capture_findings.py",
}
SHAPES_FILE = ROOT / "packages" / "scat-tools" / "ontology" / "rules.shacl"
VAR = "BYOO_TEST_WORKERS"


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
    """Raised by the recorder when a pool is asked for: nothing is forked."""


@pytest.fixture
def pools(monkeypatch):
    """The sizes of the pools asked for, in order; the CPU count is 16 unless a test says otherwise."""
    sizes = []

    class Ctx:
        def Pool(self, n=None, *args, **kwargs):
            sizes.append(n)
            raise Stop

    monkeypatch.setattr(multiprocessing, "get_context", lambda *a, **k: Ctx())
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
            mod.main(tiny_corpus(tmp_path), SHAPES_FILE, tmp_path / "out.json")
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


@pytest.mark.parametrize("key", ["locality", "locality_ant", "differential"])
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


# (c) the source


def source(key) -> str:
    return SITES[key].read_text()


@pytest.mark.parametrize("key", SITES)
def test_no_literal_eight_is_left(key):
    text = source(key)
    assert not re.search(r"Pool\(\s*8\s*\)", text)
    assert not re.search(r"min\(\s*8\s*,", text)


def test_the_four_functions_are_the_same_text():
    texts = {}
    for key in SITES:
        text = source(key)
        node = next(
            n
            for n in ast.parse(text).body
            if isinstance(n, ast.FunctionDef) and n.name == "worker_cap"
        )
        texts[key] = ast.get_source_segment(text, node)
    assert len(set(texts.values())) == 1, texts
    assert "os.environ" in next(iter(texts.values()))
