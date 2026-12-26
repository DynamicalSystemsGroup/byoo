"""A refusal never echoes a caller's text unbounded or unescaped (hosted-surface hostile input).

Every place the layer, the MCP adapter and the command line put a caller-supplied value into a refusal's
text (an operation name, an argument key, an entry, an instance, a snapshot name, a mode, an action, a
record, a candidate, a revision, an identity's issuer, subject and client, the text an exception carries)
shows it as `forms.shown` does: one printable line, at most 4000 characters in all, a text longer than the
head it shows by that head and its length. A table of the requests that reach those places runs each with
one combined hostile text (10^6 characters after a newline, an escape, a NUL, bidirectional controls, a lone
surrogate and more) and one printable astral text through the library, the MCP tool path and the command
line: every string in the outcome (keys and values) is one bounded printable line, a site that echoes the
text gave it to the surface's formatter, no exception is raised raw, and the repository is byte for byte as
it was. The full set of hostile texts runs once at the formatter (`test_forms_shown_hostile_grid`); a case
where a site accepts its text keeps every one of the seven texts it had.

A second test enumerates the producers of a refusal in the layer, the MCP adapter, the command line and the
stores, and fails when one puts a value into its text that is not shown through the helper and is not on the
register of values the pairing or the operator declares.
"""

from __future__ import annotations

import ast
import contextlib
import dataclasses
import io
import json
import os
import re
from pathlib import Path

import pytest
from byoo_surface import forms
from byoo_surface.cli import main as cli_main
from byoo_surface.layer import operations as ops
from byoo_surface.layer.identity import LOCAL, Binding, Claim
from byoo_surface.layer.refusals import RAISED, SurfaceError, encode
from byoo_surface.mcp import sdk
from byoo_surface.mcp.server import Service
from byoo_surface.stores.git import GitStore
from entries_kit import crate
from probes_kit import tree_hash
from support.hostile import (
    HOSTILE_TEXTS,
    TAG,
    bypassed,
    combined,
    formatter_spy,
    shown_through_formatter,
)
from surface_kit import ANA, ISSUER, ROLES, SEED, bindings_for, kind_installed, surface

from byoo.shown import plain_text

LIMIT = 4000
INSTANCE = "echo-1"
FRESH = "fresh-1"
"""An instance bound and never started: the starts are refused before anything is written."""

NAMED = {
    **{k: HOSTILE_TEXTS[k] for k in ("million", "newline", "escape", "nul")},
    "bidi": "a\u202eb\u2066c\u200fd",
    **{k: HOSTILE_TEXTS[k] for k in ("surrogate", "word")},
}
"""The seven hostile texts by the ids this file gives them ("bidi" is its own: other direction controls than the
shared one). A case where a site accepts its text (an instance a start admits, an option the command line takes
and refuses for another reason) runs all seven: such a case is never pruned."""
HOSTILE = {"combined": combined(), "astral": HOSTILE_TEXTS["astral"]}
"""What a site that shows a caller's text runs: one text holding every hostile part, and a printable one shown
unchanged."""
KINDS = list(HOSTILE)
ARGV = {**HOSTILE, "combined": combined("nul")}
"""A process argument cannot hold a NUL."""
ARGV_KINDS = list(ARGV)
FILE_NAMES = {**HOSTILE, "combined": combined("nul", "surrogate")}
"""A file name holds neither a NUL nor a lone surrogate."""
STORE_KINDS = [k for k in NAMED if k != "bidi"]
"""A name git holds as a ref name is not refused by the store (the layer's name rule refuses it first). The store
keeps the six: each reaches a check of its own (a NUL, a part too long, a name `git check-ref-format` refuses)
that the combined text, refused at its lone surrogate first, does not."""
TEXTS = list(dict.fromkeys([*HOSTILE.values(), *ARGV.values()]))
"""The texts a request names an instance by: each is bound, and never started."""
SRC = Path(__file__).resolve().parents[2] / "packages" / "byoo-surface" / "src" / "byoo_surface"


# ---- the table: a request that reaches an echo, per hostile value h --------------------------------------
# (label, operation, arguments(h), the command line's argv(h) or None, instance(h) or None)

