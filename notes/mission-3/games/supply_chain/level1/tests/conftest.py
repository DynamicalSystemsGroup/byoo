"""Put the crate relay's folder on the path, so the tests import ``declaration`` and ``hookups``."""

import sys
from pathlib import Path

GAME = str(Path(__file__).resolve().parents[1])
if GAME not in sys.path:
    sys.path.insert(0, GAME)
