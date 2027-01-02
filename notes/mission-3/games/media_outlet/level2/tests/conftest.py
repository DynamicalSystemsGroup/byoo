"""Put level 2's folder on the path, so the tests import ``media_outlet2`` (which puts level 1's beside it)."""

import sys
from pathlib import Path

LEVEL2 = str(Path(__file__).resolve().parents[1])
if LEVEL2 not in sys.path:
    sys.path.insert(0, LEVEL2)
