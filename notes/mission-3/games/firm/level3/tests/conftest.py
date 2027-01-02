"""Put the firm's three level folders on the path, so the tests import ``firm3``, ``firm2`` and ``firm``."""

import sys
from pathlib import Path

for level in ("level3", "level2", "level1"):
    folder = str(Path(__file__).resolve().parents[2] / level)
    if folder not in sys.path:
        sys.path.insert(0, folder)
