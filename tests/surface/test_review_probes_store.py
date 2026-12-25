"""A review's reproducing probes of the git store's names and writes, as tests (R-10, R-19).

Every record's file must be one a file system holds as itself, beside every other file of the state: a write
is refused, naming both records, when one record's file would be a folder of another's ("a.md" and
"a.md/b.md"), or when two files or folders would be one on a file system that ignores case or Unicode
normalisation ("CaSe.md" and "case.md", "é" written whole or as "e" and an accent, the Kelvin sign and "K");
and naming the record, when a part of its path is longer than 255 bytes or the whole path longer than a file
system safely holds. The refusal is one line, nothing is written, and every read after it, with or without
the local copy, reads the state as it was. Names a file system holds as distinct ("i" and the dotless "ı")
are both written.
"""

from __future__ import annotations

import math
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
from byoo_surface import forms
from byoo_surface.layer import operations as ops
from byoo_surface.layer.bundle import installed_of
from byoo_surface.layer.refusals import NOT_IN_STATE_SPACE, SurfaceError
from byoo_surface.stores.git import GitStore
from forms_kit import SCAT_BUNDLE, SCAT_FORM
from probes_kit import CASE, found_of, one_line, opened, started, tree_hash
from scat_tools import vault
from support.hostile import impostor
from surface_kit import ANA, BOT, SEED, bindings_for, surface

PAIRS = {
    "case": ("concerns/CaSe.md", "concerns/case.md"),
    "nfc-nfd": ("concerns/\u00e9.md", "concerns/e\u0301.md"),
    "file-then-folder": ("concerns/a.md", "concerns/a.md/b.md"),
    "folder-then-file": ("concerns/d.md/b.md", "concerns/d.md"),
    "kelvin": ("concerns/k.md", "concerns/\u212a.md"),
}


def _stub(s, name, instance="names"):
    return ops.act(
        s.session(ANA, instance), "stub", "land", params={"name": name, "type": "concern"}
    )


def _readable(s, instance):
    got = ops.state(s.session(ANA, instance))
    assert not isinstance(got, SurfaceError), (got.kind, got.found[:300])
    return got


@pytest.mark.parametrize("checkout", [False, True], ids=["shared", "local"])
@pytest.mark.parametrize("pair", sorted(PAIRS))
def test_R10_two_page_names_one_file_system_would_take_for_one_are_refused_naming_both(
    tmp_path, pair, checkout
):
    first, second = PAIRS[pair]
    co = tmp_path / "co" if checkout else None
    s = started(tmp_path / "store", kind="scat", instance="names", checkout=co)
    assert isinstance(_stub(s, first), ops.Landed)
    before = tree_hash(tmp_path / "store")
    got = _stub(s, second)
    assert isinstance(got, SurfaceError) and got.kind == NOT_IN_STATE_SPACE, got
    one_line(got.found)
    assert forms.shown(first) in got.found and forms.shown(second) in got.found, got.found
    assert tree_hash(tmp_path / "store") == before
    held = _readable(s, "names").records
    assert first in held and second not in held
    _readable(opened(tmp_path / "store", kind="scat", instance="names", checkout=co), "names")


@pytest.mark.parametrize("checkout", [False, True], ids=["shared", "local"])
def test_R10_names_a_file_system_holds_as_distinct_are_both_written(tmp_path, checkout):
    co = tmp_path / "co" if checkout else None
    s = started(tmp_path / "store", kind="scat", instance="names", checkout=co)
    for name in ("concerns/i.md", "concerns/\u0131.md"):
        assert isinstance(_stub(s, name), ops.Landed), name
    held = _readable(s, "names").records
    assert {"concerns/i.md", "concerns/\u0131.md"} <= set(held)


def _actant(case, perspective=None):
    scope = {"case": case}
    if perspective:
        scope["perspective"] = [perspective]  # a list, as ANT's reader reads a perspective back
    return {"type": "Actant", "fields": {"label": ["P"], "description": ["d"]}, "scope": scope}