CASES = [
    ("unknown operation", lambda h: h, lambda h: {}, lambda h: ["surface", h], None),
    ("extra argument key", lambda h: "surface.state", lambda h: {h: 1},
     lambda h: ["state", "--argument", f"{h}=1"], None),
    ("extra key beside a required one", lambda h: "surface.describe",
     lambda h: {"entry": "crates", h: 1}, lambda h: ["describe", "--entry", "crates", "--argument", f"{h}=1"], None),
    ("describe an unknown entry", lambda h: "surface.describe", lambda h: {"entry": h},
     lambda h: ["describe", "--entry", h], None),
    ("attributes of an unknown entry", lambda h: "surface.attributes", lambda h: {"entry": h},
     lambda h: ["attributes", "--entry", h], None),
    ("start an unknown entry", lambda h: "surface.start",
     lambda h: {"entry": h, "justification": "j"}, lambda h: ["start", "--entry", h, "--justification", "j"], lambda h: FRESH),
    ("start an unknown seed", lambda h: "surface.start",
     lambda h: {"entry": "crates", "justification": "j", "seed": h},
     lambda h: ["start", "--entry", "crates", "--justification", "j", "--seed", h], lambda h: FRESH),
    ("snapshot a bad name", lambda h: "surface.snapshot", lambda h: {"name": h, "justification": "j"},
     lambda h: ["snapshot", "--name", h, "--justification", "j"], None),
    ("read an unknown snapshot", lambda h: "surface.snapshot-read", lambda h: {"name": h},
     lambda h: ["snapshot-read", "--name", h], None),
    ("return to an unknown snapshot", lambda h: "surface.return",
     lambda h: {"name": h, "justification": "j"}, lambda h: ["return", "--name", h, "--justification", "j"], None),
    ("an unknown instance", lambda h: "surface.state", lambda h: {}, lambda h: ["state"], lambda h: h),
    # (the starts name an instance bound and never started)
    ("a mode that is none", lambda h: "act.pack", lambda h: {"mode": h},
     lambda h: ["act", "pack", "--mode", h], None),
    ("an argument key an action does not declare", lambda h: "act.pack",
     lambda h: {"mode": "land", h: 1}, lambda h: ["act", "pack", "--mode", "land", "--argument", f"{h}=1"], None),
    ("candidates that are no list", lambda h: "surface.bulk-trial", lambda h: {"candidates": h},
     lambda h: ["bulk-trial", "--candidates", json.dumps(h)], None),
    ("a candidate that is no object", lambda h: "surface.bulk-trial", lambda h: {"candidates": [h]},
     lambda h: ["bulk-trial", "--candidates", json.dumps([h])], None),
    ("a candidate of a bad shape", lambda h: "surface.bulk-trial", lambda h: {"candidates": [{h: h}]},
     lambda h: ["bulk-trial", "--candidates", json.dumps([{h: h}])], None),
    ("an unknown revision to look at", lambda h: "surface.migrate-look", lambda h: {"revision": h},
     lambda h: ["migrate-look", "--revision", h], None),
    ("an unknown revision to migrate to", lambda h: "surface.migrate",
     lambda h: {"revision": h, "justification": "j"}, lambda h: ["migrate", "--revision", h, "--justification", "j"], None),
    # (a handle no trial is kept under is not echoed at all: `test_echo_bounded_more` asserts that, and
    # these two requests, which echo no request text, are not in this table: they could not fail here)
    ("an attachment key an action does not declare", lambda h: "act.load_all",
     lambda h: {"mode": "land", h: 1}, lambda h: ["act", "load_all", "--mode", "land", "--argument", f"{h}=1"], None),
]  # fmt: skip

CLAIMS = [
    ("an issuer with no binding", lambda h: Claim(h, "ana", "ana-client")),
    ("a subject with no binding", lambda h: Claim(ISSUER, h, "ana-client")),
    ("a client the binding does not allow", lambda h: Claim(ISSUER, "ana", h)),
    ("an issuer, subject and client at once", lambda h: Claim(h, h, h)),
]


class Rig:
    """One git-held instance of the synthetic pairing, started, with its surfaces."""

    def __init__(self, root: Path):
        self.root = root
        self.store = GitStore(root / "store")
        hostile = [b for h in TEXTS for b in bindings_for("crates", h)]
        self.surface = surface(
            kind_installed("crates"),
            bindings=[*bindings_for("crates", INSTANCE), *bindings_for("crates", FRESH), *hostile],
            store=self.store,
        )
        got = ops.start(
            self.surface.session(ANA, INSTANCE), "crates", "the first state", SEED["crates"]
        )
        assert type(got).__name__ == "Admitted", got
        names = [INSTANCE, FRESH, *TEXTS]
        self.local = surface(
            kind_installed("crates"),
            bindings=[
                Binding(n, LOCAL, s, actor=s.capitalize(), role=r)
                for n in names
                for s, r in zip(("ana", "bo", "bot"), ROLES["crates"], strict=True)
            ],
            store=self.store,
        )

    def hash(self) -> str:
        return tree_hash(self.root / "store")

    def library(self, name, arguments, instance=None, claim=ANA):
        return encode(ops.call(self.surface, claim, instance or INSTANCE, name, arguments))

    def mcp(self, name, arguments, claim=ANA, instance=None):
        service = Service(
            self.surface,
            instance or INSTANCE,
            "crates" if instance else None,
            identity=lambda _b: claim,
        )
        return sdk.memory_remote(service.server()).call(name, arguments)

    def cli(self, argv, instance=None):
        out, err = io.StringIO(), io.StringIO()
        head = ["--instance", instance or INSTANCE, "--actor", "ana"]
        with contextlib.redirect_stderr(err):
            status = cli_main.main(
                [*head, *argv, "--json"],
                environ={},
                build=lambda config, open_store: self.local,
                out=out,
            )
        return status, out.getvalue(), err.getvalue()


@pytest.fixture(scope="module")
def rig(tmp_path_factory):
    return Rig(tmp_path_factory.mktemp("echo"))


def strings(value):
    """Every string in `value`, keys and values, however deep."""
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for k, v in value.items():
            yield from strings(k)
            yield from strings(v)
    elif isinstance(value, list | tuple):
        for v in value:
            yield from strings(v)


def nested_keys(value, depth=0):
    """The keys of the mappings that lie inside another value (not the argument object's own)."""
    if isinstance(value, dict):
        for k, v in value.items():
            if depth:
                yield k
            yield from nested_keys(v, depth + 1)
    elif isinstance(value, list | tuple):
        for v in value:
            yield from nested_keys(v, depth + 1)


_SURROGATE = forms.bounded("\ud800")


def sent(h):
    """`h` as the tool path delivers an argument: the SDK writes a lone surrogate as UTF-8 and reads each of its
    bytes back as a replacement character (an operation's name keeps it)."""
    return h.encode("utf-8", "surrogatepass").decode("utf-8", "replace")


