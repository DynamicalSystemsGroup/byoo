"""The review's own-diff fixes: SCAT's page predicate, a kept file a landing would overwrite, the ref-lock walk,
and a landing under a stale ref lock.

- The page codec reads as pages exactly the files SCAT's vault reader reads as pages: the templates folder named
  in `scat.toml` (else `templates`) is skipped, folders beginning with a dot are skipped, a file whose own name
  begins with a dot is read. One predicate (`scat_tools.pairing.page_file`) decides it for the page reader and the
  page check; the table below compares it with SCAT's own vault reader.
- A landing that would write a record over a file kept as found (at its exact path, or one that is the same
  under Unicode normalisation) is refused naming the file, the state unchanged.
- The walk for ref locks never lets a folder that vanishes under it escape a state read, and an unreadable ref
  folder is a one-line refusal naming it.
- A landing under a ref lock left by a stopped git process, the refs in line, is refused naming the lock file
  with the read side's remove hint.
"""

from __future__ import annotations

import os
import tempfile
import unicodedata
from pathlib import Path

import pytest
from byoo_surface import forms
from byoo_surface.layer import operations as ops
from byoo_surface.layer.refusals import BUSY, NOT_IN_STATE_SPACE, RAISED, SurfaceError
from byoo_surface.stores import git as gitstore
from byoo_surface.stores import outside
from forms_kit import SCAT_FORM
from probes_kit import form_files, found_of, index_file, one_line, outsider, started, write_file
from scat_tools import pairing, vault
from scat_tools.pairing import read_pages
from surface_kit import ANA

PAGES = forms.resolve(SCAT_FORM)
PAGE = b"---\ntype: concern\n---\nx\n"
REMOVE = (
    "a landing is in progress or a git process stopped mid-move; if no git process runs, remove "
)


# ---- (1) the page predicate: SCAT's vault reader and the page codec agree ------------------------------------

TABLE = {
    "no-config": {"templates/u.md": PAGE, "concerns/c.md": PAGE},
    "templates-folder-tpl": {
        "scat.toml": b'templates_folder = "tpl"\n',
        "tpl/t.md": PAGE,
        "templates/u.md": PAGE,
        "concerns/c.md": PAGE,
    },
    "templates-folder-slashes": {
        "scat.toml": b'templates_folder = "/tpl/"\n',
        "tpl/t.md": PAGE,
        "templates/u.md": PAGE,
    },
    "templates-folder-nested": {
        "scat.toml": b'templates_folder = "a/b"\n',
        "a/b/t.md": PAGE,
        "a/c.md": PAGE,
        "b/t.md": PAGE,
    },
    "templates-folder-blank": {
        "scat.toml": b'templates_folder = " / "\n',
        "templates/u.md": PAGE,
        "x.md": PAGE,
    },
    "invalid-toml": {"scat.toml": b"templates_folder = [\n", "templates/u.md": PAGE, "c.md": PAGE},
    "templates-not-at-root": {"x/templates/y.md": PAGE, "templates/z.md": PAGE},
    "hidden-file-page": {".hidden.md": PAGE, "concerns/.h.md": PAGE, "c.md": PAGE},
    "hidden-folder": {".obsidian/x.md": PAGE, "a/.git/y.md": PAGE, "a/z.md": PAGE},
    "not-markdown": {"c.txt": PAGE, "c.md.bak": PAGE, "c.md": PAGE},
    "templates-folder-dot": {
        "scat.toml": b'templates_folder = "."\n',
        "x.md": PAGE,
        "a/y.md": PAGE,
    },
    "templates-folder-dot-slash": {
        "scat.toml": b'templates_folder = "./"\n',
        "x.md": PAGE,
        "a/y.md": PAGE,
    },
    "templates-folder-dot-x": {
        "scat.toml": b'templates_folder = "./x"\n',
        "x/t.md": PAGE,
        "y.md": PAGE,
    },
    "templates-folder-dot-dot": {
        "scat.toml": b'templates_folder = ".."\n',
        "x.md": PAGE,
        "a/y.md": PAGE,
    },
    "templates-folder-dot-dot-x": {
        "scat.toml": b'templates_folder = "../x"\n',
        "x/t.md": PAGE,
        "y.md": PAGE,
    },
    "no-front-matter": {"notes.md": b"just notes\n", "c.md": PAGE},
}


