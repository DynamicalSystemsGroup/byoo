"""A drawing uses matplotlib's own DejaVu Sans, whatever the machine's font cache holds.

matplotlib keeps one font cache per user (`~/.matplotlib`), shared by every install. A cache written by an install
that found no DejaVu Sans made every drawing fail with "Failed to find font DejaVu Sans".
"""

import subprocess
import sys
from pathlib import Path

EXAMPLES = Path(__file__).resolve().parents[2] / "contracts" / "examples"

SCRIPT = """
import sys
from matplotlib import font_manager

manager = font_manager.fontManager
manager.ttflist = [f for f in manager.ttflist if "DejaVu" not in f.name]  # what a stale cache loads as
manager._findfont_cached.cache_clear()

from scat_tools import draw

drawing = draw.layered(root=sys.argv[1])
assert drawing.png().startswith(b"\\x89PNG"), drawing
assert "<svg" in drawing.svg()
"""


def test_a_font_cache_without_dejavu_sans_does_not_stop_a_drawing():
    run = subprocess.run(
        [sys.executable, "-c", SCRIPT, str(EXAMPLES)], capture_output=True, text=True, check=False
    )
    assert run.returncode == 0, run.stderr[-600:]
    assert "findfont" not in run.stderr
