"""A review's reproducing probes of the shape check, as tests (R-5, R-9 at the hosted surface).

Every text a refusal of the shape check shows, a mapping's key, a path's segment or a value, is shown bounded:
at most 4000 characters (the first 3900, then how many there are), each character outside the printable set
escaped, so the refusal is one line however long or strange the request's keys are. This holds through the
library over the git store, the MCP adapter and the command line, and a refused request leaves the store as
it was.
"""

from __future__ import annotations

import io
import json

import pytest
from byoo_surface import forms
from byoo_surface.cli import main as cli_main
from byoo_surface.layer import operations as ops
from byoo_surface.layer.bundle import installed_of
from byoo_surface.layer.identity import LOCAL, Binding
from byoo_surface.mcp import sdk
from byoo_surface.stores.git import GitStore
from forms_kit import ANT_BUNDLE
from probes_kit import CASE, found_of, one_line, started, tree_hash
from support.hostile import impostor
from surface_kit import ANA, BOT, ROLES, surface
from test_hosted_git import hosted

BIG = "x" * 10**6


def _shape_cases() -> dict:
    return {
        "no-value-many-keys": {"@language": "en", **{f"key{i}": 1 for i in range(20000)}},
        "no-value-big-key": {"@language": "en", BIG: 1},
        "id-other-big-key": {"@id": "urn:x:a", BIG: 1},
        "id-other-many": {"@id": "urn:x:a", **{f"k{i}": 1 for i in range(20000)}},
        "extra-key-big": {"@value": "x", BIG: 1},
        "type-big": {"@value": "x", "@type": BIG},
        "at-big-key": {"@" + BIG: 1},
    }


@pytest.mark.parametrize("case", sorted(_shape_cases()))
def test_R9_a_huge_key_or_many_keys_are_shown_bounded_on_one_line(case):
    value = _shape_cases()[case]
    got = forms.terms_problem({"fields": {"d": [value]}})
    assert got is not None
    one_line(got)
    if "big" in case:
        assert "first 3900 shown" in got, got[-200:]


@pytest.mark.parametrize("nested", [{BIG: {"@value": 3}}, {BIG: [{"@value": 3}]}])
def test_R9_a_huge_key_on_the_path_to_a_bad_term_is_shown_bounded(nested):
    got = forms.terms_problem({"fields": nested})
    assert got is not None and "`@value`" in got
    one_line(got)
    assert "first 3900 shown" in got


def test_R9_the_bounded_text_keeps_its_first_3900_characters_and_says_how_many_there_are():
    shown = forms.shown("y" * 5000)
    assert shown.startswith("`" + "y" * 3900) and "(first 3900 shown, 5000 characters)" in shown
    assert len(shown) <= 4000
    assert forms.shown("short") == "`short`"
    assert forms.shown("a`b") == "`a\\`b`"
    for odd in ("a\nb", "a\x00b", "a\u2028b", "a\x85b", "\x1b[2J", "a\rb", "a\ud800b"):
        one_line(forms.shown(odd))


CONTROL = {
    "key-with-newline-in-path": {"a\nb": [{"@value": 3}]},
    "extra-key-newline": {"d": [{"@value": "x", "k\nz": 1}]},
    "extra-key-nul": {"d": [{"@value": "x", "k\x00z": 1}]},
    "extra-key-u2028": {"d": [{"@value": "x", "k\u2028z": 1}]},
    "ansi-escape-key": {"d": [{"@language": "en", "\x1b[31m": 1}]},
    "id-newline": {"d": [{"@id": "bad\nid"}]},
    "lang-newline": {"d": [{"@value": "x", "@language": "a\nb"}]},
    "type-newline": {"d": [{"@value": "x", "@type": "a\nb"}]},
    "type-surrogate": {"d": [{"@value": "x", "@type": "urn:x\ud800"}]},
    "id-surrogate": {"d": [{"@id": "urn:x\ud800"}]},
}


def test_R9_a_key_or_value_with_control_characters_is_refused_on_one_line_over_the_git_store(
    tmp_path,
):
    s = started(tmp_path / "store")
    before = tree_hash(tmp_path / "store")
    for label, fields in CONTROL.items():
        record = {
            "type": "Actant",
            "scope": {"case": "hotel-keys"},
            "fields": {"label": ["x"], **fields},
        }
        got = ops.act(
            s.session(BOT, "probe"),
            "create_record",
            "land",
            params={"name": CASE + "actant/q", "record": record},
        )
        assert not isinstance(got, ops.Landed), label
        one_line(found_of(got))
        assert tree_hash(tmp_path / "store") == before, label


