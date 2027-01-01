# The CometBFT round trip (WP33)

The fishery's fixed sequence (`../proofs/README.md`, section 1), driven through one pinned CometBFT node by a Python ABCI++ application, and its outcomes compared with the base's.
The node runs on localhost only, under the engine's operating profile (no gas, blocks on traffic, one validator, first in first out).
It is evidence for phase 4's trade, not product: nothing in `spec/` or `tests/` imports it (`work-packages/WP33-scope-of-work.md`).

**How to run**, from anywhere: `sh notes/mission-3/research/reuse/roundtrip/run.sh`. It fetches the pinned release into `${XDG_CACHE_HOME:-$HOME/.cache}/byoo-cometbft`, checked against the release's published checksum, then runs `uv run --frozen pytest notes/mission-3/research/reuse/roundtrip/tests -q`.

**The tag:** not yet pinned; the latest stable release publishes no binary, and the ruling is the ACE's (`node/TAG.md`).

**Results:** pending U4 and U5.
