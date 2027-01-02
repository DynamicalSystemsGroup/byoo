"""The notes tests on the lock alone (WP36-K0, WP36-K4).

``scripts/check.sh`` and CI run ``notes/mission-3`` with ``BYOO_LOCK_ONLY=1`` and ``--group roundtrip``, where
only the locked dependencies are installed, the round trip's four pins among them (the ``roundtrip`` group). A
test module listed in ``PINNED`` needs what the lock does not hold (mcp and click, or the cached CometBFT
binary), so in that run it is skipped, and not imported, with the reason naming what it needs. Without the variable nothing
changes: run with the pins and the binary, as each folder's README or ``run.sh`` says, and it runs.

The list was found by import and by run: with the group and without the binary, each listed module either
starts a node (some of its tests fail for want of the binary, or skip by their own check) or, for the adapter,
fails to import ``anyio``. Each folder's own conftest still puts its paths on ``sys.path``.
"""

import os
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
NODE = "the cached CometBFT binary (node/fetch.py): it starts a node"
ADAPTER = (
    "the closure adapter's uv run --with pins (mcp and click) "
    "and the cached CometBFT binary: it starts nodes"
)
FISHERY = (
    "applied",
    "batched",
    "declared",
    "hookups",
    "ledger",
    "oracle",
    "reporting",
    "sequenced",
    "slots",
)
ROUND_TRIP_TESTS = ("gaps", "latency", "node", "profile", "smoke")
COVERAGE = ("c7b", "c7c", "c7d", "c8", "c8b")
PINNED = {
    "closure/adapter/tests/test_adapter.py": ADAPTER,
    "closure/adapter/tests/test_adapter_rest.py": ADAPTER,
    **{f"closure/fishery/tests/test_{n}.py": NODE for n in FISHERY},
    "response-paths/fishery": NODE,
    "research/mitigations/proofs": NODE,
    **{f"research/reuse/roundtrip/coverage/tests/test_{n}.py": NODE for n in COVERAGE},
    **{f"research/reuse/roundtrip/tests/test_{n}.py": NODE for n in ROUND_TRIP_TESTS},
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
