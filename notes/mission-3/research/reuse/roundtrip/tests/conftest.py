"""Put the round trip's folder on the path, so the tests import ``node.fetch`` and its neighbours."""

import sys
from pathlib import Path

ROUNDTRIP = Path(__file__).resolve().parents[1]
if str(ROUNDTRIP) not in sys.path:
    sys.path.insert(0, str(ROUNDTRIP))
