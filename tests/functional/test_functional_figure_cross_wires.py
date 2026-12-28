"""Wires across resolutions are drawn from the previous resolution to their consumer, never as loops or into space."""

import re
from pathlib import Path

import pytest
from functional import byoo, figures
from functional import influence as inf
from functional.diagram import mermaid

FIGURES = Path(__file__).resolve().parents[2] / "notes/mission-2/functional/figures"
NODE = re.compile(r"^\s*(\w+)(?:\(\[|\[\[|\{\{|\[|\(|\{)")
EDGE = re.compile(r'^\s*(\w+) (--|-\.) "(.*)" (-->|\.->) (\w+)$')
RESOLUTIONS = {"resolution": byoo.RESOLUTION, "minimal": byoo.minimal().reduce()}


def parse(text: str):
    nodes = {m[1] for line in text.splitlines() if (m := NODE.match(line)) and m[1] != "subgraph"}
    edges = [m.groups() for line in text.splitlines() if (m := EDGE.match(line))]
    return nodes, edges


def texts(key: str) -> dict[str, str]:
    """The generated text and, for the files on disk, the committed text."""
    name = "resolution.mmd" if key == "resolution" else "minimal-resolution.mmd"
    return {
        "generated": mermaid(RESOLUTIONS[key]),
        "file": (FIGURES / name).read_text(encoding="utf-8"),
    }


@pytest.mark.parametrize("source", ["generated", "file"])
@pytest.mark.parametrize("key", RESOLUTIONS)
def test_no_self_loop_and_no_dangling_edge(key, source):
    nodes, edges = parse(texts(key)[source])
    assert edges
    for a, _, _, _, b in edges:
        assert a != b
        assert a in nodes
        assert b in nodes


@pytest.mark.parametrize("source", ["generated", "file"])
@pytest.mark.parametrize("key", RESOLUTIONS)
def test_each_cross_wire_once_from_previous_resolution_to_consumer(key, source):
    resolution = RESOLUTIONS[key]
    text = texts(key)[source]
    nodes, edges = parse(text)
    stubs = {n for n in nodes if re.fullmatch(r"p\d+", n)}
    ids = {b.name: f"b{i}" for i, b in enumerate(resolution.blocks)}
    dotted = [e for e in edges if e[1] == "-."]
    assert len(dotted) == len(resolution.cross)
    assert all(a in stubs for a, *_ in dotted)
    for c in resolution.cross:
        found = [e for e in dotted if e[2].startswith(f"{c.name}:") and e[4] == ids[c.target.name]]
        assert len(found) == 1
    assert "resolution n−1" in text


def influence_texts() -> dict[str, str]:
    return {
        "generated": figures.influence(),
        "file": (FIGURES / "influence.mmd").read_text(encoding="utf-8"),
    }


@pytest.mark.parametrize("source", ["generated", "file"])
def test_influence_no_self_loop_and_no_dangling_edge(source):
    nodes, edges = parse(influence_texts()[source])
    assert edges
    for a, _, _, _, b in edges:
        assert a != b
        assert a in nodes
        assert b in nodes


@pytest.mark.parametrize("source", ["generated", "file"])
def test_influence_lagged_arcs_drawn_from_a_previous_resolution_stub(source):
    text = influence_texts()[source]
    _, edges = parse(text)
    stubs = {a for a, *_ in edges if re.fullmatch(r"p\d+", a)}
    lagged = [a for a in inf.ARCS if a.lag.resolutions >= 1]
    from_stub = [e for e in edges if e[0] in stubs]
    assert len(from_stub) == len(lagged)
    for a in lagged:
        target = figures.node_id(a.target)
        assert (
            sum(1 for e in from_stub if e[4] == target and e[2].startswith(a.paths[0].wires[0]))
            == 1
        )
    # every other edge runs between real nodes of one slice (or the n-or-earlier arc)
    assert all(not re.fullmatch(r"p\d+", b) for *_, b in edges)
    assert "resolution n−1" in text
