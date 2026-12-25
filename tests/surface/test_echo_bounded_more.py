"""A refusal never echoes a caller's text unbounded or unescaped: the cases a review found past the table.

`test_echo_bounded` runs a table of requests with hostile values through the library, the tool path and the
command line. This module holds what the table did not reach, each a request that a reviewer's probe made
and that reached an echo of text a caller or an outsider chose:

- a change made outside the surface (a record path, an author's name, a great many files): the refusal's
  text and its detail show each through the helper and show only the first few files, then how many more;
- a usage error of the command line for an operation the offer does not hold, with a word or a token that is
  no option: the whole error (usage line and message) is one bounded printable report;
- the service named in remote mode, a version a caller looked at (`return`, `migrate`), the list of the
  snapshots taken, in the refusal of an unknown snapshot;
- the names a refusal shows, whole to 1000 characters of the text as written (control and direction
  characters written as escapes) and then their head and their length, at 999, 1000 and 1001 characters;
- an argument of the wrong kind (a mapping where a text is named, a text where an object is named, a list
  that holds the wrong items, a value nested without end): one line that names the argument and the kind it
  takes, never the text of the Python exception that the wrong kind raised;
- a handle a request gives is not echoed at all.

Each site that shows the text it is given checks that the surface's formatter wrote it (the shared spy). A site
that refuses a caller's text for what it holds runs one combined hostile text and the astral one (`SHOWN`); the
seven texts of `HOSTILE` each run once at the formatter (`test_forms_shown_hostile_grid`). A site that takes its
text (an instance a start admits, a name a pairing runs under, a store root or a service it opens, an action it
names) keeps the seven.
"""

from __future__ import annotations

import contextlib
import dataclasses
import io
import json
import re
import subprocess

import probes_kit
import pytest
from byoo_surface import forms
from byoo_surface.cli import main as cli_main
from byoo_surface.layer import operations as ops
from byoo_surface.layer.refusals import RAISED, Stop, SurfaceError, encode
from byoo_surface.layer.store import LIMIT_VARIABLES
from byoo_surface.stores.git import GitStore
from child import run_child
from probes_kit import index_file, outsider, tree_hash, write_file
from support.hostile import HOSTILE_TEXTS, TAG, bypassed, combined
from surface_kit import ANA, SEED, bindings_for, kind_installed, surface
from test_echo_bounded import (
    _BOUNDED,
    INSTANCE,
    LIMIT,
    Rig,
    one_bounded_line,
    parsed,
    refused,
    routed,
    spy,
    strings,
)

HOSTILE = {
    **{k: HOSTILE_TEXTS[k] for k in ("million", "newline", "escape", "nul")},
    "bidi": "a\u202eb\u2066c\u200fd",
    **{k: HOSTILE_TEXTS[k] for k in ("surrogate", "word")},
}
"""The seven hostile texts each site here runs (the catalogue's bidi text is shorter: this one keeps its own)."""
KINDS = list(HOSTILE)
ARGV_KINDS = [k for k in KINDS if k != "nul"]
"""A process argument cannot hold a NUL."""
SHOWN = {"combined": combined(), "astral": HOSTILE_TEXTS["astral"]}
"""What a site that refuses a caller's text runs: one text holding every hostile part, and a printable one it
shows unchanged."""
ARGV_SHOWN = {**SHOWN, "combined": combined("nul")}

SERVICE_KINDS = ["million", "newline", "escape", "bidi", "word"]
TOTAL = 20_000
"""The most characters of all the texts of one refusal together, whatever an outsider changed."""
WRITTEN_HEAD = 40
"""The first characters of a text, as the surface's formatter writes it, by which a place that shows it is told."""


def echoed(h, outcome, *made):
    """Every place of `outcome` that echoes `h` shows it only as a formatter wrote it (`routed`, the shared spy);
    a text the catalogue traces (one ending in a long run of one plain letter) is shown so at least once."""
    count = routed(h, outcome, *made)
    with contextlib.suppress(ValueError):
        bypassed("", h)
        assert count, ascii(list(strings(outcome)))[:300]


def tagged(outcome, text):
    """Some place of `outcome` holds the first characters of `text` as the surface's formatter writes them, and
    each such place holds them right after the formatter's `TAG` (`spy` on): for a text the catalogue cannot
    trace (a path, a setting's value), which no other code may write."""
    head = _BOUNDED(text, False)[:WRITTEN_HEAD]
    places = [p for p in strings(outcome) if head in p]
    assert places, (ascii(head), ascii(list(strings(outcome)))[:300])
    for place in places:
        for at in [m.start() for m in re.finditer(f"(?={re.escape(head)})", place)]:
            if any(place.startswith(head, b) for b in range(max(0, at - len(head)), at)):
                continue  # a piece of the same writing (a head that repeats, as a run does)
            assert place[:at].endswith(TAG), ascii(place[max(0, at - 40) : at + 40])


@pytest.fixture(scope="module")
def rig(tmp_path_factory):
    return Rig(tmp_path_factory.mktemp("more"))


def total(encoded) -> int:
    return sum(len(s) for s in strings(encoded))


# ---- a change made outside: the paths, the authors, the number of files ---------------------------------


def _started(tmp_path, instance="out-1"):
    s = surface(
        kind_installed("crates"),
        bindings=bindings_for("crates", instance),
        store=GitStore(tmp_path / "repos"),
    )
    got = ops.start(s.session(ANA, instance), "crates", "the first state", SEED["crates"])
    assert type(got).__name__ == "Admitted", got
    return s, instance


def _many(count: int):
    """An edit that adds `count` record files in one commit, through the index."""

    def edit(work):
        env = probes_kit._env(work.parent)
        made = subprocess.run(
            ["git", "hash-object", "-w", "--stdin"],
            input=b"{}",
            cwd=work,
            env=env,
            capture_output=True,
            check=True,
        )
        oid = made.stdout.decode().strip()
        lines = "".join(f"100644 {oid}\trecords/f{i:06d}.json\n" for i in range(count))
        subprocess.run(
            ["git", "update-index", "--add", "--index-info"],
            input=lines.encode(),
            cwd=work,
            env=env,
            check=True,
        )

    edit.indexed = True
    return edit


