# Review inputs (trimmed for the repository: verdict lines only)

Tree: dev a59cd89d, 2026-12-23. Each `--check` script printed one line and exited as shown.

## C. `--check` scripts (13 run; all rc=0)
### uv run --frozen --all-packages python docs/registry/studies/tsb1_scoring.py --check
tsb1-registry-physical-form.md: tables equal the script output
rc=0
### uv run --frozen --all-packages python docs/registry/studies/tsb2_scoring.py --check
tsb2-xp-vocabularies.md: tables equal the script output
rc=0
### uv run --frozen --all-packages python docs/surface/studies/tsf1_scoring.py --check
tsf1-hosting-platform.md: tables equal the script output
rc=0
### uv run --frozen --all-packages python docs/surface/studies/tsf2_scoring.py --check
tsf2-shared-store.md: tables equal the script output
rc=0
### uv run --frozen --all-packages python docs/surface/studies/tsf3_scoring.py --check
tsf3-identity-provider-and-binding.md: tables equal the script output
rc=0
### uv run --frozen --all-packages python docs/surface/studies/tsf4_scoring.py --check
tsf4-mcp-server-framework.md: tables equal the script output
rc=0
### uv run --frozen --all-packages python docs/surface/studies/tsf5_scoring.py --check
tsf5-export-forms.md: tables equal the script output
rc=0
### uv run --frozen --all-packages python docs/surface/studies/joint_scoring.py --check
joint-hosted-choices.md: tables equal the script output; the verdict agrees with the matrix
rc=0
### uv run --frozen --all-packages python docs/trade-studies/ts1_scoring.py --check
ts1-conformance-engine.md: tables equal the script output
rc=0
### uv run --frozen --all-packages python docs/trade-studies/ts2_ts4_scoring.py --check
ts2-ts4-canonical-store-and-process-state.md: tables equal the script output
rc=0
### uv run --frozen --all-packages python docs/trade-studies/ts3_scoring.py --check
ts3-serialization.md: tables equal the script output
rc=0
### uv run --frozen --all-packages python docs/trade-studies/ts5_scoring.py --check
ts5-records-store-layout-serialisation-and-command.md: tables equal the script output
rc=0
### uv run --frozen --all-packages python docs/trade-studies/joint_scoring.py --check
joint-consistency.md: tables equal the script output
rc=0

Note: the six WP6f R-20 names are the SURFACE studies (`docs/surface/studies`: tsf1 to tsf5 and joint), not the four trade-studies ones; both sets were run. The registry pair (R-14, R-15 of WP6b-1) is tsb1/tsb2 above.

## C2. Study structure checker
- `uv run --frozen --all-packages python docs/trade-studies/check_studies.py --root docs/trade-studies --require-joint` -> rc=0; last line "0 failure(s), 0 warning(s) in 4 study file(s)" (43 ok lines; includes R-11 joint-consistency.md).
- The registry and surface study directories have NO checker of their own (no check*.py in docs/registry or docs/surface; `check_studies.py` is the WP2 checker, its conventions are the WP2 `ts*.md` layout). Pointed at them as an extra, it fails by construction and is NOT a gate: `--root docs/registry/studies --require-joint` rc=1 ("91 failure(s)": missing README.md and joint-consistency.md); `--root docs/surface/studies --require-joint` rc=1 ("166 failure(s)", same reason plus a source-format rule). Do not cite these two as defects of the studies; cite only the `--check` lines above.

## A, B. The A10 tidies (commit 4680f5b2 on branch WP6b-1-docfix)
Gates on that tree: `scripts/check_vocabulary.py` rc=0; `docs/contracts/check.py` rc=0, 0 FAIL; ruff check and format clean on the two touched python files; `tests/ant/test_attributes.py` 4 passed.
- D-12 glossary block (first part, four terms): registry, entry version, when-and-why attributes, attribute schema (the scope does not say which terms are the first part: cut by owner; pairing matrix and evidence mapping are B5's). The "when-and-why attributes" row left the proposed table in `docs/contracts/traceability.md` (check R-11).
- Stale test pointers now name `tests/assembly/test_attributes_check.py` (assembly-checks.md BI-83 to BI-88, line 156; traceability, process-contract PC-29/33/34/35, domain-contract DC-14).
- `packages/ant-entry/src/ant_entry/attributes.py` loses `PROVISIONAL = True` and its docstring; its test line and `docs/ant/process.md` follow (ruling 07:40 of WP6b-1-decisions).
- `docs/ant/needs.md` rows N-1, N-6, P-1, P-2, N-11, N-12, N-14, N-15 state their recorded outcome with the decision row cited; N-15's levers read "no outcome yet" (WP6b-2).

## D. R-22: digests of the two read-only references
Method: read-only, from outside each reference, no command run inside either: sorted file list (the `.git` directory excluded), `shasum -a 256` on each file, then a digest of that list; the same for the `.git` directory's files.

| Reference | Files (working tree) | Digest (working tree) | Files in `.git` | Digest (`.git` files) |
|---|---|---|---|---|
| glossary-complex | 97 | `9484e825f9d192297bbb9ac5e0dd1ba8d16461d52f84c5e13a774d020f2cf4c2` | 29 | `c3788660f9b47db360c5fc2ad1cedd2bff8a947b5275a9731732885cd4939d95` |
| ant-rdf clone kept for byoo | 282 | `1b544a60a5a730258f80dbc7541d3afc1edd7ef2fd5b29ff4dec738a32468d5c` | 665 | `273ed06f4f590c3b772002ad55ab9e0c3d50479f0891eadf6da80887f33602d2` |

- No before-digest is recorded for these references; WP0's review pinned the ant-rdf head `d71b34ea` and scat-tools `ae1ba7d` (a `check-refs.sh` exit-0 check). Supporting evidence, weaker than a digest: glossary-complex `main` is still `5216ac9b` (the commit A0 recorded as read) and the ant-rdf clone is still at `d71b34ea`; no file in either is newer than the dates of the readings.
- Read for named persons in the koi case: one person's surname appears in the source case as the source holds it; it appears in no file changed since the WP6b base `ba46cbcd`.

## E. The third case of UC-23 (WP6f R-15)
- The third case is a claim no longer supported while its figures hold. It is met where the pairing states its claims and recorded as not applicable where it states none (WP6f-decisions 21:30 ruling 5; need SN-13 accepted as written, 18:13).
- `tests/surface/test_staleness.py` covers both branches; the surface shard passed in G38b (9853 passed). Only the synthetic pairing states claims; SCAT and ANT meet two of the three cases.