def _vault_pages(files: dict[str, bytes]) -> list[str]:
    with tempfile.TemporaryDirectory() as root:
        for name, blob in files.items():
            path = Path(root, name)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(blob)
        return sorted(p.path for p in vault.read_vault(root).pages)


@pytest.mark.parametrize("case", sorted(TABLE))
def test_the_page_codec_reads_as_pages_exactly_what_scat_s_vault_reader_reads(case):
    files = TABLE[case]
    assert sorted(read_pages(files)) == _vault_pages(files)
    assert sorted(PAGES.read(files)) == _vault_pages(files)


def test_one_predicate_decides_the_page_files_and_agrees_with_scat_s_reader_on_the_table(tmp_path):
    page_file = getattr(pairing, "page_file", None)
    assert page_file is not None, "no shared page predicate"
    assert page_file("tpl/t.md", "tpl") is False
    assert page_file("templates/t.md", "tpl") is True
    assert page_file(".hidden.md", "templates") is True
    assert page_file(".obsidian/x.md", "templates") is False
    assert page_file("c.txt", "templates") is False
    assert page_file("a/b/t.md", "a/b") is False and page_file("a/c.md", "a/b") is True
    for case, files in TABLE.items():
        folder = vault._read_config(_root_with(tmp_path / case, files)).templates_folder
        assert sorted(
            n for n in files if page_file(n, folder) and files[n] == PAGE
        ) == _vault_pages(files)
    source = Path(read_pages.__code__.co_filename).read_text()
    for function in ("def read_pages(", "def page_check("):
        assert "page_file(" in source.split(function)[1].split("\ndef ")[0]


def _root_with(root: Path, files: dict[str, bytes]) -> Path:
    for name, blob in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(blob)
    return root


def test_a_page_whose_own_name_begins_with_a_dot_is_written_and_read_back():
    rec = {".hidden.md": {"type": "concern"}, "concerns/.h.md": {"type": "concern"}}
    files = _written(PAGES, rec)
    assert isinstance(files, dict), files
    assert PAGES.read(files) == rec and sorted(files) == sorted(rec)
    for name in (".h/x.md", "concerns/.h/x.md"):  # a folder beginning with a dot is not read
        with pytest.raises(ValueError) as refused:
            PAGES.write({name: {"type": "concern"}})
        assert name in str(refused.value)


def test_a_record_in_the_templates_folder_scat_toml_names_is_refused_naming_it():
    with pytest.raises(ValueError) as refused:
        PAGES.write({"tpl/t.md": {"type": "concern"}}, {"scat.toml": b'templates_folder = "tpl"\n'})
    assert "tpl/t.md" in str(refused.value)
    got = _written(
        PAGES, {"templates/t.md": {"type": "concern"}}, {"scat.toml": b'templates_folder = "tpl"\n'}
    )
    assert isinstance(got, dict) and "templates/t.md" in got, got


def test_a_hand_added_hidden_page_is_admitted_as_scat_reads_it(tmp_path):
    s = started(tmp_path / "store", kind="scat", instance="hp")
    outsider(s, "hp", tmp_path / "out", write_file("form/concerns/.h.md", PAGE))
    got = outside.admit_outside(s.session(ANA, "hp"), "take it")
    assert type(got).__name__ == "Admitted", found_of(got)
    assert "concerns/.h.md" in ops.state(s.session(ANA, "hp")).records


# ---- (2) a landing never writes a record over a kept file -----------------------------------------------------


