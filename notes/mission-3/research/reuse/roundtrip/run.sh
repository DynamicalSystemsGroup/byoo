#!/bin/sh
# The proof's command (WP33, default 1): fetch the pinned CometBFT binary into the per-user cache, then run
# the round trip's tests with the locked pytest. Run from anywhere; later units extend it.
set -eu
root=$(cd "$(dirname "$0")/../../../../.." && pwd)
here=notes/mission-3/research/reuse/roundtrip
cd "$root"
TZ=America/New_York date
uv run --frozen python "$here/node/fetch.py"
uv run --frozen pytest "$here/tests" -q