def _record(path):
    return index_file("records/" + path, "{}")


OUTSIDE_PATHS = {
    "path with an escape": "a\x1bb.json",
    "path with a newline": "a\nb.json",
    "path with direction controls": "a\u202eb\u2066c.json",
    "path of twenty parts of 200": "/".join("d" * 200 for _ in range(20)) + "/x.json",
    "path of 4034 characters": "d" * 4030 + ".json",
    "path of a million characters": "d" * 10**6 + ".json",
    "5000 record files": None,
}
"""The record path (under `records/`) an outsider adds; none: 5000 record files in one commit."""
OUTSIDE_AUTHORS = {
    "an author with an escape": "Eve\x1b[31m",
    "an author of 5000 characters": "A" * 5000,
    "an author with direction controls": "a\u202eb\u2066c",
    "an author of 100000 characters": "A" * 100_000,
}


def _outside(tmp_path, monkeypatch, edit, author="Mallory"):
    original = probes_kit._env

    def env(tmp):
        out = original(tmp)
        out["GIT_AUTHOR_NAME"] = out["GIT_COMMITTER_NAME"] = author
        return out

    monkeypatch.setattr(probes_kit, "_env", env)
    s, instance = _started(tmp_path)
    outsider(s, instance, tmp_path / "work", edit)
    before = tree_hash(tmp_path / "repos")
    got = ops.trajectory(s.session(ANA, instance))
    assert isinstance(got, SurfaceError) and got.kind == "surface:outside-change", got
    return got, before, tree_hash(tmp_path / "repos")


@pytest.mark.parametrize("label", list(OUTSIDE_PATHS))
def test_a_record_path_made_outside_is_shown_as_one_bounded_line(tmp_path, monkeypatch, label):
    path = OUTSIDE_PATHS[label]
    spy(monkeypatch)
    got, before, after = _outside(
        tmp_path, monkeypatch, _many(5000) if path is None else _record(path)
    )
    encoded = encode(got)
    one_bounded_line(encoded, label)
    assert total(encoded) <= TOTAL, (label, total(encoded))
    tagged(encoded, f"records/{path or 'f000000.json'}")
    assert after == before


@pytest.mark.parametrize("label", list(OUTSIDE_AUTHORS))
def test_an_author_made_outside_is_shown_as_one_bounded_line(tmp_path, monkeypatch, label):
    edit = write_file("records/x.json", "{}")
    spy(monkeypatch)
    got, before, after = _outside(tmp_path, monkeypatch, edit, author=OUTSIDE_AUTHORS[label])
    encoded = encode(got)
    one_bounded_line(encoded, label)
    assert total(encoded) <= TOTAL, (label, total(encoded))
    tagged(encoded, OUTSIDE_AUTHORS[label])
    echoed(OUTSIDE_AUTHORS[label], encoded)
    assert after == before


def test_the_files_of_a_change_made_outside_are_shown_the_first_few_and_how_many_more(
    tmp_path, monkeypatch
):
    got, _, _ = _outside(tmp_path, monkeypatch, _many(5000))
    encoded = encode(got)
    records = encoded["detail"]["records"]
    assert len(records) <= 11, len(records)
    more = [int(m) for r in records for m in re.findall(r"^and (\d+) more$", str(r))]
    assert more and more[0] >= 4990, records[-2:]
    assert len(encoded["detail"]["changes"]) <= 12, len(encoded["detail"]["changes"])
    assert "more" in encoded["found"], encoded["found"][-200:]


def test_a_path_made_outside_is_shown_with_its_escapes_in_the_detail(tmp_path, monkeypatch):
    got, _, _ = _outside(tmp_path, monkeypatch, _record("a\x1bb\nc.json"))
    detail = encode(got)["detail"]
    shown = json.dumps(detail["records"], ensure_ascii=False)
    assert "\\\\x1b" in shown and "\\\\n" in shown, shown[:400]


# ---- the command line: an operation the offer does not hold, and a token that is no option --------------

CLI_STRAY = [
    ("an unoffered name and a stray word", lambda h: ["surface", h, "bad"]),
    ("an unoffered name and an option with no value", lambda h: ["act", h, "--opt"]),
    ("an unoffered name after the end of options", lambda h: ["act", "--", h, "bad"]),
    ("an unoffered act name and a stray word", lambda h: ["act", h, "bad"]),
    ("an unoffered read name and a stray word", lambda h: ["read", h, "bad"]),
    (
        "an unoffered name and an argument with no value",
        lambda h: ["act", h, "--argument", "novalue"],
    ),
    ("an unoffered name and an argument of its own", lambda h: ["act", h, "--argument", h + "=1"]),
    ("an unoffered name and a text that is no JSON", lambda h: ["act", h, "--arguments", h]),
    ("an unoffered name and the help flag", lambda h: ["act", h, "-h"]),
    ("an offered command and a stray word", lambda h: ["state", h]),
    ("an offered command and an option that is none", lambda h: ["state", "--" + h]),
    (
        "an offered command and an option that is none, with a value",
        lambda h: ["state", "--" + h + "=1"],
    ),
    ("an unknown first word and an option", lambda h: [h, "--x"]),
    ("a setting that is none", lambda h: ["--" + h, "state"]),
    ("a short flag that is none", lambda h: ["state", "-" + h]),
    ("an argument that is not a pair", lambda h: ["state", "--arguments", json.dumps([h])]),
]


HELP = "an unoffered name and the help flag"
"""The one stray case the command line takes: it prints the help of the operation it names, and keeps the seven."""
STRAY = [
    pytest.param(label, argv, texts[kind], id=f"{label}-{kind}")
    for label, argv in CLI_STRAY
    for texts in [{k: HOSTILE[k] for k in ARGV_KINDS} if label == HELP else ARGV_SHOWN]
    for kind in texts
]


