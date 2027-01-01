"""The latency run's own checks (WP33-U5; R-6, default 8): its summary, and a short run on the node."""

import compare
import latency
import pytest


def test_the_summary_is_the_median_and_the_nearest_rank_95th_percentile():
    assert latency.summary([float(k) for k in range(1, 101)]) == (50.5, 95.0)
    assert latency.summary([3.0, 1.0, 2.0]) == (2.0, 3.0)


@pytest.mark.skipif(not compare.BINARY.is_file(), reason="the pinned binary is not fetched")
def test_a_short_run_gives_one_latency_a_request_and_the_blocks_they_took():
    seconds, blocks = latency.measure(close_at=3, senders=3, count=6)
    assert len(seconds) == 6 and all(s > 0 for s in seconds)
    assert 2 <= blocks <= 6