def _mcp_cases() -> dict:
    return {
        "huge-key": {"@value": "x", BIG: 1},
        "huge-keys-no-value": {"@language": "en", **{f"key{i}": 1 for i in range(5000)}},
        "newline-key": {"@value": "x", "a\nb": 1},
        "huge-type": {"@value": "x", "@type": BIG},
        "huge-id": {"@id": BIG},
        "huge-language": {"@value": "x", "@language": BIG + " x"},
        "none-value": {"@value": None},
        "bool-value": {"@value": True},
        "list-id": {"@id": ["a"]},
    }


def _actant(name: str, value) -> dict:
    return {
        "name": CASE + name,
        "record": {
            "type": "Actant",
            "fields": {"label": ["P"], "description": [value]},
            "scope": {"case": "hotel-keys"},
        },
    }


def test_R9_through_the_mcp_adapter_every_malformed_term_is_one_bounded_line_and_nothing_changes(
    tmp_path,
):
    start = {"entry": "ant", "justification": "first", "seed": "hotel-keys"}
    with hosted("ant", GitStore(tmp_path / "svc"), "e2e") as url:
        assert sdk.client(url, "t-ana").call("surface.start", start)["outcome"] == "result"
        before = tree_hash(tmp_path / "svc")
        for i, (label, value) in enumerate(_mcp_cases().items()):
            got = sdk.client(url, "t-bot").call(
                "act.create_record", {"mode": "land", "params": _actant(f"actant/m{i}", value)}
            )
            assert got["outcome"] != "result", label
            assert got["kind"] == "surface:bad-arguments", (label, got["kind"])
            one_line(got["found"])
            assert tree_hash(tmp_path / "svc") == before, label
        got = sdk.client(url, "t-bot").call(
            "act.create_record", {"mode": "land", "params": _actant("actant/fine", {"@value": BIG})}
        )
        assert got["outcome"] == "result", got
        assert sdk.client(url, "t-ana").call("surface.state", {})["outcome"] == "result"


def _nested(depth: int, kind: str):
    if kind == "object":
        top = {"@value": "x"}
        cur = top
        for _ in range(depth):
            cur["@language"] = {"k": None}
            cur = cur["@language"]
        return top
    v: list = []
    for _ in range(depth):
        v = [v]
    return {"a": v} if kind == "plain" else v


@pytest.mark.parametrize("kind", ["object", "list", "plain"])
def test_R9_through_the_mcp_adapter_a_deeply_nested_term_is_refused_or_never_sent_and_the_service_lives(
    tmp_path, kind
):
    start = {"entry": "ant", "justification": "first", "seed": "hotel-keys"}
    with hosted("ant", GitStore(tmp_path / "svc"), "e2e") as url:
        sdk.client(url, "t-ana").call("surface.start", start)
        for depth in (50, 150, 199, 201, 300, 900):
            before = tree_hash(tmp_path / "svc")
            params = _actant(f"actant/{kind}{depth}", _nested(depth, kind))
            try:
                got = sdk.client(url, "t-bot").call(
                    "act.create_record", {"mode": "land", "params": params}
                )
            except (
                ExceptionGroup,
                ValueError,
                RecursionError,
            ):  # the client cannot encode it: nothing is sent
                assert depth >= 300, depth
                assert tree_hash(tmp_path / "svc") == before
                continue
            if got["outcome"] == "result":
                assert kind in ("list", "plain") and depth < 199, (kind, depth)
                continue
            assert got["kind"] != "surface:raised", got
            one_line(got["found"])
            assert tree_hash(tmp_path / "svc") == before, (kind, depth)
        assert sdk.client(url, "t-ana").call("surface.state", {})["outcome"] == "result"


def _cli(root, instance="e2e"):
    binds = [
        Binding(instance, LOCAL, s, actor=s.capitalize(), role=r)
        for s, r in zip(("ana", "bo", "bot"), ROLES["ant"], strict=True)
    ]

    def run(actor, *argv, text=False):
        out = io.StringIO()
        status = cli_main.main(
            ["--instance", instance, "--actor", actor, *argv] + ([] if text else ["--json"]),
            environ={},
            build=lambda c, o: surface(
                installed_of(ANT_BUNDLE), bindings=binds, store=GitStore(root)
            ),
            out=out,
        )
        return status, out.getvalue()

    return run


def test_R9_through_the_command_line_a_strange_key_is_one_bounded_line_with_no_escape_sequence(
    tmp_path,
):
    run = _cli(tmp_path / "s")
    assert run("ana", "start", "--entry=ant", "--justification=first", "--seed=hotel-keys")[0] == 0
    before = tree_hash(tmp_path / "s")
    for label, value in {
        "newline-key": {"@value": "x", "a\nb": 1},
        "huge-key": {"@value": "x", "y" * 10**6: 1},
        "ansi": {"@value": "x", "\x1b[2J": 1},
    }.items():
        params = json.dumps(_actant("actant/c1", value))
        for text in (False, True):
            status, out = run(
                "bot", "act", "create_record", "--mode", "land", "--params", params, text=text
            )
            assert status != cli_main.EXIT_RESULT, label
            assert "\x1b" not in out and len(out) < 6000, (label, len(out))
            if not text:
                one_line(json.loads(out)["found"])
        assert tree_hash(tmp_path / "s") == before, label
    params = json.dumps(_actant("actant/c1", {"@value": "fine"}))
    assert (
        run("bot", "act", "create_record", "--mode", "land", "--params", params)[0]
        == cli_main.EXIT_RESULT
    )
    landed = tree_hash(tmp_path / "s")
    status, out = run("bot", "act", "create_record", "--mode", "land", "--params", params)
    assert status != cli_main.EXIT_RESULT
    one_line(json.loads(out)["found"])
    assert tree_hash(tmp_path / "s") == landed


