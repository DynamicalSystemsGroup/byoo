# WP32-U6c: trace of the call and its revision list (section 2 of the recommendation)

The unit writes the call of `notes/mission-3/research/reuse/recommendation.md` on section 1's trade (WP32-U6b, the commit below this one), under the ACE's calls of 19:30, 19:33 and 19:35 (`WP32-decisions.md`) as relayed by PM14 mid-round, and under the U6b brief's items 2 and 3 (`work-packages/briefs/wp32-u6b-brief.txt`). Worked in the worktree `WP32-U6b`, on branch `WP32-U6b`, on Thu 31 Dec 2026 from 19:40 to 19:42 (`TZ=America/New_York date`). No private source was opened, no outside page was fetched, no local clone was read, and nothing was downloaded or installed. What was read is U6b's list (`work-packages/WP32-U6b-trace.md`).

## Section by section: old reading, new reading, reasons

| Section | Old | New | Reason |
|---|---|---|---|
| The call (opening) | Build: no candidate carries admission, none carries sequencing without changing a contract's meaning | Adopt: CometBFT as the engine's sequencing machinery, the game's rules its application in Python, without the Cosmos SDK; its proof still to run | 19:33: adopting preferred, admission as the application counts as adopting, only problem-level rulings constrain; on section 1's rows only option 1 carries the sequencing engine |
| Section 2, reason | Four surveys against the contracts' meanings; no slot to wrap behind | Five points on section 1's rows: only option 1 carries sequencing; it meets P-1 to P-6; its revisions are low-level; maturity and licence; why without the SDK. Then what the evidence leaves thin | The contract test it rested on is replaced by 19:33's constraints; the thin points are the brief's remaining costs (Python reach, a node, a block per request), recorded and unmeasured |
| Section 2, revisions | None; one gap (the batch boundary instant) | None problem-level on the records' reading (P-4 a gap); L-1 to L-5 low-level, each with its clauses and decisions row, and the SDK's two more | R-5 and PM14's relay: each revision marked problem-level or low-level. The batch boundary gap is settled by the PM's default (`MISSION-3-decisions.md`, 17:59), so it is dropped |
| Section 2, U7 | Not there | What U7 leaves unproven for the adopt path, and the Python ABCI++ round trip as the proof it needs, in a later package | The brief's item 3 |
| Section 2, what would change it | Three contract-meaning conditions, each turning build to adopt | The round trip failing; a Go application acceptable; a problem-level ruling failing | The former conditions are now met or counted no concern (19:30, 19:33) |
| Section 4 | CometBFT "at its contract cost"; "No shortlisted candidate" | "as the adopted engine", the index each block fixes; "No option or supporting tool" | The cost is no longer counted; the shortlist is gone |
| Section 5, opening | "the ranking and the call stand" | They stood at the time; sections 1 and 2 were recast after it | The recheck stands as a record of U13's merge |
| `README.md`, index row | Build | Adopt, on the trade, with its proof a later package's | Its summary of the call changed (the brief) |

## Judgement calls (the writer's, preferred defaults)

1. **Adopt, not wrap.** CometBFT sits inside the base as its sequencing machinery; no slot takes the engine (`discrete-event.md`, finding 6), so there is nothing to wrap behind.
2. **Without the Cosmos SDK**, against the ACE's default pick. The records say the SDK's application is a Go module, rewriting the Python specification, and that it brings tokens, fees and gas that permissioned players do not pay; ABCI++ allows an application in any language. Its added parts (entry checks, a counter, spans) are low-level pieces the application can carry. The file says so and names the gap (whether fees and gas can be set aside) and the condition that would take the SDK (a Go application acceptable).
3. **The call is adopt despite the thin points.** No maintained Python path, a block per request under the null and a node to run are all recorded, and none is measured. Under 19:33 none is a ruling; each is what the round trip tests, and a failed round trip is the first thing named as changing the call.
4. **The fallback names no single option.** On the records, neither Temporal nor the eventsourcing library carries one sequence across cases, so a failed round trip leads to weighing options 2 to 4 again, with that part byoo's code either way.
5. **P-4 is left a gap for him, not read as met.** No record examines, for any engine, the fusion the world model declares.
6. **L-5 is listed though the null could be kept as is**, since batch closing moves from C-P4.8's criteria to the consensus round either way.

