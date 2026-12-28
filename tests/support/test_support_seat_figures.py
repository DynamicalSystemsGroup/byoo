"""The seat-view figures: one per role-bearing example, drawn by ``support.seat_figures`` and checked there.

The six ``seat-view-<example>.mmd`` files of ``notes/mission-2/logical/figures/`` are this generator's: it renders
them from the examples' declarations through ``support.seats``, and its ``--check`` compares them with the files on
disk. The specification's own figure check (``tests/logical/test_logical_figures.py``) leaves them alone.
"""

from __future__ import annotations

import os
import subprocess
import sys

from support import seat_figures

TEXT = seat_figures.render()
SEAT_VIEWS = [
    f"seat-view-{x}.mmd"
    for x in ("eligibility", "game", "letters", "sensing", "traceability", "tuning")
]


def test_a_seat_view_is_drawn_for_each_role_bearing_example_and_none_for_minimal():
    names = sorted(n for n in TEXT if n.startswith("seat-view-"))
    assert names == [
        f"seat-view-{x}.mmd"
        for x in ("eligibility", "game", "letters", "sensing", "traceability", "tuning")
    ]
    for n in names:
        assert TEXT[n].startswith("---\ntitle:") and "flowchart LR" in TEXT[n]


def test_the_seat_figures_regenerate_with_no_difference():
    assert sorted(TEXT) == SEAT_VIEWS  # nothing else is drawn here
    assert seat_figures.main(["--check"]) == 0


def test_check_mode_exits_non_zero_on_a_stale_or_missing_seat_figure_and_zero_after_regeneration(
    tmp_path,
):
    assert seat_figures.main(["--check"], target=tmp_path) == 1  # every figure is missing
    assert seat_figures.main([], target=tmp_path) == 0
    assert sorted(p.name for p in tmp_path.iterdir()) == SEAT_VIEWS
    assert seat_figures.main(["--check"], target=tmp_path) == 0
    f = tmp_path / "seat-view-game.mmd"
    f.write_text(f.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    assert seat_figures.main(["--check"], target=tmp_path) == 1  # stale
    assert seat_figures.main([], target=tmp_path) == 0
    assert seat_figures.main(["--check"], target=tmp_path) == 0
    (tmp_path / "seat-view-letters.mmd").unlink()
    assert seat_figures.main(["--check"], target=tmp_path) == 1  # missing
    assert seat_figures.main([], target=tmp_path) == 0
    assert seat_figures.main(["--check"], target=tmp_path) == 0


def test_the_seat_check_reports_a_seat_view_it_does_not_draw_and_ignores_the_specifications_figures(
    tmp_path,
):
    assert seat_figures.main([], target=tmp_path) == 0
    for other in ("stage-view.mmd", "loop.mmd", "gds-spec.mmd", "notes.md"):
        (tmp_path / other).write_text("not a seat view\n", encoding="utf-8")
    assert seat_figures.main(["--check"], target=tmp_path) == 0  # not this check's files
    (tmp_path / "seat-view-minimal.mmd").write_text("", encoding="utf-8")
    assert seat_figures.main(["--check"], target=tmp_path) == 1  # a seat view nothing draws


def test_generation_is_deterministic_across_hash_seeds():
    code = "import support.seat_figures as f; print(repr(f.render()))"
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
    assert len(runs) == 1 and seat_figures.render() == seat_figures.render()
