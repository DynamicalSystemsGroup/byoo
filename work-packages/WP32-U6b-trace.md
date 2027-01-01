# WP32-U6b: trace of the trade (section 1 of the recommendation)

The unit recasts section 1 of `notes/mission-3/research/reuse/recommendation.md` as one trade of four options, under its brief (`work-packages/briefs/wp32-u6b-brief.txt`, PM14, at `4c88ffa6c`) as widened twice mid-round by PM14 on the ACE's calls (`WP32-decisions.md`, 19:33 and 19:35). Worked in the worktree `WP32-U6b`, cut from dev at `4c88ffa6c`, on Thu 31 Dec 2026 from 19:32 to 19:40 (`TZ=America/New_York date`). The call and its revision list are WP32-U6c's, in its own commit on top of this one (`work-packages/WP32-U6c-trace.md`). No private source was opened, no outside page was fetched, no local clone was read, and nothing was downloaded or installed: every claim is drawn from the survey records and the repository.

## What was read

- `AGENTS.md`; the brief; the scope (G2, D-2, R-4, R-5, defaults 3 and 5); `notes/inputs/sequencing-engine.md`, to its 19:35 entry.
- `WP32-decisions.md`, 19:30, 19:33 and 19:35, and `MISSION-3-decisions.md`, 19:33. The 19:33 and 19:35 rows are on the main checkout's dev at `1f99f7996` and `6628fcad8`, not yet on `origin/dev` when read; they were read with `git show`, and this branch was not merged with them.
- Every file in `notes/mission-3/research/reuse/` in full; `WP32-U6-trace.md`.
- The decisions rows the problem-level rulings cite: `MISSION-3-decisions.md`, Wed 30 Dec 2026, 14:35 (5.1), Thu 31 Dec 2026, 12:58 (8.2, 8.3), 15:47 (Q2 (b)) and 17:59 (the batch boundary default).

## Section by section: old reading, new reading, reasons

| Section | Old | New | Reason |
|---|---|---|---|
| Title, opening, basis | "The shortlist"; defaults 3 and 5; one trace | "The trade"; default 5's ranking replaced; three traces; the basis names the calls of 19:30 to 19:35 and dev `6628fcad8` | 19:35 replaces the ranked shortlist with a trade; the contracts did not change |
| U13 paragraph | "The ranking and the call are unchanged" | "It changed neither the ranking nor the call of the time" | Both have since been recast; the U13 recheck itself stands |
| Section 1 | A ranked shortlist of six, by fit then by cost in contracts' meanings and low-level calls; checks counted as fit; CometBFT third, costed at three meanings and two low-level calls | One table of four options (CometBFT with the Cosmos SDK, Temporal, the eventsourcing library, build), on the seven rows 19:35 names, with each of the six problem-level rulings a row; low-level defaults listed, not costed | 19:33: only problem-level rulings constrain, low-level rows are revisable defaults, admission as an engine's application counts as adopting; 19:35: one trade of four options on the same rows |
| CometBFT's entry | A paragraph with its costs | Folded into the table's first column | The table holds every claim it made, re-sorted by row |
| TLA+ and Hypothesis | Ranks 1 and 2 | Beside the trade, unchanged in substance | 19:35: they apply to every option; their reasoning still holds |
| python-statemachine, Temporal, Tessera | Ranks 4 to 6 | Where the supporting tools sit; Temporal as a job runner in options 1, 3 and 4 and the engine in option 2; DBOS's identity scope now a low-level default | 19:35 places supporting tools where they fit; identity scope is in 19:33's list of low-level rulings |
| Left off | Fabric and Canton on contract cost; others on fit | *Other picks*: each candidate the ACE named as a possible swap, and the rest, judged on the new rows | 19:35 allows a swap with its reason; none fits better |
| Section 3 | "The top two: TLA+ (rank 1) and Hypothesis (rank 2)" | The aids beside the trade; each engine option's proof is section 1's last row, not WP32's | The ranks are gone; R-4 stands, met by U7, and WP32 runs no engine proof (`WP32-decisions.md`, 19:43) |
| `README.md` | D-2 "a ranked shortlist"; section 3 "ranks the shortlist by fit, then by cost (default 5)" | "a trade of three engines against building"; "weighs four options on the same rows" | Its description of the ranking changed; its index row, which states the call, is U6c's |

