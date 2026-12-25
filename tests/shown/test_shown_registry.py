"""The registry of text producers (`byoo.shown_registry`): registering, a duplicate refused, a producer found in a
source tree that nobody registered, and the registry readable without any test machinery or the operating surface."""

from __future__ import annotations

import subprocess
import sys
import textwrap
from pathlib import Path

import pytest
import shown_hostile
from shown_drivers import DRIVERS, Driver, called_codes, code_of, discover, driver

from byoo import shown_registry as sr
from byoo.shown_registry import KINDS, Producer, Registry, RegistryError


@pytest.fixture(autouse=True)
def _only_the_hostile_values_of_this_directory():
    """Another directory's files register hostile values as they are collected (`tests/surface/surface_producers.py`
    adds three texts among the names, imported by `tests/test_bounded_everywhere.py` and the surface's tests), so
    in one process of the whole tree the generator holds more than it does in a run of this directory. The tests
    here count the values a driver is given: each runs with the values `shown_hostile` itself defines, and
    the others are put back after it."""
    tables = (shown_hostile.HOSTILE, shown_hostile.NAMES)
    saved = [dict(table) for table in tables]
    saved_name_like = set(shown_hostile.NAME_LIKE)
    for table in tables:
        for label in [
            k
            for k, build in table.items()
            if getattr(build, "__module__", None) != shown_hostile.__name__
        ]:
            del table[label]
    shown_hostile.NAME_LIKE.intersection_update(shown_hostile.NAMES)
    yield
    for table, before in zip(tables, saved, strict=True):
        table.clear()
        table.update(before)
    shown_hostile.NAME_LIKE.clear()
    shown_hostile.NAME_LIKE.update(saved_name_like)


def p(name="f", module="m.a", kind="refusal", driver_="d", package="pkg", **kw):
    return Producer(package, module, name, kind, driver_, **kw)


def test_a_producer_registered_is_found_by_its_place_and_listed_in_order():
    r = Registry()
    b, a = p("b"), p("a", module="m.a")
    assert r.register(b) is b
    r.register(a)
    assert r.lookup("m.a", "b") is b and r.lookup("m.a", "a") is a
    assert r.lookup("m.a", "c") is None and r.lookup("m.z", "a") is None
    assert [x.name for x in r.producers()] == ["a", "b"]


def test_producers_can_be_listed_by_package():
    r = Registry()
    r.register(p("a", package="one"))
    r.register(p("b", package="two"))
    assert [x.name for x in r.producers("one")] == ["a"]
    assert [x.name for x in r.producers("two")] == ["b"]
    assert len(r.producers()) == 2


def test_the_bound_of_a_producer_is_its_kinds_unless_named():
    assert p(kind="finding").bound == "finding"
    assert p(kind="finding", bound="refusal").bound == "refusal"


def test_registering_the_same_place_twice_is_refused_and_keeps_the_first():
    r = Registry()
    first = r.register(p("f", kind="finding"))
    with pytest.raises(RegistryError, match="already registered"):
        r.register(p("f", kind="refusal"))
    assert r.lookup("m.a", "f") is first
    assert len(r.producers()) == 1


def test_the_same_name_in_another_module_is_another_producer():
    r = Registry()
    r.register(p("f", module="m.a"))
    r.register(p("f", module="m.b"))
    assert len(r.producers()) == 2


@pytest.mark.parametrize(
    "bad",
    [
        {"kind": "story"},
        {"bound": "huge"},
        {"name": ""},
        {"module": ""},
        {"driver_": ""},
        {"package": ""},
        {"name": None},
    ],
)
def test_a_malformed_entry_is_refused(bad):
    with pytest.raises(RegistryError):
        p(**bad)


def test_only_a_producer_is_registered():
    with pytest.raises(RegistryError):
        Registry().register(("m.a", "f"))  # type: ignore[arg-type]


def test_every_kind_has_a_bound():
    assert set(sr.BOUND_BYTES) == set(KINDS)
    assert sr.BOUND_BYTES["refusal"] > sr.REFUSAL_BYTES


def test_register_rows_registers_one_module_of_a_package():
    r = Registry()
    r.register_rows("pkg", "m.a", [("f", "refusal", "d"), ("C.g", "exception", "e")])
    assert [(x.name, x.kind, x.driver, x.package) for x in r.producers()] == [
        ("C.g", "exception", "e", "pkg"),
        ("f", "refusal", "d", "pkg"),
    ]


def test_the_module_level_functions_act_on_the_one_registry():
    assert sr.register == sr.REGISTRY.register
    assert sr.producers() == sr.REGISTRY.producers()
    assert sr.lookup("no.such.module", "f") is None


# ---- an unregistered producer is found ---------------------------------------------------------------------

TREE = {
    "__init__.py": "",
    "a.py": """
        from x import Refusal, Finding

        def refuses(v):
            return Refusal("k", f"found {v}", "w", "r")

        def finds(v):
            return Finding("k", v)

        class C:
            def method(self, v):
                def inner():
                    raise ValueError(f"bad {v}")
                inner()

            def fine(self):
                raise ValueError("a literal message")

        def formats(v):
            raise KeyError("no such %s" % v)

        def reasons(v):
            return reason("RR-1", v, "w", "r")

        def quiet(v):
            return v + 1
    """,
    "sub/__init__.py": "def start(v):\n    raise TypeError(v)\n",
    "sub/b.py": "def other(v):\n    return Rejection('x', v, 'y', 'z')\n",
}