def test_the_codec_refuses_to_write_a_record_over_a_kept_file_naming_it():
    with pytest.raises(ValueError) as refused:
        PAGES.write({"concerns/newp.md": {"type": "concern"}}, {"concerns/newp.md": b"notes\n"})
    one_line(str(refused.value))
    assert "concerns/newp.md" in str(refused.value)
    nfd, nfc = "concerns/e\u0301.md", "concerns/\u00e9.md"
    with pytest.raises(ValueError) as refused:
        PAGES.write({nfc: {"type": "concern"}}, {nfd: b"notes\n"})
    assert forms.shown(nfd) in str(refused.value) or forms.shown(nfc) in str(refused.value)


@pytest.mark.parametrize(
    "path,record",
    [
        ("form/concerns/newp.md", "concerns/newp.md"),
        ("form/concerns/e\u0301.md", "concerns/\u00e9.md"),
        ("form/concerns/\u00e9.md", "concerns/e\u0301.md"),
    ],
)
def test_a_landing_that_would_overwrite_a_kept_file_is_refused_and_the_state_is_unchanged(
    tmp_path, path, record
):
    s = started(tmp_path / "store", kind="scat", instance="kp")
    outsider(s, "kp", tmp_path / "out", index_file(path, "HAND NOTES, no front matter\n"))
    got = outside.admit_outside(s.session(ANA, "kp"), "take it")
    assert type(got).__name__ == "Admitted", found_of(got)
    before, head = form_files(s, "kp"), s.store.head("kp")
    kept = [
        k
        for k in before
        if unicodedata.normalize("NFC", k) == unicodedata.normalize("NFC", path[5:])
    ]
    assert [before[k] for k in kept] == [b"HAND NOTES, no front matter\n"]
    landed = ops.act(
        s.session(ANA, "kp"), "stub", "land", params={"name": record, "type": "concern"}
    )
    assert isinstance(landed, SurfaceError) and landed.kind == NOT_IN_STATE_SPACE, landed
    one_line(landed.found)
    assert "kept as found" in landed.found
    assert forms.shown(kept[0]) in landed.found or forms.shown(record) in landed.found
    assert s.store.head("kp") == head and form_files(s, "kp") == before


# ---- (3) the walk for ref locks --------------------------------------------------------------------------------


def _store(tmp_path):
    s = started(tmp_path / "store", kind="scat", instance="w")
    got = ops.act(
        s.session(ANA, "w"), "stub", "land", params={"name": "concerns/a.md", "type": "concern"}
    )
    assert isinstance(got, ops.Landed), got
    return s, Path(s.store.repository("w").path)


def _walked(git_dir: Path):
    """The lock the walk finds, or the error that escaped it."""
    try:
        return gitstore._ref_lock(git_dir)
    except OSError as escaped:
        return escaped


def _written(codec, records, before=None):
    """The files written, or the refusal."""
    try:
        return codec.write(records, before)
    except ValueError as refused:
        return refused


def test_a_snapshot_folder_that_vanishes_under_the_walk_is_skipped(tmp_path, monkeypatch):
    _, git_dir = _store(tmp_path)
    for name in ("d0", "d1", "d2"):
        (git_dir / "refs/tags/snapshot" / name / "e").mkdir(parents=True)
    real = os.scandir

    class Pruned:  # a folder a concurrent prune removes while it is listed: reading it fails midway
        def __init__(self, path):
            self.path = path

        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

        def close(self):
            pass

        def __iter__(self):
            raise FileNotFoundError(2, "No such file or directory", str(self.path))

    def scandir(path="."):
        if str(path).endswith(("snapshot/d1", "snapshot/d1/e")):
            return Pruned(path)
        return real(path)

    monkeypatch.setattr(os, "scandir", scandir)
    assert _walked(git_dir) is None
    (git_dir / "refs/tags/snapshot/d2/e/x.lock").write_text("x")
    assert _walked(git_dir) == git_dir / "refs/tags/snapshot/d2/e/x.lock"