def refused_on_the_wire(arguments) -> bool:
    """The SDK's client cannot encode a lone surrogate in a key inside a value: it raises, and nothing is sent."""
    return any(isinstance(k, str) and "\ud800" in k for k in nested_keys(arguments))


def one_bounded_line(encoded, what):
    for text in strings(encoded):
        assert len(text) <= LIMIT, (what, len(text), text[:80])
        assert text.isprintable(), (what, ascii(text)[:200])


def refused(encoded, what):
    assert encoded["outcome"] in ("error", "refused"), (what, str(encoded)[:300])
    one_bounded_line(encoded, what)


_BOUNDED = forms._bounded
"""The surface formatter's writer, read before any spy takes its place: `shown`, `bounded` and `fitted` each
write a text by it, and the code under test reaches it through the module, whatever name it imported."""


HEAD = 64
"""The first characters of a caller's text by which a place where the platform wrote it is told."""
PLATFORM = re.compile(r"\w+Error: ")
"""An exception's message as a refusal quotes it: its class's name, then its text."""


def spy(monkeypatch):
    """From now on each formatter puts `TAG` before every text it writes: the shared one (`formatter_spy`) and
    the surface's, at `forms._bounded`."""
    formatter_spy(monkeypatch)
    monkeypatch.setattr(forms, "_bounded", lambda text, *a, **k: TAG + _BOUNDED(text, *a, **k))


def routed(h, outcome, *made, whole=None):
    """Every place of `outcome` that echoes `h` shows it only as a formatter wrote it, right after `TAG`
    (`bypassed`); returns how many places show it so (`shown_through_formatter`). A text that does not end in a
    long run of one plain letter, by which the catalogue finds its traces, is checked by the combined text of the
    same site instead. `made` are texts a site makes of `h` and shows whole (a group's operation name, a folder
    beside a root): a place may show any of them. A place where the platform wrote the text in an exception's message, as `repr` writes it
    (a file name too long), shows the formatter's `TAG` between the exception's name and that text. `whole` is
    a value a site shows by `plain_text`, holding none of `h` (a candidate of a bad shape): some place shows that
    text right after `TAG`."""
    platform = repr(h[:HEAD])[:-1]
    for place in strings(outcome):
        named = PLATFORM.search(place)
        at = place.find(platform, named.end()) if named else -1
        assert at < 0 or TAG in place[named.end() : at], ascii(place)[:300]
    if whole is not None:
        text = TAG + plain_text(whole)[:HEAD]
        assert any(text in place for place in strings(outcome)), ascii(outcome)[:300]
    try:
        bypassed("", h)
    except ValueError:
        return 0
    places = [p for p in strings(outcome) if not (PLATFORM.search(p) and platform in p)]
    texts = (h, *made)
    for place in places:
        assert not all(bypassed(place, t) for t in texts), ascii(place)[:300]
    return sum(any(shown_through_formatter(place, t) for t in texts) for place in places)


WHOLE = {"a candidate of a bad shape": lambda h: {h: h}}
"""The value a case's site shows by `plain_text` in place of the request text (see `routed`)."""


def shows(label, h):
    return WHOLE[label](h) if label in WHOLE else None


def parsed(err):
    """A usage error's message is the formatter's: `TAG` stands right after the parser's `error: `."""
    assert f": error: {TAG}" in err, ascii(err)[-300:]


# ---- the library and the MCP tool path ---------------------------------------------------------------


@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize("label, name, arguments, argv, instance", CASES, ids=[c[0] for c in CASES])
def test_a_refusal_echoes_a_request_value_as_one_bounded_line_through_the_library(
    rig, monkeypatch, label, name, arguments, argv, instance, kind
):
    h = HOSTILE[kind]
    before = rig.hash()
    spy(monkeypatch)
    got = rig.library(name(h), arguments(h), instance=None if instance is None else instance(h))
    refused(got, label)
    routed(h, got, whole=shows(label, h))
    assert got.get("kind") != RAISED, got
    assert rig.hash() == before


@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize(
    "label, name, arguments, argv, instance",
    [c for c in CASES if c[4] is None or c[4]("x") != "x"],
    ids=[c[0] for c in CASES if c[4] is None or c[4]("x") != "x"],
)
def test_a_refusal_echoes_a_request_value_as_one_bounded_line_through_the_tool_path(
    rig, monkeypatch, label, name, arguments, argv, instance, kind
):
    h = HOSTILE[kind]
    before = rig.hash()
    spy(monkeypatch)
    if refused_on_the_wire(arguments(h)):
        with pytest.raises(BaseExceptionGroup) as raised:
            rig.mcp(name(h), arguments(h), instance=None if instance is None else instance(h))
        assert "surrogates not allowed" in repr(raised.value)
        assert rig.hash() == before
        return
    got = rig.mcp(name(h), arguments(h), instance=None if instance is None else instance(h))
    refused(got, label)
    routed(
        h if any(_SURROGATE in p for p in strings(got)) else sent(h),
        got,
        whole=shows(label, sent(h)),
    )
    assert got.get("kind") != RAISED, got
    assert rig.hash() == before


@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize("label, claim", CLAIMS, ids=[c[0] for c in CLAIMS])
def test_a_refusal_echoes_an_identity_as_one_bounded_line_through_the_library_and_the_tool_path(
    rig, monkeypatch, label, claim, kind
):
    h = HOSTILE[kind]
    before = rig.hash()
    for way in (rig.library, rig.mcp):
        spy(monkeypatch)
        got = way("surface.state", {}, claim=claim(h))
        refused(got, label)
        routed(h, got)
        assert got["kind"] == "surface:unbound", got
    assert rig.hash() == before


