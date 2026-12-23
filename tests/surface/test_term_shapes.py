"""R-5 and R-9 for RDF terms in a request: the surface reads a mapping with a key beginning `@` as an RDF term's
JSON-LD value object, and takes exactly four shapes: `{"@value": text}`, `{"@value": text, "@language": tag}`,
`{"@value": text, "@type": IRI}` and `{"@id": IRI}`. Any other such mapping (both a language and a datatype, no
`@value`, a key besides these, a `@value` that is not a text, a datatype or id that is no IRI, a language that
is no tag) is refused before the step runs, with one line naming the problem: `surface:bad-arguments`, never an
exception out of the operation. The same refusal comes through the MCP adapter, the command line and the
library over the git store, and the instance is left as it was.
"""

from __future__ import annotations

import io
import json

import pytest
from byoo_surface.cli import main as cli_main
from byoo_surface.layer import operations as ops
from byoo_surface.layer.bundle import installed_of
from byoo_surface.layer.identity import LOCAL, Binding
from byoo_surface.layer.refusals import BAD_ARGUMENTS, SurfaceError
from byoo_surface.mcp import sdk
from byoo_surface.stores.git import GitStore
from forms_kit import ANT_BUNDLE
from surface_kit import ANA, BOT, ROLES, SEED, bindings_for, surface
from test_hosted_git import hosted

CASE = "https://w3id.org/ant/cases/hotel-keys/"
XSD = "http://www.w3.org/2001/XMLSchema#"

MALFORMED = {
    "language-and-type": ({"@value": "x", "@language": "en", "@type": XSD + "string"}, "@type"),
    "no-value": ({"@language": "en"}, "@value"),
    "extra-key": ({"@value": "x", "colour": "red"}, "colour"),
    "value-number": ({"@value": 3}, "@value"),
    "value-object": ({"@value": {"a": 1}}, "@value"),
    "value-list": ({"@value": ["a"]}, "@value"),
    "type-space": ({"@value": "x", "@type": "a b"}, "@type"),
    "type-angle": ({"@value": "x", "@type": XSD + "int<eger"}, "@type"),
    "type-not-text": ({"@value": "x", "@type": 7}, "@type"),
    "id-space": ({"@id": CASE + "a b"}, "@id"),
    "id-with-value": ({"@id": CASE + "network", "@value": "x"}, "@id"),
    "language-bad": ({"@value": "x", "@language": "en US"}, "@language"),
    "unknown-at-key": ({"@value": "x", "@direction": "ltr"}, "@direction"),
    "long-iri": ({"@id": "no iri " + "x" * 5000}, "@id"),
}


def create(value) -> dict:
    return {
        "name": CASE + "actant/porter",
        "record": {
            "type": "Actant",
            "fields": {"label": ["Porter"], "description": [value]},
            "scope": {"case": "hotel-keys"},
        },
    }


def _one_line(text: str, named: str) -> None:
    assert text.isprintable() and named in text and len(text) <= 4000, text[:300]


@pytest.mark.parametrize("case", MALFORMED, ids=list(MALFORMED))
def test_R9_a_malformed_value_object_is_refused_by_the_library_on_the_git_store(tmp_path, case):
    value, named = MALFORMED[case]
    instance = "ant-shapes"

    def opened():
        return surface(
            installed_of(ANT_BUNDLE),
            bindings=bindings_for("ant", instance),
            store=GitStore(tmp_path / "store"),
        )

    s = opened()
    begun = ops.start(s.session(ANA, instance), "ant", "the first state", SEED["ant"])
    assert type(begun).__name__ == "Admitted", begun
    before = ops.state(s.session(ANA, instance))
    for mode in ("trial", "land"):
        got = ops.act(s.session(BOT, instance), "create_record", mode, params=create(value))
        assert isinstance(got, SurfaceError) and got.kind == BAD_ARGUMENTS, got
        _one_line(got.found, named)
    got = ops.act(
        s.session(BOT, instance), "create_record", "land",
        attachments={"note": value}, params=create("plain"),
    )  # fmt: skip
    assert isinstance(got, SurfaceError) and got.kind == BAD_ARGUMENTS, got
    after = ops.state(opened().session(ANA, instance))
    assert after.records == before.records and after.version == before.version


@pytest.mark.parametrize("case", MALFORMED, ids=list(MALFORMED))
def test_R9_a_malformed_value_object_is_an_error_result_through_the_mcp_adapter(tmp_path, case):
    value, named = MALFORMED[case]
    start = {"entry": "ant", "justification": "the first state", "seed": SEED["ant"]}
    with hosted("ant", GitStore(tmp_path / "service"), "ant-shapes") as url:
        assert sdk.client(url, "t-ana").call("surface.start", start)["outcome"] == "result"
        got = sdk.client(url, "t-bot").call(
            "act.create_record", {"mode": "land", "params": create(value)}
        )
        state = sdk.client(url, "t-ana").call("surface.state", {})
    assert got["outcome"] != "result" and got["kind"] == BAD_ARGUMENTS, got
    _one_line(got["found"], named)
    assert CASE + "actant/porter" not in state["value"]["records"]


@pytest.mark.parametrize("case", MALFORMED, ids=list(MALFORMED))
def test_R9_a_malformed_value_object_is_refused_by_the_command_line(tmp_path, case):
    value, named = MALFORMED[case]
    instance, root = "ant-shapes", tmp_path / "store"
    binds = [
        Binding(instance, LOCAL, s, actor=s.capitalize(), role=r)
        for s, r in zip(("ana", "bo", "bot"), ROLES["ant"], strict=True)
    ]

    def run(actor, *argv):
        out = io.StringIO()
        status = cli_main.main(
            ["--instance", instance, "--actor", actor, *argv, "--json"],
            environ={},
            build=lambda config, open_store: surface(
                installed_of(ANT_BUNDLE), bindings=binds, store=GitStore(root)
            ),
            out=out,
        )
        return status, json.loads(out.getvalue())

    status, _ = run("ana", "start", "--entry=ant", "--justification=first", f"--seed={SEED['ant']}")
    assert status == cli_main.EXIT_RESULT
    status, got = run(
        "bot", "act", "create_record", "--mode", "land", "--params", json.dumps(create(value))
    )
    assert status != cli_main.EXIT_RESULT and got["kind"] == BAD_ARGUMENTS, got
    _one_line(got["found"], named)
    status, state = run("ana", "state")
    assert CASE + "actant/porter" not in state["value"]["records"]


@pytest.mark.parametrize(
    "value",
    [
        {"@value": "x"},
        {"@value": "x", "@language": "en-US"},
        {"@value": "042", "@type": XSD + "integer"},
        {"@id": CASE + "network"},
        {"plain": {"nested": ["object", 1]}},
        "a@b",
    ],
)
def test_R9_each_of_the_four_shapes_and_a_plain_mapping_pass_the_shape_check(value):
    from byoo_surface import forms

    assert forms.terms_problem({"fields": {"description": [value]}}) is None