@pytest.mark.parametrize("folder", ["refs/tags/snapshot", "refs/byoo"])
def test_an_unreadable_ref_folder_is_a_one_line_refusal_naming_it(tmp_path, folder):
    s, git_dir = _store(tmp_path)
    old = s.store.head("w")
    got = ops.act(
        s.session(ANA, "w"), "stub", "land", params={"name": "concerns/b.md", "type": "concern"}
    )
    assert isinstance(got, ops.Landed), got
    s.store.repository("w").run(
        "update-ref", gitstore.WRITTEN_REF, old
    )  # out of line: locks are looked for
    unreadable = git_dir / folder
    unreadable.mkdir(parents=True, exist_ok=True)
    unreadable.chmod(0)
    try:
        got = ops.state(s.session(ANA, "w"))
    except OSError as escaped:
        got = escaped
    finally:
        unreadable.chmod(0o755)
    assert isinstance(got, SurfaceError) and got.kind == RAISED, got
    one_line(got.found)
    assert forms.shown(str(unreadable)) in got.found and "PermissionError" in got.found


# ---- (4) a landing under a stale ref lock ------------------------------------------------------------------------


def test_a_landing_under_a_stale_lock_with_the_refs_in_line_names_the_lock_and_how_to_remove_it(
    tmp_path,
):
    s = started(tmp_path / "store", kind="scat", instance="sl")
    first = ops.act(
        s.session(ANA, "sl"), "stub", "land", params={"name": "concerns/a.md", "type": "concern"}
    )
    assert isinstance(first, ops.Landed), first
    repo = s.store.repository("sl")
    lock = Path(repo.path) / (gitstore.STATE_REF + ".lock")
    lock.write_text(first.version + "\n")
    refs = repo.run("for-each-ref").stdout

    got = ops.act(
        s.session(ANA, "sl"), "stub", "land", params={"name": "concerns/c.md", "type": "concern"}
    )
    assert isinstance(got, SurfaceError) and got.kind == BUSY, got
    one_line(got.found)
    assert REMOVE + forms.shown(str(lock)) in got.found, got.found
    assert repo.run("for-each-ref").stdout == refs and lock.exists()


# ---- the page predicate crossed with scat.toml's variants, on disk -------------------------------------------

NFC, NFD = unicodedata.normalize("NFC", "caf\u00e9"), unicodedata.normalize("NFD", "caf\u00e9")
NAMES = [
    "a.md", "templates/a.md", "templates/sub/a.md", "tpl/a.md", "tpl/s/a.md", "Templates/a.md", "a/b/c.md",
    "a/b/c/d.md", "a/c.md", "x/a/b.md", ".x/a.md", ".hidden.md", ".md", "a/.md", "concerns/.dot.md",
    "concerns/c.md", ".dot/a.md", "a/.dot/b.md", "A.MD", "a.Md", "a.md.txt", NFC + ".md", NFD + "-d.md",
    NFC + "/x.md", "x.md", "x/tpl/a.md", "tpl.md", "t\u00e9/a.md", "a b/c d.md", "a\\b.md", "x/t.md", "y.md",
    "a/y.md", "b/t.md",
]  # fmt: skip
TOMLS = {
    "absent": None, "nested": b'"a/b"', "case": b'"Templates"', "trail": b'"tpl/"', "lead": b'"/tpl"',
    "dot": b'"."', "dot-slash": b'"./"', "dot-slash-x": b'"./x"', "dot-dot": b'".."', "dot-dot-x": b'"../x"',
    "dot-x": b'".x"', "empty": b'""', "space": b'"  "', "int": b"3", "root": b'"/"', "double-slash": b'"a//b"',
    "a-file": b'"x.md"', "invalid": b"= =",
}  # fmt: skip


