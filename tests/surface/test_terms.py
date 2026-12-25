"""R-5, R-18 and R-19 for RDF terms: a language-tagged literal, a typed literal and an IRI keep their language
and datatype through the MCP adapter, the command line and the git store with an RDF Turtle form.

The surface writes a term as its JSON-LD value object (`{"@value", "@language"}`, `{"@value", "@type"}`,
`{"@id"}`) and hands the step plain values only: what a codec reads back is a plain mapping of plain texts,
never an rdflib term or any other subclass of a text (the base refuses scalar subclasses at its boundary).
The records are ANT's (the worked case `hotel-keys`), its form named by key (`rdf-turtle`).
"""

from __future__ import annotations

import io
import json

import pytest
from byoo_surface.cli import main as cli_main
from byoo_surface.layer import operations as ops
from byoo_surface.layer.bundle import installed_of
from byoo_surface.layer.identity import LOCAL, Binding
from byoo_surface.mcp import sdk
from byoo_surface.stores.git import GitStore
from forms_kit import ANT_BUNDLE, ANT_FORM
from rdflib import Graph, Literal, URIRef
from surface_kit import ANA, BOT, ROLES, SEED, bindings_for, surface
from test_hosted_git import hosted

CASE = "https://w3id.org/ant/cases/hotel-keys"
PORTER = f"{CASE}/actant/porter"
BELL = f"{CASE}/actant/bell"
NETWORK = f"{CASE}/network"
XSD_DATE = "http://www.w3.org/2001/XMLSchema#date"
XSD_INTEGER = "http://www.w3.org/2001/XMLSchema#integer"
XSD_DECIMAL = "http://www.w3.org/2001/XMLSchema#decimal"
XSD_BOOLEAN = "http://www.w3.org/2001/XMLSchema#boolean"

LANGUAGE = {"@value": "Gepäckträger", "@language": "de"}
TYPED = {"@value": "2026-12-22", "@type": XSD_DATE}
IRI = {"@id": NETWORK}


def created(name: str, description: dict) -> dict:
    """The parameters of a `create_record` of an actant whose one description is `description`."""
    label = name.rsplit("/", 1)[-1].capitalize()
    return {
        "name": name,
        "record": {
            "type": "Actant",
            "fields": {"label": [label], "description": [description], "participatesIn": [IRI]},
            "scope": {"case": "hotel-keys"},
        },
    }


CREATES = (created(PORTER, LANGUAGE), created(BELL, TYPED))
START = {"entry": "ant", "justification": "the first state", "seed": SEED["ant"]}


def exactly_plain(value) -> bool:
    """Whether `value` is plain data all through: dicts with text keys, lists, and values of exactly the types
    str, int, float, bool or None (no subclass of any)."""
    if type(value) is dict:
        return all(type(k) is str and exactly_plain(v) for k, v in value.items())
    if type(value) is list:
        return all(exactly_plain(v) for v in value)
    return value is None or type(value) in (str, int, float, bool)


def assert_kept(records: dict) -> None:
    assert records[PORTER]["fields"]["description"] == [LANGUAGE]
    assert records[BELL]["fields"]["description"] == [TYPED]
    assert records[PORTER]["fields"]["participatesIn"] == [IRI]
    assert exactly_plain(records)


def test_R5_terms_keep_language_and_datatype_through_the_mcp_adapter_on_the_git_store(tmp_path):
    with hosted("ant", GitStore(tmp_path / "service"), "ant-terms") as url:
        assert sdk.client(url, "t-ana").call("surface.start", START)["outcome"] == "result"
        bot = sdk.client(url, "t-bot")
        for params in CREATES:
            got = bot.call("act.create_record", {"mode": "land", "params": params})
            assert got["outcome"] == "result", got
        state = sdk.client(url, "t-ana").call("surface.state", {})
    assert_kept(state["value"]["records"])


def _cli(root, instance: str, actor: str, *argv: str) -> tuple[int, dict]:
    """The command line in local mode, each invocation a new surface over the git store at `root`."""
    binds = [
        Binding(instance, LOCAL, s, actor=s.capitalize(), role=r)
        for s, r in zip(("ana", "bo", "bot"), ROLES["ant"], strict=True)
    ]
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


def test_R5_terms_keep_language_and_datatype_through_the_command_line_on_the_git_store(tmp_path):
    root, instance = tmp_path / "store", "ant-terms"
    status, begun = _cli(root, instance, "ana", "start", *(f"--{k}={v}" for k, v in START.items()))
    assert status == cli_main.EXIT_RESULT, begun
    for params in CREATES:
        status, got = _cli(
            root, instance, "bot", "act", "create_record", "--mode", "land",
            "--params", json.dumps(params),
        )  # fmt: skip
        assert status == cli_main.EXIT_RESULT, got
    status, state = _cli(root, instance, "ana", "state")
    assert status == cli_main.EXIT_RESULT, state
    assert_kept(state["value"]["records"])


def _form_files(store: GitStore, instance: str) -> dict[str, bytes]:
    tree = store.tree(instance, store.head(instance))
    return {p: b for p, b in tree.state_files().items() if p.endswith(".ttl")}


