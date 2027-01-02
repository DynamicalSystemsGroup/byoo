"""The latency run's own checks (WP33-U5; R-6, default 8): its summary, and a short run on the node."""

import tomllib

import compare
import latency
import pytest
from node import configure

needs_binary = pytest.mark.skipif(
    not compare.BINARY.is_file(), reason="the pinned binary is not fetched"
)


def test_the_summary_is_the_median_and_the_nearest_rank_95th_percentile():
    assert latency.summary([float(k) for k in range(1, 101)]) == (50.5, 95.0)
    assert latency.summary([3.0, 1.0, 2.0]) == (2.0, 3.0)


@needs_binary
@pytest.mark.parametrize("value", ["0s", "10ms"])
def test_the_node_carries_the_timeout_commit_given(value):
    with configure.node_home(compare.BINARY, timeout_commit=value) as home:
        consensus = tomllib.loads((home.path / "config" / "config.toml").read_text())["consensus"]
    assert consensus["timeout_commit"] == value


@needs_binary
def test_with_no_timeout_commit_given_the_node_keeps_its_default():
    with configure.node_home(compare.BINARY) as home:
        consensus = tomllib.loads((home.path / "config" / "config.toml").read_text())["consensus"]
    assert consensus["timeout_commit"] == "1s"


@needs_binary
def test_a_short_run_gives_one_latency_a_request_the_blocks_they_took_and_the_empty_ones():
    seconds, blocks, empty = latency.measure(close_at=3, senders=3, count=6, timeout_commit="10ms")
    assert len(seconds) == 6 and all(s > 0 for s in seconds)
    assert 2 <= blocks <= 6
    assert empty >= 1  # at least the proof block after the last request (R-6)
