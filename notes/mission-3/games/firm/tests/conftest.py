"""Put the firm's folder on the path, so the tests import ``declaration``, ``hookups`` and ``play``."""

import sys
from pathlib import Path

FIRM = str(Path(__file__).resolve().parents[1])
if FIRM not in sys.path:
    sys.path.insert(0, FIRM)
