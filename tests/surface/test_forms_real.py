"""The form (decision of 01:14; design 7.2; R-19): SCAT's and ANT's X_D kept in the repository in their own
forms, as their own tools read them.

After a landing through the surface on the git store, the files of a SCAT instance are SCAT pages, read by
SCAT's own vault reader (front matter, type, page links), and the files of an ANT instance are Turtle, parsed
by rdflib into the graph ANT's entry makes of the records and read back by ANT's own case reader, with each
file's place giving its scope as in ANT's worked cases. Neither is ever silently the JSON fallback, which is
kept for a pairing that declares no form (the synthetic third pairing). Two pairings over one store are each
kept in their own form, and two surfaces naming different forms for one pairing are refused (`FORM_CLASH`).
"""

from __future__ import annotations

import dataclasses
import json

import pytest
import synthetic_kit as sk
from byoo_surface.layer import operations as ops
from byoo_surface.layer.bundle import installed_of
from byoo_surface.layer.identity import LOCAL, Binding, Claim
from byoo_surface.layer.refusals import Stop
from byoo_surface.stores.git import FORM, FORM_CLASH, GitStore, JsonForm
from forms_kit import ANT_BUNDLE, ANT_FORM, SCAT_BUNDLE, SCAT_FORM
from surface_kit import ANA, BOT, SEED, bindings_for, surface


def codec(spec):
    """The surface's codec a form part names, resolved as the registry resolves it."""
    try:
        from byoo_surface import forms
    except ImportError as exc:  # pragma: no cover (before the surface has its named codecs)
        raise AssertionError(f"the surface has no named codecs: {exc}") from None
    return forms.resolve(spec)


FOB = "https://w3id.org/ant/cases/hotel-keys/actant/fob"
DESK = "https://w3id.org/ant/cases/hotel-keys/actant/desk"

LANDINGS = {
    "scat": [
        (ANA, "stub", {"name": "concerns/c9.md", "type": "concern"}),
        (ANA, "record_edge", {"record": "narratives/n1.md", "node": "c9"}),
    ],
    "ant": [
        (BOT, "edit_record", {"name": FOB, "fields": {"label": ["A brass fob"]}}),
        (
            BOT,
            "create_record",
            {
                "name": DESK,
                "record": {
                    "type": "Actant",
                    "fields": {
                        "label": ["Front desk"],
                        "description": ["Where a guest leaves the key."],
                    },
                    "scope": {"case": "hotel-keys"},
                },
            },
        ),
    ],
}
BUNDLES = {"scat": SCAT_BUNDLE, "ant": ANT_BUNDLE}


def installed(bundle):
    got = installed_of(bundle)
    assert not hasattr(got, "kind"), got
    return got


def landed(kind: str, store: GitStore, instance: str | None = None):
    instance = instance or f"{kind}-real"
    s = surface(installed(BUNDLES[kind]), bindings=bindings_for(kind, instance), store=store)
    got = ops.start(s.session(ANA, instance), kind, "the first state", SEED[kind])
    assert type(got).__name__ == "Admitted", got
    for who, action, params in LANDINGS[kind]:
        done = ops.act(s.session(who, instance), action, "land", params=params)
        assert isinstance(done, ops.Landed), (action, done)
    return s, instance


def form_files(store: GitStore, instance: str) -> dict[str, bytes]:
    tree = store.tree(instance, store.head(instance))
    return {
        p[len(FORM) + 1 :]: b for p, b in tree.state_files().items() if p.startswith(FORM + "/")
    }


def not_json(blob: bytes) -> bool:
    try:
        json.loads(blob)
    except ValueError:
        return True
    return False


# ---- SCAT: pages -------------------------------------------------------------------------------------


