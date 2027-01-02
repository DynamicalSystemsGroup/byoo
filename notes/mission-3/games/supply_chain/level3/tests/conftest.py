"""Put the folders of levels 1 to 3 on the path, so the tests import ``crate_relay_l3`` and it the levels below."""

import sys
from pathlib import Path

GAMES = Path(__file__).resolve().parents[2]
for level in ("level1", "level2", "level3"):
    if str(GAMES / level) not in sys.path:
        sys.path.insert(0, str(GAMES / level))
