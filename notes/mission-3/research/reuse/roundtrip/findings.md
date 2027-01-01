# The round trip's findings, for the chief engineer's review

Each finding names what differs and the smallest change proposed; none edits a contract (WP33, default 9). They go to his review in one list (MISSION-3 R-15).

## F-1. Recent CometBFT releases ship no binaries (bears on A1, the adoption's cost)

**What was found.** No stable CometBFT release published after 3 Feb 2025 carries a binary or a checksum file: v0.38.18 to v0.38.27, v0.39.x and v0.40.x publish none, the latest stable release v0.40.1 (5 Dec 2026) included (the releases, https://github.com/cometbft/cometbft/releases, read Fri 01 Jan 2027, 00:31; `node/TAG.md`). The round trip therefore runs v0.38.17, the newest release of the supported v0.38 line with binaries, nine patch releases behind v0.38.27, by the ACE's ruling (`work-packages/WP33-decisions.md`, Fri 01 Jan 2027, 00:36).

**Why it matters.** If the adoption stands, phase 4 cannot take a current official binary as this proof does. It would build CometBFT from its source with a Go toolchain, or run the project's container images. Either needs his allowance (the 00:21 allowance covers one release binary), and either adds to the adoption's cost: a toolchain or a container runtime in the lean stack, and the work of tracking the supported line's security patches.

**Smallest change proposed.** None to the design. Phase 4's trade (A1) counts the build route as part of the engine's cost, and his allowance for one of the two is asked for there.