@pytest.mark.parametrize("checkout", [False, True], ids=["shared", "local"])
@pytest.mark.parametrize(
    "scopes",
    [(("Hotel", None), ("hotel", None)), (("hotel", "Pp"), ("hotel", "pP"))],
    ids=["case-folders", "perspective-folders"],
)
def test_R10_two_ant_folders_differing_only_by_case_are_refused_naming_both_records(
    tmp_path, scopes, checkout
):
    co = tmp_path / "co" if checkout else None
    s = started(tmp_path / "store", kind="ant", instance="antp", checkout=co)
    (c1, p1), (c2, p2) = scopes
    a1 = ops.act(s.session(BOT, "antp"), "create_record", "land",
                 params={"name": CASE + "actant/A1", "record": _actant(c1, p1)})  # fmt: skip
    assert isinstance(a1, ops.Landed), a1
    before = tree_hash(tmp_path / "store")
    got = ops.act(s.session(BOT, "antp"), "create_record", "land",
                  params={"name": CASE + "actant/A2", "record": _actant(c2, p2)})  # fmt: skip
    assert isinstance(got, SurfaceError) and got.kind == NOT_IN_STATE_SPACE, got
    one_line(got.found)
    assert "actant/A1" in got.found and "actant/A2" in got.found, got.found
    assert tree_hash(tmp_path / "store") == before
    _readable(s, "antp")


LONG = {
    "segment-300": ("concerns/" + "y" * 300 + ".md", False),
    "name-5000": ("x" * 5000 + ".md", False),
    "path-1500-in-short-segments": ("/".join(["z" * 100] * 15) + ".md", False),
    "path-330-in-short-segments": ("/".join(["abcdefghij"] * 30) + ".md", True),
    "segment-253": ("concerns/" + "y" * 250 + ".md", True),
}


@pytest.mark.parametrize("checkout", [False, True], ids=["shared", "local"])
@pytest.mark.parametrize("case", sorted(LONG))
def test_R10_a_path_part_over_255_bytes_or_a_path_too_long_is_refused_and_reads_stay_whole(
    tmp_path, case, checkout
):
    name, lands = LONG[case]
    co = tmp_path / "co" if checkout else None
    s = started(tmp_path / "store", kind="scat", instance="n", checkout=co)
    before = tree_hash(tmp_path / "store")
    got = _stub(s, name, "n")
    if lands:
        assert isinstance(got, ops.Landed), got
    else:
        assert isinstance(got, SurfaceError) and got.kind == NOT_IN_STATE_SPACE, got
        one_line(got.found)
        assert tree_hash(tmp_path / "store") == before
    held = _readable(s, "n").records
    assert (name in held) is lands
    _readable(opened(tmp_path / "store", kind="scat", instance="n", checkout=co), "n")


MUST_REFUSE = {
    "../escape.md",
    "/abs.md",
    "concerns/../../esc2.md",
    ".git/config.md",
    "a/.git/x.md",
    "concerns/x\x00y.md",
    "concerns/a\nb.md",
    "concerns/case.md",
    "concerns/\u00e9.md",
    "a.md",
    "x" * 300 + ".md",
    "templates/t.md",
    ".hid/x.md",
    "concerns//dbl.md",
    "concerns\\win.md",
    "concerns/trail.md ",
    "x" * 5000 + ".md",
}  # fmt: skip  (a page whose own name begins with a dot, "concerns/.dot.md", is one SCAT reads)
NAMES = [
    "concerns/a.md", "../escape.md", "/abs.md", "concerns/../../esc2.md", ".git/config.md", "a/.git/x.md",
    "concerns/x\x00y.md", "concerns/a\nb.md", "concerns/CaSe.md", "concerns/case.md", "concerns/e\u0301.md",
    "concerns/\u00e9.md", "a.md/b.md", "a.md", "x" * 300 + ".md", "concerns/" + "y" * 250 + ".md",
    "templates/t.md", "a/templates/t.md", ".hid/x.md", "concerns/.dot.md", "concerns//dbl.md",
    "concerns\\win.md", "C:/x.md", "concerns/a b.md", "concerns/ a.md", "con/aux.md", "concerns/\u202e.md",
    "~/home.md", "concerns/trail.md ", "concerns/%2e%2e.md", "concerns/nul.md", "x" * 5000 + ".md",
]  # fmt: skip


def _outside_digest(base: Path) -> str:
    return tree_hash(base / "outside")


