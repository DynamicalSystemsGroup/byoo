# WP33 — Review report

A fresh acceptance review of WP33, the CometBFT round trip with the engine's operating profile and a prior-art read, against its approved scope, for the ACE, who accepts under the chief engineer's mandate. Written on Fri 01 Jan 2027 from 03:40 to 03:52 (New York; `TZ=America/New_York date`) in the worktree `byoo-wt/WP33-review`, on branch WP33-review from `dev` at `bbb08228c`. The reviewer built none of the work. This report reviews and recommends. It does not accept, and it fixes nothing. No private source was opened. The only network reads were `gh run list` for CI and a `git fetch` of `origin/main`; `run.sh` found the release and the definitions already in the cache and downloaded nothing.

| | |
|---|---|
| **Scope of work** | `work-packages/WP33-scope-of-work.md` |
| **Scope approval verified** | `WP33-decisions.md`, row of Fri 01 Jan 2027, 00:28: the ACE approves the scope as drafted by PM15 (107 lines), with its eleven defaults as one item, under the chief engineer's mandate. Committed at `b024b6f68` (00:28). `git diff b024b6f68 HEAD -- work-packages/WP33-scope-of-work.md` shows one change, `428cac1fe` (00:30): default 6 reads "The 00:21 row's condition" in place of "His 00:21 condition". That is the wording fix the 00:28 row itself orders into U1's first commit. No other change and no amendment is recorded. The status line still reads DRAFT with the approval "not yet written", as WP32's does; the record is the decisions row |
| **Work reviewed** | `b024b6f68..bbb08228c` on `dev`: the eight unit merges (`0b19eee8f` U1, `b0442f051` U2, `a882f6e53` U3, `a9ad884dc` U4, `f4fe13d78` U5b, `88bf949ad` U5, `0cbe12f87` U6, `f7081c2a0` U7), reached through the gates `6a33e72ae` (pm15-2), `4ea41cbbf` (pm15-3), `055c2d767` (pm15-4), `52de3c29b` (pm15-5), `ddc894320` (pm15-6), `f067f70b5` (pm15-7) and `79e3b0904` (pm15-9); and the PM's and the ACE's records commits for WP33 |
| **Supervisor (accepts)** | The ACE, under the chief engineer's mandate (mzargham) |
| **Acceptance record** | The ACE's acceptance in `WP33-decisions.md` |

## Deliverables

All paths are under `notes/mission-3/research/reuse/roundtrip/` unless named otherwise.