def _library_cases() -> dict:
    cyclic = {"@value": "x"}
    cyclic["self"] = cyclic
    cyclic_list = {"@value": "x"}
    cyclic_list["@language"] = [cyclic_list]
    deep = {"@value": "x"}
    d = deep
    for _ in range(5000):
        d["@language"] = {"@value": "y"}
        d = d["@language"]
    nest: list = []
    for _ in range(3000):
        nest = [nest]
    return {
        "huge-type": {"@value": "x", "@type": BIG},
        "huge-id": {"@id": BIG},
        "huge-lang": {"@value": "x", "@language": BIG + " x"},
        "huge-key": {"@value": "x", BIG: 1},
        "huge-extra-keys": {"@value": "x", **{f"k{i}": 1 for i in range(20000)}},
        "none-value": {"@value": None},
        "bytes-value": {"@value": b"x"},
        "bool-value": {"@value": True},
        "int-value": {"@value": 1},
        "nan-value": {"@value": float("nan")},
        "list-id": {"@id": ["a"]},
        "none-id": {"@id": None},
        "bool-type": {"@value": "x", "@type": True},
        "int-lang": {"@value": "x", "@language": 1},
        "none-lang": {"@value": "x", "@language": None},
        "none-type": {"@value": "x", "@type": None},
        "empty-lang": {"@value": "x", "@language": ""},
        "empty-type": {"@value": "x", "@type": ""},
        "empty-id": {"@id": ""},
        "subclass-value": {"@value": impostor("a subclass of str", "x")},
        "subclass-id": {"@id": impostor("a subclass of str", "urn:x:y")},
        "subclass-key": {impostor("a subclass of str", "@value"): "x"},
        "int-key": {1: "x", "@value": "x"},
        "tuple-key": {("a",): 1, "@value": "x"},
        "cyclic": cyclic,
        "cyclic-list": cyclic_list,
        "deep-language": deep,
        "deep-list-value": {"@value": nest},
        "nul-in-id": {"@id": "urn:x:\x00"},
        "surrogate-id": {"@id": "urn:x:\ud800"},
        "newline-in-id": {"@id": "urn:x:a\nb"},
        "control-lang": {"@value": "x", "@language": "en\n"},
        "separator-lang": {"@value": "x", "@language": "en-US\u2028"},
        "at-only": {"@": 1},
        "id-not-text-with-lang": {"@id": 5, "@language": "en"},
        "set-value": {"@value": {"a"}},
        "tuple-value": {"@value": ("a",)},
        "bad-in-list": [{"@value": "x"}, {"@id": "nope"}],
        "bad-in-object": {"k": {"j": [{"@value": 3}]}},
    }


def test_R9_through_the_library_every_malformed_term_is_refused_on_one_line_and_nothing_changes(
    tmp_path,
):
    s = started(tmp_path / "store")
    before = tree_hash(tmp_path / "store")
    for i, (label, value) in enumerate(_library_cases().items()):
        got = ops.act(
            s.session(BOT, "probe"), "create_record", "land", params=_actant(f"actant/l{i}", value)
        )
        assert not isinstance(got, ops.Landed), label
        one_line(found_of(got))
        assert tree_hash(tmp_path / "store") == before, label
    for i, value in enumerate(({"@value": BIG}, {"@value": "a\x00b"}, {"@value": "\ud800"})):
        got = ops.act(
            s.session(BOT, "probe"), "create_record", "land", params=_actant(f"actant/ok{i}", value)
        )
        assert isinstance(got, ops.Landed), (i, got)
    assert not isinstance(ops.state(s.session(ANA, "probe")), Exception)


def test_R9_a_plain_nested_object_in_an_ant_field_lands_as_json_and_reads_back_never_raised(
    tmp_path,
):
    s = started(tmp_path / "store")
    got = ops.act(
        s.session(BOT, "probe"),
        "create_record",
        "land",
        params=_actant("actant/plain", {"a": [[1]]}),
    )
    assert isinstance(got, ops.Landed), got
    held = ops.state(s.session(ANA, "probe")).records[CASE + "actant/plain"]
    assert held["fields"]["description"] == [{"a": [[1]]}]