# ---- the command line ----------------------------------------------------------------------------------


@pytest.mark.parametrize("kind", ARGV_KINDS)
@pytest.mark.parametrize("label, name, arguments, argv, instance", CASES, ids=[c[0] for c in CASES])
def test_a_refusal_echoes_a_request_value_as_one_bounded_line_through_the_command_line(
    rig, monkeypatch, label, name, arguments, argv, instance, kind
):
    h = ARGV[kind]
    before = rig.hash()
    spy(monkeypatch)
    status, out, err = rig.cli(argv(h), instance=None if instance is None else instance(h))
    assert status in (2, 3, 4), (label, status, out[:200], err[:200])
    for text in (out, err):
        assert len(text) <= 2 * LIMIT + 400, (label, len(text))
    if status == 2:
        assert err.count("\n") <= 8, ascii(err)[:300]
        assert all(c.isprintable() or c == "\n" for c in err), ascii(err)[:300]
        assert not out
        parsed(err)
    else:
        got = json.loads(out)
        refused(got, label)
        routed(h, got, whole=shows(label, h))
        assert got.get("kind") != RAISED, got
    assert rig.hash() == before


CLI_USAGE = [
    ("a command that is none", lambda h: [h]),
    ("a group that is none", lambda h: ["act", h]),
    ("a positional beside an unoffered operation", lambda h: ["surface", "nosuchop", h]),
    ("an option with no value", lambda h: ["surface", "nosuchop", "--" + h]),
    ("an option of no name", lambda h: ["state", "--" + h, "1"]),
    ("a pair that is none", lambda h: ["state", "--argument", h]),
]


@pytest.mark.parametrize("kind", ARGV_KINDS)
@pytest.mark.parametrize("label, argv", CLI_USAGE, ids=[c[0] for c in CLI_USAGE])
def test_a_usage_error_echoes_a_word_as_one_bounded_line(rig, monkeypatch, label, argv, kind):
    h = ARGV[kind]
    before = rig.hash()
    spy(monkeypatch)
    status, out, err = rig.cli(argv(h))
    assert status in (2, 3, 4), (label, status, out[:200], err[:200])
    if status == 2:
        assert len(err) <= 2 * LIMIT + 800, len(err)
        assert all(c.isprintable() or c == "\n" for c in err), ascii(err)[:300]
        assert not out
        parsed(err)
    else:
        refused(json.loads(out), label)
        routed(h, json.loads(out), "act." + h)
    assert rig.hash() == before


# ---- an exception a pairing's function raises, and the options of the command line ---------------------


@pytest.mark.parametrize("kind", KINDS)
def test_a_pairing_s_exception_is_reported_as_one_bounded_line(rig, monkeypatch, kind):
    h = HOSTILE[kind]

    def seed():
        raise ValueError(h)

    installed = kind_installed("crates")
    installed = dataclasses.replace(installed, seeds={**installed.seeds, "boom": seed})
    s = surface(installed, bindings=bindings_for("crates", "boom-1"), store=rig.store)
    before = rig.hash()
    spy(monkeypatch)
    got = encode(
        ops.call(
            s,
            ANA,
            "boom-1",
            "surface.start",
            {"entry": "crates", "justification": "j", "seed": "boom"},
        )
    )
    assert got["kind"] == RAISED, got
    one_bounded_line(got, "a raised exception")
    routed(h, got)
    assert rig.hash() == before


OPTIONS = ("--store", "--bindings", "--installed", "--instance", "--actor")
TAKEN = {
    "--store": ("million", "newline", "escape", "bidi", "word"),
    "--actor": tuple(k for k in NAMED if k != "nul"),
}
"""The texts that keep their case: those the command line takes as an option's value before it refuses for
another reason (the instance was never started), and a store root too long for the file system, which the
store's opener refuses where the combined text (refused at its lone surrogate first) does not reach."""
OPENED = {"encodable": combined("nul", "surrogate")}
"""A path the command line can encode and so opens, refused there: its routing is checked where the combined
text (refused at its lone surrogate first) and the runs of one letter do not reach."""
OPTION_CASES = (
    [(o, k) for o in OPTIONS for k in ARGV_KINDS]
    + [(o, k) for o, taken in TAKEN.items() for k in taken]
    + [(o, k) for o in ("--store", "--bindings") for k in OPENED]
)


@pytest.mark.parametrize("option, kind", OPTION_CASES, ids=[f"{o}-{k}" for o, k in OPTION_CASES])
def test_an_option_value_is_echoed_as_one_bounded_line(tmp_path, monkeypatch, option, kind):
    h = {**NAMED, **ARGV, **OPENED}[kind]
    out, err = io.StringIO(), io.StringIO()
    spy(monkeypatch)
    with contextlib.redirect_stderr(err):
        status = cli_main.main(
            [option, h, "surface", "state", "--json"],
            environ={"BYOO_SURFACE_INSTALLED": "surface_kit:CRATES", "BYOO_SURFACE_INSTANCE": "i"},
            out=out,
        )
    assert status in (2, 3, 4), (status, out.getvalue()[:200], err.getvalue()[:200])
    if status != 2:
        refused(json.loads(out.getvalue()), option)
        routed(h, json.loads(out.getvalue()), os.path.abspath(h))
    else:
        assert len(err.getvalue()) <= 2 * LIMIT + 400
        assert all(c.isprintable() or c == "\n" for c in err.getvalue()), ascii(err.getvalue())[
            :300
        ]
        parsed(err.getvalue())


