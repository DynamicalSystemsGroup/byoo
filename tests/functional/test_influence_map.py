"""The influence diagram maps onto the resolution DAG: section 5 of the spec and its Proposition 4 (R-9).

The node, arc and closed-loop tables are read from ``spec.md`` and compared row by row with
``functional.influence``, so a transcription slip fails. Each clause of Proposition 4 has a test,
and the checks have planted faults: among them a wrong wire on a path, a node on the wrong block, a
path left out, a chain on a direct arc, a dropped arc, every route to N-27 but the one admitted, and
an added cycle.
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
from support.hookup import with_persisting_hookup

SPEC = (ROOT / "notes" / "mission-2" / "functional" / "spec.md").read_text(encoding="utf-8")
TOKEN = re.compile(r"((?:W|CL)-\d+)(?: \[(C-K\d(?::\w+)?)\])?")
RESOLUTION_WIRES = {**byoo.WIRES, **byoo.CROSS}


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


def test_the_closed_loop_wires_are_the_spec_s_table_and_leave_the_resolution_unchanged():
    rows = table("| Id | Source port | Target port | Type |")
    assert [r[0] for r in rows] == list(inf.LOOP)
    for cid, source, target, kind in rows:
        link = inf.LOOP[cid]
        ends = re.findall(r"`([^`]+)\.(\w+)`", source + target)
        assert ends == [(link.source, link.source_port), (link.target, link.target_port)], cid
        assert link.type == kind, cid
    by_name = {b.name: b for b in byoo.RESOLUTION.blocks}
    sources = {(x.source, x.source_port, x.type) for x in inf.LOOP.values() if x.source in by_name}
    assert {(b, p, by_name[b].port("output", p).type.__name__) for b, p, _ in sources} == sources
    assert sources == {("advance", "held", "Held"), ("actuate", "world", "World"),
                       ("reply", "result", "Result")}  # fmt: skip
    assert by_name.keys().isdisjoint(inf.LOOP_BLOCKS) and set(inf.LOOP).isdisjoint(RESOLUTION_WIRES)
    assert (len(byoo.RESOLUTION.blocks), len(byoo.RESOLUTION.wires)) == (20, 47)


def test_the_counts_are_the_spec_s():
    assert len(inf.NODES) == 27 and len(inf.ARCS) == 61
    graph = inf.unroll(inf.ARCS, slices=3, actors=2, metrics=4)
    per_slice = Counter(k for _, k, _ in graph)
    assert per_slice == {0: 23 + 2 * 2 + 4 + 1, 1: 23 + 2 * 2 + 4, 2: 23 + 2 * 2 + 4}
    kinds = Counter(inf.NODES[n].kind for n, k, _ in graph if k == 1)
    assert kinds == {inf.Kind.CHANCE: 3, inf.Kind.DECISION: 2, inf.Kind.DETERMINISTIC: 22,
                     inf.Kind.UTILITY: 4}  # fmt: skip


def test_proposition_4a_every_arc_s_paths_are_chains_of_wires_between_its_blocks():
    assert inf.problems() == []


def test_proposition_4a_blk_is_a_homomorphism_into_the_closed_loop_dag_s_reachability():
    g = inf.unroll(inf.ARCS, slices=3, actors=2, metrics=2)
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


def _without(*couplings: str) -> Binding:
    """The full class with couplings or declarations null, and the blocks they own null-filled."""
    full = byoo.full()
    fills = dict(full.filling.fills)
    for b in byoo.RESOLUTION.of_tier(Tier.CONCRETE):
        if b.owner and {b.owner, b.owner.split(":")[0]} & set(couplings):
            fills[b.name] = NullFill("constant")
    filling = Filling(byoo.RESOLUTION, f"no {', '.join(couplings)}", fills, (), couplings)
    return Binding(filling, "instance", full.binds)


DECLARATIONS = ("C-K4:condition", "C-K4:binding", "C-K4:rule")
CLASSES = {
    "full": byoo.full(),
    "minimal": byoo.minimal(),
    "minimal, hookup unbound": with_persisting_hookup(byoo.minimal(), None),
    "positions only": byoo.minimal(null_couplings=("C-K2",)),
} | {f"without {c}": _without(c) for c in (*byoo.COUPLINGS, *DECLARATIONS)}
CLASSES["without C-K3 and C-K4:binding"] = _without("C-K3", "C-K4:binding")


def _kept(binding: Binding) -> set[str]:
    """The ids of the resolution's wires that survive a class's reduction."""
    resolution = binding.reduce()
    return {k for k, w in RESOLUTION_WIRES.items() if w in (*resolution.wires, *resolution.cross)}


@pytest.mark.parametrize("name", CLASSES)
def test_proposition_4b_an_arc_exists_exactly_when_one_of_its_paths_survives_reduction(name):
    binding = CLASSES[name]
    resolution, off = binding.reduce(), binding.filling.off
    blocks = {b.name for b in resolution.blocks} | set(inf.LOOP_BLOCKS)
    wires = _kept(binding)
    wires |= {k for k, w in inf.LOOP.items() if {w.source, w.target} <= blocks}
    for a in inf.ARCS:
        ends = {inf.NODES[a.source].block, inf.NODES[a.target].block} <= blocks
        noted = [[replace(byoo.WIRES[w], coupling=d) for w, d in p.notes] for p in a.paths]
        exists = ends and any(not any(x.leaves_with & off for x in xs) for xs in noted)
        survives = any(set(p.wires) <= wires for p in a.paths)
        assert exists == survives, (name, a)


def test_an_or_arc_vanishes_only_when_both_of_its_alternatives_go():
    (arc,) = [a for a in inf.ARCS if (a.source, a.target) == ("N-10", "N-13")]
    both = "without C-K3 and C-K4:binding"
    for name in ("full", "without C-K3", "without C-K4:binding", both):
        wires = _kept(CLASSES[name])
        assert any(set(p.wires) <= wires for p in arc.paths) == (name != both), name


def test_proposition_4c_every_block_and_every_wire_is_accounted_for():
    images = {n.block for n in inf.NODES.values()}
    assert images == {b.name for b in byoo.RESOLUTION.blocks} | set(inf.LOOP_BLOCKS)
    on_paths = {w for a in inf.ARCS for p in a.paths for w in p.wires}
    assert on_paths == {f"W-{i}" for i in range(1, 54)} | set(inf.LOOP)


def test_proposition_4d_every_arc_but_those_into_n5_and_n6_lies_in_section_4_s_resolution():
    for a in inf.ARCS:
        wires = {w for p in a.paths for w in p.wires}
        assert (wires <= set(RESOLUTION_WIRES)) == (a.target not in ("N-5", "N-6")), a


def test_proposition_4e_the_diagram_and_the_closed_loop_dag_are_acyclic():
    graphlib.TopologicalSorter(inf.unroll(inf.ARCS, slices=4, actors=3, metrics=2)).prepare()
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

N13_VIA_W24 = (*N13.paths, inf.Path(("W-18", "W-24")))
N7_N13 = next(a for a in inf.ARCS if (a.source, a.target) == ("N-7", "N-13"))
N7_N13_VIA_W24 = (*N7_N13.paths, inf.Path(("W-7", "W-24")))
N10_N18 = inf.Arc("N-10", "N-18", (inf.Path(("W-18", "W-23")),))
N5_N4 = inf.Arc("N-5", "N-4", (inf.Path(("CL-3",)),), inf.Lag(0, True))
N26_N4 = inf.Arc("N-26", "N-4", (inf.Path(("CL-4",)),), inf.Lag(1, True))


def _drop(source, target):
    return tuple(a for a in inf.ARCS if (a.source, a.target) != (source, target))


FAULTS = ("wrong wire", "broken chain", "unknown wire", "wrong block", "lost lag", "coarse note",
          "incomplete", "empty path", "chain on a direct arc", "chain on a direct arc from intake",
          "chain on a new direct arc", "dropped arc", "dropped chain arc",
          "a parent for the arrival order", "a result for the arrival order")  # fmt: skip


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
        (
            inf.NODES,
            _edit(inf.ARCS, "N-10", "N-13", paths=N13_VIA_W24),
            "N-10 -> N-13: ('W-18', 'W-24') is a chain",
        ),
        (
            inf.NODES,
            _edit(inf.ARCS, "N-7", "N-13", paths=N7_N13_VIA_W24),
            "N-7 -> N-13: ('W-7', 'W-24') is a chain",
        ),
        (inf.NODES, (*inf.ARCS, N10_N18), "N-10 -> N-18: ('W-18', 'W-23') is a chain"),
        (inf.NODES, _drop("N-14", "N-16"), "N-14 -> N-16: no arc"),
        (inf.NODES, _drop("N-20", "N-27"), "N-20 -> N-27: no arc"),
        (inf.NODES, (*inf.ARCS, N5_N4), "N-5 -> N-4: an arc"),
        (inf.NODES, (*inf.ARCS, N26_N4), "N-26 -> N-4: an arc"),
    ],
    ids=FAULTS,
)
def test_the_path_check_names_each_planted_fault(nodes, arcs, named):
    found = inf.problems(nodes, arcs)
    assert any(named in p for p in found), found


def _routes_to_metrics(source: inf.Node) -> set[tuple[str, ...]]:
    """Every chain of up to six wires from a node's ports to metric evaluation one index on."""
    found = set()

    def go(path: tuple[str, ...], at: str, lag: inf.Lag) -> None:
        for w, x in inf.WIRING.items():
            if x.source != at or w in path or (not path and x.source_port not in source.ports):
                continue
            if (span := inf.total([lag, x.lag])).resolutions == 1 and x.target == inf.LE:
                found.add((*path, w))
            elif span.resolutions <= 1 and len(path) < 5:
                go((*path, w), x.target, span)

    go((), source.block, inf.SAME)
    return found


