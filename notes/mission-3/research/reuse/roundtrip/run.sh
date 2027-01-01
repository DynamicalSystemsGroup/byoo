#!/bin/sh
# The proof's command (WP33, default 1): fetch the pinned CometBFT binary and the tag's message definitions
# into the per-user cache, then run the round trip's tests with the locked pytest and the bindings' pinned
# packages (default 6; size.md), then the comparison on the fixed sequence (compare.py). Run from anywhere;
# later units extend it.
set -eu
root=$(cd "$(dirname "$0")/../../../../.." && pwd)
here=notes/mission-3/research/reuse/roundtrip
cd "$root"
TZ=America/New_York date
uv run --frozen python "$here/node/fetch.py"
uv run --frozen python "$here/node/definitions.py"
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    pytest "$here/tests" -q
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    python "$here/compare.py"