@pytest.mark.parametrize("label, argv, h", STRAY)
def test_a_usage_error_of_the_command_line_is_one_bounded_report(rig, monkeypatch, label, argv, h):
    before = rig.hash()
    spy(monkeypatch)
    status, out, err = rig.cli(argv(h))
    assert status in (0, 2, 3, 4), (label, status, out[:200], err[:200])
    assert len(err) <= LIMIT, (label, len(err))
    assert len(out) <= 2 * LIMIT + 800, (label, len(out))
    assert all(c.isprintable() or c == "\n" for c in err), ascii(err)[:300]
    assert err.count("\n") <= 8, ascii(err)[:300]
    if out.strip().startswith("{"):
        got = json.loads(out)
        one_bounded_line(got, label)
        assert got.get("kind") != RAISED, got
    else:
        assert all(c.isprintable() or c == "\n" for c in out), ascii(out)[:300]
        assert len(out.splitlines()) <= 80
    if status == 2:
        parsed(err)
    else:
        routed(h, json.loads(out) if out.strip().startswith("{") else out, "act." + h)
    assert rig.hash() == before


class _Down:
    def operations(self):
        raise RuntimeError("down")

    def call(self, *a):
        raise RuntimeError("down")


@pytest.mark.parametrize("kind", SERVICE_KINDS)
def test_the_service_named_in_remote_mode_is_shown_quoted_and_bounded(monkeypatch, kind):
    h = HOSTILE[kind]
    out, err = io.StringIO(), io.StringIO()
    spy(monkeypatch)
    with contextlib.redirect_stderr(err):
        cli_main.main(
            ["--service", h, "state", "--json"], environ={}, connect=lambda url: _Down(), out=out
        )
    got = json.loads(out.getvalue())
    one_bounded_line(got, "the client's error")
    assert got["kind"] == RAISED, got
    assert forms.shown(h, forms.NAME_SHOWN) in got["where"], got["where"][:200]
    echoed(h, got)


# ---- a version a caller looked at ---------------------------------------------------------------------


@pytest.fixture(scope="module")
def kept(tmp_path_factory):
    r = Rig(tmp_path_factory.mktemp("looked"))
    assert (
        r.library("surface.snapshot", {"name": "keep1", "justification": "j"})["outcome"]
        == "result"
    )
    return r


@pytest.mark.parametrize("kind", SHOWN)
def test_a_version_looked_at_in_a_return_is_shown_as_one_bounded_line(kept, monkeypatch, kind):
    h = SHOWN[kind]
    before = kept.hash()
    spy(monkeypatch)
    got = kept.library("surface.return", {"name": "keep1", "justification": "j", "looked_at": h})
    assert got["kind"] == "surface:version-moved", got
    one_bounded_line(got, "a version looked at")
    assert total(got) <= TOTAL
    echoed(h, got)
    assert kept.hash() == before


def _revised(tmp_path=None):
    from byoo_surface.layer.memory import MemoryStore
    from byoo_surface.layer.migrate import Carried, Revised

    from byoo.step import TrialCopy

    installed = kind_installed("crates")
    fields = {f.name: getattr(installed, f.name) for f in dataclasses.fields(installed)}
    fields.update(name="crates-b", versions={k: v + "x" for k, v in installed.versions.items()})
    revised = Revised(
        **fields, migrations=lambda state: Carried(TrialCopy(state.stage, dict(state.records)))
    )
    s = surface(installed, revised, bindings=bindings_for("crates", INSTANCE), store=MemoryStore())
    ops.start(s.session(ANA, INSTANCE), "crates", "the first state", SEED["crates"])
    return s


@pytest.mark.parametrize("kind", SHOWN)
def test_a_version_looked_at_in_a_migration_is_shown_as_one_bounded_line(monkeypatch, kind):
    h = SHOWN[kind]
    s = _revised()
    arguments = {"revision": "crates-b", "justification": "j", "looked_at": h}
    spy(monkeypatch)
    got = encode(ops.call(s, ANA, INSTANCE, "surface.migrate", arguments))
    assert got["kind"] == "surface:version-moved", got
    one_bounded_line(got, "a version looked at")
    assert total(got) <= TOTAL
    echoed(h, got)


# ---- the list of the snapshots taken ------------------------------------------------------------------


def test_the_snapshots_listed_in_the_refusal_of_an_unknown_one_are_bounded_as_a_whole(tmp_path):
    r = Rig(tmp_path)
    for i in range(80):
        name = f"s{i:03d}" + "n" * 90
        assert (
            r.library("surface.snapshot", {"name": name, "justification": "j"})["outcome"]
            == "result"
        )
    got = r.library("surface.snapshot-read", {"name": "nosuch"})
    assert got["kind"] == "surface:unknown-snapshot", got
    one_bounded_line(got, "the list of snapshots")
    assert total(got) <= TOTAL


# ---- a name is shown whole to 1000 characters of its written text, then its head and its length --------

WRITTEN = {
    "plain": ("a", 1),
    "newlines": ("\n", 2),
    "direction controls": ("\u202e", 6),
    "an escape": ("\x1b", 4),
}


def _text_of_written_length(unit: str, width: int, written: int) -> str:
    """A text of `unit` characters (each written in `width`), then plain ones, whose written text is exactly
    `written` characters long."""
    n = written // width if width > 1 else 0
    return unit * n + "p" * (written - n * width)


@pytest.mark.parametrize("written", [999, 1000, 1001, 1002])
@pytest.mark.parametrize("label", list(WRITTEN))
def test_a_name_is_shown_whole_up_to_1000_characters_of_its_written_text(label, written):
    unit, width = WRITTEN[label]
    text = _text_of_written_length(unit, width, written)
    got = forms.shown(text, forms.NAME_SHOWN)
    assert got.startswith("`") and len(got) <= LIMIT
    escaped = got.strip("`")
    if written <= forms.NAME_SHOWN:
        assert len(escaped) == written, (label, written, len(escaped))
        assert "(first" not in escaped
    else:
        assert escaped.endswith(f", {len(text)} characters)"), escaped[-60:]
        head, _, _ = escaped.partition("... (first ")
        assert len(head) <= forms.NAME_SHOWN
        assert len(head) > forms.NAME_SHOWN - width
    assert got.isprintable()


