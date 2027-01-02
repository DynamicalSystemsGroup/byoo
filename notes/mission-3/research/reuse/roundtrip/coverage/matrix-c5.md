# Matrix fragment: WP35-C5

- **Unit:** C5 (C5a the code, `42568828f`; C5b this fragment): execute jobs with their bound, several cases and actors, and batches under a count rule.
- **Sequences run:** `harbour.cases`, `harbour.jobs`, `harbour.counted` and `harbour.bound` (`sequences/harbour.py`: the fishery on the cases `bay` and `cove`, the actors `ana` and `ben`, and the execute `survey`). Each sequence is run in two forms: as it stands, where the application asks the oracle inside `FinalizeBlock`, and on the clock item's stand-in (`c5.py`'s docstring; M5's option (c), `../../../mitigations/time.md` section 4). Each form ends with a replay, in which a fresh application is given the node's stored blocks.
- **Command:** `uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 python notes/mission-3/research/reuse/roundtrip/coverage/c5.py harbour.<sequence>`
- **Run:** Fri 01 Jan 2027, 04:58:05 to 04:59:31, on CometBFT v0.38.17 with one validator on 127.0.0.1, each node started and stopped by its own PID.

Calls are numbered by their line in each run. The columns compared are C1's: the decision, the refusals, the move state, n and the reading. For a survey, the reading is its answer or its ruling's kind. The base is `spec/`, with one request at a time in the order sent, which is block order (WP33's R-8; the scope's default 3). n is the held state's index before the resolution (C5a); on the fishery's fixed sequence it gives WP33's base column exactly. No resolution raises no events, because `spec/`'s `raise_events` always raises the decision event, so no sequence reaches the no-event limit. A call held past its group is named in its run's count line.

| Clause | What the calls show | Reached by | Status |
|---|---|---|---|
| C-B5.26 | one identity, `h1`, on two cases gives two moves (3, 4); a repeat by the actor who spent it returns the first move's state, now applied (7) | `harbour.cases` 3, 4, 7 | passes |
| C-B5.26 | another actor's repeat of `h1` on the same case (5) is refused at the role check on both sides: that is `spec/`'s form, where the clause makes it a new move decided on its merits | `harbour.cases` 5 | cannot run in the clause's form: `spec/` keys a spent identity by case and identity (its known departure: `../../proofs/README.md` section 2; `../../../sequencing/README.md` 6.3) |
| C-B5.27 | a receipt for `bay`, sent with `cove`'s call (6), settles `ana`'s queued `h1` before `bay`'s next move is checked (7) | `harbour.cases` 6, 7 | passes |
| C-B5.33 | indices and n grow by one across two cases and two actors, refused requests included | all four, both forms | passes |
| C-B5.2 | two actors identified per call from their credentials; a credential not verified is refused (9) | `harbour.cases` 9 | passes, at the index as `spec/` resolves it; refusal at entry is C6's and F-4's |
| C-B2.6 | a survey answered within the bound (`jobs` 3, `counted` 8); one whose job reaches the bound reads cannot be determined (`jobs` 4, 6; `bound` 5), in `spec/`'s form, with the answer taken in the resolution | `harbour.jobs` 3 to 6; `harbour.counted` 8; `harbour.bound` 5 | passes on the first run, in both forms |
| C-B2.6 | the replay: as it stands, the oracle is asked again: 3 times in `jobs`, where a warm oracle's answers replace cannot be determined and the results differ; once in `counted`, with the same results, app hash and node; on the clock item it is asked 0 times, and results and app hash are the same | `harbour.jobs`, `harbour.counted`, replays | as it stands: **differs** (an F-7 instance, below); on the clock item: passes |
| C-B5.31, C-P4.8 | V1: under a count of 3, the batch holding a job at its bound. As it stands, the batch is held and never committed (4, 5); on the clock item it closes at the survey, one item short of the count (block 3) | `harbour.bound` 4, 5 | as it stands: **differs** (an F-7 instance, below); on the clock item: passes |
| C-P4.8 | a batch closes at its count of 3 and holds the item that meets it (`counted` blocks 2, 3, 4); the item after it (10) is held past its group and goes to the next batch with 11 and 12, the count's form of V3 | `harbour.counted` 1 to 12, both forms | passes, in part: every counted item is a request. No sequence puts a receipt under a count, so a receipt's place in the count is checked only through `c5.SEQUENCED`, not by a run. V3's form for time (M5's T-2) is not run, since the stand-in has no time criterion |
| C-P4.8, C-P4.13 | one batch holding moves of two actors on one case (4 to 6): the third move reads the state the first two left and is refused under_quota, as the base resolves it one at a time | `harbour.counted` 4 to 6 | passes (the null value of C-P4.13) |
| C-P4.10 | within a batch, items are in arrival order, which is the order sent | `harbour.counted`, `harbour.bound` | passes |
| C-B5.34, C-B5.36, C-B5.37 | an execute's answer as a signal at its own index, held under the move's identity for its span; at the bound, cannot be determined entered by the base as a signal | none | cannot run: `spec/` takes the answer in the resolution and holds no answer as a signal (`../../proofs/README.md` section 2) |

