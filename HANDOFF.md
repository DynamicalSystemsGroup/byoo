# WP6-U0 handoff (paused)

## Done (branch WP6-U0, on top of dev a3384668)
- `packages/ant-entry/` workspace member (package `ant_entry`, depends on byoo only); `uv.lock` gains only that member.
- Snapshot of ant-rdf at d71b34e under `packages/ant-entry/src/ant_entry/cases/`, unmodified: ontology and shapes (CC0-1.0),
  shared practices, the hotel-keys case and the koi case (15 files; CC-BY-4.0), the licence texts, `MANIFEST.tsv` (source
  path, commit, sha256, licence) and `NOTICE.md`. scallops and pi-learning are not copied.
- `tests/ant/test_provenance.py` (10 tests): digests, exact file set, mutants (changed byte, missing file, stray file),
  notices, case dirs are exactly hotel-keys and koi, koi listed and equal to the clone by digest where the clone is present.
- Tests were written first (red) for both the snapshot and the koi change. No command was run inside the clone; nothing from
  dsg-ant-private was read or copied.
- Checked after the koi commit: `tests/ant` (10 passed), ruff check and format, `check_vocabulary.py` and `--imports`.
  The full `scripts/check.sh` passed on the commit before koi (c00380c9). A second run on the koi head was started and is
  recorded in `/private/tmp/claude-501/s/028331487638/scratchpad/wp6-u0/check2.out` if it finished.

## Next
- Read `check2.out` (last line `rc=0` means `scripts/check.sh` passed on the koi head), or re-run `scripts/check.sh` once.
- The PM's gate and the review re-run on the head.

## Open points
- `ontology/` was copied whole, including `ant-prov-align.ttl` and `ant-shapes-lint.ttl` (default 7 says not carried; U1 decides).
- ant-rdf's cross-reference check is Python under `src/` and is not copied; U1 needs it for R-5.
- The vocabulary check scans only `src/byoo` by default, so the new package is not scanned.
- R-14's "clone `git status --porcelain` before and after" cannot be run (no command inside the clone); equality is by digest.