@pytest.mark.parametrize("written", [999, 1000, 1001])
def test_a_name_of_a_request_is_shown_whole_up_to_1000_characters_of_its_written_text_in_a_refusal(
    rig, monkeypatch, written
):
    name = _text_of_written_length("\n", 2, written)
    spy(monkeypatch)
    got = rig.library("surface.describe", {"entry": name})
    assert got["kind"] == "surface:not-installed", got
    one_bounded_line(got, "an entry")
    tagged(got, name)
    if written <= forms.NAME_SHOWN:
        assert forms.shown(name, forms.NAME_SHOWN) in got["found"], got["found"][:80]
        assert "(first" not in got["found"]
    else:
        assert f", {len(name)} characters)" in got["found"], got["found"][-80:]


def test_a_name_of_two_hundred_direction_controls_is_shown_as_its_head_and_its_length():
    name = "\u202e" * 200
    got = forms.shown(name, forms.NAME_SHOWN)
    assert got == "`" + "\\u202e" * 166 + "... (first 166 shown, 200 characters)`"


def test_501_newlines_are_shown_as_a_head_and_999_characters_and_a_newline_are_too():
    assert forms.shown("\n" * 501, forms.NAME_SHOWN).endswith(
        "... (first 500 shown, 501 characters)`"
    )
    got = forms.shown("p" * 999 + "\n", forms.NAME_SHOWN)
    assert got == "`" + "p" * 999 + "... (first 999 shown, 1000 characters)`"


def test_the_docstrings_of_the_helper_say_what_it_does_to_a_name():
    sentence = (
        "A refusal shows a name a request gave as one printable line: its text with control and "
        "direction characters written as escapes, whole to 1000 characters of that written text and "
        "then its head and its length, and never more than 4000 characters in all"
    )
    assert sentence in " ".join(forms.__doc__.split())
    for doc in (forms.shown.__doc__, forms.bounded.__doc__):
        flat = " ".join(doc.split())
        assert "written as escapes" in flat and "of that written text" in flat, flat


# ---- an argument of the wrong kind ----------------------------------------------------------------------


def _deep(n: int, kind=dict):
    top = cur = kind()
    for _ in range(n):
        nxt = kind()
        if kind is dict:
            cur["k"] = nxt
        else:
            cur.append(nxt)
        cur = nxt
    return top


WRONG = [
    # (label, operation, arguments, the argument it names, the kind it takes)
    ("describe, entry a mapping", "surface.describe", {"entry": {"a": 1}}, "entry", "text"),
    ("describe, entry a list", "surface.describe", {"entry": ["a\n"]}, "entry", "text"),
    ("describe, entry a number", "surface.describe", {"entry": 12}, "entry", "text"),
    ("attributes, entry a mapping", "surface.attributes", {"entry": {"a": 1}}, "entry", "text"),
    ("start, justification a mapping", "surface.start", {"entry": "crates", "justification": {"a": 1}}, "justification", "text"),
    ("snapshot, name a mapping", "surface.snapshot", {"name": {"a": 1}, "justification": "j"}, "name", "text"),
    ("snapshot, justification a list", "surface.snapshot", {"name": "n", "justification": ["j"]}, "justification", "text"),
    ("snapshot-read, name a list", "surface.snapshot-read", {"name": ["a"]}, "name", "text"),
    ("return, looked_at a mapping", "surface.return", {"name": "n", "justification": "j", "looked_at": {"a": 1}}, "looked_at", "text"),
    ("migrate, revision a mapping", "surface.migrate", {"revision": {"a": 1}, "justification": "j"}, "revision", "text"),
    ("migrate-look, revision a list", "surface.migrate-look", {"revision": [1]}, "revision", "text"),
    ("act, mode a mapping", "act.pack", {"mode": {"a": 1}}, "mode", "text"),
    ("act, trial a mapping", "act.pack", {"mode": "land", "trial": {"a": 1}}, "trial", "handle"),
    ("act, params a text", "act.pack", {"mode": "trial", "params": "s"}, "params", "object"),
    ("act, params a list", "act.pack", {"mode": "trial", "params": ["s"]}, "params", "object"),
    ("act, params a list of pairs", "act.pack", {"mode": "trial", "params": [["a", 1]]}, "params", "object"),
    ("promote, handle a mapping", "surface.promote", {"handle": {"a": 1}}, "handle", "handle"),
    ("promote, attachments a text", "surface.promote", {"handle": "h", "attachments": "s"}, "attachments", "object"),
    ("promote-trial, action a list", "surface.promote-trial", {"action": ["a"], "records": ["x"]}, "action", "text"),
    ("promote-trial, records a text", "surface.promote-trial", {"action": "pack", "records": "s"}, "records", "list"),
    ("promote-trial, records of mappings", "surface.promote-trial", {"action": "pack", "records": [{}]}, "records", "text"),
    ("promote-trial, records of numbers", "surface.promote-trial", {"action": "pack", "records": [1]}, "records", "text"),
    ("bulk-land, handles a text", "surface.bulk-land", {"handles": "s"}, "handles", "list"),
    ("bulk-land, handles of mappings", "surface.bulk-land", {"handles": [{}]}, "handles", "text"),
    ("bulk-land, handles of numbers", "surface.bulk-land", {"handles": [1]}, "handles", "text"),
    ("bulk-land, attachments of texts", "surface.bulk-land", {"handles": ["x"], "attachments": ["s"]}, "attachments", "object"),
    ("bulk-trial, candidates a text", "surface.bulk-trial", {"candidates": "s"}, "candidates", "list"),
    ("bulk-trial, candidates of numbers", "surface.bulk-trial", {"candidates": [1]}, "candidates", "object"),
    ("signoff, action a list", "surface.signoff", {"action": ["a"]}, "action", "text"),
    ("signoff, batch a text", "surface.signoff", {"action": "pack", "batch": "s"}, "batch", "list"),
    ("signoff, batch of mappings", "surface.signoff", {"action": "pack", "batch": [{}]}, "batch", "text"),
    ("signoff, attachments a text", "surface.signoff", {"action": "pack", "attachments": "s"}, "attachments", "object"),
]  # fmt: skip


