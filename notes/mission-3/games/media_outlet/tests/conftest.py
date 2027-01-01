"""Put the media outlet's folder on the path, so the tests import ``declaration``, ``hookups`` and ``play``."""

import sys
from pathlib import Path

OUTLET = str(Path(__file__).resolve().parents[1])
if OUTLET not in sys.path:
    sys.path.insert(0, OUTLET)
