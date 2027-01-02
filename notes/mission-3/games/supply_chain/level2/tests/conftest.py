"""Put level 2's folder and level 1's on the path, so the tests import ``crate_relay_l2`` and it imports level 1."""

import sys
from pathlib import Path

GAMES = Path(__file__).resolve().parents[2]
for level in ("level1", "level2"):
    if str(GAMES / level) not in sys.path:
        sys.path.insert(0, str(GAMES / level))