@pytest.mark.parametrize("label, name, arguments, argument, kind", WRONG, ids=[c[0] for c in WRONG])
def test_an_argument_of_the_wrong_kind_is_refused_naming_it_and_the_kind_it_takes(
    rig, label, name, arguments, argument, kind
):
    before = rig.hash()
    got = rig.library(name, arguments)
    assert got["outcome"] == "error", got
    assert got["kind"] == "surface:bad-arguments", got
    assert f"`{argument}`" in got["found"], got["found"]
    assert kind in got["found"], got["found"]
    assert "Error" not in got["found"] and "dictionary update" not in got["found"], got["found"]
    one_bounded_line(got, label)
    assert rig.hash() == before


def test_each_argument_of_the_wrong_kind_is_refused_by_the_dispatcher_s_one_check_of_kinds(
    rig, monkeypatch
):
    check, refused = ops._kinds, []

    def spy(arguments, spec):
        try:
            check(arguments, spec)
        except Stop:
            refused.append(spec)
            raise

    monkeypatch.setattr(ops, "_kinds", spy)
    for label, name, arguments, _argument, _kind in WRONG:
        refused.clear()
        rig.library(name, arguments)
        assert refused, f"{label}: not refused by `_kinds`"


@pytest.mark.parametrize("depth", [501, 5000, 100_000])
@pytest.mark.parametrize("shape", [dict, list])
def test_an_argument_nested_without_end_is_refused_naming_it(rig, depth, shape):
    deep = _deep(depth, shape)
    before = rig.hash()
    for name, arguments, argument in (
        ("surface.bulk-trial", {"candidates": [deep] if shape is dict else deep}, "candidates"),
        ("surface.describe", {"entry": deep}, "entry"),
        ("act.pack", {"mode": "trial", "params": deep}, "params"),
    ):
        got = rig.library(name, arguments)
        assert got["kind"] == "surface:bad-arguments", (name, got)
        assert f"`{argument}`" in got["found"], got["found"]
        assert "levels" in got["found"], got["found"]
        one_bounded_line(got, name)
    assert rig.hash() == before


def test_an_argument_that_is_cyclic_is_refused_naming_it(rig):
    cyclic: dict = {}
    cyclic["a"] = cyclic
    got = rig.library("act.pack", {"mode": "trial", "params": cyclic})
    assert got["kind"] == "surface:bad-arguments", got
    assert "`params`" in got["found"], got


@pytest.mark.parametrize("given", [["a\nb"], "a\nb", 5, [["a", 1]], ("a",), b"a"])
def test_arguments_that_are_no_object_are_refused_in_one_line(rig, given):
    got = encode(ops.call(rig.surface, ANA, INSTANCE, "surface.state", given))
    assert got["kind"] == "surface:bad-arguments", got
    assert "arguments" in got["found"], got
    one_bounded_line(got, "arguments that are no object")


@pytest.mark.parametrize("key", [1, None, ("a", "\n"), b"a\x1b"])
def test_an_argument_key_that_is_no_text_is_refused_in_one_line(rig, key):
    got = rig.library("surface.state", {key: 1})
    assert got["kind"] == "surface:bad-arguments", got
    one_bounded_line(got, "an argument key")


def test_a_candidate_nested_just_under_the_bound_is_shown_as_one_bounded_line(rig):
    got = rig.library("surface.bulk-trial", {"candidates": [{"x": _deep(400)}]})
    assert got["kind"] == "surface:bad-arguments", got
    one_bounded_line(got, "a candidate")


# ---- a handle a request gives is not echoed ------------------------------------------------------------

HANDLE_TAIL = 16
"""The last characters of a handle by which a place that echoes any piece of its end is told."""
HANDLES = [
    ("a promotion kept under no handle", "surface.promote", lambda h: {"handle": h}),
    ("a set of handles no trial is kept under", "surface.bulk-land", lambda h: {"handles": [h]}),
    ("a trial no handle names", "act.pack", lambda h: {"mode": "land", "trial": h}),
]


@pytest.mark.parametrize("kind", SHOWN)
@pytest.mark.parametrize("label, name, arguments", HANDLES, ids=[c[0] for c in HANDLES])
def test_a_handle_no_trial_is_kept_under_is_not_echoed(rig, label, name, arguments, kind):
    h = SHOWN[kind]
    before = rig.hash()
    got = rig.library(name, arguments(h))
    refused(got, label)
    assert got["kind"] == "surface:unknown-trial", got
    shown = forms.shown(h[:20], forms.NAME_SHOWN)[1:-1]
    tail = h[
        -HANDLE_TAIL:
    ]  # the combined text's last letters: a piece of it from anywhere but its start
    for text in strings(got):
        assert h not in text and shown not in text and tail not in text, (label, text[:100])
    assert rig.hash() == before


# ---- what a change made outside shows of a name: its head and its length -------------------------------


def test_a_tag_added_outside_is_shown_with_a_head_of_its_name_and_its_length(tmp_path):
    from byoo_surface.stores import git as gitstore

    s, instance = _started(tmp_path)
    repo = s.store.repository(instance)
    first = s.store.history(instance)[0].version
    name = "t" * 250
    env = probes_kit._env(tmp_path)
    probes_kit._git(
        env, f"--git-dir={repo.path}", "update-ref", gitstore.SNAPSHOT_REF + name, first
    )
    got = ops.state(s.session(ANA, instance))
    assert isinstance(got, SurfaceError) and got.kind == "surface:outside-change", got
    assert f"`{'t' * 200}... (first 200 shown, 250 characters)` added outside" in got.found
    one_bounded_line(encode(got), "a tag added outside")


def test_a_path_made_outside_is_shown_with_a_head_of_it_and_its_length(tmp_path, monkeypatch):
    got, _, _ = _outside(tmp_path, monkeypatch, _record("d" * 4030 + ".json"))
    head = "records/" + "d" * 192
    assert f"record file {head}... (first 200 shown, 4043 characters) added" in got.found, (
        got.found[:300]
    )
    assert any("(first 200 shown, 4043 characters)" in x for x in encode(got)["detail"]["changes"])


