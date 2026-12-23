"""An installed entry is found by its bare name through the entry-point group `byoo_surface.entries`; the
`module:attribute` form is unchanged; a name not found is refused by name, listing the names found."""

from __future__ import annotations

from importlib.metadata import EntryPoint

import pytest
from byoo_surface.layer import discover
from byoo_surface.layer.registry import Registry


def _points(monkeypatch, *points: tuple[str, str]):
    found = [EntryPoint(n, v, discover.GROUP) for n, v in points]
    monkeypatch.setattr(
        discover, "entry_points", lambda group: found if group == discover.GROUP else []
    )


def test_a_bare_name_resolves_through_the_entry_point_group(monkeypatch):
    _points(monkeypatch, ("crates", "entries_kit:CRATES_BUNDLE"))
    (entry,) = Registry.load(["crates"]).entries()
    assert entry.name == "crates" and entry.accepted


def test_the_module_attribute_form_is_unchanged(monkeypatch):
    _points(monkeypatch)
    (entry,) = Registry.load(["entries_kit:CRATES_BUNDLE"]).entries()
    assert entry.name == "crates" and entry.accepted


def test_a_name_not_found_is_refused_listing_the_names_found(monkeypatch):
    _points(
        monkeypatch, ("beta", "entries_kit:CRATES_BUNDLE"), ("alpha", "entries_kit:CRATES_BUNDLE")
    )
    with pytest.raises(discover.EntryNotFound) as raised:
        Registry.load(["nothing"])
    text = str(raised.value)
    assert "\n" not in text and "`nothing`" in text and "alpha, beta" in text, text


def test_no_entry_installed_is_said(monkeypatch):
    _points(monkeypatch)
    with pytest.raises(discover.EntryNotFound, match="none installed"):
        Registry.load(["ant"])


def test_two_distributions_claiming_one_name_with_different_values_is_refused(monkeypatch):
    _points(monkeypatch, ("crates", "entries_kit:CRATES_BUNDLE"), ("crates", "other:BUNDLE"))
    with pytest.raises(ValueError, match="more than one"):
        Registry.load(["crates"])