# ---- a record name in a finding, an observer's failure, the operator's references -----------------------


@pytest.mark.parametrize("kind", KINDS)
def test_a_finding_the_state_already_held_shows_a_record_name_as_one_bounded_line(
    rig, monkeypatch, kind
):
    from byoo.step.judge import HARD, Finding, Judgement

    h = HOSTILE[kind]
    held = Finding("constraint", "c1", h, "required", HARD, message="m")
    installed = dataclasses.replace(
        kind_installed("crates"), judge=lambda before, after: Judgement((held,), (held,))
    )
    s = surface(installed, bindings=bindings_for("crates", FRESH), store=rig.store)
    before = rig.hash()
    spy(monkeypatch)
    got = encode(
        ops.call(s, ANA, FRESH, "surface.start", {"entry": "crates", "justification": "j"})
    )
    assert got["kind"] == "surface:not-in-state-space", got
    one_bounded_line(got, "a finding's record name")
    routed(h, got)
    assert rig.hash() == before


TICK = "a`b\\c\nd"
"""A name with a backquote, a backslash and a newline: shown, it is quoted so that the line is not ambiguous."""
SHOWN_TICK = "`a\\`b\\\\c\\nd`"


def _held_finding():
    from byoo.step.judge import HARD, Finding, Judgement

    held = Finding("constraint", "c1", TICK, "required", HARD, message="m")
    return lambda before, after: Judgement((held,), (held,))


def test_a_start_shows_a_record_name_quoted_and_escaped(rig):
    installed = dataclasses.replace(kind_installed("crates"), judge=_held_finding())
    s = surface(installed, bindings=bindings_for("crates", FRESH), store=rig.store)
    got = encode(
        ops.call(s, ANA, FRESH, "surface.start", {"entry": "crates", "justification": "j"})
    )
    assert got["found"] == f"record {SHOWN_TICK}: m", got


def test_a_migration_shows_a_record_name_quoted_and_escaped(tmp_path):
    from byoo_surface.layer.memory import MemoryStore
    from byoo_surface.layer.migrate import Carried, Revised

    from byoo.step import TrialCopy

    installed = kind_installed("crates")
    fields = {f.name: getattr(installed, f.name) for f in dataclasses.fields(installed)}
    fields.update(
        name="crates-b",
        versions={k: v + "x" for k, v in installed.versions.items()},
        judge=_held_finding(),
    )
    revised = Revised(
        **fields, migrations=lambda state: Carried(TrialCopy(state.stage, dict(state.records)))
    )
    s = surface(installed, revised, bindings=bindings_for("crates", INSTANCE), store=MemoryStore())
    ops.start(s.session(ANA, INSTANCE), "crates", "the first state", SEED["crates"])
    arguments = {"revision": "crates-b", "justification": "j"}
    got = encode(ops.call(s, ANA, INSTANCE, "surface.migrate", arguments))
    assert got["kind"] == "surface:not-in-state-space", got
    assert got["found"] == f"record {SHOWN_TICK}: m", got
    one_bounded_line(got, "a migration's finding")


@pytest.mark.parametrize("kind", KINDS)
def test_an_observer_s_failure_is_reported_as_one_bounded_line(tmp_path, monkeypatch, kind):
    from byoo_surface.layer.memory import MemoryStore

    h = HOSTILE[kind]
    s = surface(
        kind_installed("crates"), bindings=bindings_for("crates", INSTANCE), store=MemoryStore()
    )
    ops.start(s.session(ANA, INSTANCE), "crates", "the first state", SEED["crates"])

    def failing(session, version):
        raise ValueError(h)

    s.observe(failing)
    arguments = {"mode": "land", "params": {"name": "c9", "crate": crate()}}
    spy(monkeypatch)
    got = encode(ops.call(s, ANA, INSTANCE, "act.pack", arguments))
    assert got["outcome"] == "result", got
    assert got["value"]["not_current"], got
    one_bounded_line(got, "an observer's failure")
    routed(h, got)


@pytest.mark.parametrize("kind", KINDS)
def test_the_operator_s_references_and_names_are_shown_as_one_bounded_line(monkeypatch, kind):
    from byoo_surface.layer.registry import Registry

    h = HOSTILE[kind]
    spy(monkeypatch)
    with pytest.raises(ValueError) as raised:
        Registry.load([h])
    one_bounded_line(str(raised.value), "a reference")
    routed(h, str(raised.value))
    twice = dataclasses.replace(kind_installed("crates"), name=h)
    spy(monkeypatch)
    with pytest.raises(ValueError) as raised:
        Registry([twice, twice])
    one_bounded_line(str(raised.value), "two pairings of one name")
    routed(h, str(raised.value))


# ---- the store's own write entry -----------------------------------------------------------------------


@pytest.mark.parametrize("kind", STORE_KINDS)
def test_the_git_store_shows_a_snapshot_name_and_an_instance_as_one_bounded_line(
    tmp_path, monkeypatch, kind
):
    from byoo_surface.layer import snapshot as snap
    from byoo_surface.layer.refusals import Stop

    from byoo.step import ProcessRecord, TrajectoryEntry

    h = NAMED[kind]
    store = GitStore(tmp_path / "repos")
    s = surface(kind_installed("crates"), bindings=bindings_for("crates", INSTANCE), store=store)
    ops.start(s.session(ANA, INSTANCE), "crates", "the first state", SEED["crates"])
    before = tree_hash(tmp_path / "repos")
    view = store.open(INSTANCE)
    view.intent = snap.Tagged(tag=h)
    view.version()
    copy = view.copy()
    at = "2026-12-21T12:00:00+00:00"
    record = ProcessRecord("words", "w", "@snapshot", "Ana", "keeper", at)
    spy(monkeypatch)
    with pytest.raises(Stop) as stopped:
        view.replace(
            copy, (record,), TrajectoryEntry("@snapshot", "Ana", "keeper", None, at, ("words",))
        )
    one_bounded_line(encode(stopped.value.error), "the store's snapshot name")
    routed(h, encode(stopped.value.error))
    assert tree_hash(tmp_path / "repos") == before