def test_a_file_of_the_local_copy_edited_outside_is_shown_with_a_head_and_its_length(tmp_path):
    s = surface(
        kind_installed("crates"),
        bindings=bindings_for("crates", INSTANCE),
        store=GitStore(tmp_path / "repos", checkout=tmp_path / "copy"),
    )
    got = ops.start(s.session(ANA, INSTANCE), "crates", "the first state", SEED["crates"])
    assert type(got).__name__ == "Admitted", got
    name = "e" * 250 + ".json"
    (s.store.checkout_dir(INSTANCE) / "form" / name).write_text("{}")
    got = ops.state(s.session(ANA, INSTANCE))
    assert isinstance(got, SurfaceError) and got.kind == "surface:outside-change", got
    head = "form/" + "e" * 195
    assert f"file {head}... (first 200 shown, 260 characters) was edited" in got.found, got.found
    one_bounded_line(encode(got), "an edited file")


def test_the_brief_of_a_change_shows_every_field_as_one_bounded_line():
    from byoo_surface.stores.outside import Change

    h = "x" * 10**6
    n = "a\nb\x1b" * 5000
    change = Change(
        h,
        n,
        (h, n) * 20,
        ((h, n),) * 30,
        (("added", h), (n, n)) * 20,
        ((h, "moved", h, None), (n, "added", None, n)) * 20,
        (h, n) * 20,
    )
    brief = change.brief()
    one_bounded_line(brief, "the brief of a change")
    assert total(brief) <= 24_000, total(brief)
    for key in ("changes", "commits", "records", "tags", "edited"):
        assert len(brief[key]) == 11, (key, len(brief[key]))
        assert brief[key][-1].startswith("and "), brief[key][-1]


# ---- a promotion of working material that a record's own name makes hostile -----------------------------


@pytest.mark.parametrize("kind", KINDS)
def test_a_working_record_with_a_hostile_name_is_shown_quoted_and_bounded_in_a_promotion(
    monkeypatch, kind
):
    from byoo_surface.layer import promote
    from sets_kit import scrap, seed, started

    h = HOSTILE[kind]

    def hostile_seed():
        got = seed()
        records = dict(got.records)
        records[h] = records.pop("s2")
        records["s2"] = scrap(weight=1, status="fair")
        return dataclasses.replace(got, records=records)

    s, instance = started(seeds={"sets": hostile_seed})
    direct = ops.act(s.session(ANA, instance), "lift", "trial", params={"records": ["s1", h]})
    assert isinstance(direct, ops.Tried), direct
    name, key = forms.shown(h, forms.NAME_SHOWN), forms.bounded(h)
    spy(monkeypatch)
    got = promote.land(s.session(ANA, instance), direct.handle, {"stamp": "Ana stamps"})
    assert isinstance(got, SurfaceError) and got.kind == promote.WORKING, got
    encoded = encode(got)
    one_bounded_line(encoded, "a promotion of working material")
    found = encoded["found"].replace(TAG, "")  # the text without the marks the spy put
    assert found.startswith(name + ": a rough scrap"), found[:80]
    assert [k.replace(TAG, "") for k in encoded["detail"]] == [key]
    echoed(h, encoded)


@pytest.mark.parametrize("kind", KINDS)
def test_the_memory_store_shows_an_instance_whose_version_moved_quoted_and_bounded(
    monkeypatch, kind
):
    from byoo_surface.layer.memory import MemoryStore
    from byoo_surface.layer.store import Intent, VersionMoved

    h = HOSTILE[kind]
    store = MemoryStore()
    s = surface(kind_installed("crates"), bindings=bindings_for("crates", h), store=store)
    got = ops.start(s.session(ANA, h), "crates", "the first state", SEED["crates"])
    assert type(got).__name__ == "Admitted", got
    spy(monkeypatch)
    for write in (
        lambda: store._write(h, "0" * 12, None, (), None, Intent()),
        lambda: store._write_whole(h, "0" * 12, None, (), (), Intent()),
    ):  # a write pinned at a version that is gone
        with pytest.raises(VersionMoved) as moved:
            write()
        text = str(moved.value)
        one_bounded_line(text, "a version that moved")
        assert text.startswith(f"instance {forms.shown(h, forms.NAME_SHOWN)} is at "), text[:80]
        echoed(h, text)


# ---- the root of a store that takes no limits; the entry named to the MCP service ----------------------


class _NoLimits:
    """A store that takes no read limits."""


@pytest.mark.parametrize("kind", ARGV_KINDS)
def test_the_root_of_a_store_that_takes_no_limits_is_shown_quoted_and_bounded(monkeypatch, kind):
    h = HOSTILE[kind]
    spy(monkeypatch)
    out, err = io.StringIO(), io.StringIO()
    environ = {
        "BYOO_SURFACE_INSTALLED": "surface_kit:CRATES",
        "BYOO_SURFACE_INSTANCE": "i",
        "BYOO_SURFACE_FILE_BYTES": "10",
    }
    with contextlib.redirect_stderr(err):
        status = cli_main.main(
            ["--store", h, "surface", "state", "--json"],
            environ=environ,
            open_store=lambda root: _NoLimits(),
            out=out,
        )
    assert status in (2, 3, 4), (status, out.getvalue()[:200], err.getvalue()[:200])
    got = json.loads(out.getvalue())
    refused(got, "the root of a store")
    assert forms.shown(h, forms.NAME_SHOWN) in got["where"], got["where"][:120]
    echoed(h, got)


@pytest.mark.parametrize("kind", KINDS)
def test_the_instance_and_the_entry_a_service_is_named_with_are_shown_quoted_and_bounded(
    tmp_path, monkeypatch, kind
):
    from byoo_surface.mcp.server import Service

    h = HOSTILE[kind]
    s = surface(
        kind_installed("crates"),
        bindings=bindings_for("crates", h),
        store=GitStore(tmp_path / "repos"),
    )
    got = ops.start(s.session(ANA, h), "crates", "the first state", SEED["crates"])
    assert type(got).__name__ == "Admitted", got
    spy(monkeypatch)
    with pytest.raises(ValueError) as raised:
        Service(s, h, "other")
    one_bounded_line(str(raised.value), "a service named with another entry")
    assert str(raised.value).startswith(
        f"instance {forms.shown(h, forms.NAME_SHOWN)} runs under "
    ), str(raised.value)[:100]
    echoed(h, str(raised.value))


