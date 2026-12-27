"""Cross-step wires are drawn from the previous step to their consumer, never as loops or into space."""

import re
from pathlib import Path

import pytest
from functional import byoo
from functional.diagram import mermaid

FIGURES = Path(__file__).resolve().parents[2] / "notes/mission-2/functional/figures"
NODE = re.compile(r"^\s*(\w+)(?:\(\[|\[\[|\{\{|\[|\(|\{)")
EDGE = re.compile(r'^\s*(\w+) (--|-\.) "(.*)" (-->|\.->) (\w+)$')
STEPS = {"step": byoo.STEP, "minimal": byoo.minimal().reduce()}


def parse(text: str):
    nodes = {m[1] for line in text.splitlines() if (m := NODE.match(line)) and m[1] != "subgraph"}
    edges = [m.groups() for line in text.splitlines() if (m := EDGE.match(line))]
    return nodes, edges


def texts(key: str) -> dict[str, str]:
    """The generated text and, for the files on disk, the committed text."""
    name = "step.mmd" if key == "step" else "minimal-step.mmd"
    return {"generated": mermaid(STEPS[key]), "file": (FIGURES / name).read_text(encoding="utf-8")}


@pytest.mark.parametrize("source", ["generated", "file"])
@pytest.mark.parametrize("key", STEPS)
def test_no_self_loop_and_no_dangling_edge(key, source):
    nodes, edges = parse(texts(key)[source])
    assert edges
    for a, _, _, _, b in edges:
        assert a != b
        assert a in nodes
        assert b in nodes


@pytest.mark.parametrize("source", ["generated", "file"])
@pytest.mark.parametrize("key", STEPS)
def test_each_cross_wire_once_from_previous_step_to_consumer(key, source):
    step = STEPS[key]
    text = texts(key)[source]
    nodes, edges = parse(text)
    stubs = {n for n in nodes if re.fullmatch(r"p\d+", n)}
    ids = {b.name: f"b{i}" for i, b in enumerate(step.blocks)}
    dotted = [e for e in edges if e[1] == "-."]
    assert len(dotted) == len(step.cross)
    assert all(a in stubs for a, *_ in dotted)
    for c in step.cross:
        found = [e for e in dotted if e[2].startswith(f"{c.name}:") and e[4] == ids[c.target.name]]
        assert len(found) == 1
    assert "step n−1" in text
