"""CometBFT v0.38.17's ABCI++ bindings for Python (WP33, D-3): generated messages, hand framing and server.

The generated modules import one another as ``tendermint.<package>.<file>_pb2`` (the compiler's
layout), so this folder is put on the path once, when the package is first imported.
"""

import sys
from pathlib import Path

_HERE = str(Path(__file__).resolve().parent)
if _HERE not in sys.path:
    sys.path.append(_HERE)
