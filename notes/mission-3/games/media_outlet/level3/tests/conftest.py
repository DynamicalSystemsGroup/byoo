"""Put level 3's folder on the path, so the tests import ``media_outlet3`` (which puts levels 1 and 2 beside it)."""

import sys
from pathlib import Path

LEVEL3 = str(Path(__file__).resolve().parents[1])
if LEVEL3 not in sys.path:
    sys.path.insert(0, LEVEL3)
