"""Put the firm's level 1 folder on the path, so the tests import ``firm``."""

import sys
from pathlib import Path

LEVEL1 = str(Path(__file__).resolve().parents[1])
if LEVEL1 not in sys.path:
    sys.path.insert(0, LEVEL1)