@pytest.fixture
def tree(tmp_path: Path) -> Path:
    root = tmp_path / "toy"
    for rel, body in TREE.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(textwrap.dedent(body))
    return root


def test_discover_finds_every_function_that_builds_a_shown_text(tree):
    assert discover(tree, "toy") == {
        ("toy.a", "refuses"),
        ("toy.a", "finds"),
        ("toy.a", "C.method"),
        ("toy.a", "formats"),
        ("toy.a", "reasons"),
        ("toy.sub", "start"),
        ("toy.sub.b", "other"),
    }


def test_a_producer_nobody_registered_is_found_and_registering_it_clears_it(tree):
    r = Registry()
    found = discover(tree, "toy")
    r.register(p("refuses", module="toy.a"))
    assert ("toy.a", "refuses") not in r.unregistered(found)
    assert ("toy.a", "finds") in r.unregistered(found)
    assert len(r.unregistered(found)) == len(found) - 1
    for module, name in sorted(found):
        if r.lookup(module, name) is None:
            r.register(p(name, module=module))
    assert r.unregistered(found) == ()


def test_a_new_producer_added_to_a_file_is_found_again(tree):
    r = Registry()
    for module, name in discover(tree, "toy"):
        r.register(p(name, module=module))
    (tree / "a.py").write_text(
        (tree / "a.py").read_text() + "\ndef added(v):\n    raise ValueError(f'new {v}')\n"
    )
    assert r.unregistered(discover(tree, "toy")) == (("toy.a", "added"),)


def test_the_base_source_is_scanned_by_the_same_finder():
    import byoo

    root = Path(byoo.__file__).resolve().parent
    found = discover(root, "byoo")
    assert (
        "byoo.process.refusal",
        "Refusal.__post_init__",
    ) not in found  # it bounds, it builds nothing
    assert len(found) > 50


# ---- drivers ------------------------------------------------------------------------------------------------


def test_a_driver_is_registered_once_by_name():
    name = "test-only driver of the registry's tests"

    @driver(name, values="names")
    def run(value):
        return [value]

    try:
        assert DRIVERS[name].run is run and DRIVERS[name].values == "names"
        with pytest.raises(ValueError, match="already registered"):
            driver(name)(run)
        with pytest.raises(ValueError, match="values"):
            driver("another test-only driver", values="everything")
    finally:
        del DRIVERS[name]


def test_the_values_a_driver_is_given_follow_its_kind():
    def of(kind):
        return Driver("x", lambda v: [], kind).hostile()

    assert set(of("names")) < set(of("declaration")) < set(of("data"))


def test_the_profile_proves_which_producer_a_driver_reached():
    from byoo.shown import shown_name

    code = code_of("byoo.shown", "shown_name")
    other = code_of("byoo.shown", "bounded_text")
    assert code is not None and other is not None and code is not other
    result, seen = called_codes(lambda: shown_name("a"), {code, other})
    assert result == "a" and seen == {code}
    _, seen = called_codes(lambda: 1 + 1, {code})
    assert seen == set()


def test_the_code_of_a_method_and_of_a_missing_place():
    assert code_of("byoo.process.refusal", "Refusal.__post_init__") is not None
    assert code_of("byoo.process.refusal", "Refusal.nothing") is None
    assert code_of("byoo.no_such_module", "f") is None


# ---- the registry stands alone ----------------------------------------------------------------------------


def test_the_registry_is_readable_without_the_test_machinery_or_the_surface():
    code = (
        "import sys\n"
        "import byoo.shown_registry as r\n"
        "r.producers(); r.lookup('a', 'b')\n"
        "bad = [m for m in sys.modules if m.split('.')[0] in "
        "('pytest', '_pytest', 'shown_drivers', 'shown_hostile', 'shown_api', 'byoo_surface', 'scat_tools')]\n"
        "assert not bad, bad\n"
        "print('ok')\n"
    )
    done = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, timeout=10, check=False
    )
    assert done.returncode == 0 and done.stdout.strip() == "ok", done.stderr


PRIVATE = {
    "__init__.py": "",
    "m.py": """
        def builds(v):
            return Oops("fixed words")

        def stops():
            raise bail("fixed words")

        def plain(v):
            return v

        def raises(v):
            raise ValueError(f"bad {v}")

        def refuses(v):
            return Refusal("k", v, "w", "r")
    """,
}


@pytest.fixture
def private(tmp_path: Path) -> Path:
    root = tmp_path / "own"
    for rel, body in PRIVATE.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(textwrap.dedent(body))
    return root


def test_a_package_names_its_own_constructors_and_only_then_are_their_callers_found(private):
    default = {("own.m", "raises"), ("own.m", "refuses")}
    assert discover(private, "own") == default
    assert discover(private, "own", constructors={"Oops"}) == default | {("own.m", "builds")}
    both = discover(private, "own", constructors=frozenset({"Oops", "bail"}))
    assert both == default | {("own.m", "builds"), ("own.m", "stops")}


def test_the_rule_for_an_exception_with_a_message_that_is_not_a_literal_can_be_turned_off(private):
    assert discover(private, "own", raising=False) == {("own.m", "refuses")}
    assert discover(private, "own", constructors={"Oops"}, raising=False) == {
        ("own.m", "refuses"),
        ("own.m", "builds"),
    }
