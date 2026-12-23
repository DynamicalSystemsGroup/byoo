"""The bundle-to-installed adapter (the registry's code reference; design 2.3): an entry exports a bundle of
the base's own types, and one generic adapter on the surface's side turns it into the installed pairing.

The adapter reads the bundle by its parts (`bundle.Bundle`, a structural form: the entry imports nothing from
the surface), checks each, and builds `Installed` (or the revision form, `Revised`, when the bundle carries a
migration part). A part missing or of the wrong type is the surface's error `surface:not-installed`, naming
the part; never a bare exception. The tests' own entries are bundles passed through it, and give the same
installed pairing as one built by hand from the same parts. The registry takes a bundle wherever it takes an
installed pairing.
"""

from __future__ import annotations

import ast
import dataclasses
import types
from pathlib import Path

import pytest
from byoo_surface.layer import bundle
from byoo_surface.layer.migrate import Revised
from byoo_surface.layer.refusals import NOT_INSTALLED, SurfaceError
from byoo_surface.layer.registry import Installed, Registry
from entries_kit import ant_bundle, crates_bundle, scat_bundle
from forms_kit import SCAT_FORM
from sets_kit import SetMarks


def codec(spec):
    """The surface's codec a form part names, resolved as the registry resolves it."""
    try:
        from byoo_surface import forms
    except ImportError as exc:  # pragma: no cover (before the surface has its named codecs)
        raise AssertionError(f"the surface has no named codecs: {exc}") from None
    return forms.resolve(spec)


HERE = Path(__file__).resolve().parent
BUNDLES = {"crates": crates_bundle, "scat": scat_bundle, "ant": ant_bundle}
PARTS = [f.name for f in dataclasses.fields(Installed)]


@pytest.mark.parametrize("kind", BUNDLES)
def test_a_bundle_gives_the_installed_pairing_built_by_hand_from_its_parts(kind):
    given = BUNDLES[kind]()
    by_hand = Installed(**{p: getattr(given, p) for p in PARTS})
    got = bundle.installed_of(given)
    assert type(got) is Installed and got == by_hand


def test_the_bundle_s_parts_are_the_installed_pairing_s_and_a_migration_part():
    assert bundle.PARTS == (*PARTS, "migrations")
    assert set(bundle.REQUIRED) == {"name", "pairing", "operations", "judge", "versions"}


def test_marks_form_and_a_migration_part_pass_through():
    def carried(copy):
        return copy

    given = dataclasses.replace(
        crates_bundle(), marks=SetMarks(), form=SCAT_FORM, migrations=carried
    )
    got = bundle.installed_of(given)
    assert isinstance(got, Revised) and got.migrations is carried
    assert isinstance(got.marks, SetMarks) and got.form is SCAT_FORM


def _without(part):
    given = crates_bundle()
    fields = {f.name: getattr(given, f.name) for f in dataclasses.fields(given) if f.name != part}
    return types.SimpleNamespace(**fields)


@pytest.mark.parametrize("part", ["name", "pairing", "operations", "judge", "versions"])
def test_a_bundle_missing_a_required_part_is_the_surface_s_error_naming_it(part):
    got = bundle.installed_of(_without(part))
    assert isinstance(got, SurfaceError) and got.kind == NOT_INSTALLED
    assert f"`{part}`" in got.found and "bundle" in got.where


def test_a_bundle_missing_an_optional_part_takes_its_default():
    got = bundle.installed_of(_without("marks"))
    assert isinstance(got, Installed) and got.marks is None


@pytest.mark.parametrize(
    "part, value",
    [
        ("name", 3),
        ("name", ""),
        ("pairing", "a pairing"),
        ("operations", {"pack": 3}),
        ("operations", ["pack"]),
        ("judge", "a judge"),
        ("versions", {"process": 1}),
        ("guards", {"weighed": None}),
        ("enforce_deciders", "yes"),
        ("readers", {"tally": "count"}),
        ("seeds", {"two": 2}),
        ("waivers", object()),
        ("marks", object()),
        ("form", object()),
        ("migrations", "a function"),
    ],
)
def test_a_bundle_with_a_part_of_the_wrong_type_is_the_surface_s_error_naming_it(part, value):
    given = dataclasses.replace(crates_bundle(), **{part: value})
    got = bundle.installed_of(given)
    assert isinstance(got, SurfaceError) and got.kind == NOT_INSTALLED, got
    assert f"`{part}`" in got.found and got.required


@pytest.mark.parametrize("value", [None, 3, "crates"])
def test_something_that_is_no_bundle_is_the_surface_s_error(value):
    got = bundle.installed_of(value)
    assert isinstance(got, SurfaceError) and got.kind == NOT_INSTALLED


def _imports(path: Path) -> set[str]:
    out = set()
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.ImportFrom):
            out.add(node.module or "")
        elif isinstance(node, ast.Import):
            out.update(a.name for a in node.names)
    return out


@pytest.mark.parametrize("module", ["entries_kit.py", "forms_kit.py"])
def test_the_entries_import_nothing_from_the_surface(module):
    assert not any(m.startswith("byoo_surface") for m in _imports(HERE / module))


def test_the_adapter_imports_no_registry_package():
    found = _imports(Path(bundle.__file__))
    assert not any(m.startswith("byoo_registry") for m in found), found


def test_the_registry_takes_a_bundle_where_it_takes_an_installed_pairing():
    assert Registry([crates_bundle()]).lookup("crates").accepted
    loaded = Registry.load(["entries_kit:CRATES_BUNDLE"])
    assert loaded.lookup("crates").installed == bundle.installed_of(loaded_bundle())


def loaded_bundle():
    from entries_kit import CRATES_BUNDLE

    return CRATES_BUNDLE


def test_the_registry_lists_a_bad_bundle_as_refused_and_serves_the_others():
    registry = Registry([_without("judge"), scat_bundle()])
    assert registry.lookup("scat").accepted
    (bad,) = [e for e in registry.entries() if e.name != "scat"]
    assert not bad.accepted and bad.installed is None and bad.name == "crates"
    (error,) = bad.problems
    assert error.kind == NOT_INSTALLED and "`judge`" in error.found
    from byoo_surface.layer import operations as ops
    from surface_kit import surface

    listed = {x.name: x for x in ops.entries(surface(_without("judge"), scat_bundle()))}
    assert not listed["crates"].accepted and listed["crates"].problems == (error,)
    assert listed["scat"].accepted


def test_a_bad_bundle_with_no_name_is_listed_under_a_name_of_its_own():
    registry = Registry([types.SimpleNamespace(), crates_bundle()])
    names = [e.name for e in registry.entries()]
    assert "crates" in names and len(names) == 2
    (bad,) = [e for e in registry.entries() if e.name != "crates"]
    assert not bad.accepted and bad.problems[0].kind == NOT_INSTALLED


def test_a_bad_bundle_has_no_form_and_its_attributes_are_refused_with_every_reason():
    from byoo_surface.layer import operations as ops
    from surface_kit import surface

    s = surface(_without("judge"), scat_bundle())
    assert s.registry.form_of("crates") is None
    got = ops.attributes(s, "crates")
    assert isinstance(got, SurfaceError) and got.kind == NOT_INSTALLED
    (error,) = got.detail["surface"]
    assert "`judge`" in error.found
