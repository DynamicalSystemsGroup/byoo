"""A codec owns only what it writes (R-17, R-19; the ACE's ruling on hand-added prose and triples).

Everything else in a state file is kept as found and written back unchanged at every landing: a page's prose
outside the links the codec lists, a front-matter line whose value did not change (its spelling and quoting as
written), a file that is no record, and a Turtle statement the entry's reading does not take in (its text as
written). A landing that would change a value the kept text also states is refused, naming the file; a kept
part that cannot be kept (a file a file system would take for a record's) is refused at admission, naming the
file, with the state as it was. The real SCAT vaults' pages read and written back are byte for byte the files
they were read from.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from byoo_surface import forms
from byoo_surface.layer import operations as ops
from byoo_surface.layer.refusals import NOT_IN_STATE_SPACE, SurfaceError
from byoo_surface.stores import outside
from forms_kit import ANT_FORM, SCAT_FORM
from probes_kit import (
    CASE,
    change_first,
    form_files,
    found_of,
    index_file,
    one_line,
    outsider,
    started,
)
from rdflib import Graph, Literal, URIRef
from surface_kit import ANA, BOT, ROOT

PAGES = forms.resolve(SCAT_FORM)
TURTLE = forms.resolve(ANT_FORM)
PROSE = b"\nSome prose I added by hand, with *emphasis* and a list:\n\n- one\n- two\n"
C1 = "concerns/c1.md"
ACTANTS = "cases/hotel-keys/perspectives/_default/actant.ttl"
FOB = CASE + "actant/fob"
SIGNED = {"signature": "Ana signs"}


def _body(blob: bytes) -> bytes:
    """What follows a page's front matter."""
    lines = blob.split(b"\n")
    close = next(i for i in range(1, len(lines)) if lines[i].rstrip(b"\r") == b"---")
    return b"\n".join(lines[close + 1 :])


def _front(blob: bytes) -> list[bytes]:
    lines = blob.split(b"\n")
    close = next(i for i in range(1, len(lines)) if lines[i].rstrip(b"\r") == b"---")
    return lines[1:close]


def _admitted(tmp_path, kind, edit):
    s = started(tmp_path / "store", kind=kind, instance="kp")
    outsider(s, "kp", tmp_path / "out", edit)
    got = outside.admit_outside(s.session(ANA, "kp"), "take it")
    return s, got


def test_R19_prose_and_an_unknown_key_added_by_hand_survive_admission_and_two_landings_byte_for_byte(
    tmp_path,
):
    hand = b"colour: 'blue'   # chosen by hand\n"
    s, got = _admitted(
        tmp_path,
        "scat",
        change_first("c1.md", lambda b: b.replace(b"---\n", b"---\n" + hand, 1) + PROSE),
    )
    assert type(got).__name__ == "Admitted", found_of(got)
    found = form_files(s, "kp")[C1]
    assert PROSE in found and hand in found
    ana = s.session(ANA, "kp")
    assert isinstance(
        ops.act(
            ana, "set_status", "land", attachments=SIGNED, params={"record": C1, "to": "draft"}
        ),
        ops.Landed,
    )
    first = form_files(s, "kp")[C1]
    assert _body(first) == _body(found)
    assert hand.rstrip(b"\n") in _front(first)
    assert b'"draft"' in first or b"draft" in first
    landed = ops.act(ana, "record_edge", "land", params={"record": C1, "node": "n1"})
    assert isinstance(landed, ops.Landed), found_of(landed)
    second = form_files(s, "kp")[C1]
    assert _body(second).endswith(PROSE) and b"[[n1]]" in second
    assert hand.rstrip(b"\n") in _front(second)
    assert ops.state(ana).records[C1]["links"] == ["n1"]
    assert isinstance(
        ops.act(ana, "stub", "land", params={"name": "concerns/z.md", "type": "concern"}),
        ops.Landed,
    )
    assert form_files(s, "kp")[C1] == second


def test_R19_a_landing_that_changes_links_the_kept_prose_also_states_is_refused_naming_the_file(
    tmp_path,
):
    s, got = _admitted(
        tmp_path, "scat", change_first("c1.md", lambda b: b + b"\nSee [[other]] by hand.\n")
    )
    assert type(got).__name__ == "Admitted", found_of(got)
    ana = s.session(ANA, "kp")
    assert ops.state(ana).records[C1]["links"] == ["other"]
    head = s.store.head("kp")
    refused = ops.act(ana, "record_edge", "land", params={"record": C1, "node": "n1"})
    assert isinstance(refused, SurfaceError) and refused.kind == NOT_IN_STATE_SPACE, refused
    one_line(refused.found)
    assert C1 in refused.found
    assert s.store.head("kp") == head


def test_R19_a_page_s_kept_prose_conflict_is_refused_by_the_codec_naming_the_file():
    assert getattr(PAGES, "keeps", False) and getattr(TURTLE, "keeps", False)
    before = {C1: b'---\ntype: "concern"\n---\n\n## Links\n\n- [[a]]\n\nSee [[b]] by hand.\n'}
    rec = PAGES.read(before)
    assert rec[C1]["links"] == ["a", "b"]
    assert PAGES.write(rec, before) == before
    rec[C1]["links"] = ["a", "c", "b"]
    out = PAGES.write(rec, before)[C1]
    assert out.endswith(b"\nSee [[b]] by hand.\n") and b"- [[c]]" in out
    rec[C1]["links"] = ["a"]
    with pytest.raises(ValueError) as refused:
        PAGES.write(rec, before)
    one_line(str(refused.value))
    assert C1 in str(refused.value)