@pytest.mark.parametrize(
    ("source", "excluded"),
    [
        ("N-20", {("W-47", "W-25", "W-27", "W-28"), ("W-47", "W-18", "W-24", "W-27", "W-28")}),
        ("N-21", {("W-50", "W-26", "W-27", "W-28"), ("W-49", "W-8", "W-27", "W-28")}),
    ],
)
def test_n27_s_chains_are_exactly_the_routes_its_rule_by_port_admits(source, excluded):
    (arc,) = [a for a in inf.ARCS if (a.source, a.target) == (source, "N-27")]
    listed, routes = {p.wires for p in arc.paths}, _routes_to_metrics(inf.NODES[source])
    assert listed == inf.chains(inf.NODES[source], inf.NODES["N-27"]) and len(listed) == 1
    assert listed | excluded < routes
    for r in routes - listed:
        notes = tuple((w, c) for w in r if (c := inf.WIRING[w].coupling))
        for paths in ((*arc.paths, inf.Path(r, notes)), (inf.Path(r, notes),)):
            found = inf.problems(arcs=_edit(inf.ARCS, source, "N-27", paths=paths))
            assert any(p.startswith(f"{source} -> N-27: chains") for p in found), r


def test_a_direct_wire_into_the_next_slice_s_metric_evaluation_keeps_the_tables_valid():
    """A correct change to section 4: actuate.world wired straight to metric evaluation at lag 1."""
    links = {
        **inf.WIRING,
        "W-99": inf.Link("actuate", "world", inf.LE, "world", "World", inf.BEFORE),
    }
    (n27,) = [a for a in inf.ARCS if (a.source, a.target) == ("N-20", "N-27")]
    arcs = _edit(inf.ARCS, "N-20", "N-27", paths=(*n27.paths, inf.Path(("W-99",))))
    new = [inf.Arc("N-20", t, (inf.Path(("W-99",)),), inf.BEFORE) for t in ("N-15", "N-16")]
    assert inf.problems(arcs=(*arcs, *new), links=links) == []
    assert inf.problems(arcs=arcs, links=links) != []


def test_n1_carries_every_port_an_arc_from_the_slice_before_leaves_by():
    n1 = inf.NODES["N-1"]
    assert n1.block == inf.LOOP_BLOCKS[1]
    ports = {inf.WIRING[p.wires[0]].source_port for a in inf.ARCS if a.source in inf.STANDS_FOR
             and a.lag == inf.BEFORE for p in a.paths}  # fmt: skip
    assert ports == {"world", "held"} and ports <= set(n1.ports)
    assert {p.wires[0] for a in inf.ARCS if a.source in inf.STANDS_FOR and a.lag == inf.BEFORE
            for p in a.paths} <= set(inf.INITIAL)  # fmt: skip


def test_an_added_cycle_is_caught():
    arcs = (*inf.ARCS, inf.Arc("N-18", "N-7", (inf.Path(("W-10",)),)))
    with pytest.raises(graphlib.CycleError):
        graphlib.TopologicalSorter(inf.unroll(arcs, slices=2, actors=1, metrics=1)).prepare()
