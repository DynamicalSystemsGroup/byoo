"""Put the response paths' fishery folder on the path, so the tests import its modules."""

import sys
from pathlib import Path

FISHERY = str(Path(__file__).resolve().parents[1])
if FISHERY not in sys.path:
    sys.path.insert(0, FISHERY)
