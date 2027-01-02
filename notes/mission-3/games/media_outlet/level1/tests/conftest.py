"""Put level 1's folder on the path, so the tests import ``media_outlet``."""

import sys
from pathlib import Path

LEVEL1 = str(Path(__file__).resolve().parents[1])
if LEVEL1 not in sys.path:
    sys.path.insert(0, LEVEL1)