def test_R10_hostile_page_names_never_reach_outside_the_store_and_every_read_stays_whole(tmp_path):
    sandbox = tmp_path / "sandbox"
    (tmp_path / "outside").mkdir()
    (tmp_path / "outside" / "canary").write_text("c")
    outside0 = _outside_digest(tmp_path)
    store, co = sandbox / "store", sandbox / "checkout"
    s = started(store, kind="scat", instance="names", checkout=co)
    for name in NAMES:
        before = tree_hash(store)
        got = _stub(s, name)
        if name in MUST_REFUSE:
            assert not isinstance(got, ops.Landed), ascii(name)[:60]
        if not isinstance(got, ops.Landed):
            one_line(found_of(got))
            assert tree_hash(store) == before, ascii(name)[:60]
        _readable(s, "names")
    assert _outside_digest(tmp_path) == outside0
    held = _readable(opened(store, kind="scat", instance="names", checkout=co), "names").records
    assert "concerns/CaSe.md" in held and "concerns/case.md" not in held


CODEC_REFUSED = [
    "a\tb.md", "a.MD", "a\x00b.md", "a\\b.md", "a\nb.md", "a/./b.md", "a/../b.md", "./a.md", "a/b/",
    "a.md/", "x" * 300 + ".md",
]  # fmt: skip
CODEC_HELD = [
    "a/b.md",
    "x y/\u00e9.md",
    " a.md",
    "a .md",
    "A.md",
    "a.md.md",
    "a#b.md",
    "a:b.md",
    "a|b.md",
    "a[b].md",
    "a'b.md",
    "e\u0301.md",
    "x" * 251 + ".md",
    "\u65e5\u672c/\u8a9e.md",
    "a\u2028b.md",
    "a\x85b.md",
    "a\ufeffb.md",
    "con.md",
    "a\x7fb.md",
    "a?b.md",
    "a*b.md",
    'a"b.md',
    "a<b>.md",
    "a%20b.md",
    "a~.md",
    "~a.md",
    "-a.md",
    "@a.md",
    "\u202ea.md",
    "a\u200b.md",
    "\U0001f600.md",
    "a/b/c/d/e/f/g/h.md",
    "a/.md",
    ".md",
    ".a.md",
]  # fmt: skip  (a file whose own name begins with a dot is a page SCAT's vault reader reads)


def test_R19_the_page_codec_holds_every_name_a_vault_holds_and_refuses_the_rest_on_one_line(
    tmp_path,
):
    c = forms.resolve(SCAT_FORM)
    for name in CODEC_REFUSED:
        with pytest.raises(ValueError) as refused:
            c.write({name: {"type": "concern", "x": 1}})
        one_line(str(refused.value))
    for i, name in enumerate(CODEC_HELD):
        rec = {name: {"type": "concern", "x": 1}}
        files = c.write(rec)
        assert forms.same(c.read(files), rec), ascii(name)
        root = tmp_path / f"v{i}"
        for n, b in files.items():
            p = root / n
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(b)
        assert [p.path for p in vault.read_vault(root).pages] == [name], ascii(name)


def _listing(root: Path):
    return [
        (p.relative_to(root).as_posix(), p.stat().st_size if p.is_file() else -1)
        for p in sorted(root.rglob("*"))
    ]


def test_R10_a_refused_page_name_leaves_the_store_s_files_and_folders_as_they_were(tmp_path):
    s = started(tmp_path / "store", kind="scat", instance="a")
    before = _listing(tmp_path / "store")
    for name in ("concerns/x\ty.md", "../up.md", "concerns/.h/x.md", "templates/q.md"):
        got = _stub(s, name, "a")
        assert isinstance(got, SurfaceError), ascii(name)
        one_line(got.found)
        assert _listing(tmp_path / "store") == before, ascii(name)


def _land_one(s, kind, i):
    if kind == "scat":
        return _stub(s, f"concerns/t{i}.md", "c")
    rec = {"type": "Actant", "fields": {"label": [f"L{i}"], "description": ["d"]},
           "scope": {"case": "hotel-keys"}}  # fmt: skip
    return ops.act(s.session(BOT, "c"), "create_record", "land",
                   params={"name": CASE + f"actant/t{i}", "record": rec})  # fmt: skip


