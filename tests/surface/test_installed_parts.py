"""SN-18 and the form (design 2.3, 7.2; R-12, R-15): the installed pairing's `marks` and `form` parts.

`marks` says which records are flags, working material, the deliverable or interpretations with grounds;
they stay in X_D and the product leaves flags and working material out. The work on sets reads it from the
installed pairing itself, with no form extended beside the core's.

`form` is the X_D codec. The git store takes it from the installed pairing an instance runs under (the
surface hands the store its registry's forms), so SCAT's X_D is kept as its pages and ANT's as Turtle, and
the store's generic JSON codec is used only for a pairing that declares no form (the crates).
"""

from __future__ import annotations

import dataclasses
import json

import pytest
from byoo_surface.layer import flags, promote
from byoo_surface.layer import operations as ops
from byoo_surface.layer.refusals import Stop
from byoo_surface.layer.registry import Installed
from byoo_surface.stores.git import FORM, FORM_CLASH, GitStore, JsonForm
from forms_kit import ANT_FORM, SCAT_FORM
from sets_kit import SetMarks
from sets_kit import installed as sets_installed
from sets_kit import started as sets_started
from surface_kit import ANA, BOT, SEED, bindings_for, crate, kind_installed, surface


def codec(spec):
    """The surface's codec a form part names, resolved as the registry resolves it."""
    try:
        from byoo_surface import forms
    except ImportError as exc:  # pragma: no cover (before the surface has its named codecs)
        raise AssertionError(f"the surface has no named codecs: {exc}") from None
    return forms.resolve(spec)


def test_SN18_the_installed_pairing_form_carries_marks_and_form():
    names = {f.name: f.default for f in dataclasses.fields(Installed)}
    assert "marks" in names and names["marks"] is None
    assert "form" in names and names["form"] is None


def test_SN18_the_work_on_sets_reads_the_marks_from_the_installed_pairing_itself():
    got = sets_installed()
    assert type(got) is Installed and isinstance(got.marks, SetMarks)
    s, instance = sets_started()
    entry = s.session(BOT, instance).entry()
    assert flags.marks_of(entry) is entry.installed.marks
    listed = flags.listed(s.session(BOT, instance))
    assert [f.name for f in listed.flags] == ["q1", "q2"]
    shown = {p.name for p in promote.deliverable(s.session(BOT, instance)).records}
    assert not shown & {"q1", "q2", "s2"}  # flags and working material stay out of the product
    assert {"q1", "q2", "s2"} <= set(ops.state(s.session(BOT, instance)).records)  # kept in X_D


def test_SN18_a_pairing_with_no_marks_part_presents_its_whole_state():
    s, instance = sets_started(marks=False)
    assert s.session(BOT, instance).entry().installed.marks is None
    shown = {p.name for p in promote.deliverable(s.session(BOT, instance)).records}
    assert shown == set(ops.state(s.session(BOT, instance)).records)


# ---- the form ---------------------------------------------------------------------------------------

LANDINGS = {
    "scat": (ANA, "stub", {"name": "concerns/c9.md", "type": "concern"}),
    "ant": (
        BOT,
        "edit_record",
        {
            "name": "https://w3id.org/ant/cases/hotel-keys/actant/fob",
            "fields": {"label": ["A brass fob"]},
        },
    ),
    "crates": (ANA, "pack", {"name": "c3", "crate": crate()}),
}
FORMS = {"scat": SCAT_FORM, "ant": ANT_FORM, "crates": None}


def _git_started(kind, tmp_path, instance=None):
    instance = instance or f"{kind}-forms"
    installed = dataclasses.replace(kind_installed(kind), form=FORMS[kind])
    store = GitStore(tmp_path / "repos")
    s = surface(installed, bindings=bindings_for(kind, instance), store=store)
    got = ops.start(s.session(ANA, instance), kind, "the first state", SEED[kind])
    assert type(got).__name__ == "Admitted", got
    who, action, params = LANDINGS[kind]
    landed = ops.act(s.session(who, instance), action, "land", params=params)
    assert isinstance(landed, ops.Landed), landed
    return s, store, instance


def _form_files(store, instance):
    tree = store.tree(instance, store.head(instance))
    return {
        p[len(FORM) + 1 :]: b for p, b in tree.state_files().items() if p.startswith(FORM + "/")
    }


def test_form_scat_s_x_d_is_kept_as_its_pages_after_a_land(tmp_path):
    s, store, instance = _git_started("scat", tmp_path)
    files = _form_files(store, instance)
    records = ops.state(s.session(ANA, instance)).records
    assert set(files) == set(records)  # one page per record, at the record's own name
    assert "concerns/c9.md" in files
    assert files == codec(SCAT_FORM).write(records)
    assert files["concerns/c9.md"].startswith(b"---\n")
    assert not any(p.endswith(".json") for p in files)
    assert files != JsonForm().write(records)