## Judgement calls (the writer's, preferred defaults)

1. **No swap.** Canton with Daml fails P-1 as recorded (no SHOULD or MAY, no third verdict), and the record does not say whether an application could encode them; Canton 3 has no Python client. DBOS costs less to run than Temporal, but its record judges only the execute's job, not a move's machine, and names no users. KurrentDB is source-available with a client only, where the eventsourcing library is BSD-3-Clause and native. Fabric and the Polkadot SDK pass the problem-level rows on the records' reading, but neither can take a Python application. Each reason is in *Other picks*.
2. **Fabric's checks before ordering count as reading order**, a low-level default under 19:33's list. The record (`blockchain.md`, Hyperledger Fabric) names no decisions row for C-B5.7 or C-B5.35 there, so the reading is the writer's.
3. **One sequence over every case is a function of the engine, not a ruling.** It is default 2's sequencing (C-B5.33) and bears on `evidence.md`'s EV-2. Options 2 and 3 do not carry it, so it and the pool and batches would be byoo's code; it is therefore in the fit row and not in the low-level row (the review round, F-1).
4. **The Cosmos SDK is kept in option 1 as the ACE picked it**, with the cells naming what it adds (entry checks, a counter, spans, identity per account, gas, a Go application). Whether the call takes CometBFT with or without it is U6c's.
5. **Gaps are named, not filled.** P-4 (fusion) is not examined for any engine; latency under the null is recorded for none; the eventsourcing record names no pool or batch closing; Temporal's cross-case readings and hashing in workflow code are not examined.
6. **Section 5, the U13 recheck, is left as written.** It records the state at U13's merge; its CometBFT and Temporal claims feed the table's P-3, P-5 and P-6 rows.

## Left out

- No contract, `spec/`, `tests/`, `scripts/` or `proofs/` file was touched (R-4); no proof was run.
- `notes/mission-3/research/README.md` is not edited (D-4).

## Checks

- `scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/research/reuse`: three reports, all `evidence.md`'s known lines.
- The prose check as `scripts/check.sh` runs it: no listed word.
- `uv run --frozen ruff format --check .`: 355 files already formatted.
- `uv run --frozen pytest tests/scripts/test_research_record.py tests/scripts/test_record_pointers.py -q`: 204 passed.
- No local absolute path in either file.

## Review round (PASS WITH FIXES)

Thu 31 Dec 2026, 19:50 (`TZ=America/New_York date`), one commit on `474f0ad15` covering U6b and U6c. For U6b:

- **F-1.** Temporal's "one sequence per workflow" and the eventsourcing library's "commit position as the index" are removed from the low-level row. Fit now says options 2 and 3 do not carry one sequence over every case, a function of the engine (default 2; C-B5.33; EV-2), so it and the pool and batches would be byoo's code. Judgement 3 is amended to match.
- **G-3, U6b's share.** Section 3's row above cites the ACE's 19:43 row in place of PM14's relay.
- **Non-blocking.** The option 1 header reads "with or without the Cosmos SDK"; Temporal's identities cell cites DBOS's record and names the gap for Temporal; Temporal's P-3 cell says the bound stays byoo's code in the workflow; the eventsourcing P-5 cell adds the four questions, 1; option 1's P-5 cell names the application's hashes beside CometBFT's block chain, with the replay gap (L-6); Raft has "no pool, batches, blocks or guards"; P-4 reads "a fusion the world model declares" (C-B5.34), keeping a section 8 word out; the basis records WP30-U15 (`38300a2a4`; C-B5 0.18, C-P4 0.8), under which option 1's P-3 cell still holds.

## Delta round (PASS WITH FIXES): his yield

Thu 31 Dec 2026, 19:56 (`TZ=America/New_York date`). origin/dev at `39bb8986e` was merged into the branch (`git merge --no-ff origin/dev`, `0737c6ac9`; no rebase), so the 19:51 rows exist where they are cited. He yielded on 8.4's atomic write (`MISSION-3-decisions.md` and `WP32-decisions.md`, 19:51; his words in `notes/inputs/sequencing-engine.md`). For U6b's table: the basis line records the yield read at `39bb8986e`; option 1's P-3 cell adds that the bound is read on the proposer's clock and checked by validators only against block time (N-1). The rest of the round is U6c's.

## Size

`recommendation.md` +29/−23, `README.md` +2/−2, and this trace.