@pytest.mark.parametrize("kind", ["scat", "ant"])
def test_R10_six_concurrent_landings_never_raise_and_what_landed_is_what_is_held(tmp_path, kind):
    for rnd in range(2):
        s = started(tmp_path / f"{kind}{rnd}", kind=kind, instance="c")
        with ThreadPoolExecutor(max_workers=6) as pool:
            futures = [pool.submit(_land_one, s, kind, i) for i in range(6)]
            out = [f.result() for f in futures]  # a raise in any landing fails the test here
        held = _readable(s, "c").records
        landed = [i for i, o in enumerate(out) if isinstance(o, ops.Landed)]
        names = [f"concerns/t{i}.md" if kind == "scat" else CASE + f"actant/t{i}" for i in range(6)]
        assert landed and landed == [i for i in range(6) if names[i] in held]


INSTANCES = [
    "../evil", "a/b", "..", "/abs", "x\x00y", "CON", "a" * 300, "a b", "\u00e9", "e\u0301", "E", "e",
    "-rf", "--upload-pack=x", "a\nb", "", "refs/heads/x", ".git", "HEAD",
]  # fmt: skip


def test_R10_a_hostile_instance_name_is_held_inside_the_store_s_root(tmp_path):
    (tmp_path / "outside").mkdir()
    (tmp_path / "outside" / "c").write_text("c")
    before = _outside_digest(tmp_path)
    for i, inst in enumerate(INSTANCES):
        root = tmp_path / "sb" / f"r{i}"
        s = surface(
            installed_of(SCAT_BUNDLE), bindings=bindings_for("scat", inst), store=GitStore(root)
        )
        got = ops.start(s.session(ANA, inst), "scat", "first", SEED["scat"])
        assert isinstance(got, ops.Admitted), (ascii(inst)[:40], found_of(got)[:200])
        assert _outside_digest(tmp_path) == before, ascii(inst)[:40]


def test_R10_an_attachment_reads_back_as_landed_or_is_refused_on_one_line(tmp_path):
    cases = {
        "tuple": (1, 2), "nested-tuple": ((1, 2), [3, (4,)]), "frozenset": frozenset({"a"}), "set": {1, 2},
        "bytes": b"\x00\xff", "empty": "", "space": "  ", "newline": "\n", "nul": "\x00", "surrogate": "\ud800",
        "nan": math.nan, "inf": math.inf, "negative-zero": -0.0, "big": 2**200, "true": True,
        "mark-text": '=json:{"a":1}', "mark-only": "=json:", "mark-bad": "=json:{bad",
        "mark-string": '=json:"x"', "mark-null": "=json:null", "mark-nested": "=json:=json:1",
        "mark-space-first": " =json:1", "int-key": {1: "a"}, "tuple-in-dict": {"k": (1,)},
        "list-of-bytes": [b"a"], "huge": "x" * 10**6, "unicode": "\u0301e\U0001f600",
        "emoji-mark": "=json:\U0001f600",
    }  # fmt: skip
    refused = {
        "none": None,
        "subclass": impostor("a subclass of str", "hello"),
        "subclass-mark": impostor("a subclass of str", "=json:1"),
    }
    for i, (label, value) in enumerate({**cases, **refused}.items()):
        root = tmp_path / f"s{i}"
        s = opened(root, kind="scat", instance="s-1")
        assert isinstance(
            ops.start(s.session(ANA, "s-1"), "scat", "first", SEED["scat"]), ops.Admitted
        )
        before = tree_hash(root)
        done = ops.act(s.session(ANA, "s-1"), "set_status", "land", attachments={"signature": value},
                       params={"record": "concerns/c1.md", "to": "draft"})  # fmt: skip
        if label in refused:
            assert not isinstance(done, ops.Landed), label
            one_line(found_of(done))
            assert tree_hash(root) == before, label
            continue
        assert isinstance(done, ops.Landed), (label, found_of(done)[:200])
        again = opened(root, kind="scat", instance="s-1")
        held = [p for p in again.store.open("s-1").process_records() if p.name == "signature"][-1]
        got = held.content
        if isinstance(value, float) and math.isnan(value):
            assert isinstance(got, float) and math.isnan(got), label
        else:
            assert type(got) is type(value) and got == value, label