## Left out

- No contract, `spec/`, `tests/`, `scripts/` or `proofs/` file was touched (R-4); no proof was run.
- The scope's R-4 bounds U7's proof to D-2's top one or two candidates. The trade has no ranks, and U7 proves the verification aids; the adopted engine's proof is named here. The ACE ruled that R-4 stands as written and is met by U7, that WP32 adds no CometBFT proof, and that the round trip goes to him as a package candidate at his review of the whole design, with no scope amendment (`WP32-decisions.md`, 19:43).

## Checks

- `scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/research/reuse`: three reports, all `evidence.md`'s known lines.
- The prose check as `scripts/check.sh` runs it: no listed word.
- `uv run --frozen ruff format --check .`: 355 files already formatted.
- `uv run --frozen pytest tests/scripts/test_research_record.py tests/scripts/test_record_pointers.py -q`: 204 passed.
- No local absolute path in either file.

## Review round (PASS WITH FIXES)

Thu 31 Dec 2026, 19:50 (`TZ=America/New_York date`), one commit on `474f0ad15` covering U6b and U6c. For U6c:

- **G-1.** Actuation after commit was wrongly read as no revision. `FinalizeBlock` cannot actuate, so every write would reply queued, with applied or stale arriving later as a signal, against C-B5.37's atomic write (his ruling 8.4, `MISSION-3-decisions.md`, 14:46, clarified at 15:00), C-B5.14's stale test at actuation and C-B5.35's actuation in sequence order. It is now W-1, **problem-level, for him**, with the gap that a write's reply waiting for its receipt's index is not examined. The opening, the revision list and `README.md`'s index row now name it, and a declined W-1 is added to what would change the call. I checked C-B5.37's text at `origin/dev` before writing it.
- **G-2.** L-6, the refusal link: an event with no index links into its case's chain, though no block carries it and `CheckTx` is local to a node, so it is not rebuilt under L-2 replay and the nodes differ under L-3; either the link is revised or the heads persist outside block replay, the choice open (gap). L-7, the clock: a deterministic application reads block time, which C-P4.8's time criteria, C-B2.6's job bound, C-P4.11's bounds and C-P4.12's spans use (gap). The thin list adds W-1, L-6, L-7 and no user list read; option 1's low-level cell names L-6 and L-7.
- **G-3.** The proof paragraph, section 3 and the trace's *Left out* cite the ACE's 19:43 row: R-4 stands and U7 meets it; the round trip is a package candidate at his review of the whole design, needing a pinned CometBFT release (his to allow) and byoo's own bindings.
- **Non-blocking.** L-5 cites C-B5.31; the fallback reads "none fixes one sequence across cases before resolution, with a pool and batches"; section 2's first reason names that sequence a function of the engine; judgement 5 avoids a section 8 word.

## Delta round (PASS WITH FIXES): his yield

Thu 31 Dec 2026, 19:56 (`TZ=America/New_York date`), one commit after merging origin/dev at `39bb8986e` (`0737c6ac9`).

- **Y-1.** He yielded on W-1, 8.4's atomic write (`MISSION-3-decisions.md` and `WP32-decisions.md`, 19:51). The headline, section 2's reasons, the revision list and `README.md`'s index row now say the call rests on no open problem-level revision; W-1 is kept, marked yielded, with C-B5.37, C-B5.14 and C-B5.35 revised with the adoption after his review of the whole design, and no contract edited here (R-4). Its gap and its line in what would change the call are removed; a reply that waits for its receipt's index stays a design option.
- **N-1.** L-7 now says `ProcessProposal` and `FinalizeBlock` must be deterministic and read block time, and only `PrepareProposal` may read the proposer's clock, citing `sources-ledgers.md`'s CometBFT rows (Ordering, and Finality for `FinalizeBlock`'s determinism, added beyond the review's text since the Ordering row does not state it) and S2 for block time.
- **N-2.** L-6 names the chain of no case beside the case's chain and cites the pending-moves row (C1 to C3); the thin list says "link into chains".
- **N-3.** W-1 adds C-B5.35's re-judgment under fourth-form rules (his 8.6), whose sum-of-bounds claim beside the chain is not examined (gap).

## Size

`recommendation.md` +30/−17, `README.md` +1/−1, and this trace.