def _triples(blob: bytes):
    return set(Graph().parse(data=blob.decode(), format="turtle"))


HAND_TTL = (
    "\n# added by hand\n"
    '<https://example.org/note> <https://example.org/says> "kept as written" .\n'
    f'<{FOB}> <https://example.org/colour> "brass"@en .\n'
)


def test_R19_triples_added_by_hand_survive_admission_and_two_landings_as_written(tmp_path):
    s, got = _admitted(tmp_path, "ant", change_first("actant.ttl", lambda b: b + HAND_TTL.encode()))
    assert type(got).__name__ == "Admitted", found_of(got)
    found = form_files(s, "kp")[ACTANTS]
    assert HAND_TTL.encode() in found
    bot = s.session(BOT, "kp")
    for i, words in enumerate(("first words", "second words")):
        landed = ops.act(
            bot, "edit_record", "land", params={"name": FOB, "fields": {"description": [words]}}
        )
        assert isinstance(landed, ops.Landed), found_of(landed)
        now = form_files(s, "kp")[ACTANTS]
        for line in HAND_TTL.strip("\n").split("\n")[1:]:
            assert line.encode() in now, (i, line)
        held = _triples(now)
        assert (
            URIRef(FOB),
            URIRef("https://example.org/colour"),
            Literal("brass", lang="en"),
        ) in held
        assert ops.state(s.session(ANA, "kp")).records[FOB]["fields"]["description"] == [words]
        if i == 0:
            after_first = now
    assert after_first.split(b"# kept as found", 1)[-1] == now.split(b"# kept as found", 1)[-1]


def test_R19_a_landing_that_states_what_a_kept_triple_states_is_refused_naming_the_file(tmp_path):
    hand = f'\n<{CASE}actant/zz> <http://www.w3.org/2000/01/rdf-schema#label> "hand" .\n'
    s, got = _admitted(tmp_path, "ant", change_first("actant.ttl", lambda b: b + hand.encode()))
    assert type(got).__name__ == "Admitted", found_of(got)
    head = s.store.head("kp")
    rec = {"type": "Actant", "fields": {"label": ["P"], "description": ["d"]},
           "scope": {"case": "hotel-keys", "perspective": ["_default"]}}  # fmt: skip
    refused = ops.act(
        s.session(BOT, "kp"),
        "create_record",
        "land",
        params={"name": CASE + "actant/zz", "record": rec},
    )
    assert isinstance(refused, SurfaceError) and refused.kind == NOT_IN_STATE_SPACE, refused
    one_line(refused.found)
    assert ACTANTS in refused.found
    assert s.store.head("kp") == head


@pytest.mark.parametrize(
    "kind,path",
    [("scat", "form/Concerns/notes.txt"), ("ant", "form/cases/Hotel-Keys/notes.txt")],
)
def test_R19_a_kept_file_a_file_system_would_take_for_a_record_s_folder_is_refused_at_admission(
    tmp_path, kind, path
):
    s = started(tmp_path / "store", kind=kind, instance="kp")
    outsider(s, "kp", tmp_path / "out", index_file(path, "kept"))
    head = s.store.head("kp")
    got = outside.admit_outside(s.session(ANA, "kp"), "take it")
    assert isinstance(got, SurfaceError), got
    one_line(got.found)
    assert path[5:] in got.found, got.found
    assert s.store.head("kp") == head


def _vaults() -> list[Path]:
    return sorted({p.parent for p in (ROOT / "packages" / "scat-tools").rglob("scat.toml")})


def test_R19_every_real_scat_page_read_and_written_back_is_the_file_it_was_read_from():
    assert getattr(PAGES, "keeps", False) and getattr(TURTLE, "keeps", False)
    total = 0
    for root in _vaults():
        files = {p.relative_to(root).as_posix(): p.read_bytes() for p in sorted(root.rglob("*.md"))}
        recs = PAGES.read(files)
        if not recs:
            continue
        written = PAGES.write(recs, files)
        for name in recs:
            assert written[name] == files[name], "a page of a real vault"
        changed = {n: {**r, "probe-added": 1} for n, r in recs.items()}
        rewritten = PAGES.write(changed, files)
        for name in recs:
            assert _body(rewritten[name]) == _body(files[name]), "a page body of a real vault"
        total += len(recs)
    assert total > 250, total


def test_R19_a_landing_elsewhere_leaves_a_hand_written_page_and_turtle_file_byte_for_byte():
    assert getattr(PAGES, "keeps", False) and getattr(TURTLE, "keeps", False)
    page = {"p.md": b"---\ntype:   concern   # odd spacing\nstatus: 'stub'\n---\nprose\n"}
    recs = PAGES.read(page)
    out = PAGES.write({**recs, "q.md": {"type": "concern"}}, page)
    assert out["p.md"] == page["p.md"]
    rec = {FOB: {"type": "Actant", "fields": {"label": ["x"], "description": ["d"]},
                 "scope": {"case": "hotel-keys", "perspective": ["_default"]}}}  # fmt: skip
    files = TURTLE.write(rec)
    hand = {p: b + HAND_TTL.encode() for p, b in files.items()}
    got = TURTLE.read(hand)
    assert TURTLE.write(got, hand) == hand
