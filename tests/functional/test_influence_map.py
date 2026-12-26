"""The influence diagram maps onto the step DAG: section 5 of the spec and its Proposition 4 (R-9).

The node, arc and closed-loop tables are read from ``spec.md`` and compared row by row with
``functional.influence``, so a transcription slip fails. Each clause of Proposition 4 has a test, and
the checks have planted faults: among them a wrong wire on a path, a node on the wrong block, a path
left out and an added cycle.
"""

from __future__ import annotations

import graphlib
import re
from collections import Counter
from dataclasses import replace

import pytest
from functional import byoo
from functional import influence as inf
from functional.glossary import ROOT
from functional.model import Binding, Filling, NullFill, Tier

SPEC = (ROOT / "notes" / "mission-2" / "functional" / "spec.md").read_text(encoding="utf-8")
TOKEN = re.compile(r"((?:W|CL)-\d+)(?: \[(C-K\d(?::\w+)?)\])?")
STEP_WIRES = {**byoo.WIRES, **byoo.CROSS}


def table(header: str) -> list[list[str]]:
    """The cells of each row of the spec's table whose header line is ``header``, ``\\|`` unescaped."""
    lines = SPEC.splitlines()
    rows = []
    for line in lines[lines.index(header) + 2 :]:
        if not line.startswith("|"):
            break
        cells = re.split(r"(?<!\\)\|", line.strip()[1:-1])
        rows.append([c.strip().replace("\\|", "|") for c in cells])
    return rows


def spec_path(cell: str) -> tuple[inf.Path, ...]:
    """Section 5.3's path cell: alternatives split by ``|``, chains by ``→``; nothing else may be left."""
    paths = []
    for alternative in cell.split(" | "):
        tokens = [TOKEN.fullmatch(t) for t in alternative.split(" → ")]
        assert all(tokens), f"left over in {cell!r}"
        notes = tuple((t[1], t[2]) for t in tokens if t[2])
        paths.append(inf.Path(tuple(t[1] for t in tokens), notes))
    return tuple(paths)


def spec_arcs() -> list[inf.Arc]:
    arcs = []
    for target, parent, path, notes in table("| Target | Parent | Path | Notes |"):
        if parent.endswith("⁻"):
            lag = inf.Lag(1)
        elif "\\le n" in notes:
            lag = inf.Lag(0, True)
        elif "< n" in notes:
            lag = inf.Lag(1, True)
        else:
            lag = inf.Lag()
        arcs.append(inf.Arc(parent.rstrip("⁻"), target, spec_path(path), lag))
    return arcs


def test_the_nodes_are_the_spec_s_table():
    rows = table("| Node | Variable | Kind | Plate | Block ($\\mathrm{blk}$) | Port |")
    assert [r[0] for r in rows] == list(inf.NODES)
    for nid, variable, kind, plate, block, port in rows:
        n = inf.NODES[nid]
        assert (n.variable, n.kind.value) == (variable, re.split(r"[,;]", kind)[0]), nid
        assert (n.plate or "", n.first_slice_only) == (plate, "slice 0 only" in kind), nid
        assert n.block == re.sub(r" \(5\.2\)| of slice \$n\+1\$", "", block), nid
        assert n.lead == (1 if "of slice $n+1$" in block else -1 if nid == "N-1" else 0), nid
        assert list(n.ports) == (re.findall(r"`(\w+)`", port) or port.split("; ")), nid


def test_the_arcs_are_the_spec_s_table():
    assert spec_arcs() == list(inf.ARCS)