# ---- a change made outside the surface, with names of its own ------------------------------------------


@pytest.mark.parametrize("kind", NAMED)
@pytest.mark.parametrize("file_kind", FILE_NAMES)
@pytest.mark.parametrize("folder", ["form", "records"])
def test_a_change_made_outside_is_reported_as_one_bounded_line(
    tmp_path, monkeypatch, kind, file_kind, folder
):
    """The start admits an instance of each of the seven names (so all seven stay); the file is named by the
    combined text or the astral one."""
    from probes_kit import outsider, write_file

    h = NAMED[kind]
    name = FILE_NAMES[file_kind][:200] + ".json"
    s = surface(
        kind_installed("crates"),
        bindings=bindings_for("crates", h),
        store=GitStore(tmp_path / "repos"),
    )
    assert (
        type(ops.start(s.session(ANA, h), "crates", "the first state", SEED["crates"])).__name__
        == "Admitted"
    )
    outsider(s, h, tmp_path / "work", write_file(folder + "/" + name, "{}"))
    before = tree_hash(tmp_path / "repos")
    spy(monkeypatch)
    got = ops.trajectory(s.session(ANA, h))
    assert isinstance(got, SurfaceError) and got.kind == "surface:outside-change", got
    one_bounded_line(encode(got), "an outside change")
    routed(h, encode(got))
    routed(f"{folder}/{FILE_NAMES[file_kind][:200]}", encode(got))
    assert tree_hash(tmp_path / "repos") == before


# ---- the names an operator gives the MCP entry point ----------------------------------------------------


@pytest.mark.parametrize("kind", KINDS)
def test_the_mcp_entry_point_shows_a_reference_and_an_instance_as_one_bounded_line(
    rig, monkeypatch, kind
):
    from byoo_surface.mcp import operator
    from byoo_surface.mcp.settings import SettingsError

    h = HOSTILE[kind]
    spy(monkeypatch)
    with pytest.raises(SettingsError) as exited:
        operator.named(h)
    one_bounded_line(str(exited.value), "a reference")
    routed(h, str(exited.value))
    for instance, named in ((h, None), (INSTANCE, h)):
        spy(monkeypatch)
        with pytest.raises(ValueError) as raised:
            Service(rig.surface, instance, named)
        one_bounded_line(str(raised.value), "an instance or an entry named to the service")
        routed(h, str(raised.value))


# ---- every producer of a refusal shows what it echoes through the helper --------------------------------

PRODUCERS = ("stop", "Stop", "SurfaceError")
"""The calls whose arguments are a refusal's found, where, required and detail."""
SHOWN = ("shown", "bounded", "fitted")

