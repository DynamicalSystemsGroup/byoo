"""Put the guild's folder on the path, so the tests import ``declaration``, ``hookups`` and ``play``."""

import sys
from pathlib import Path

GUILD = str(Path(__file__).resolve().parents[1])
if GUILD not in sys.path:
    sys.path.insert(0, GUILD)