def test_the_closed_loop_wires_are_the_spec_s_table_and_leave_the_step_unchanged():
    rows = table("| Id | Source port | Target port | Type |")
    assert [r[0] for r in rows] == list(inf.LOOP)
    for cid, source, target, kind in rows:
        link = inf.LOOP[cid]
        ends = re.findall(r"`([^`]+)\.(\w+)`", source + target)
        assert ends == [(link.source, link.source_port), (link.target, link.target_port)], cid
        assert link.type == kind, cid
    by_name = {b.name: b for b in byoo.STEP.blocks}
    sources = {(x.source, x.source_port, x.type) for x in inf.LOOP.values() if x.source in by_name}
    assert {(b, p, by_name[b].port("output", p).type.__name__) for b, p, _ in sources} == sources
    assert sources == {("advance", "held", "Held"), ("land", "world", "World"),
                       ("reply", "result", "Result")}  # fmt: skip
    assert by_name.keys().isdisjoint(inf.LOOP_BLOCKS) and set(inf.LOOP).isdisjoint(STEP_WIRES)
    assert (len(byoo.STEP.blocks), len(byoo.STEP.wires)) == (20, 46)


def test_the_counts_are_the_spec_s():
    assert len(inf.NODES) == 27 and len(inf.ARCS) == 60
    graph = inf.unroll(inf.ARCS, slices=3, actors=2, losses=4)
    per_slice = Counter(k for _, k, _ in graph)
    assert per_slice == {0: 23 + 2 * 2 + 4 + 1, 1: 23 + 2 * 2 + 4, 2: 23 + 2 * 2 + 4}
    kinds = Counter(inf.NODES[n].kind for n, k, _ in graph if k == 1)
    assert kinds == {inf.Kind.CHANCE: 3, inf.Kind.DECISION: 2, inf.Kind.DETERMINISTIC: 22,
                     inf.Kind.UTILITY: 4}  # fmt: skip


def test_proposition_4a_every_arc_s_paths_are_chains_of_wires_between_its_blocks():
    assert inf.problems() == []


def test_proposition_4a_blk_is_a_homomorphism_into_the_closed_loop_dag_s_reachability():
    g = inf.unroll(inf.ARCS, slices=3, actors=2, losses=2)
    h = inf.unroll_h(slices=4)
    below: dict[tuple[str, int], set[tuple[str, int]]] = {}
    for v in graphlib.TopologicalSorter(h).static_order():
        below[v] = set().union(*({u, *below[u]} for u in h[v]))
    for v, parents in g.items():
        for u in parents:
            assert inf.blk(u) in below[inf.blk(v)], (u, v)


def test_no_arc_joins_two_nodes_of_one_block_at_one_index():
    for a in inf.ARCS:
        s, t = inf.NODES[a.source], inf.NODES[a.target]
        same = a.lag == inf.Lag() and s.lead == t.lead
        assert not (same and s.block == t.block), a


def _without(coupling: str) -> Binding:
    """The full class with one coupling or declaration null, and the blocks it owns null-filled."""
    full = byoo.full()
    fills = dict(full.filling.fills)
    for b in byoo.STEP.of_tier(Tier.CONCRETE):
        if b.owner and coupling in (b.owner, b.owner.split(":")[0]):
            fills[b.name] = NullFill("constant")
    filling = Filling(byoo.STEP, f"no {coupling}", fills, (), (coupling,))
    return Binding(filling, "instance", full.binds)


DECLARATIONS = ("C-K4:condition", "C-K4:binding", "C-K4:rule")
CLASSES = {
    "full": byoo.full(),
    "minimal": byoo.minimal(),
    "minimal, verbose off": byoo.minimal(verbose=False),
    "positions only": byoo.minimal(null_couplings=("C-K2",)),
} | {f"without {c}": _without(c) for c in (*byoo.COUPLINGS, *DECLARATIONS)}


@pytest.mark.parametrize("name", CLASSES)
def test_proposition_4b_an_arc_exists_exactly_when_one_of_its_paths_survives_reduction(name):
    binding = CLASSES[name]
    step, off = binding.reduce(), binding.filling.off
    blocks = {b.name for b in step.blocks} | set(inf.LOOP_BLOCKS)
    wires = {k for k, w in STEP_WIRES.items() if w in (*step.wires, *step.cross)}
    wires |= {k for k, w in inf.LOOP.items() if {w.source, w.target} <= blocks}
    for a in inf.ARCS:
        ends = {inf.NODES[a.source].block, inf.NODES[a.target].block} <= blocks
        noted = [[replace(byoo.WIRES[w], coupling=d) for w, d in p.notes] for p in a.paths]
        exists = ends and any(not any(x.leaves_with & off for x in xs) for xs in noted)
        survives = any(set(p.wires) <= wires for p in a.paths)
        assert exists == survives, (name, a)