@pytest.mark.parametrize("kind", KINDS)
def test_the_name_an_instance_was_started_under_is_shown_quoted_and_bounded(
    tmp_path, monkeypatch, kind
):
    from byoo_surface.mcp.server import Service

    h = HOSTILE[kind]
    installed = dataclasses.replace(kind_installed("crates"), name=h)
    s = surface(
        installed,
        bindings=bindings_for("crates", INSTANCE),
        store=GitStore(tmp_path / "repos"),
    )
    got = ops.start(s.session(ANA, INSTANCE), h, "the first state", SEED["crates"])
    assert type(got).__name__ == "Admitted", got
    spy(monkeypatch)
    with pytest.raises(ValueError) as raised:
        Service(s, INSTANCE, "other")
    one_bounded_line(str(raised.value), "an entry an instance runs under")
    assert f"runs under {forms.shown(h, forms.NAME_SHOWN)}, not " in str(raised.value)
    echoed(h, str(raised.value))


# ---- a version a snapshot is taken at; an optional argument given as none -------------------------------


@pytest.mark.parametrize("kind", SHOWN)
def test_a_version_given_to_take_a_snapshot_at_is_shown_as_one_bounded_line(monkeypatch, kind):
    from byoo_surface.layer import snapshot as snap
    from byoo_surface.layer.refusals import Stop

    h = SHOWN[kind]
    s = _revised()
    session = s.session(ANA, INSTANCE)
    spy(monkeypatch)
    with pytest.raises(Stop) as stopped:
        snap.take(session, session.entry(), "keep", "j", at_version=h)
    got = encode(stopped.value.error)
    assert got["kind"] == "surface:version-moved", got
    one_bounded_line(got, "a version a snapshot is taken at")
    assert total(got) <= TOTAL
    echoed(h, got)


@pytest.mark.parametrize(
    "name, arguments",
    [
        ("surface.return", {"name": "nosuch", "justification": "j", "looked_at": None}),
        ("surface.start", {"entry": "nosuch", "justification": "j", "seed": None}),
    ],
)
def test_an_optional_argument_given_as_none_is_taken_as_not_given(rig, name, arguments):
    got = rig.library(name, arguments)
    assert got["kind"] != "surface:bad-arguments", got  # (the pairing's own code may still raise)


def test_params_given_as_none_is_taken_as_not_given_and_the_member_the_action_reads_is_named(rig):
    """`params` as none is `params` left out: the refusal names the member the action reads and the request
    did not hold (`crate`), not the argument `params` as the wrong kind of value."""
    got = rig.library("act.pack", {"mode": "trial", "params": None, "trial": None})
    assert got["kind"] == "surface:bad-arguments", got
    member = f"`{forms.shown('crate', forms.NAME_SHOWN)}`"  # the member named as the surface shows a name
    assert got["found"] == f"required parameter missing: {member} of `params`", got


def test_an_argument_that_shares_its_parts_over_sixty_levels_is_refused_at_once(rig):
    import threading

    shared: list = []
    for _ in range(60):
        shared = [shared, shared]  # 2**60 paths through sixty levels
    answered: list = []
    worker = threading.Thread(
        target=lambda: answered.append(rig.library("surface.describe", {"entry": shared})),
        daemon=True,
    )
    worker.start()
    worker.join(timeout=30)
    assert not worker.is_alive(), "the walk of an argument that shares its parts does not end"
    got = answered[0]
    assert got["kind"] == "surface:bad-arguments", got
    assert "`entry`" in got["found"], got["found"]


# ---- the read limits an environment gives, on the MCP entry and the command line ------------------------

LIMIT_VALUES = {
    "a million characters": "9" * 10**6 + "x",
    "a newline": "1\n2",
    "an escape": "\x1b[31m1",
    "direction controls": "1\u202e2",
}


@pytest.mark.parametrize("label", list(LIMIT_VALUES))
@pytest.mark.parametrize("variable", list(LIMIT_VARIABLES.values()))
def test_a_bad_read_limit_stops_the_mcp_entry_with_one_bounded_line(
    rig, monkeypatch, variable, label
):
    from byoo_surface.mcp import __main__ as entry

    spy(monkeypatch)
    with pytest.raises(SystemExit) as exited:
        entry.store_limits(rig.surface, {variable: LIMIT_VALUES[label]})
    one_bounded_line(str(exited.value.code), "the entry's limit refusal")
    assert variable in str(exited.value.code)
    tagged(str(exited.value.code), LIMIT_VALUES[label])


@pytest.mark.parametrize("label", list(LIMIT_VALUES))
@pytest.mark.parametrize("variable", list(LIMIT_VARIABLES.values()))
def test_a_bad_read_limit_is_refused_on_the_command_line_as_one_bounded_line(
    monkeypatch, variable, label
):
    out, err = io.StringIO(), io.StringIO()
    spy(monkeypatch)
    environ = {
        "BYOO_SURFACE_INSTALLED": "surface_kit:CRATES",
        "BYOO_SURFACE_INSTANCE": "i",
        variable: LIMIT_VALUES[label],
    }
    with contextlib.redirect_stderr(err):
        cli_main.main(
            ["surface", "state", "--json"], environ=environ, open_store=lambda root: None, out=out
        )
    got = json.loads(out.getvalue())
    refused(got, "the command line's limit refusal")
    assert variable in got["found"]
    tagged(got, LIMIT_VALUES[label])


# ---- a ref lock the store finds held, with the path of the store's root in it ---------------------------


