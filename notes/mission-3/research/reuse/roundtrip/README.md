# The CometBFT round trip (WP33)

The fishery's fixed sequence (`../proofs/README.md`, section 1), driven through one pinned CometBFT node by a Python ABCI++ application, and its outcomes compared with the base's.
The node runs on localhost only, under the engine's operating profile (no gas, blocks on traffic, one validator, first in first out).
It is evidence for phase 4's trade, not product: nothing in `spec/` or `tests/` imports it (`work-packages/WP33-scope-of-work.md`).

**How to run**, from anywhere: `sh notes/mission-3/research/reuse/roundtrip/run.sh`. It fetches the pinned release into `${XDG_CACHE_HOME:-$HOME/.cache}/byoo-cometbft`, checked against the release's published checksum, then runs `uv run --frozen pytest notes/mission-3/research/reuse/roundtrip/tests -q`.

**The tag:** v0.38.17, the ACE's ruling (`work-packages/WP33-decisions.md`, Fri 01 Jan 2027, 00:36; `node/TAG.md`): the latest stable release, v0.40.1, publishes no binary (finding F-1, `findings.md`).
The gap: v0.38.17 is nine patch releases behind v0.38.27, the newest of its line, whose notes mark it as carrying important security fixes.
The proof runs on localhost only, with no outside peer, so the gap bears little on it; an adoption would take the supported line's current patch.

**Results:** pending U4 and U5.