REGISTER = {
    # file::expression -> why it holds nothing a request wrote
    "cli/main.py::', '.join(named)":
        'the names of the local options, from a fixed list',
    'cli/main.py::_raised(exc, where)':
        'an error built from a bounded exception text',
    'cli/outside.py::command.command':
        'one of the two command names of the module (the admit command or `return`), never a request\'s text',
    'cli/outside.py::rest[0]':
        'one of the two command names of the module: the function returns before it builds any text unless `rest[0]` is one of them',
    'cli/remote.py::_address(url)':
        'the host and port of the service address as one name shown through the helper, nothing else of the URL',
    'cli/remote.py::leaf.response.status_code':
        'the status code of the answer, a number',
    'cli/remote.py::variable':
        "the name of the environment variable that holds the token, a constant of the surface (`TOKEN_VARIABLE`), never a request's",
    'layer/admission.py::act':
        "the act's name, a constant of the layer",
    'layer/admission.py::bound.actor':
        "the actor the operator's binding names",
    'layer/admission.py::bound.role':
        "the role the operator's binding names",
    'layer/admission.py::version[:12]':
        'a version id the store made (hex), cut to twelve characters or whole',
    'layer/admission.py::view.version()':
        'a version id the store made (hex), cut to twelve characters or whole',
    'layer/admission.py::tuple((dataclasses.replace(f, record=forms.bounded(f.record), message=forms.bounded(f.message)) for f in standing))':
        'the base findings, with each record and message bounded',
    'layer/migrate.py::tuple((dataclasses.replace(f, record=forms.bounded(f.record), message=forms.bounded(f.message)) for f in standing))':
        'the base findings, with each record and message bounded',
    'layer/bulk.py::i':
        'a count or an index, not a text',
    'layer/bulk.py::len(given)':
        'a count or an index, not a text',
    'layer/bulk.py::len(handles)':
        'a count or an index, not a text',
    "layer/bundle.py::', '.join(REQUIRED)":
        "a name or text the pairing, the operator or the layer declares, never a request's",
    'layer/bundle.py::installed_of(given)':
        "a name or text the pairing, the operator or the layer declares, never a request's (an operator's bundle)",
    'layer/bundle.py::part':
        "a name or text the pairing, the operator or the layer declares, never a request's (a part of a bundle)",
    'layer/bundle.py::required':
        "a name or text the pairing, the operator or the layer declares, never a request's (what a part must be)",
    "layer/catalogue.py::', '.join(sorted(RESERVED))":
        "a name or text the pairing, the operator or the layer declares, never a request's",
    'layer/migrate.py::dict(settings[CURRENT])':
        "a name or text the pairing, the operator or the layer declares, never a request's (the pairing versions)",
    'layer/migrate.py::m.looked_at':
        'a version id the store made (hex), cut to twelve characters or whole',
    'layer/migrate.py::m.looked_at[:12]':
        'a version id the store made (hex), cut to twelve characters or whole',
    'layer/operations.py::_parameters(spec)':
        "a name or text the pairing, the operator or the layer declares, never a request's (the catalogue's parameters)",
    'layer/operations.py::KINDS[p.kind][1]':
        "a name or text the pairing, the operator or the layer declares, never a request's (how a kind is named)",
    'layer/operations.py::of[1]':
        "a name or text the pairing, the operator or the layer declares, never a request's (how a kind is named)",
    'layer/operations.py::p.name':
        "a name or text the pairing, the operator or the layer declares, never a request's (a declared parameter)",
    'layer/operations.py::i':
        'a count or an index, not a text',
    'layer/operations.py::str(absent)':
        'the message of the step\'s NoSuchRecord, which byoo.shown.quoted has bounded when the exception is built (a name of a record the request gave)',
    'layer/operations.py::forms.terms_problem(given, forms.NODES if shared else None)':
        'a text the function that builds it has already shown through the helper',
    'layer/session.py::forms.sharing_problem(given)':
        'a text of fixed words and two numbers, built by the function that judges the sharing',
    'layer/session.py::what':
        "a name or text the pairing, the operator or the layer declares, never a request's (the word attachment or parameter)",
    'layer/operations.py::spec.name': "the catalogue's operation name, from the pairing's declarations",
    "layer/operations.py::'; '.join(parts)": 'the two texts built above: the extra names bounded, the missing ones declared',
    'layer/operations.py::what':
        "a name or text the pairing, the operator or the layer declares, never a request's (the word attachment or parameter)",
    'layer/promote.py::{forms.bounded(name): reason for name, reason in working}':
        "record names bounded, with the pairing's reasons",
    "layer/registry.py::', '.join(sorted(forms.CODECS))":
        "a name or text the pairing, the operator or the layer declares, never a request's",
    'layer/registry.py::entry.outcome':
        "the assembly's own outcome, passed on as data",
    'layer/registry.py::entry.problems':
        'the declared problems, passed on as data',
    'layer/snapshot.py::dict(entry.installed.versions)':
        "a name or text the pairing, the operator or the layer declares, never a request's (the pairing versions)",
    'layer/snapshot.py::dict(k.versions)':
        "a name or text the pairing, the operator or the layer declares, never a request's (the pairing versions)",
    'layer/snapshot.py::version[:12]':
        'a version id the store made (hex), cut to twelve characters or whole',
    'layer/snapshot.py::view.version()':
        'a version id the store made (hex), cut to twelve characters or whole',
    "layer/store.py::', '.join((f'`{SETTING_VARIABLES[k]}`' for k in sorted(limits)))":
        "a name or text the pairing, the operator or the layer declares, never a request's (the names of the store's settings)",
    'layer/store.py::_SECONDS[setting][1]':
        "a name or text the pairing, the operator or the layer declares, never a request's (what a setting must be)",
    'layer/store.py::forms.LIMIT_MAX[setting]':
        "a name or text the pairing, the operator or the layer declares, never a request's (a number)",
    'layer/store.py::variable':
        "a name or text the pairing, the operator or the layer declares, never a request's (the name of an environment variable)",
    'layer/store.py::where':
        "a name or text the pairing, the operator or the layer declares, never a request's (the operator's own phrase)",
    'stores/outside.py::found.brief()':
        "the change `plain` holds, with each path, author and name through the helper and the first ten of each list (`test_echo_bounded_more`: paths, authors, 5000 files)",
    'stores/git.py::cap':
        "a name or text the pairing, the operator or the layer declares, never a request's (a number: the output limit)",
    'stores/git.py::timeout':
        "a name or text the pairing, the operator or the layer declares, never a request's (a number: the process limit)",
    'stores/git.py::git_timeout_problem(git_timeout)':
        'a text the function that builds it has already shown through the helper',
    'stores/git.py::dataclasses.replace(hung.error, found=forms.bounded(found))':
        'a refusal whose found text is bounded whole through the helper (the stopped process, then the landing made or not known)',
    'stores/git.py::lock_wait_problem(lock_wait)':
        'a text the function that builds it has already shown through the helper',
    'stores/git.py::forms.limit_problem(setting, value)':
        'a text the function that builds it has already shown through the helper',
    'stores/git.py::_form_name(form)':
        "a name or text the pairing, the operator or the layer declares, never a request's (a codec's key)",
    'stores/git.py::_form_name(held)':
        "a name or text the pairing, the operator or the layer declares, never a request's (a codec's key)",
    'stores/git.py::forms.LIMIT_MAX[setting]':
        "a name or text the pairing, the operator or the layer declares, never a request's (a number)",
    'stores/git.py::setting':
        "a name or text the pairing, the operator or the layer declares, never a request's (the name of a store setting)",
}  # fmt: skip


