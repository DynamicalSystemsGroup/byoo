"""The figures (D-7) regenerate from the executable specification with no difference (R-9)."""

from __future__ import annotations

import os
import re
import subprocess
import sys

from functional import figures
from functional import influence as inf


def test_the_figures_regenerate_with_no_difference():
    assert figures.main(["--check"]) == 0


def test_check_mode_exits_non_zero_on_any_difference_or_extra_file(tmp_path):
    assert figures.main(["--check"], target=tmp_path) == 1
    assert figures.main([], target=tmp_path) == 0
    assert figures.main(["--check"], target=tmp_path) == 0
    figure = tmp_path / "resolution.mmd"
    figure.write_text(figure.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    assert figures.main(["--check"], target=tmp_path) == 1
    assert figures.main([], target=tmp_path) == 0
    (tmp_path / ".DS_Store").write_text("", encoding="utf-8")
    assert figures.main(["--check"], target=tmp_path) == 0
    (tmp_path / "old.mmd").write_text("", encoding="utf-8")
    assert figures.main(["--check"], target=tmp_path) == 1


def test_generation_is_deterministic_across_hash_seeds():
    code = "import functional.figures as f; print(repr(f.render()))"
    runs = {
        subprocess.run(
            [sys.executable, "-c", code],
            env={**os.environ, "PYTHONHASHSEED": seed},
            capture_output=True,
            text=True,
            check=True,
        ).stdout
        for seed in ("1", "2", "3")
    }
    assert len(runs) == 1


def test_the_influence_figure_draws_every_node_by_kind_and_every_arc():
    text = figures.render()["influence.mmd"]
    for nid, node in inf.NODES.items():
        opened, _ = figures.SHAPES[node.kind]
        assert re.search(rf"^ +{figures.node_id(nid)}{re.escape(opened)}", text, re.MULTILINE), nid
    assert text.count(" --> ") + text.count(" .-> ") == len(inf.ARCS)
    assert "metric evaluation of slice n+1" in text


def test_the_mapping_table_lists_every_node_and_arc():
    text = figures.render()["influence-to-resolution.md"]
    for nid in inf.NODES:
        assert f"\n| {nid} |" in text, nid
    for a in inf.ARCS:
        assert f"\n| {a.source} → {a.target} |" in text, a
