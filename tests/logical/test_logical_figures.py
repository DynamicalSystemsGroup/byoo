"""The logical figures (WP14d-U14, D-6, R-11, R-12): stage view, closed loop and gds-viz figure."""

from __future__ import annotations

import os
import re
import subprocess
import sys
from collections import defaultdict

import gds_viz
from functional.gds_bridge import build
from logical import board, figures
from logical.step import STEP, WIRES

TEXT = figures.render()
STAGE = TEXT["stage-view.mmd"]
IDS = {b.name: f"b{i}" for i, b in enumerate(STEP.blocks)}


def test_the_figures_regenerate_with_no_difference():
    assert figures.main(["--check"]) == 0


def test_check_mode_exits_non_zero_on_any_difference_or_extra_file(tmp_path):
    assert figures.main(["--check"], target=tmp_path) == 1
    assert figures.main([], target=tmp_path) == 0
    assert figures.main(["--check"], target=tmp_path) == 0
    f = tmp_path / "loop.mmd"
    f.write_text(f.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    assert figures.main(["--check"], target=tmp_path) == 1
    assert figures.main([], target=tmp_path) == 0
    (tmp_path / "old.mmd").write_text("", encoding="utf-8")
    assert figures.main(["--check"], target=tmp_path) == 1


def test_the_specifications_check_leaves_the_seat_views_to_their_own_generator(tmp_path):
    assert sorted(TEXT) == ["gds-spec.mmd", "loop.mmd", "stage-view.mmd"]
    assert figures.main([], target=tmp_path) == 0
    assert sorted(p.name for p in tmp_path.iterdir()) == sorted(TEXT)  # no seat view is written
    (tmp_path / "seat-view-x.mmd").write_text("not a figure of this generator\n", encoding="utf-8")
    assert figures.main(["--check"], target=tmp_path) == 0  # neither stale nor an extra file
    (tmp_path / "old.mmd").write_text("", encoding="utf-8")
    assert figures.main(["--check"], target=tmp_path) == 1  # any other extra file is reported
    (tmp_path / "old.mmd").unlink()
    (tmp_path / "loop.mmd").unlink()
    assert figures.main(["--check"], target=tmp_path) == 1  # and a missing figure of its own


def test_generation_is_deterministic_across_hash_seeds():
    code = "import logical.figures as f; print(repr(f.render()))"
    env = {**os.environ, "PYTHONPATH": os.pathsep.join(sys.path)}
    runs = {
        subprocess.run(
            [sys.executable, "-c", code],
            env={**env, "PYTHONHASHSEED": seed},
            capture_output=True,
            text=True,
            check=True,
        ).stdout
        for seed in ("1", "2", "3")
    }
    assert len(runs) == 1 and figures.render() == figures.render()


# The stage view.


def test_every_block_is_in_exactly_one_stage():
    seen = [b for blocks in figures.STAGES.values() for b in blocks]
    assert sorted(seen) == sorted(b.name for b in STEP.blocks)
    assert len(seen) == len(set(seen))
    for name, id_ in IDS.items():
        assert len(re.findall(rf"^ +{id_}[\[({{]", STAGE, re.MULTILINE)) == 1, name


def test_the_stage_graph_is_an_acyclic_chain():
    stage = figures.stage_of()
    edges = {(stage[w.source.name], stage[w.target.name]) for w in STEP.wires} - {
        (i, i) for i in range(9)
    }
    assert all(a < b for a, b in edges)  # every wire runs forward, so no cycle
    succ = defaultdict(set)
    for a, b in edges:
        succ[a].add(b)
    order, done = [], set()

    def visit(n, path=()):
        assert n not in path, "cycle"
        if n not in done:
            for m in sorted(succ[n]):
                visit(m, (*path, n))
            done.add(n)
            order.append(n)

    for n in sorted(figures.STAGES):
        visit(n)
    assert sorted(order) == sorted(figures.STAGES)
    # a chain: each stage after the first has a wire (or gate) from the one before
    for n in sorted(figures.STAGES)[1:]:
        assert any(b == n for _, b in edges)


def test_the_rule_check_is_placed_with_the_estimate_it_reads():
    stage = figures.stage_of()
    assert stage["rule check"] == stage["loss evaluation"] == stage["loss inputs"]
    assert stage["state check"] == stage["role check"] < stage["rule check"] < stage["decide"]


def test_verdict_only_wires_are_folded_into_gates():
    verdicts = {k: w for k, w in WIRES.items() if w.source_type.__name__ == "Verdict"}
    assert verdicts
    for k, w in verdicts.items():
        assert k in STAGE and "gate" in STAGE, k
        assert f'{IDS[w.source.name]} -- "{w.source_port}' not in STAGE
        assert f"{IDS[w.source.name]} --" not in "".join(
            line for line in STAGE.splitlines() if "Verdict" in line and "gate" not in line
        )
    assert "Verdict" not in "".join(
        line for line in STAGE.splitlines() if "-->" in line and " -- " in line
    )


def test_record_flows_are_folded_into_the_record_stage():
    stage = figures.stage_of()
    inside = [w for w in STEP.wires if stage[w.target.name] == 8 and stage[w.source.name] == 8]
    assert inside
    for w in inside:  # drawn nowhere: folded into the stage
        assert f"{IDS[w.source.name]} --" not in STAGE or f"--> {IDS[w.target.name]}" not in STAGE
    for src in {w.source.name for w in STEP.wires if stage[w.target.name] == 8} - set(
        figures.STAGES[8]
    ):
        assert re.search(rf"^ +{IDS[src]} -- \".*\" --> s8$", STAGE, re.MULTILINE), src


def test_no_stage_view_wire_is_a_self_loop_or_dangles():
    declared = set(re.findall(r"^ +(\w+)[\[({]", STAGE, re.MULTILINE)) | set(
        re.findall(r"^ +subgraph (\w+)", STAGE, re.MULTILINE)
    )
    for a, b in re.findall(
        r"^ +(\w+) (?:--|-\.|==).*?(?:-->|\.->|==>) (\w+)$", STAGE, re.MULTILINE
    ):
        assert a != b
        assert a in declared and b in declared, (a, b)


def test_slot_markers_equal_the_boards_classification():
    for b in STEP.blocks:
        e = board.BOARD[b.name]
        marker = e.classification + (f" · {e.kind}" if e.classification == "slot" else "")
        line = next(l for l in STAGE.splitlines() if re.match(rf"^ +{IDS[b.name]}[\[({{]", l))
        assert f"<br/>{marker}" in line, b.name
        assert re.search(
            rf"^ +class .*\b{IDS[b.name]}\b.* {figures.css(e)}$", STAGE, re.MULTILINE
        ), b.name


def test_the_boundaries_are_annotations():
    for name, id_ in IDS.items():
        line = next(l for l in STAGE.splitlines() if re.match(rf"^ +{id_}[\[({{]", l))
        own = board.BOUNDARY.get(name)
        if own:
            assert f"boundary: {own}" in line, name


def _assert_cross_wires_from_previous_step(text, ids):
    stubs = re.findall(r'^ +(p\d+)\["', text, re.MULTILINE)
    assert stubs and len(set(stubs)) == len(stubs)
    edges = re.findall(r'^ +(\w+) -\. "(.*?)" \.-> (\w+)$', text, re.MULTILINE)
    for src, label, dst in edges:
        assert src in stubs and src != dst, (
            label
        )  # no self-loop, none from outside the previous step
    for c in STEP.cross:
        label = f"{c.name}: {c.source_port} → {c.target_port}: {c.source_type.__name__}"
        hits = [e for e in edges if e[1] == label and e[2] == ids[c.target.name]]
        assert len(hits) == 1, label


def test_each_cross_step_wire_appears_once_from_a_previous_step_node():
    loop = TEXT["loop.mmd"]
    _assert_cross_wires_from_previous_step(STAGE, IDS)
    _assert_cross_wires_from_previous_step(loop, figures.LOOP_IDS)
    for link in ("CL-1", "CL-2", "CL-4"):  # the loop's own wires from earlier steps
        assert len(re.findall(rf'-\. "{link}: ', loop)) == 1, link
    assert len(re.findall(r" -\. ", loop)) == len(STEP.cross) + 3  # nothing else is dotted


def test_the_loop_shows_the_operators_the_step_and_the_world():
    loop = TEXT["loop.mmd"]
    for needle in ("operators", "listing evaluation", "request", "step n", "world", "plant",
                   "CL-3", "CL-5", "disturbance input", "land", "observe"):  # fmt: skip
        assert needle in loop, needle


# The gds-viz figure.


def test_the_gds_figure_is_gds_viz_of_the_verified_spec():
    spec, _ = build(STEP)
    assert TEXT["gds-spec.mmd"].endswith(gds_viz.spec_to_mermaid(spec) + "\n")


def test_the_translation_keeps_every_block_and_wire():
    spec, _ = build(STEP)
    assert sorted(spec.blocks) == sorted(b.name for b in STEP.blocks)
    counts = {n: len(w.wires) for n, w in spec.wirings.items()}
    assert counts == {STEP.name: len(STEP.wires), f"{STEP.name} across steps": len(STEP.cross)}
    pairs = {(w.source.name, w.target.name) for w in (*STEP.wires, *STEP.cross)}
    drawn = set()
    text = gds_viz.spec_to_mermaid(spec)
    for a, b in re.findall(r"^ +(\w+) -->(?:\|.*?\|)? (\w+)$", text, re.MULTILINE):
        drawn.add((a, b))
    assert drawn == {(a.replace(" ", "_"), b.replace(" ", "_")) for a, b in pairs}


# The seat views (WP14d-U10).


def test_a_seat_view_is_drawn_for_each_role_bearing_example_and_none_for_minimal():
    names = sorted(n for n in TEXT if n.startswith("seat-view-"))
    assert names == [
        f"seat-view-{x}.mmd"
        for x in ("eligibility", "game", "letters", "sensing", "traceability", "tuning")
    ]
    for n in names:
        assert TEXT[n].startswith("---\ntitle:") and "flowchart LR" in TEXT[n]


def test_the_loop_labels_break_before_the_id_and_the_reply_stub_has_its_own_frame():
    loop = TEXT["loop.mmd"]
    assert "credential: Credential<br/>(W-1)" in loop
    assert 'subgraph earlier ["an earlier step"]' in loop
    prev = loop.split('subgraph prev ["step n−1"]')[1].split("\n    end")[0]
    assert "reply" not in prev


def test_the_cl4_link_is_long_so_its_label_clears_the_operators_title():
    assert 'Result, from an earlier step" -..-> req' in TEXT["loop.mmd"]
