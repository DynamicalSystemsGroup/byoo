"""R-19 and R-4 for the surface's named codecs (`byoo_surface.forms`): an entry names its form by key in its
bundle's form part, with the settings and functions of its own that the codec takes; the surface resolves
the key to its generic codec when the registry installs the pairing.

- each key resolves to its own codec (its key and media type), with the entry's functions as its settings;
- a key no codec has, a missing setting or a setting of the wrong kind refuses that installed pairing with
  one line naming it, the other pairings still served;
- the codecs are generic: the module imports no pairing or entry, and names no SCAT, ANT or agentic word;
- the test kit holds no codec of its own: the worked entries' bundles carry the entries' own form parts.
"""

from __future__ import annotations

import ast
import dataclasses
from pathlib import Path

import pytest
from byoo_surface.layer import operations as ops
from byoo_surface.layer.bundle import installed_of
from byoo_surface.layer.refusals import NOT_INSTALLED, Stop
from byoo_surface.layer.registry import Registry
from byoo_surface.stores.git import FORM_CLASH, GitStore
from entries_kit import CRATES_BUNDLE
from forms_kit import ANT_BUNDLE, ANT_FORM, SCAT_BUNDLE, SCAT_FORM
from surface_kit import ANA, PACKAGE, ROOT, SEED, bindings_for, surface

SOURCE = PACKAGE / "src" / "byoo_surface"
KIT = ROOT / "tests" / "surface" / "forms_kit.py"


def forms():
    try:
        from byoo_surface import forms as module
    except ImportError as exc:  # pragma: no cover (before the surface has its named codecs)
        raise AssertionError(f"the surface has no named codecs: {exc}") from None
    return module


def entry_of(bundle):
    (entry,) = Registry([bundle]).entries()
    return entry


# ---- each key resolves to its own codec -----------------------------------------------------------


@pytest.mark.parametrize(
    "bundle, key, media",
    [
        (SCAT_BUNDLE, "markdown-front-matter", "text/markdown"),
        (ANT_BUNDLE, "rdf-turtle", "text/turtle"),
    ],
    ids=["markdown", "turtle"],
)
def test_R19_an_entry_s_form_key_resolves_to_the_surface_s_codec_of_that_key(bundle, key, media):
    module = forms()
    entry = entry_of(bundle)
    assert entry.accepted, entry.problems
    form = Registry([bundle]).form_of(bundle.name)
    assert form.key == key and form.media_type == media
    assert type(form) is module.CODECS[key].make
    assert module.CODECS[key].media_type == media


def test_R19_the_resolved_codec_carries_the_entry_s_own_functions():
    form = Registry([ANT_BUNDLE]).form_of("ant")
    assert form.graph is ANT_FORM["graph"]
    assert form.places is ANT_FORM["places"]
    assert form.reader is ANT_FORM["read"]
    pages = Registry([SCAT_BUNDLE]).form_of("scat")
    assert pages.reader is SCAT_FORM["read"]
    assert (pages.listed, pages.heading) == (SCAT_FORM["listed"], SCAT_FORM["heading"])


def test_R19_the_registry_keeps_each_entry_s_form_apart():
    registry = Registry([SCAT_BUNDLE, ANT_BUNDLE, CRATES_BUNDLE])
    assert registry.form_of("scat").key == "markdown-front-matter"
    assert registry.form_of("ant").key == "rdf-turtle"
    assert registry.form_of("crates") is None


# ---- what cannot be resolved is refused, in one line naming it -------------------------------------


@pytest.mark.parametrize(
    "form, named",
    [
        ({"key": "no-such-form"}, "`no-such-form`"),
        (
            {"key": "rdf-turtle", "graph": ANT_FORM.get("graph"), "read": ANT_FORM.get("read")},
            "`places`",
        ),
        ({**ANT_FORM, "places": "cases"}, "`places`"),
        ({**SCAT_FORM, "colour": "blue"}, "`colour`"),
        (
            {"key": "markdown-front-matter", "read": SCAT_FORM.get("read"), "listed": "x"},
            "`heading`",
        ),
        ({"key": "markdown-front-matter"}, "`read`"),
        ({"key": 7}, "`7`"),
    ],
    ids=[
        "unknown-key",
        "missing-setting",
        "wrong-kind",
        "unknown-setting",
        "half-pair",
        "no-reader",
        "not-text",
    ],
)
def test_R19_a_form_part_the_surface_cannot_resolve_refuses_that_pairing_in_one_line(form, named):
    bundle = dataclasses.replace(SCAT_BUNDLE, form=form)
    registry = Registry([bundle, CRATES_BUNDLE])
    entry = registry.lookup("scat")
    assert not entry.accepted
    (problem,) = [p for p in entry.problems if "form" in p.where]
    assert problem.kind == NOT_INSTALLED
    assert named in problem.found and "\n" not in problem.found
    assert "scat" in problem.where
    with pytest.raises(Stop) as refused:
        registry.accepted("scat")
    assert refused.value.error.kind == NOT_INSTALLED
    assert registry.accepted("crates").accepted  # the other pairing is still served


