# The pinned tag (R-2): v0.38.17

**The tag is v0.38.17** (https://github.com/cometbft/cometbft/releases/tag/v0.38.17, published 3 Feb 2025), the ACE's ruling on option (b) below (`work-packages/WP33-decisions.md`, Fri 01 Jan 2027, 00:36), which revises the 00:21 row's "latest stable release", the ACE's own condition; every other condition stands. The asset for this machine is `cometbft_0.38.17_darwin_arm64.tar.gz`, SHA-256 `0809221df1ed6b1471b266a8bbdc673331c7ac45f26c20af91bb383e3e6457a5`; for Linux CI machines, `cometbft_0.38.17_linux_amd64.tar.gz`, SHA-256 `ca4d7ca0df296e092462edc92a3f07a4cd1e6c0366516e382a0726b522806f38`; both as `SHA256SUMS-0.38.17.txt` gives them, and `fetch.py` matches each against that file at fetch time. The gap to v0.38.27 is recorded in the README.

Read on Fri 01 Jan 2027, 00:31 to 00:33 (`TZ=America/New_York date`), from the releases page, https://github.com/cometbft/cometbft/releases, through `gh api repos/cometbft/cometbft/releases` (read only), and the project's README on its default branch.

## What the releases show

- **The latest stable release is v0.40.1** (5 Dec 2026, https://github.com/cometbft/cometbft/releases/tag/v0.40.1), which GitHub marks as the latest and which is no pre-release. It publishes **no assets**: no binary and no checksum file.
- No stable release since v1.0.1 and v0.38.17 (both 3 Feb 2025) publishes a binary: v0.38.18 to v0.38.27, v0.39.0 to v0.39.4 and v0.40.0 to v0.40.1 have none (v0.39.0's one asset is a benchmark note in Markdown). The newest v0.38 is v0.38.27 (5 Dec 2026), also without assets.
- The README's *Supported Versions* lists v0.38.x alone ("ABCI 2.0, which implements the entirety of ABCI++"); v1.x is not listed.
- **v1.0.1** (https://github.com/cometbft/cometbft/releases/tag/v1.0.1) has the highest version number and carries binaries and `SHA256SUMS-1.0.1.txt`, all uploaded by the release workflow at release time. It also carries four files named `poc-<n>.txt`, 17 bytes each, uploaded by the same workflow four months later (13 Jun 2025), which the release page does not explain. The binaries and checksum file show no later change (each asset's upload and update times agree).
- **v0.38.17** (https://github.com/cometbft/cometbft/releases/tag/v0.38.17) is the newest release of the supported line with binaries and `SHA256SUMS-0.38.17.txt`; nine later patch releases of the line (v0.38.18 to v0.38.27; no v0.38.24 release is published) carry fixes, the newest marked as containing important security fixes.

Every one of these carries `PrepareProposal`, `ProcessProposal` and `FinalizeBlock` (ABCI 2.0, from v0.38 on).

## The published checksums of the two tags with binaries

| Tag | Checksum file | darwin arm64 (this machine) | linux amd64 |
|---|---|---|---|
| v1.0.1 | `SHA256SUMS-1.0.1.txt` | `cometbft_1.0.1_darwin_arm64.tar.gz`: `846221698d4717306967ceb1d2f4ef54ef0cd597a8db388efee945d1c5b9d21e` | `cometbft_1.0.1_linux_amd64.tar.gz`: `9cb91ec0be0c47b69c7ce254665d006c5d9656ba5acae2d6fd836d4d9bcba61a` |
| v0.38.17 | `SHA256SUMS-0.38.17.txt` | `cometbft_0.38.17_darwin_arm64.tar.gz`: `0809221df1ed6b1471b266a8bbdc673331c7ac45f26c20af91bb383e3e6457a5` | `cometbft_0.38.17_linux_amd64.tar.gz`: `ca4d7ca0df296e092462edc92a3f07a4cd1e6c0366516e382a0726b522806f38` |

## Why the ruling was needed

The 00:21 row names one official release binary of the latest stable release. The latest stable release publishes no binary, so the condition could not be met as written, and choosing another tag would have been trying another tag. The writer stopped, downloaded nothing but the two checksum files' text, and returned the choice to the ACE with three options: (a) v1.0.1, the highest version with binaries, outside the supported line and with the stray uploads above; (b) v0.38.17, the newest supported release with binaries, nine patches behind; (c) v0.40.1 built from its source, which needs a Go toolchain the allowance does not cover. The ACE chose (b) and refused (a) and (c). That recent releases ship no binaries is finding F-1 (`../findings.md`).
