"""Put the coverage folder and WP33's round trip folder on the path, so the tests import ``drive``."""

import sys
from pathlib import Path

COVERAGE = Path(__file__).resolve().parents[1]
for folder in (COVERAGE.parent, COVERAGE):
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))