def test_R19_terms_keep_language_and_datatype_in_the_store_s_turtle_and_read_back_plain(tmp_path):
    from byoo_surface import forms

    instance = "ant-terms"
    s = surface(
        installed_of(ANT_BUNDLE),
        bindings=bindings_for("ant", instance),
        store=GitStore(tmp_path / "store"),
    )
    begun = ops.start(s.session(ANA, instance), "ant", "the first state", SEED["ant"])
    assert type(begun).__name__ == "Admitted", begun
    for params in CREATES:
        done = ops.act(s.session(BOT, instance), "create_record", "land", params=params)
        assert isinstance(done, ops.Landed), done
    reopened = surface(
        installed_of(ANT_BUNDLE),
        bindings=bindings_for("ant", instance),
        store=GitStore(tmp_path / "store"),
    )
    records = ops.state(reopened.session(ANA, instance)).records
    assert_kept(records)
    graph = Graph()
    for blob in _form_files(GitStore(tmp_path / "store"), instance).values():
        graph.parse(data=blob.decode(), format="turtle")
    objects = set(graph.objects(URIRef(PORTER))) | set(graph.objects(URIRef(BELL)))
    assert Literal("Gepäckträger", lang="de") in objects
    assert Literal("2026-12-22", datatype=URIRef(XSD_DATE)) in objects
    assert URIRef(NETWORK) in objects
    codec = forms.resolve(ANT_FORM)
    assert codec.read(codec.write(records)) == records
    assert exactly_plain(codec.read(codec.write(records)))


def test_R19_an_rdf_term_is_handed_on_as_its_plain_json_ld_value_object():
    from byoo_surface import forms

    class Text(str):
        pass

    got = forms.plain(
        {
            Text("lang"): Literal("Gepäckträger", lang="de"),
            "typed": Literal("2026-12-22", datatype=URIRef(XSD_DATE)),
            "iri": URIRef(NETWORK),
            "plain": [Literal("x"), Text("y"), 3, 1.5, True, None],
        }
    )
    assert got == {
        "lang": LANGUAGE,
        "typed": TYPED,
        "iri": IRI,
        "plain": ["x", "y", 3, 1.5, True, None],
    }
    assert exactly_plain(got)


def test_R19_the_turtle_codec_hands_on_plain_values_whatever_the_entry_s_reader_returns():
    """An entry's reader that returns rdflib terms as they are: the codec turns each into its value object."""
    from byoo_surface import forms

    here = URIRef(f"{CASE}/thing")
    said = URIRef(f"{CASE}/said")

    def graph(records):
        g = Graph()
        for name, rec in records.items():
            for value in rec["said"]:
                g.add((URIRef(name), said, Literal(value["@value"], lang=value.get("@language"),
                       datatype=URIRef(value["@type"]) if "@type" in value else None)))  # fmt: skip
        return g

    def read(parsed):
        out: dict = {}
        for g in parsed.values():
            for s, _p, o in sorted(g):
                out.setdefault(s, {"said": []})["said"].append(o)
        return out

    form = forms.resolve(
        {"key": "rdf-turtle", "graph": graph, "places": lambda n, r: ["all.ttl"], "read": read}
    )
    records = {str(here): {"said": [LANGUAGE, TYPED]}}
    got = form.read(form.write(records))
    assert list(got) == [str(here)]
    assert sorted(got[str(here)]["said"], key=json.dumps) == sorted(
        [LANGUAGE, TYPED], key=json.dumps
    )
    assert exactly_plain(got)


@pytest.mark.parametrize(
    "term, expected",
    [
        (Literal("x", lang="en-US"), {"@value": "x", "@language": "en-US"}),
        (Literal("x", lang="EN"), {"@value": "x", "@language": "EN"}),
        (
            Literal("042", datatype=URIRef(XSD_INTEGER), normalize=False),
            {"@value": "042", "@type": XSD_INTEGER},
        ),
        (Literal("7", datatype=URIRef(XSD_INTEGER)), {"@value": "7", "@type": XSD_INTEGER}),
        (
            Literal("1.50", datatype=URIRef(XSD_DECIMAL), normalize=False),
            {"@value": "1.50", "@type": XSD_DECIMAL},
        ),
        (
            Literal("TRUE", datatype=URIRef(XSD_BOOLEAN), normalize=False),
            {"@value": "TRUE", "@type": XSD_BOOLEAN},
        ),
    ],
    ids=["en-US", "EN", "integer-042", "integer", "decimal", "boolean"],
)
def test_R19_a_reader_s_term_keeps_its_language_as_written_and_its_datatype_and_lexical_form(
    term, expected
):
    """An entry's reader returning terms as rdflib gives them: language case, datatype and lexical form kept."""
    from byoo_surface import forms

    assert forms.plain(term) == expected
    form = forms.resolve(
        {
            "key": "rdf-turtle",
            "graph": lambda records: Graph(),
            "places": lambda n, r: ["all.ttl"],
            "read": lambda parsed: {"r": {"v": [term]}},
        }
    )
    got = form.read({"all.ttl": b""})
    assert got == {"r": {"v": [expected]}} and exactly_plain(got)