**Counts:** 12 rows: 8 pass (one, C-P4.8's count, in part), 2 differ as they stand and pass on the clock item, and 2 cannot run.

## Findings

Both are instances of F-7 (L-7). The scope (C5's row) records a sequence that depends on the base's clock as differs, then reruns it on M5's clock item. This fragment keeps both results.

- **A job at its bound cannot close its batch without the base's clock (C-B2.6, C-B5.31, C-P4.8; V1).** In `harbour.bound`, under a count of 3, the node held the harvest (4) and the survey (5) for good, and they were never committed. The base resolved both: the harvest applied at n 3, and the survey at n 4 as cannot be determined. As it stands, the application learns of the bound only in `FinalizeBlock`, after a batch has closed, so the bound cannot close one. Smallest change: M5's clock item, in which `PrepareProposal` asks the oracle and closes the batch at a job's bound. The rerun on it: 5 calls, 0 differ.
- **A replay asks the oracle again, and the app hash cannot see its answers (C-B2.6, C-B5.34).** In `harbour.jobs`, as it stands, the replay asked the oracle 3 more times. The warm oracle then answered 60 and 80 where the first run read cannot be determined at the bound. The results differed, yet the app hash was the same and the node ran on. WP33's `app_hash` covers the world, n, the spent identities, the queue, the next index and the held inputs, but not the replies. So the hash is blind to the oracle's answer by construction. This is F-7's "related point not examined": an answer taken inside `FinalizeBlock` must be recorded for a replay to rebuild it. Smallest change: the answer recorded in the block (M5, section 4, the estimate's oracle answer, applied to `spec/`'s execute). The rerun on it: the oracle asked 0 times, and results, app hash and node all the same. The hash's blindness is the new gap traded below.

**Evidence that agrees with M1's trade (G-T2).** During C5a's first try (Fri 01 Jan 2027, about 04:45), the calls under the null were broadcast together. The node's mempool then dropped the byte-identical repeat of `survey 30 s1` while the first was still waiting. The repeat's caller, which knows the call by its hash, received the first call's result, and the node's n fell one behind the base's from that call on. `spec/` resolved the repeat at its own index. This agrees with M1's trade, in which intake adds a per-submission nonce and the application joins a repeat with the same identity within one batch (C-B5.36). Without the nonce, the join happens in the mempool and is hidden from the application. The driver now waits on each call under the null, and a test holds every call under a count to bytes of its own.

## The new gap: WP33's app hash covers neither an execute's answer nor the results (traded under 02:22)

**The gap.** WP33's application hashes the world, n, the spent identities' move states, the queue, the next index and the held inputs. It does not hash an execute's answer, which `spec/` holds in no state, and it does not hash the results. A replay that rebuilds different answers therefore gives the same app hash, as `harbour.jobs` showed.

**CometBFT v0.38.17, read Fri 01 Jan 2027, at the tag:**
- [`consensus/replay.go`](https://github.com/cometbft/cometbft/blob/v0.38.17/consensus/replay.go): the handshake's `replayBlocks` replays stored blocks with `sm.ExecCommitBlock`. Before each one, it checks only the app hash (`assertAppHashEqualsOneFromBlock`), and at the end against the state (`assertAppHashEqualsOneFromState`). No results hash is compared there.
- [`state/execution.go`](https://github.com/cometbft/cometbft/blob/v0.38.17/state/execution.go): `ExecCommitBlock` checks only that the number of results equals the number of transactions, and returns the app hash. `TxResultsHash` appears only in `updateState`, where it is written into the state.
- [`state/validation.go`](https://github.com/cometbft/cometbft/blob/v0.38.17/state/validation.go): `validateBlock` compares `block.LastResultsHash` with `state.LastResultsHash`. It runs when a block is applied (`ApplyBlock`, `ValidateBlock`): on a peer that computes its own results, or on the handshake's last block when the state is behind. It never runs on a fresh application given stored blocks.

**Options.**
- **(a)** The app hash also covers each result's outcome (a running hash of the results), so the handshake's app-hash check halts on a divergent replay.
- **(b)** Rely on CometBFT's `LastResultsHash`. Per the three files above, it is checked only where a block is validated, so a lone validator's own replay is never checked.
- **(c)** Record the answer in the block: M5's clock item, as the stand-in does. The replay reads the answers and never asks the oracle.
- **(d)** The contract's form: the answer enters as a signal at its own index and is held in the working state under the identity (C-B5.34). It is in the block and in the hashed state, and `spec/` would build it at phase 4.
- **(e)** The application persists its state at each commit and reports its height in `Info`, so a restart replays nothing. A lost store still replays, with the cause intact.
- **(f)** (c) with (a).

**Criteria and weights.**

| Id | Criterion | Traces to | Weight |
|---|---|---|---|
| 1 | A replay of the blocks rebuilds the same record: each index's results and answers | C-B5.33, C-B5.34; default 3's replay (C-P4.6, C-B3.17) | 0.30 |
| 2 | A divergence is detected, never silent | C-B5.33 (a fixed index is never changed), C-B3.13 | 0.20 |
| 3 | A job's oracle is asked once: a replay starts no second run | C-B2.6, C-B5.37 | 0.20 |
| 4 | No change to a contract, or to `spec/` before phase 4 | R-8; WP35's non-goals | 0.15 |
| 5 | Thin, and the engine's own mechanism where it serves | mission G7; adopt over invent (31 Dec 2026, 19:33) | 0.15 |

The weights sum to 1.00.

**Scores** (1 to 5; totals are weighted means).

| | a | b | c | d | e | f |
|---|---|---|---|---|---|---|
| 1 | 2: detects, does not rebuild | 1 | 5: shown, results same | 5 | 3: only while the store holds | 5 |
| 2 | 5: the handshake halts | 2: a peer's `validateBlock` only | 3: removes this cause only | 4: answers hashed, results not | 2 | 5 |
| 3 | 1: asked again, then halts | 1 | 5: shown, 0 asks | 5 | 3 | 5 |
| 4 | 5: the application only | 5 | 5: M5 needs no contract change | 2: a `spec/` build (phase 4) | 4: a store in the application (C-B5.16: phase 3's) | 5 |
| 5 | 4: a few lines; the engine's own check | 5: nothing to build | 3: about a hundred lines (M5) | 3 | 2: a store and its height | 3 |
| **Total** | **3.15** | **2.40** | **4.30** | **4.05** | **2.80** | **4.70** |

**Sweep.** Each weight is run from 0 to 1, with the others scaled in proportion; the script is in scratch and not kept. (f) leads at every value of criteria 1 to 4, tying only at the ends. On criterion 5 it loses the lead to (b) above 0.605, four times its base weight: that is the value of building nothing, weighed against a silent divergence.

**Pick: (f).** The answer is recorded in the block (M5, section 4), and the app hash covers the results, so any other cause of divergence halts the handshake instead of passing it. (d) is the phase 4 form, and once `spec/` holds answers as signals it meets criterion 1 in the same way. (f) does not show C-B5.34's form, the answer as a signal at its own index held under the identity: its clock item carries the answer inside the block, and that form is left to (d). So criterion 4's 5 means no contract text changes now. Neither (f) nor (d) changes a contract's meaning: the contracts name no app hash, and M5's page proposes no text. So nothing goes to him, and WP33's trades are not reopened. The change to the app hash is the application's, for M5's proof or an M7 unit, as the PM routes it.

## The runs

Fri 01 Jan 2027, 04:58:05 to 04:59:31, pasted whole. Each form ends with its exit status; each command's start, end and exit code are on the `===` lines.

```text
=== harbour.cases start Fri 01 Jan 2027, 04:58:05
Using CPython 3.12.12
Creating virtual environment at: .venv
Installed 16 packages in 42ms
sequence harbour.cases, game harbour, as it stands, count null
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
open_season bay ana                 | admitted  -            applied   0      - | admitted  -            applied   0      - | same    block 2 seq 0
open_season cove ben                | admitted  -            applied   1      - | admitted  -            applied   1      - | same    block 3 seq 1
harvest 4 h1 bay ana unreachable    | admitted  -            queued    2  40.00 | admitted  -            queued    2  40.00 | same    block 5 seq 2
harvest 3 h1 cove ben               | admitted  -            applied   3  40.00 | admitted  -            applied   3  40.00 | same    block 6 seq 3
harvest 4 h1 bay ben                | refused   harvest      -         4      - | refused   harvest      -         4      - | same    block 7 seq 4
harvest 2 c2 cove ben outside=bay +done(bay:h1)| admitted  -            applied   5  37.00 | admitted  -            applied   5  37.00 | same    block 10 seq 6
harvest 4 h1 bay ana                | admitted  -            applied   6      - | admitted  -            applied   6      - | same    block 11 seq 7
harvest 2 bay ben                   | admitted  -            applied   7  20.00 | admitted  -            applied   7  20.00 | same    block 12 seq 8
harvest 1 cove zed                  | refused   credential   -         8      - | refused   credential   -         8      - | same    block 13 seq 9
harvest 6 cove ana                  | refused   under_quota  -         9  35.00 | refused   under_quota  -         9  35.00 | same    block 14 seq 10

10 calls, 0 differ

a fresh application given the node's stored blocks:
  the oracle asked in the replay: 0 times
  results, app hash, node running: same, same, same
exit status 0

sequence harbour.cases, game harbour, on the clock item, count null
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
open_season bay ana                 | admitted  -            applied   0      - | admitted  -            applied   0      - | same    block 2 seq 0
open_season cove ben                | admitted  -            applied   1      - | admitted  -            applied   1      - | same    block 3 seq 1
harvest 4 h1 bay ana unreachable    | admitted  -            queued    2  40.00 | admitted  -            queued    2  40.00 | same    block 5 seq 2
harvest 3 h1 cove ben               | admitted  -            applied   3  40.00 | admitted  -            applied   3  40.00 | same    block 6 seq 3
harvest 4 h1 bay ben                | refused   harvest      -         4      - | refused   harvest      -         4      - | same    block 7 seq 4
harvest 2 c2 cove ben outside=bay +done(bay:h1)| admitted  -            applied   5  37.00 | admitted  -            applied   5  37.00 | same    block 10 seq 6
harvest 4 h1 bay ana                | admitted  -            applied   6      - | admitted  -            applied   6      - | same    block 11 seq 7
harvest 2 bay ben                   | admitted  -            applied   7  20.00 | admitted  -            applied   7  20.00 | same    block 12 seq 8
harvest 1 cove zed                  | refused   credential   -         8      - | refused   credential   -         8      - | same    block 13 seq 9
harvest 6 cove ana                  | refused   under_quota  -         9  35.00 | refused   under_quota  -         9  35.00 | same    block 14 seq 10

10 calls, 0 differ

a fresh application given the node's stored blocks:
  the oracle asked in the replay: 0 times
  results, app hash, node running: same, same, same
exit status 0

=== exit 0 end 04:58:36
=== harbour.jobs start Fri 01 Jan 2027, 04:58:36
sequence harbour.jobs, game harbour, as it stands, count null
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
open_season bay ana                 | admitted  -            applied   0      - | admitted  -            applied   0      - | same    block 2 seq 0
open_season cove ben                | admitted  -            applied   1      - | admitted  -            applied   1      - | same    block 3 seq 1
survey 3 cove ana                   | admitted  -            applied   2   6.00 | admitted  -            applied   2   6.00 | same    block 4 seq 2
survey 30 s1 cove ana               | admitted  -            applied   3 cannot be determined | admitted  -            applied   3 cannot be determined | same    block 5 seq 3
survey 30 s1 cove ana               | admitted  -            applied   4      - | admitted  -            applied   4      - | same    block 6 seq 4
survey 40 bay ben                   | admitted  -            applied   5 cannot be determined | admitted  -            applied   5 cannot be determined | same    block 7 seq 5

6 calls, 0 differ

a fresh application given the node's stored blocks:
  the oracle asked in the replay: 3 times
  results, app hash, node running: DIFFER, same, same
exit status 1

sequence harbour.jobs, game harbour, on the clock item, count null
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
open_season bay ana                 | admitted  -            applied   0      - | admitted  -            applied   0      - | same    block 2 seq 0
open_season cove ben                | admitted  -            applied   1      - | admitted  -            applied   1      - | same    block 3 seq 1
survey 3 cove ana                   | admitted  -            applied   2   6.00 | admitted  -            applied   2   6.00 | same    block 4 seq 2
survey 30 s1 cove ana               | admitted  -            applied   3 cannot be determined | admitted  -            applied   3 cannot be determined | same    block 5 seq 3
survey 30 s1 cove ana               | admitted  -            applied   4      - | admitted  -            applied   4      - | same    block 6 seq 4
survey 40 bay ben                   | admitted  -            applied   5 cannot be determined | admitted  -            applied   5 cannot be determined | same    block 7 seq 5

6 calls, 0 differ

a fresh application given the node's stored blocks:
  the oracle asked in the replay: 0 times
  results, app hash, node running: same, same, same
exit status 0

=== exit 1 end 04:58:54
=== harbour.counted start Fri 01 Jan 2027, 04:58:54
sequence harbour.counted, game harbour, as it stands, count 3
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
open_season bay ana                 | admitted  -            applied   0      - | admitted  -            applied   0      - | same    block 2 seq 0
open_season cove ben                | admitted  -            applied   1      - | admitted  -            applied   1      - | same    block 2 seq 1
open_season bay ben                 | refused   open_season  -         2      - | refused   open_season  -         2      - | same    block 2 seq 2
harvest 4 bay ana                   | admitted  -            applied   3  40.00 | admitted  -            applied   3  40.00 | same    block 3 seq 3
harvest 4 bay ben                   | admitted  -            applied   4  36.00 | admitted  -            applied   4  36.00 | same    block 3 seq 4
harvest 3 bay ana                   | refused   under_quota  -         5  32.00 | refused   under_quota  -         5  32.00 | same    block 3 seq 5
harvest 1 cove ben                  | admitted  -            applied   6  40.00 | admitted  -            applied   6  40.00 | same    block 4 seq 6
survey 5 cove ana                   | admitted  -            applied   7  10.00 | admitted  -            applied   7  10.00 | same    block 4 seq 7
harvest 1 cove ana                  | admitted  -            applied   8  39.00 | admitted  -            applied   8  39.00 | same    block 4 seq 8
harvest 2 cove ben                  | admitted  -            applied   9  38.00 | admitted  -            applied   9  38.00 | same    block 11 seq 9
harvest 0.5 cove ana                | admitted  -            applied  10  36.00 | admitted  -            applied  10  36.00 | same    block 11 seq 10
harvest 1.5 cove ben                | admitted  -            applied  11  35.50 | admitted  -            applied  11  35.50 | same    block 11 seq 11

12 calls, 0 differ; held past their group: [10]

a fresh application given the node's stored blocks:
  the oracle asked in the replay: 1 times
  results, app hash, node running: same, same, same
exit status 0

sequence harbour.counted, game harbour, on the clock item, count 3
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
open_season bay ana                 | admitted  -            applied   0      - | admitted  -            applied   0      - | same    block 2 seq 0
open_season cove ben                | admitted  -            applied   1      - | admitted  -            applied   1      - | same    block 2 seq 1
open_season bay ben                 | refused   open_season  -         2      - | refused   open_season  -         2      - | same    block 2 seq 2
harvest 4 bay ana                   | admitted  -            applied   3  40.00 | admitted  -            applied   3  40.00 | same    block 3 seq 3
harvest 4 bay ben                   | admitted  -            applied   4  36.00 | admitted  -            applied   4  36.00 | same    block 3 seq 4
harvest 3 bay ana                   | refused   under_quota  -         5  32.00 | refused   under_quota  -         5  32.00 | same    block 3 seq 5
harvest 1 cove ben                  | admitted  -            applied   6  40.00 | admitted  -            applied   6  40.00 | same    block 4 seq 6
survey 5 cove ana                   | admitted  -            applied   7  10.00 | admitted  -            applied   7  10.00 | same    block 4 seq 7
harvest 1 cove ana                  | admitted  -            applied   8  39.00 | admitted  -            applied   8  39.00 | same    block 4 seq 8
harvest 2 cove ben                  | admitted  -            applied   9  38.00 | admitted  -            applied   9  38.00 | same    block 11 seq 9
harvest 0.5 cove ana                | admitted  -            applied  10  36.00 | admitted  -            applied  10  36.00 | same    block 11 seq 10
harvest 1.5 cove ben                | admitted  -            applied  11  35.50 | admitted  -            applied  11  35.50 | same    block 11 seq 11

12 calls, 0 differ; held past their group: [10]

a fresh application given the node's stored blocks:
  the oracle asked in the replay: 0 times
  results, app hash, node running: same, same, same
exit status 0

=== exit 0 end 04:59:18
=== harbour.bound start Fri 01 Jan 2027, 04:59:18
sequence harbour.bound, game harbour, as it stands, count 3
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
open_season bay ana                 | admitted  -            applied   0      - | admitted  -            applied   0      - | same    block 2 seq 0
open_season cove ben                | admitted  -            applied   1      - | admitted  -            applied   1      - | same    block 2 seq 1
harvest 1 cove ana                  | admitted  -            applied   2  40.00 | admitted  -            applied   2  40.00 | same    block 2 seq 2
harvest 2 bay ana                   | admitted  -            applied   3  40.00 | admitted  -            held      3      - | DIFFERS block - seq -
survey 50 cove ana                  | admitted  -            applied   4 cannot be determined | admitted  -            held      4      - | DIFFERS block - seq -

5 calls, 2 differ; held past their group: [4, 5]; held, never committed: [4, 5]

a fresh application given the node's stored blocks:
  the oracle asked in the replay: 0 times
  results, app hash, node running: same, same, same
exit status 1

sequence harbour.bound, game harbour, on the clock item, count 3
call                                | base (spec/)                             | node (CometBFT v0.38.17)
                                    | decision  refused by   move      n gauges | decision  refused by   move      n gauges |
open_season bay ana                 | admitted  -            applied   0      - | admitted  -            applied   0      - | same    block 2 seq 0
open_season cove ben                | admitted  -            applied   1      - | admitted  -            applied   1      - | same    block 2 seq 1
harvest 1 cove ana                  | admitted  -            applied   2  40.00 | admitted  -            applied   2  40.00 | same    block 2 seq 2
harvest 2 bay ana                   | admitted  -            applied   3  40.00 | admitted  -            applied   3  40.00 | same    block 3 seq 3
survey 50 cove ana                  | admitted  -            applied   4 cannot be determined | admitted  -            applied   4 cannot be determined | same    block 3 seq 4

5 calls, 0 differ

a fresh application given the node's stored blocks:
  the oracle asked in the replay: 0 times
  results, app hash, node running: same, same, same
exit status 0

=== exit 1 end 04:59:31
```
