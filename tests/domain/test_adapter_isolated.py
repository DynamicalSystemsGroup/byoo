"""WP5b R-8: the engine is called in one module, and no engine type is in the base's interface.

`grep -rn pyshacl src/byoo` lists one module (the adapter); the adapter takes a data graph and a shapes graph
and returns findings in the registry's terms; nothing in the public interface of `byoo.domain` names a type of
the engine.
"""

import inspect
import subprocess
import typing
from pathlib import Path

from rdflib import RDF, Graph, Literal, Namespace
from rdflib.namespace import SH

from byoo import domain
from byoo.domain import Finding, conform

ROOT = Path(__file__).resolve().parents[2]
EX = Namespace("urn:x:")
CF = Namespace("https://w3id.org/byoo/conform#")

SHAPES = """
@prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix ex: <urn:x:> .
@prefix cf: <https://w3id.org/byoo/conform#> .
ex:S a sh:NodeShape ; cf:rule "R-1" ; sh:targetClass ex:Thing ;
  sh:property [ sh:path ex:name ; sh:minCount 1 ; sh:severity sh:Warning ] .
"""


def test_the_engine_is_named_in_one_module():
    out = subprocess.run(
        ["grep", "-rln", "--include=*.py", "pyshacl", "src/byoo"],
        check=False,
        cwd=ROOT,
        capture_output=True,
        text=True,
    ).stdout.split()
    assert out == ["src/byoo/domain/conform.py"], out


def _types(obj, seen=None):
    """Every class named by the annotations of a public callable and of its dataclass fields."""
    seen = set() if seen is None else seen
    found = set()

    def walk(t):
        for a in typing.get_args(t):
            walk(a)
        if isinstance(t, type) and t not in seen:
            seen.add(t)
            found.add(t)
            if hasattr(t, "__dataclass_fields__"):
                for h in typing.get_type_hints(t).values():
                    walk(h)

    if callable(obj):
        for h in typing.get_type_hints(obj).values():
            walk(h)
    return found


def test_no_engine_type_in_the_interface():
    names = [n for n in domain.__all__ if callable(getattr(domain, n))]
    assert "conform" in names
    for n in names:
        for t in _types(getattr(domain, n)) | {getattr(domain, n)}:
            if inspect.isclass(t) or inspect.isfunction(t):
                assert not t.__module__.startswith("pyshacl"), (n, t)


def test_conform_returns_findings_in_the_registry_terms():
    shapes = Graph().parse(data=SHAPES, format="turtle")
    data = Graph()
    data.add((EX.a, RDF.type, EX.Thing))
    data.add((EX.b, RDF.type, EX.Thing))
    data.add((EX.b, EX.name, Literal("b")))
    found = conform(data, shapes)
    assert [type(f) for f in found] == [Finding]
    f = found[0]
    assert (f.rule, f.tier, f.record, f.place) == ("R-1", "warning", str(EX.a), "name")


def test_conform_reads_the_tier_from_the_severity_it_is_given():
    shapes = Graph().parse(data=SHAPES, format="turtle")
    data = Graph()
    data.add((EX.a, RDF.type, EX.Thing))
    (f,) = conform(data, shapes, tiers={SH.Warning: "soft-error"})
    assert f.tier == "soft-error"


def test_a_shape_without_a_rule_id_is_refused():
    shapes = Graph().parse(data=SHAPES.replace('cf:rule "R-1" ;', ""), format="turtle")
    data = Graph()
    data.add((EX.a, RDF.type, EX.Thing))
    try:
        conform(data, shapes)
    except ValueError as e:
        assert "rule" in str(e)
    else:
        raise AssertionError("a shape with no rule id was accepted")