@pytest.mark.parametrize("toml", sorted(TOMLS))
def test_the_page_predicate_and_reader_agree_with_the_vault_reader_on_disk_for_every_name(
    tmp_path, toml
):
    root = tmp_path / "vault"
    for name in NAMES:
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(PAGE)
    if TOMLS[toml] is not None:
        (root / "scat.toml").write_bytes(b"templates_folder = " + TOMLS[toml] + b"\n")
    files = {  # as the file system holds them (one that ignores case holds fewer)
        Path(here, name).relative_to(root).as_posix(): Path(here, name).read_bytes()
        for here, _, names in os.walk(root)
        for name in names
    }
    read = vault.read_vault(root)
    pages = sorted(p.path for p in read.pages)
    folder = vault._read_config(root).templates_folder
    assert sorted(n for n in files if pairing.page_file(n, folder)) == sorted(
        pages + list(read.non_pages)
    )
    assert sorted(read_pages(files)) == pages


# ---- what the review's mutants showed untested ---------------------------------------------------------------


def test_the_walk_for_ref_locks_does_not_follow_a_link_to_a_folder(tmp_path):
    _, git_dir = _store(tmp_path)
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    (elsewhere / "x.lock").write_text("x")
    (git_dir / "refs/tags/snapshot").mkdir(parents=True, exist_ok=True)
    (git_dir / "refs/tags/snapshot/link").symlink_to(elsewhere, target_is_directory=True)
    assert _walked(git_dir) is None


def test_a_folder_replaced_by_a_file_under_the_walk_is_passed_over(tmp_path, monkeypatch):
    _, git_dir = _store(tmp_path)
    (git_dir / "refs/tags/snapshot/d1").mkdir(parents=True)
    real = os.scandir

    def scandir(path="."):
        if str(path).endswith("snapshot/d1"):
            raise NotADirectoryError(20, "Not a directory", str(path))
        return real(path)

    monkeypatch.setattr(os, "scandir", scandir)
    assert _walked(git_dir) is None


def test_a_landing_whose_version_moved_names_no_lock_even_with_one_held(tmp_path):
    from byoo_surface.layer.store import VersionMoved

    from byoo.step import TrajectoryEntry

    s, git_dir = _store(tmp_path)
    view = s.store.open("w")
    copy = view.copy()
    got = ops.act(
        s.session(ANA, "w"), "stub", "land", params={"name": "concerns/m.md", "type": "concern"}
    )
    assert isinstance(got, ops.Landed), got  # the version moved under the view
    (git_dir / "refs/tags/snapshot").mkdir(parents=True, exist_ok=True)
    (git_dir / "refs/tags/snapshot/x.lock").write_text("x")
    try:
        view.replace(
            copy, (), TrajectoryEntry("stub", "Ana", "coder", None, "2026-12-21T12:00:00+00:00")
        )
        moved = None
    except VersionMoved as raised:
        moved = raised
    assert moved is not None and moved.held is None, moved


def test_a_reading_placed_in_other_files_is_not_offered_as_the_form_to_write(tmp_path):
    from forms_kit import ANT_FORM

    def read(parsed):
        out = ANT_FORM["read"](parsed)
        for rec in out.values():
            if rec.get("scope") == {"case": "hotel-keys"}:
                rec["scope"] = {
                    "case": "elsewhere"
                }  # same keys, but placed in another case's files
        return out

    codec = forms.resolve({**ANT_FORM, "read": read})
    name = "https://w3id.org/ant/cases/hotel-keys/actant/p"
    try:
        codec.write(
            {name: {"type": "Actant", "fields": {"label": ["p"]}, "scope": {"case": "hotel-keys"}}}
        )
        text = None
    except ValueError as refused:
        text = str(refused)
    assert text is not None and "cannot be kept" in text, text
    assert "instead" not in text, text


def test_the_page_form_itself_refuses_a_folder_beginning_with_a_dot():
    bare = forms.resolve({"key": "markdown-front-matter", "read": read_pages})  # no entry check
    got = _written(bare, {".h/x.md": {"type": "concern"}})
    assert isinstance(got, ValueError) and "folder beginning with a dot" in str(got), got


def test_an_optional_setting_given_as_none_is_unset():
    from forms_kit import ANT_FORM

    try:
        codec = forms.resolve({**ANT_FORM, "placed": None})
    except ValueError as refused:
        codec = refused
    assert not isinstance(codec, ValueError), codec
    assert codec.placed is None