def _producers():
    """Every call of a producer, with the function it is in (its assignments say what a name holds)."""
    for path in sorted(SRC.rglob("*.py")):
        rel = path.relative_to(SRC).as_posix()
        if rel.startswith(("export/", "forms.py")) or rel == "layer/refusals.py":
            continue
        tree = ast.parse(path.read_text())
        for func in [tree, *(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef))]:
            for node in _own(func):
                if isinstance(node, ast.Call) and _called(node) in PRODUCERS:
                    yield rel, node, func


def _own(func):
    """The nodes of `func` that are not in a function nested in it."""
    stack = list(ast.iter_child_nodes(func))
    while stack:
        node = stack.pop()
        yield node
        if not isinstance(node, ast.FunctionDef):
            stack.extend(ast.iter_child_nodes(node))


def _called(node):
    f = node.func
    return f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else None


def _assigned(func, name):
    """The expressions `name` is assigned in `func`'s own statements (a parameter or loop variable: none)."""
    return [
        n.value
        for n in _own(func)
        if isinstance(n, ast.Assign)
        and any(isinstance(t, ast.Name) and t.id == name for t in n.targets)
    ]


def _unshown(rel, expr, func, seen=()):
    """The expressions in `expr` that are not shown through the helper and not on the register: a name the
    function assigns is followed to what it holds."""
    if isinstance(expr, ast.Constant):
        return
    if isinstance(expr, ast.Call) and _called(expr) in (*SHOWN, *PRODUCERS):
        return  # shown through the helper, or a producer nested in another (it is examined on its own)
    if (
        isinstance(expr, ast.Attribute)
        and expr.attr == "__name__"
        and isinstance(expr.value, ast.Call)
    ):
        return  # the name of a type
    if isinstance(expr, ast.Dict):
        for value in expr.values:
            yield from _unshown(rel, value, func, seen)
        return
    if isinstance(expr, ast.IfExp):
        yield from _unshown(rel, expr.body, func, seen)
        yield from _unshown(rel, expr.orelse, func, seen)
        return
    if isinstance(expr, ast.Subscript) and isinstance(expr.value, ast.JoinedStr):
        yield from _unshown(rel, expr.value, func, seen)
        return
    if isinstance(expr, ast.JoinedStr):
        for part in expr.values:
            if isinstance(part, ast.FormattedValue):
                if part.conversion in (ord("r"), ord("a")):
                    yield f"{ast.unparse(part.value)}!{chr(part.conversion)}"
                else:
                    yield from _unshown(rel, part.value, func, seen)
                if part.format_spec is not None:
                    yield from _unshown(rel, part.format_spec, func, seen)
        return
    if isinstance(expr, ast.BinOp) and isinstance(expr.op, ast.Add):
        yield from _unshown(rel, expr.left, func, seen)
        yield from _unshown(rel, expr.right, func, seen)
        return
    if isinstance(expr, ast.Name):
        if expr.id.isupper():
            return  # a constant of the layer
        held = _assigned(func, expr.id)
        if held and expr.id not in seen:
            for value in held:
                yield from _unshown(rel, value, func, (*seen, expr.id))
            return
    text = ast.unparse(expr)
    if f"{rel}::{text}" not in REGISTER:
        yield f"{rel}::{text}"


def _args(call):
    return [*call.args, *(k.value for k in call.keywords)]


def test_every_producer_of_a_refusal_shows_what_it_echoes_through_the_helper():
    seen, found = 0, set()
    for rel, call, func in _producers():
        seen += 1
        for arg in _args(call):
            found.update(f"{text}   (line {call.lineno})" for text in _unshown(rel, arg, func))
    assert seen >= 40, seen
    assert not found, "\n".join(sorted(found))


def test_the_register_holds_only_expressions_a_producer_has():
    have = set()
    for rel, call, func in _producers():
        for arg in _args(call):
            have.update(_every(rel, arg, func))
    stale = [k for k in REGISTER if k not in have]
    assert not stale, stale


def _every(rel, expr, func):
    """What `_unshown` would name in `expr`, shown or not, so that the register can be checked against it."""
    if isinstance(expr, ast.JoinedStr):
        for part in expr.values:
            if isinstance(part, ast.FormattedValue):
                yield from _every(rel, part.value, func)
    elif isinstance(expr, ast.Dict):
        for value in expr.values:
            yield from _every(rel, value, func)
    elif isinstance(expr, ast.IfExp):
        yield from _every(rel, expr.body, func)
        yield from _every(rel, expr.orelse, func)
    elif isinstance(expr, ast.Subscript) and isinstance(expr.value, ast.JoinedStr):
        yield from _every(rel, expr.value, func)
    elif isinstance(expr, ast.BinOp) and isinstance(expr.op, ast.Add):
        yield from _every(rel, expr.left, func)
        yield from _every(rel, expr.right, func)
    elif isinstance(expr, ast.Name) and _assigned(func, expr.id):
        for value in _assigned(func, expr.id):
            yield from _every(rel, value, func)
    elif not isinstance(expr, ast.Constant):
        yield f"{rel}::{ast.unparse(expr)}"


def test_the_register_holds_no_blanket_entry():
    """A bare name or a call whose value is not shown would let any edit of that expression pass: the
    outside change's detail is shown by its own method (tested), and the command line bounds `where` itself."""
    for key in ("cli/main.py::where", "stores/outside.py::found.plain()"):
        assert key not in REGISTER, key


def test_the_helper_clamps_what_the_table_relies_on():
    assert len(forms.shown("x" * 10**6)) < 4000
    assert forms.shown("a\nb") == "`a\\nb`"
    assert forms.shown("w" * 4000).endswith("(first 3900 shown, 4000 characters)`")
    assert isinstance(SurfaceError("k", "f", "w", "r"), SurfaceError)