def test_proposition_4c_every_block_and_every_wire_is_accounted_for():
    images = {n.block for n in inf.NODES.values()}
    assert images == {b.name for b in byoo.STEP.blocks} | set(inf.LOOP_BLOCKS)
    on_paths = {w for a in inf.ARCS for p in a.paths for w in p.wires}
    assert on_paths == {f"W-{i}" for i in range(1, 53)} | set(inf.LOOP)


def test_proposition_4d_every_arc_but_those_into_n5_and_n6_lies_in_section_4_s_step():
    for a in inf.ARCS:
        wires = {w for p in a.paths for w in p.wires}
        assert (wires <= set(STEP_WIRES)) == (a.target not in ("N-5", "N-6")), a


def test_proposition_4e_the_diagram_and_the_closed_loop_dag_are_acyclic():
    graphlib.TopologicalSorter(inf.unroll(inf.ARCS, slices=4, actors=3, losses=2)).prepare()
    graphlib.TopologicalSorter(inf.unroll_h(slices=4)).prepare()


def _edit(arcs, source, target, **change):
    return tuple(
        replace(a, **change) if (a.source, a.target) == (source, target) else a for a in arcs
    )


def _swap(arcs, source, target, old, new):
    (a,) = [a for a in arcs if (a.source, a.target) == (source, target)]
    paths = tuple(replace(p, wires=tuple(new if w == old else w for w in p.wires)) for p in a.paths)
    return _edit(arcs, source, target, paths=paths)


WRONG_BLOCK = {**inf.NODES, "N-9": replace(inf.NODES["N-9"], block="role check")}
N12 = next(a for a in inf.ARCS if (a.source, a.target) == ("N-10", "N-12"))
COARSE = tuple(replace(p, notes=(("W-20", "C-K4"),)) if "W-20" in p.wires else p for p in N12.paths)
N13 = next(a for a in inf.ARCS if (a.source, a.target) == ("N-10", "N-13"))

FAULTS = ("wrong wire", "broken chain", "unknown wire", "wrong block", "lost lag", "coarse note",
          "incomplete", "empty path")  # fmt: skip


@pytest.mark.parametrize(
    ("nodes", "arcs", "named"),
    [
        (inf.NODES, _swap(inf.ARCS, "N-10", "N-12", "W-18", "W-22"), "N-10 -> N-12"),
        (inf.NODES, _swap(inf.ARCS, "N-20", "N-27", "W-47", "W-48"), "N-20 -> N-27"),
        (inf.NODES, _swap(inf.ARCS, "N-7", "N-8", "W-3", "W-99"), "W-99"),
        (WRONG_BLOCK, inf.ARCS, "N-9"),
        (inf.NODES, _edit(inf.ARCS, "N-21", "N-7", lag=inf.Lag()), "N-21 -> N-7"),
        (inf.NODES, _edit(inf.ARCS, "N-10", "N-12", paths=COARSE), "N-10 -> N-12"),
        (inf.NODES, _edit(inf.ARCS, "N-10", "N-13", paths=N13.paths[1:]), "N-10 -> N-13"),
        (inf.NODES, _edit(inf.ARCS, "N-7", "N-8", paths=(inf.Path(()),)), "N-7 -> N-8"),
    ],
    ids=FAULTS,
)
def test_the_path_check_names_each_planted_fault(nodes, arcs, named):
    found = inf.problems(nodes, arcs)
    assert any(named in p for p in found), found


def test_an_added_cycle_is_caught():
    arcs = (*inf.ARCS, inf.Arc("N-18", "N-7", (inf.Path(("W-10",)),)))
    with pytest.raises(graphlib.CycleError):
        graphlib.TopologicalSorter(inf.unroll(arcs, slices=2, actors=1, losses=1)).prepare()