def test_form_ant_s_x_d_is_kept_as_turtle_after_a_land(tmp_path):
    s, store, instance = _git_started("ant", tmp_path)
    files = _form_files(store, instance)
    records = ops.state(s.session(ANA, instance)).records
    assert files == codec(ANT_FORM).write(records)
    assert all(p.endswith(".ttl") for p in files)
    fob = records["https://w3id.org/ant/cases/hotel-keys/actant/fob"]
    assert fob["fields"]["label"] == ["A brass fob"]
    for blob in files.values():
        json_like = blob.lstrip().startswith(b"{")
        assert not json_like and b"@prefix" in blob


def test_form_a_pairing_with_no_form_falls_back_to_the_json_codec(tmp_path):
    s, store, instance = _git_started("crates", tmp_path)
    files = _form_files(store, instance)
    records = ops.state(s.session(ANA, instance)).records
    assert files == JsonForm().write(records)
    assert json.loads(next(iter(files.values())))["name"] in records


def test_form_one_store_keeps_each_instance_in_its_own_pairing_s_form(tmp_path):
    store = GitStore(tmp_path / "repos")
    scat = dataclasses.replace(kind_installed("scat"), form=SCAT_FORM)
    crates = kind_installed("crates")
    binds = bindings_for("scat", "s-1") + bindings_for("crates", "c-1")
    s = surface(scat, crates, bindings=binds, store=store)
    for kind, inst in (("scat", "s-1"), ("crates", "c-1")):
        got = ops.start(s.session(ANA, inst), kind, "the first state", SEED[kind])
        assert type(got).__name__ == "Admitted", got
    assert _form_files(store, "s-1") == codec(SCAT_FORM).write(
        ops.state(s.session(ANA, "s-1")).records
    )
    assert _form_files(store, "c-1") == JsonForm().write(ops.state(s.session(ANA, "c-1")).records)
    again = GitStore(tmp_path / "repos")  # a second store object over the same repositories
    t = surface(scat, crates, bindings=binds, store=again)
    assert ops.state(t.session(ANA, "s-1")).records == ops.state(s.session(ANA, "s-1")).records


def _two_surfaces_over_one_store(tmp_path, first_has_the_form: bool):
    store = GitStore(tmp_path / "repos")
    scat = dataclasses.replace(kind_installed("scat"), form=SCAT_FORM)
    crates = kind_installed("crates")
    binds = bindings_for("scat", "s-1")
    one = surface(scat, crates, bindings=binds, store=store) if first_has_the_form else None
    two = surface(crates, bindings=binds, store=store)
    if not first_has_the_form:
        one = surface(crates, bindings=binds, store=store)
        two = surface(scat, crates, bindings=binds, store=store)
    return store, one, two


def test_form_two_surfaces_over_one_store_never_drop_a_form(tmp_path):
    for first in (True, False):
        store, one, two = _two_surfaces_over_one_store(tmp_path / str(first), first)
        with_form = one if first else two
        got = ops.start(with_form.session(ANA, "s-1"), "scat", "the first state", SEED["scat"])
        assert type(got).__name__ == "Admitted", got
        records = ops.state(with_form.session(ANA, "s-1")).records
        assert _form_files(store, "s-1") == codec(SCAT_FORM).write(records), first


def test_form_two_surfaces_naming_different_forms_for_one_pairing_are_refused(tmp_path):
    store = GitStore(tmp_path / "repos")
    binds = bindings_for("scat", "s-1")
    one = surface(
        dataclasses.replace(kind_installed("scat"), form=SCAT_FORM), bindings=binds, store=store
    )
    got = ops.start(one.session(ANA, "s-1"), "scat", "the first state", SEED["scat"])
    assert type(got).__name__ == "Admitted", got
    turtle = dataclasses.replace(kind_installed("scat"), form=ANT_FORM)
    with pytest.raises(Stop) as refused:
        surface(turtle, bindings=binds, store=store)
    error = refused.value.error
    assert error.kind == FORM_CLASH
    assert (
        "`scat`" in error.found
        and "`markdown-front-matter`" in error.found
        and "`rdf-turtle`" in error.found
    )
    # the first surface still reads its pages as pages, the second's form never attached
    assert store.form_for({"entry": "scat"}).key == "markdown-front-matter"
    records = ops.state(one.session(ANA, "s-1")).records
    assert _form_files(store, "s-1") == codec(SCAT_FORM).write(records)


def test_form_two_surfaces_naming_the_same_form_share_it_and_add_nothing(tmp_path):
    store = GitStore(tmp_path / "repos")
    binds = bindings_for("scat", "s-1")
    one = surface(
        dataclasses.replace(kind_installed("scat"), form=SCAT_FORM), bindings=binds, store=store
    )
    held = dict(store.forms)
    two = surface(
        dataclasses.replace(kind_installed("scat"), form=SCAT_FORM), bindings=binds, store=store
    )
    assert dict(store.forms) == held  # the same forms again add nothing
    got = ops.start(two.session(ANA, "s-1"), "scat", "the first state", SEED["scat"])
    assert type(got).__name__ == "Admitted", got
    records = ops.state(one.session(ANA, "s-1")).records
    assert _form_files(store, "s-1") == codec(SCAT_FORM).write(records)
