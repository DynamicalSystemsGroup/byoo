"""Put F2's folder on the path, so the tests import ``quota``."""

import sys
from pathlib import Path

F2 = str(Path(__file__).resolve().parents[1])
if F2 not in sys.path:
    sys.path.insert(0, F2)
