#!/bin/sh
# The proof's command (WP33, default 1): fetch the pinned CometBFT binary and the tag's message definitions
# into the per-user cache, then run the round trip's tests with the locked pytest and every pinned package
# (default 6; size.md): the bindings' three and the worker's websockets. Then the comparison on the fixed
# sequence (compare.py), and the same sequence with the actuator worker (compare_worker.py; worker.md).
# Run from anywhere. The latency run (latency.py) takes several minutes and is the README's separate command.
set -eu
root=$(cd "$(dirname "$0")/../../../../.." && pwd)
here=notes/mission-3/research/reuse/roundtrip
pins="--with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 --with websockets==17.4"
cd "$root"
TZ=America/New_York date
uv run --frozen python "$here/node/fetch.py"
uv run --frozen python "$here/node/definitions.py"
# $pins is unquoted on purpose: it splits into the --with options.
uv run --frozen $pins pytest "$here/tests" -q
uv run --frozen $pins python "$here/compare.py"
uv run --frozen $pins python "$here/compare_worker.py"