| ID | Verdict | Evidence |
|---|---|---|
| D-1 the prior-art read | met | `prior-art.md` (132 lines, U1): a section for each of the nine systems (Slinky and Connect on dYdX v4, Terra, Sei, Umee, Ojo, Band; IBC, THORChain, Axelar), each with two or three links to its own documentation and a date read. The summary table (lines 9 to 19) maps each onto P-3, P-4 or P-6 and clause ids. "The pattern the application follows" (line 115) names the pattern D-1 states. U1's fresh review made four citation fixes (`4b7e01d8e`) |
| D-2 the pinned node and its cache | met | `node/TAG.md` (the tag v0.38.17 with its options, the ACE's 00:36 ruling), `node/fetch.py` (the checksum check), `node/configure.py` (the profile). The cache is `~/.cache/byoo-cometbft/v0.38.17/`, outside the repository |
| D-3 the bindings, the application and the comparison | met | `bindings/` (generated from the tag's definitions by `bindings/generate.py`, with a header on every generated file), `app/fishery_app.py`, `app/worker_app.py`, `app/worker.py`, `app/readings.py`, `compare.py` and `compare_worker.py`. This review's run prints both tables line by line (R-4) |
| D-4 the operating profile, tested | met | `tests/test_profile.py` (R-5, R-6, R-7, R-8 and F-2's point) and `tests/test_node.py`. The latency tables are in the README, lines 121 to 165 |
| D-5 the examinations | met | `tests/test_gaps.py` (P-4, L-6, L-7) and `findings.md` F-5 to F-8, one each by id |
| D-6 the size record | met with observation | `size.md` holds the definitions with their hashes, the `wc -l` output, and the four dependencies with version, licence, last release date and page. Its hand-line count is stale (G-2) |
| D-7 the records | met with observation | The README (method, result, the one command, the latency tables), `findings.md` (an index of twelve, then a section each), `WP33-decisions.md` (33 rows, 00:28 to 03:41), `WP33-progress.md`, the eight traces, board rows 284 to 290, INDEX row 60, and the pointer at line 46 of `notes/mission-3/research/reuse/README.md`. Several of these stop before U7's merge, or before the ACE's 02:38 call (G-1, G-3) |

## Requirements

| ID | Verdict | Evidence |
|---|---|---|
| R-1 the release | met | `git ls-files notes/mission-3/research/reuse/roundtrip` lists only `.py`, `.md` and `.sh` files: no binary or archive. The proof's command runs `tests/test_fetch.py`: a wrong checksum is refused, its bytes deleted and no second tag tried (line 79); a mismatch exits nonzero and says the writer stops (line 96); only a release tag names a URL (line 118); writes go only under the cache (line 69); the cache is the XDG folder (line 49). All passed in this review's run |
| R-2 the tag | met | README lines 26 to 35 and `node/TAG.md` name v0.38.17, the ACE's ruling of 00:36 (he revised his own 00:21 condition, the latest stable release, because no stable release after 3 Feb 2025 publishes binaries). `size.md` lists the five `.proto` files with SHA-256 and bytes, each blob hash checked against GitHub's contents API at the tag, and `tests/test_definitions.py` checks the cache against that list. The two imports the tag lacks are named with their source (grpcio-tools 1.86.1's bundled `timestamp.proto` and `duration.proto`); `gogoproto` is not read but its options stripped, a tested step (PM15's call of 01:02, R-2's stop not reached) |
| R-3 localhost only | met | `tests/test_node.py` reads the configuration (line 55) and every listening address of the node (line 69); both passed. `grep -rn 0.0.0.0` under `roundtrip/` finds nothing. Each node is started by the harness and stopped by its PID; after this review's run `ps` showed no cometbft process |
| R-4 the comparison | met | This review's run of `run.sh`, below: both tables "10 calls, 0 differ", with every line the same as README lines 67 to 91. `tests/test_compare.py` line 15: altering one outcome makes that line, and only it, differ, with exit status 1. W-1 is named as F-3 and exercised by the worker's comparison (the ACE's 01:44 row) |
| R-5 no gas | met | `test_r5_no_gas_…` (`tests/test_profile.py:76`): a 50 kB and a small transaction, both committed with code 0, gas zero, in the order sent; `max_gas` is -1 (`tests/test_node.py:88`) |
| R-6 blocks on traffic | met | `test_r6_…` (`tests/test_profile.py:91`): no block over the idle spells beyond the proof block. Latency, median and 95th percentile over 200 requests with the machine named, at `timeout_commit` 1 s, 0 s and 10 ms (README lines 127 to 161, the ACE's 02:06 call), and the README's answer on L-5 (lines 163 to 165): each request took its own block at every setting |
| R-7 one validator | met | Genesis and the `validators` call give one (`tests/test_node.py:88`, `tests/test_profile.py:107`). README line 117 cites the tag's `docs/introduction/README.md`, "Consensus Overview", for finality on commit |
| R-8 no priority reordering | met | `test_r8_…` (`tests/test_profile.py:113`): nine requests under a count rule of three, block order equal to the order sent |
| R-9 the gaps | met | `findings.md` F-5 (P-4, tested), F-6 (L-6, tested; several nodes not examined, by non-goal), F-7 (L-7, measured and tested on the idle lag), F-8 (N-3, a recorded finding: `spec/` builds no fourth form, default 10) |
| R-10 size | met with observation | `size.md` has the `wc -l` output and each dependency's version, licence and last release date, read from PyPI and dated. But its hand count, 346 lines at 00:59, predates U3's fix round (`e60d731b7`) and U4's read-error fix (`3eb7af409`). Today `wc -l` of the same five files gives 383 (framing 51, server 106), and the tests' list lacks `tests/test_server.py` (69 lines), added in `e60d731b7` (G-2) |
| R-11 no outward change | met | For each of the eight unit merges, `git diff --name-only <merge>^1 <merge>` lists only paths under `roundtrip/`, WP33's traces and progress, the scope (U1's wording fix), the pointer in `reuse/README.md` (U6), and, in U7, WP35-M3's `mitigations/refusals.md` and `mitigations/proofs/refusals_test.py` (O-3). None touches a contract, `spec/`, the glossary, `tests/`, `scripts/`, `pyproject.toml` or `uv.lock`. No file under `spec/` or `tests/` imports the proof (`grep -rn "roundtrip" spec tests` finds nothing). Every `--with` in the README, `run.sh` and `worker.md` is `==`, and the four pins equal `size.md`'s table. Every gate merge named above is an ancestor of `dev` (`git merge-base --is-ancestor`) |
| R-12 the prior-art read | met | See D-1. Each of the nine sections has a URL and a date read. Clause ids cited include C-B5.14, C-B5.25 to C-B5.29, C-B5.31, C-B5.32, C-B5.34 (16 times), C-B5.36 and C-B5.37, with P-3 (11), P-4 (14) and P-6 (8). Nothing was downloaded (U1's trace) |
| R-13 method | met with observation | `uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/research/reuse/roundtrip`: "no listed word … (13 terms, 0 allowed hits)". `uv run --frozen ruff format --check notes/mission-3/research/reuse/roundtrip`: "48 files already formatted". A `git log` of the range searched for co-authored, generated, Claude and Anthropic finds nothing. Each unit was reviewed fresh (decisions rows 00:43 to 03:26). Three units passed about 600 lines: U2 652, U3 790 (reviewed in two halves), U5 618; each is recorded with its reason. U4 was drafted before its tests (01:30 row, (4)), recorded, and its review checked that each test fails on a broken outcome (O-2) |

**This review's run of the proof's command.** `sh notes/mission-3/research/reuse/roundtrip/run.sh`, started Fri Jan 1 03:41:57 EST 2027, exit status 0. Its summary lines:

```text
${XDG_CACHE_HOME:-$HOME/.cache}/byoo-cometbft/v0.38.17/cometbft
${XDG_CACHE_HOME:-$HOME/.cache}/byoo-cometbft/v0.38.17/proto
60 passed in 50.71s
10 calls, 0 differ
CometBFT v0.38.17, the actuator worker outside FinalizeBlock
10 calls, 0 differ
```

The cache lines show the cache variable in place of the home folder. Every line of both tables was "same", with the same blocks and sequence indices as the README's pasted run.

## Definition of good enough

| Item | Verdict | Evidence |
|---|---|---|
| D-1 to D-7 written | met | As above; G-1 to G-3 are stale records, not missing ones |
| R-1 to R-13 hold | met | As above, R-10 and R-13 with observations |
| The comparison passes, or every difference is named | met | Both comparisons, 10 calls, 0 differ, rerun here. Every departure outside the sequence is a finding with its clause (F-1 to F-12) |
| A fresh review bounded to R-1 to R-13 finds no open defect | not met until G-1 to G-3 are fixed | The proof, its code and its tests carry no defect this review found. The records carry three: the README's entry rule and result predate U7 (G-1), `size.md`'s count predates two fix rounds (G-2), and the progress file, board and INDEX stop before U6's and U7's merges (G-3) |
| `scripts/check.sh --full` green | met | Run in this worktree at `bbb08228c`, from 03:44 to 03:50: tests "4257 passed, 4 skipped, 20 xfailed in 318.05s"; lint, format ("410 files already formatted"), lock, attribution, crosswalk, vocabulary ("no listed word") and identifiers ("no retired name") passed: "check passed", exit 0. The gate's own run at `f7081c2a0` gave the same counts (`WP33-decisions.md`, 03:41) |
| CI on `dev` green | met | `gh run list --branch dev --limit 4`, at 03:45: success for `bbb08228c` ("Gate pm15-9 recorded", run 53114511542) and for `7ddd338af` (pm15-8). The gate's full tier, run 53114167108 on `89a4fdb80`, is recorded green (03:41 row) |

## Non-goals

| Non-goal | Touched? | Evidence |
|---|---|---|
| A contract, `spec/`, glossary or `tests/` change | no | R-11 |
| Base code, or code the base imports | no | Nothing under `spec/` or `tests/` imports the proof (R-11) |
| The Cosmos SDK, several validators or nodes, a public network, any address but localhost | no | One validator (R-7), 127.0.0.1 only (R-3). L-6's several nodes are recorded as not examined (F-6) |
| Any binary but the one release binary, or a second tag | no | One tag, v0.38.17, by the ACE's ruling of 00:36 after U2 stopped and returned as the scope requires (00:35 row). `tests/test_fetch.py` proves no second tag is tried |
| A change to `scripts/check.sh`, `uv.lock` or `pyproject.toml` | no | R-11. Four packages run by pinned `--with` (default 6; the ACE's 01:50 row for websockets) |
| The fishery's ledger | no | The ticket desk was not used |
| Naming or using a private source; merges to `main` | no | The traces name none. No WP33 unit merge is an ancestor of `origin/main`, fetched at 03:47 |

## Outside the scope

- **Diff.** The unit merges touch `roundtrip/` (D-1 to D-6), WP33's traces and progress (D-7), the scope (U1, the ordered wording fix), the pointer in `reuse/README.md` (D-7), and two WP35-M3 files (U7's second round; O-3). `roundtrip/coverage/` is WP35-C1's, not WP33's.
- **Units not in the scope's table.** U5b (the actuator worker), the ACE's call at 01:44 within G2 and G4; and U7 (G-R1, the entry check), PM15's plan at 02:52 from WP35-M3's finding. Both stay inside D-3 and R-4 (O-1).
- **Non-goals touched:** none.

## Findings F-1 to F-12 and their dispositions

Every finding has a disposition. WP35 (`WP35-scope-of-work.md`, units M1 to M6) carries a mitigation page for each of F-1 to F-11 and for F-12 through L-5; all six M-units are merged.

| Finding | Disposition | Carried to | Packet |
|---|---|---|---|
| F-1 no recent binaries | the ACE, 00:36 ("a finding for his review") | WP35-M1, `mitigations/profile.md` (merged, pm15-8, `7ddd338af`): the pinned image as S13's stage, a source build as fallback, his allowance needed | A1's note |
| F-2 the transaction cache | the ACE, 01:44 (endorsed), and 02:05 with its correction row (the cache stays off; two revisit triggers). **Amended, not flipped,** by WP35-M1's nonce (`WP35-decisions.md`, 02:33 brief, 02:49 result): 02:05's premise falls, the profile gains a sixth point, a per-submission nonce at intake | WP35-M1 (merged) | **not carried**: PC1 names neither the fifth point (cache off) nor the sixth (the nonce) (G-4) |
| F-3 W-1's late resolution | the ACE, 01:44: exercised by U5b, ten of ten; W-1 yielded by him (WP32, 19:51) | WP35-M2, `mitigations/worker.md` (merged, pm15-9) | A3; H14 |
| F-4 a refusal at entry | the ACE, 01:44 (stays for his list beside L-6); G-R1 fixed by U7 | WP35-M3, `mitigations/refusals.md` (merged, pm15-8) | H8 |
| F-5 P-4's fusion | none by the ACE; a mitigation page | WP35-M4, `mitigations/readings.md` (merged, pm15-9) | H10, H11; line 25 still says P-4 is examined by no record (G-4) |
| F-6 L-6's lost link | none by the ACE; a mitigation page | WP35-M3 (merged) | H8; row L-6 (line 44) still "open, not examined; the round trip" (G-4) |
| F-7 L-7's block time | none by the ACE; a mitigation page | WP35-M5, `mitigations/time.md` (merged, pm15-7, `f067f70b5`) | H7, H14; row L-7 (line 45) still "not examined; the round trip" (G-4) |
| F-8 N-3's re-judgment | none by the ACE; a mitigation page | WP35-M6, `mitigations/fourth-form.md` (merged, pm15-9) | line 23 still "not examined; the round trip tests it" (G-4) |
| F-9 the stale test's position half | a mitigation page | WP35-M2 (merged) | A3 (C-B5.14 among W-1's clauses) |
| F-10 the key of a move with no identity | none needed: `spec/`'s departure joins WP32's list | WP35-M2 (merged) | none needed |
| F-11 a lone receipt's block | a mitigation page | WP35-M2 (merged) | H13 |
| F-12 the block wait | the ACE, 02:38: 10 ms the provisional default, WP35-M1's L-5 trade governing; M1 refines it (10 ms under the null, set per rig from the batch rule), not flipped | WP35-M1 (merged) | L-5 row; PC1's second point; A1's note (the 02:53 edit) |

No finding is left without a disposition. Two of WP33's own records do not yet show theirs: `findings.md`'s F-2 section (lines 34 to 37) states the 02:05 call but not M1's amendment, and its F-12 section (line 119) and the README (lines 115 and 165) say the profile keeps the tag's 1 s, without the ACE's 02:38 call (G-1).

## Observations (not counted as failures)

- **O-1. Two units beyond the scope's table.** U5b was the ACE's call (01:44) to exercise the pattern D-1 names, inside G2 and G4; U7 was PM15's plan (02:52) to take WP35-M3's G-R1 into WP33's harness. The scope makes the unit cut the PM's call, and each is recorded with its reason.
- **O-2. U4 was not written test first.** Recorded in the 01:30 row (4). The tests caught a defect before any node run, and the fresh review checked that each would fail on a broken outcome and that the node's column is read from the committed result (01:33 row). The breach cannot be undone; U5 and later units were briefed test first and record their tests failing first.
- **O-3. U7 edited two of WP35-M3's files.** `mitigations/proofs/refusals_test.py` (the entry assertion turned to code 0) and one line of `mitigations/refusals.md`, outside WP33's blast radius. It is PM15's recorded call (02:57 and 03:12), so U7's change to `CheckTx` and the assertion that mirrors it land green together; U7's delta review passed it, and the mitigations proofs gave 12 passed (03:26 row).
- **O-4. The comparison tests the engine's path, not the rules.** Both columns run `spec/`'s rules through the same module (README line 53, the 01:33 review). The README says so plainly; it is the scope's default 5.
- **O-5. The scope's status line still reads DRAFT.** As in WP32's scope; the approval is the 00:28 decisions row.
- **O-6. The 0 s latency run's tail** (849 ms at the 95th percentile, count of 4) is stated as unexamined (README line 165, `e6dc4a049`). F-12's trade rests on the 10 ms and 1 s runs, not on it.

## Open decisions (for the ACE)

- **G-1. The README and `findings.md` predate U7 and the 02:38 call** (a defect in D-7). (a) README line 44 still says `CheckTx` refuses "a request `spec/`'s intake refuses"; since U7 it refuses only intake's form refusals, and a request for a case not held passes entry and is refused at its index (`app/fishery_app.py` lines 6 to 8, 40 to 43). (b) The Result (lines 57 to 95) is the run of 02:34, "58 passed", before U7; today's run gives "60 passed" with the same twenty lines. (c) Lines 115 and 165 say the profile keeps the tag's 1 s; the ACE's 02:38 call made 10 ms the profile's provisional default, with the round trip run at 1 s. (d) `findings.md` F-2 lacks M1's amendment (the nonce, `WP35-decisions.md` 02:49), and F-12 lacks the 02:38 call. **Exact fix:** line 44 to read "`CheckTx` is entry: a request `spec/`'s intake refuses by its form is refused there, its kind in the log and the code, and takes no index (C-B5.29); a request for a case not held passes entry and is refused at its index, which it keeps (C-B5.7; F-4, since U7)"; replace the Result block with this review's run of 03:41 (or U7's), pasted whole, cache lines masked; lines 115 and 165 to say the round trip runs at the tag's 1 s as run, and the profile's provisional default is 10 ms (`WP33-decisions.md`, 02:38), traded in WP35-M1's L-5 page; add a "Since" paragraph to F-2 naming M1's sixth point and the 02:49 row, and one to F-12 naming the 02:38 call, in the form of F-4's "Since U7".
- **G-2. `size.md`'s hand-line count is stale** (a defect in D-6, against R-10). Lines 20 to 43 give 346 hand lines and 279 test lines at 00:59; U3's fix round and U4's read-error fix brought the five hand files to 383, and added `tests/test_server.py` (69). Line 73 says websockets' pin "U6 folds into `run.sh`", which U6 did. **Exact fix:** rerun both `wc -l` commands (adding `tests/test_server.py` to the second), paste the output with the date, and put line 73 in the past tense.
- **G-3. The progress file, the board and INDEX stop before the merges** (a defect in D-7). `WP33-progress.md` has no entry for U7's merge (`f7081c2a0`, gate pm15-9 at `79e3b0904`, 03:41); board row 290 has U6 "active" (merged at `0cbe12f87`, gate pm15-7), and the board has no WP33-U7 row; INDEX row 60 ends "U6 active". **Exact fix:** a progress entry for 03:41 (U7 merged at `f7081c2a0` through gate pm15-9, `79e3b0904`; `run.sh` 60 passed, both comparisons 10 of 10; CI green); board row 290 to merged at `0cbe12f87`, and a WP33-U7 row, merged at `f7081c2a0`; INDEX row 60 to "U6 merged at `f067f70b5`; U7 merged at `79e3b0904`; closing review `WP33-review.md`", with `WP33-review.md` added to its files.
- **G-4. The packet does not carry WP33's results in full** (`notes/mission-3/design/whole-design-review.md`, WP28's record). The 01:30 row said "the packet's A2 gains the point at U6"; PC1 (line 52) names four points and the block wait, not F-2's cache point or M1's nonce. Line 23 (N-3), line 25 (P-4) and rows L-6 and L-7 (lines 44 and 45) still say not examined, awaiting the round trip, which has examined each (F-5 to F-8, with M3 to M6's pages). **Exact fix:** PC1 gains "(5) no transaction cache (`[mempool] cache_size = 0`), byoo's move identity the only duplicate protection (F-2; `WP33-decisions.md`, 02:05), with a per-submission nonce at intake (WP35-M1; `WP35-decisions.md`, 02:49)"; line 23, line 25 and rows L-6 and L-7 cite F-8, F-5, F-6 and F-7 as examined by the round trip, with the WP35 page and H row that carries each.
- **G-5. `scripts/check.sh --full` in this worktree.** Resolved: green at `bbb08228c`, 4257 passed, 4 skipped, 20 xfailed (03:44 to 03:50). No decision is left.
- **G-6. Observations O-1 to O-6, as one item:** accept these as is, or pick any to act on.

## Gap dispositions

These are proposals for the ACE. The ACE disposes. Under the standing rules, defects are fixed and gaps placed, never deferred (`MISSION-3-decisions.md`, 02:22).

| Gap | Proposed disposition | Reason or follow-up |
|---|---|---|
| G-1 the README and findings | fix forward in **WP33-U8**, a records unit of about 30 lines, before acceptance | Stale text in D-7 is a defect. No code, test or outcome changes |
| G-2 `size.md`'s count | fix forward in WP33-U8, before acceptance | D-6's number is what G5 and phase 4's trade read; it must be the delivered code's |
| G-3 progress, board, INDEX | fix forward in WP33-U8 or the PM's next records commit, before acceptance | Records the PM keeps; the merge and gate facts are already in the 03:41 decisions row |
| G-4 the packet | placed: the PM's next packet edit (a WP28 records change, as the 02:53 edit was), before his review is sent | The packet is WP28's record, outside WP33's blast radius; the 01:30 row's promise was WP33's and was missed at U6 |
| G-5 the full check | resolved: green at `bbb08228c` | "check passed", exit 0, 03:50 |
| O-1 units beyond the table | proposed: accept as is | Recorded calls, inside the scope's goals |
| O-2 U4 not test first | proposed: accept as is | Recorded; the review covered the risk; later units held the rule |
| O-3 U7's edits to M3's files | proposed: accept as is | A recorded call, reviewed, mirrors one assertion |
| O-4 the comparison's reach | proposed: accept as is | Stated in the README; default 5 |
| O-5 the status line | proposed: accept as is | WP32's precedent; the decisions row is the record |
| O-6 the 0 s tail | proposed: accept as is | Stated as unexamined; no call rests on it |

## Recommendation

**Verdict: recommend acceptance once WP33-U8 fixes G-1 to G-3 (records only); the proof, its code and its result need no change.**

1. Every deliverable exists at its path and serves its goal. The proof's command, rerun for this review, gives 60 passed and both comparisons "10 calls, 0 differ", line for line the README's. R-1 to R-13 hold by their stated checks; R-11's blast radius is clean for every unit merge, with U7's two WP35-M3 edits a recorded call.
2. All twelve findings have a disposition: ACE rows for F-1 to F-4 and F-12, F-2 amended by WP35-M1's nonce, and a merged WP35 mitigation page for each of F-1 to F-12 (F-12 through L-5), with the packet's H and A rows where his review is needed.
3. What is not yet good enough is the records: the README's entry rule and pasted result predate U7, `size.md`'s count predates two fix rounds, and the progress file, board and INDEX stop before the last merges. These are defects, to be fixed forward, about 40 lines. The packet's PC1 and its L-6, L-7, N-3 and P-4 lines (G-4) are placed in the PM's next packet edit.

Acceptance is the ACE's act, recorded in `WP33-decisions.md`. This report does not accept the work.