def test_R19_scat_s_files_in_the_repository_are_pages_scat_s_own_reader_reads(tmp_path):
    from scat_tools.tbox import TBOX
    from scat_tools.vault import read_vault

    store = GitStore(tmp_path / "repos")
    s, instance = landed("scat", store)
    records = ops.state(s.session(ANA, instance)).records
    files = form_files(store, instance)
    assert set(files) == set(records) and "concerns/c9.md" in files
    vault_dir = tmp_path / "vault"
    for name, blob in files.items():
        assert not_json(blob) and blob.startswith(b"---\n"), name
        (vault_dir / name).parent.mkdir(parents=True, exist_ok=True)
        (vault_dir / name).write_bytes(blob)
    vault = read_vault(vault_dir)  # SCAT's own reader, on the files as the repository holds them
    assert not vault.non_pages
    pages = {p.path: p for p in vault.pages}
    assert set(pages) == set(records)
    for name, page in pages.items():
        assert page.frontmatter_error is None, name
        assert page.type_key in TBOX.page_types, name
        rec = records[name]
        assert page.fields == {k: v for k, v in rec.items() if k != "links"}, name
        assert [link.target for link in page.links] == rec["links"], name
    assert [link.target for link in pages["narratives/n1.md"].links] == ["c9"]


# ---- ANT: Turtle -------------------------------------------------------------------------------------


def test_R19_ant_s_files_in_the_repository_are_turtle_ant_s_entry_reads_as_its_own(tmp_path):
    from ant_entry import cases
    from rdflib import Graph
    from rdflib.compare import isomorphic

    store = GitStore(tmp_path / "repos")
    s, instance = landed("ant", store)
    records = ops.state(s.session(ANA, instance)).records
    assert records[FOB]["fields"]["label"] == ["A brass fob"] and DESK in records
    files = form_files(store, instance)
    union = Graph()
    scoped = []
    for path, blob in sorted(files.items()):
        assert path.endswith(".ttl") and not_json(blob), path
        assert path.split("/")[0] in ("cases", "shared"), path
        g = Graph().parse(data=blob.decode(), format="turtle")  # rdflib parses each file alone
        union += g
        at = cases.INSTANCES / path
        scoped.append(cases.Scoped(at, cases.scope_of(at), g))
    assert isomorphic(union, cases.graph_of(records))  # the graph the entry's own checks read
    assert cases.read(scoped) == records  # the entry's own case reader gives the state back
    assert any(p.startswith("cases/hotel-keys/perspectives/_default/") for p in files)
    assert any(p.startswith("shared/") for p in files)
    assert "cases/hotel-keys/actant.ttl" in files  # the desk, in the case and no perspective


def test_R19_ant_s_worked_case_round_trips_through_its_form_with_its_scopes():
    from ant_entry import cases

    case = cases.read_case("hotel-keys")
    files = codec(ANT_FORM).write(case)
    assert codec(ANT_FORM).read(files) == case
    assert files == codec(ANT_FORM).write(codec(ANT_FORM).read(files))  # deterministic
    scopes = {json.dumps(r["scope"], sort_keys=True) for r in case.values()}
    assert len(scopes) == 3  # in a perspective, in the case only, shared


def test_R19_scat_s_pages_round_trip_and_refuse_what_is_not_a_page(tmp_path):
    from entries_kit import scat_seed

    records = scat_seed().records
    assert codec(SCAT_FORM).read(codec(SCAT_FORM).write(records)) == records
    without = {
        "concerns/c1.md": {"type": "concern", "status": "stub"}
    }  # no links key: none written
    assert codec(SCAT_FORM).read(codec(SCAT_FORM).write(without)) == without
    for bad in (
        {"concerns/c1.txt": {"type": "concern"}},
        {"templates/c1.md": {"type": "concern"}},
        {"concerns/c1.md": {"status": "stub"}},
    ):
        with pytest.raises(ValueError):
            codec(SCAT_FORM).write(bad)
    # what a page or a Turtle file can hold, though not as a link line or a folder, is kept exactly
    odd = {"concerns/c1.md": {"type": "concern", "links": ["a|b"]}}
    files = codec(SCAT_FORM).write(odd)
    assert codec(SCAT_FORM).read(files) == odd
    assert codec(SCAT_FORM).write(codec(SCAT_FORM).read(files)) == files  # byte for byte
    from scat_tools.vault import read_vault

    for name, blob in files.items():  # SCAT's own vault reader reads the same value
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_bytes(blob)
    pages = read_vault(tmp_path).pages
    assert [(p.path, dict(p.fields)) for p in pages] == list(odd.items())
    # a scope ANT's reader does not read back from the file's place is refused, naming the file
    scoped = {FOB: {"type": "Actant", "scope": {"perspective": ["_default"]}}}
    with pytest.raises(ValueError) as refused:
        codec(ANT_FORM).write(scoped)
    assert "`shared/actant.ttl`" in str(refused.value)