def test_R19_a_form_part_that_is_neither_named_nor_none_is_refused_by_the_adapter():
    got = installed_of(dataclasses.replace(SCAT_BUNDLE, form=object()))
    assert getattr(got, "kind", None) is not None
    assert "form" in got.found + got.where


def test_R19_resolve_names_every_key_it_offers_when_refusing_one():
    module = forms()
    with pytest.raises(ValueError, match="no-such-form") as refused:
        module.resolve({"key": "no-such-form"})
    for key in module.CODECS:
        assert key in str(refused.value)


def test_R19_two_surfaces_naming_different_keys_for_one_pairing_are_refused_by_key(tmp_path):
    store = GitStore(tmp_path / "repos")
    s = surface(installed_of(SCAT_BUNDLE), bindings=bindings_for("scat", "s-1"), store=store)
    assert (
        type(ops.start(s.session(ANA, "s-1"), "scat", "the first state", SEED["scat"])).__name__
        == "Admitted"
    )
    other = dataclasses.replace(SCAT_BUNDLE, form=ANT_FORM)
    with pytest.raises(Stop) as refused:
        surface(installed_of(other), bindings=bindings_for("scat", "s-1"), store=store)
    assert refused.value.error.kind == FORM_CLASH
    assert "`markdown-front-matter`" in refused.value.error.found
    assert "`rdf-turtle`" in refused.value.error.found


# ---- the codecs are generic --------------------------------------------------------------------------


def _imports(path: Path) -> set[str]:
    out = set()
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.Import):
            out |= {a.name.split(".")[0] for a in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
            out.add(node.module.split(".")[0])
    return out


def test_R4_the_named_codecs_import_no_pairing_and_no_entry():
    forms()
    path = SOURCE / "forms.py"
    assert _imports(path) <= {
        "__future__",
        "base64",
        "contextvars",
        "functools",
        "hashlib",
        "json",
        "math",
        "re",
        "collections",
        "dataclasses",
        "typing",
        "unicodedata",
        "rdflib",
    }
    for source in SOURCE.rglob("*.py"):
        assert not _imports(source) & {"scat_tools", "ant_entry"}, source


def _yaml_pages(files):
    """A reader of pages any entry could supply: YAML front matter by PyYAML, links from the body's lines."""
    import yaml

    out = {}
    for name, blob in files.items():
        _, front, body = blob.decode().split("---\n", 2)
        rec = yaml.safe_load(front)
        if "## To" in body.split("\n"):
            rec["to"] = [line[4:-2] for line in body.split("\n") if line.startswith("- [[")]
        out[name] = rec
    return out


def test_R19_the_markdown_codec_is_generic_over_the_entry_s_reader():
    module = forms()
    form = module.resolve(
        {"key": "markdown-front-matter", "read": _yaml_pages, "listed": "to", "heading": "## To"}
    )
    records = {
        "a/one.md": {"kind": "note", "n": 3, "weird key": [1, {"x": None}], "to": ["two", "three"]},
        "b.md": {"kind": "note", "to": []},
        "c.md": {"kind": "note", "to": ["a]]b"]},  # not a link line: kept in the front matter
    }
    assert form.read(form.write(records)) == records
    for bad in ({"../up.md": {}}, {"x.txt": {}}, {".h/x.md": {}}):
        with pytest.raises(ValueError):
            form.write(bad)


# ---- the test kit holds no codec -----------------------------------------------------------------------


def test_R19_the_test_kit_holds_no_codec_and_takes_its_forms_from_the_entries():
    tree = ast.parse(KIT.read_text())
    assert not [n.name for n in ast.walk(tree) if isinstance(n, ast.ClassDef | ast.FunctionDef)]
    froms = {n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
    assert {"scat_tools.pairing", "ant_entry.cases"} <= froms
    import scat_tools.pairing
    from ant_entry import cases

    assert SCAT_FORM is getattr(scat_tools.pairing, "FORM", None)
    assert ANT_FORM is getattr(cases, "FORM", None)