@pytest.mark.parametrize("kind", ["escape", "bidi", "million", "newline"])
def test_a_ref_lock_a_store_finds_held_is_shown_as_one_bounded_line(monkeypatch, kind):
    from pathlib import Path

    from byoo_surface.stores import git as gitstore

    lock = (
        Path("/ROOT-7f3a")
        / (HOSTILE[kind][:900] * (900 // len(HOSTILE[kind][:900]) or 1))
        / "state.lock"
    )
    spy(monkeypatch)
    got = encode(gitstore._locked(lock, 1.5).error)
    one_bounded_line(got, "a held ref lock")
    tagged(got, str(lock))
    assert got["found"].count("ROOT-7f3a") == 1, got["found"][:120]
    assert "ROOT-7f3a" in got["detail"]["lock"], got["detail"]


# ---- the operator's references (the module that reads them is the operator's, not the entry point's) ----


@pytest.mark.parametrize("kind", SHOWN)
def test_the_operator_s_reference_is_shown_once_by_the_name_rule(monkeypatch, kind):
    from byoo_surface.mcp import operator
    from byoo_surface.mcp.settings import SettingsError

    h = SHOWN[kind]
    spy(monkeypatch)
    with pytest.raises(SettingsError) as raised:
        operator.named(h)
    text = str(raised.value)
    one_bounded_line(text, "a reference")
    assert text.endswith(forms.shown(h, forms.NAME_SHOWN)), text[-200:]
    assert text.count("MODULE:ATTRIBUTE") == 1
    echoed(h, text)


# ---- a URL or a host the operator's settings carry, at the functions that refuse it --------------------

OPERATOR_TEXTS = {
    "million": "x" * 10**6,
    "newline": "a\nb",
    "escape": "a\x1b[31mb\x1b]0;t\x07c",
    "bidi": "a\u202eb\u2066c\u200fd",
    "word": "w" * 4000,
}
"""What a setting could hold: a refusal that names it shows it once, as one printable line of its own bound."""

_DRIVER = """
import json, sys
from byoo_surface import forms
kind, which, tag = sys.argv[1], sys.argv[2], sys.argv[3]
texts = json.loads(sys.stdin.read())
text = texts[kind]
written = forms._bounded
forms._bounded = lambda text, *a, **k: tag + written(text, *a, **k)  # the spy of `spy`, in the child
try:
    if which == "url":
        from byoo_surface.mcp import oidc
        oidc.fetch_json(text)
    else:
        from byoo_surface.mcp import sdk
        sdk.bindable(text, 0)
except BaseException as exc:
    print(json.dumps({"type": type(exc).__name__, "text": str(exc)}))
else:
    print(json.dumps({"type": None, "text": ""}))
"""


def _refusal(kind, which):
    got = run_child(_DRIVER, args=[kind, which, TAG], input=json.dumps(SHOWN), timeout=10)
    assert got.outcome == "ok", got.stderr[-500:]
    # the one JSON line is the whole of the output, as when the output was read whole
    assert "\n" not in got.stdout.strip(), got.stderr[-500:]
    return got.data


@pytest.mark.parametrize("kind", SHOWN)
def test_a_url_the_key_set_fetch_refuses_is_shown_by_the_name_rule(monkeypatch, kind):
    got = _refusal(kind, "url")
    spy(monkeypatch)
    assert got["type"] == "ValueError", got
    one_bounded_line(got["text"], "a key-set URL")
    assert got["text"].endswith(forms.shown(SHOWN[kind], forms.NAME_SHOWN)), got["text"][-200:]
    echoed(SHOWN[kind], got["text"])


@pytest.mark.parametrize("kind", SHOWN)
def test_a_host_the_bind_check_refuses_is_shown_by_the_name_rule(monkeypatch, kind):
    got = _refusal(kind, "host")
    spy(monkeypatch)
    assert got["type"] == "Unbindable", got
    one_bounded_line(got["text"], "a bind host")
    assert got["text"].startswith(forms.shown(SHOWN[kind], forms.NAME_SHOWN)), got["text"][:200]
    echoed(SHOWN[kind], got["text"])


@pytest.mark.parametrize("kind", ["million", "newline", "escape", "bidi", "word"])
def test_the_empty_folder_refusal_shows_a_hostile_module_name_as_one_bounded_line(kind, tmp_path):
    """A reference whose module cannot be found while the working directory is empty: its name is still one line."""
    code = (
        "import json, sys\n"
        "from byoo_surface.mcp import lines, operator\n"
        "line = lines.one_line\n"
        "lines.one_line = lambda text, *a, **k: sys.argv[1] + line(text, *a, **k)\n"  # the formatter, tagged
        "text = json.loads(sys.stdin.read())\n"
        "try:\n"
        "    operator.named(text + ':a')\n"
        "except Exception as exc:\n"
        "    print(json.dumps({'type': type(exc).__name__, 'text': str(exc)}))\n"
    )
    folder = tmp_path / "mounted"
    folder.mkdir()
    got = run_child(
        code, args=[TAG], input=json.dumps(OPERATOR_TEXTS[kind]), timeout=10, cwd=folder
    )
    assert got.outcome == "ok", got.stderr[-500:]
    # the one JSON line is the whole of the output, as when the output was read whole
    assert "\n" not in got.stdout.strip(), got.stderr[-500:]
    said = got.data
    assert said["type"] == "SettingsError", said
    one_bounded_line(said["text"], "the empty-folder refusal")
    assert "is empty" in said["text"] or "MODULE:ATTRIBUTE" in said["text"], said["text"][:200]
    echoed(OPERATOR_TEXTS[kind], said["text"])


def _shared():
    part = [0]
    for _ in range(20):
        part = [part, part]
    return part


@pytest.mark.parametrize("kind", ["million", "newline", "escape", "bidi", "word"])
def test_the_session_request_shows_an_action_name_by_the_name_rule_when_a_value_shares_parts(
    rig, monkeypatch, kind
):
    h = OPERATOR_TEXTS[kind]
    where = f"action {forms.shown(h, forms.NAME_SHOWN)}"
    spy(monkeypatch)
    with pytest.raises(Stop) as raised:
        rig.surface.session(ANA, INSTANCE).request(h, {}, {"p": _shared()})
    one_bounded_line(encode(raised.value.error), "an action name")
    assert raised.value.error.where.replace(TAG, "") == where, raised.value.error.where[:200]
    echoed(h, encode(raised.value.error))