# ---- the fallback, and two pairings over one store ---------------------------------------------------


def synthetic_started(store: GitStore, instance: str = "hives-real"):
    binds = [
        Binding(instance, LOCAL, s, actor=s.capitalize(), role=sk.ROLE_OF[s])
        for s in ("ana", "bo", "bot")
    ]
    s = surface(installed(sk.BUNDLE), bindings=binds, store=store)
    who = Claim(LOCAL, "ana")
    got = ops.start(s.session(who, instance), sk.KIND, "the first state", "two")
    assert type(got).__name__ == "Admitted", got
    params = {"name": "h3", "hive": sk.hive(sk.NAMES)}
    assert isinstance(
        ops.act(s.session(who, instance), "found_hive", "land", params=params), ops.Landed
    )
    return s, instance, who


def test_R19_a_pairing_with_no_form_gets_json_and_a_formed_one_never_does(tmp_path):
    store = GitStore(tmp_path / "repos")
    s, instance, who = synthetic_started(store)
    records = ops.state(s.session(who, instance)).records
    assert form_files(store, instance) == JsonForm().write(records)
    for kind in ("scat", "ant"):
        t, inst = landed(kind, store)
        files = form_files(store, inst)
        records = ops.state(t.session(ANA, inst)).records
        assert files != JsonForm().write(records)
        assert files == codec(BUNDLES[kind].form).write(records)
        assert not any(p.endswith(".json") for p in files) and all(map(not_json, files.values()))


def test_R19_three_pairings_over_one_git_store_are_each_kept_in_their_own_form(tmp_path):
    store = GitStore(tmp_path / "repos")
    binds = bindings_for("scat", "s-1") + bindings_for("ant", "a-1")
    s = surface(installed(SCAT_BUNDLE), installed(ANT_BUNDLE), bindings=binds, store=store)
    for kind, inst in (("scat", "s-1"), ("ant", "a-1")):
        got = ops.start(s.session(ANA, inst), kind, "the first state", SEED[kind])
        assert type(got).__name__ == "Admitted", got
    h, hinst, who = synthetic_started(store)
    assert form_files(store, "s-1") == codec(SCAT_FORM).write(
        ops.state(s.session(ANA, "s-1")).records
    )
    assert form_files(store, "a-1") == codec(ANT_FORM).write(
        ops.state(s.session(ANA, "a-1")).records
    )
    assert form_files(store, hinst) == JsonForm().write(ops.state(h.session(who, hinst)).records)
    again = GitStore(
        tmp_path / "repos"
    )  # a second store over the same repositories reads each back
    t = surface(installed(SCAT_BUNDLE), installed(ANT_BUNDLE), bindings=binds, store=again)
    for inst in ("s-1", "a-1"):
        assert ops.state(t.session(ANA, inst)).records == ops.state(s.session(ANA, inst)).records


def test_R19_two_surfaces_naming_different_real_forms_for_one_pairing_are_refused(tmp_path):
    store = GitStore(tmp_path / "repos")
    s, instance = landed("scat", store)
    wrong = dataclasses.replace(installed(SCAT_BUNDLE), form=ANT_FORM)
    with pytest.raises(Stop) as refused:
        surface(wrong, bindings=bindings_for("scat", instance), store=store)
    assert refused.value.error.kind == FORM_CLASH
    assert (
        "`markdown-front-matter`" in refused.value.error.found
        and "`rdf-turtle`" in refused.value.error.found
    )
    records = ops.state(s.session(ANA, instance)).records
    assert form_files(store, instance) == codec(SCAT_FORM).write(records)  # still pages


def test_R19_the_real_forms_are_the_bundles_form_parts():
    assert SCAT_BUNDLE.form is SCAT_FORM and ANT_BUNDLE.form is ANT_FORM
    assert codec(SCAT_FORM).key == "markdown-front-matter" and codec(ANT_FORM).key == "rdf-turtle"
