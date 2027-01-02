"""The notes tests on the lock alone (WP36-K0).

``scripts/check.sh`` and CI run ``notes/mission-3`` with ``BYOO_LOCK_ONLY=1``, where only the locked
dependencies are installed. A test module listed in ``PINNED`` needs a ``uv run --with`` pin or the cached
CometBFT binary, so in that run it is skipped, and not imported, with the reason naming what it needs. Without
the variable nothing changes: run with the pins, as each folder's README or ``run.sh`` says, and it runs.

The list was found by import: on the lock alone every round-trip entry fails to import ``google.protobuf``
(directly, or through WP33's round trip), and ``test_node.py`` imports cleanly but starts the cached binary.
Each folder's own conftest still puts its paths on ``sys.path``.
"""

import os
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
ROUND_TRIP = (
    "the round trip's uv run --with pins (grpcio-tools, grpcio, protobuf, websockets; "
    "a test that starts a node also needs the cached CometBFT binary)"
)
ADAPTER = (
    "the closure adapter's uv run --with pins (the round trip's four, mcp and click) "
    "and the cached CometBFT binary: it starts nodes"
)
ROUND_TRIP_TESTS = (
    "app",
    "compare",
    "framing",
    "gaps",
    "latency",
    "profile",
    "server",
    "smoke",
    "worker",
)
PINNED = {
    "closure/adapter/tests/test_adapter.py": ADAPTER,
    "closure/adapter/tests/test_adapter_rest.py": ADAPTER,
    "closure/fishery/tests/test_applied.py": ROUND_TRIP,
    "closure/fishery/tests/test_ledger.py": ROUND_TRIP,
    "closure/fishery/tests/test_oracle.py": ROUND_TRIP,
    "closure/fishery/tests/test_sequenced.py": ROUND_TRIP,
    "closure/fishery/tests/test_slots.py": ROUND_TRIP,
    "response-paths/fishery": ROUND_TRIP,
    "research/mitigations/proofs": ROUND_TRIP,
    "research/reuse/roundtrip/coverage": ROUND_TRIP,
    **{f"research/reuse/roundtrip/tests/test_{n}.py": ROUND_TRIP for n in ROUND_TRIP_TESTS},
    "research/reuse/roundtrip/tests/test_node.py": (
        "the cached CometBFT binary (node/fetch.py): it starts a node"
    ),
}
"""What each pinned folder or file needs, by its path under ``notes/mission-3``."""


def needs(path: Path) -> str | None:
    """What the test module at ``path`` needs beyond the lock, or None if the lock is enough."""
    rel = path.resolve().relative_to(HERE).as_posix()
    for entry, reason in PINNED.items():
        if rel == entry or rel.startswith(entry + "/"):
            return reason
    return None


def pytest_make_collect_report(collector):
    """On the lock alone, report a pinned module as skipped instead of importing it."""
    if os.environ.get("BYOO_LOCK_ONLY") != "1" or not isinstance(collector, pytest.Module):
        return None
    reason = needs(collector.path)
    if reason is None:
        return None
    longrepr = (str(collector.path), 0, f"Skipped: needs {reason}")
    return pytest.CollectReport(collector.nodeid, "skipped", longrepr, [])
