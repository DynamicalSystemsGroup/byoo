# T6: byoo's own write, logged as observed (E4-G3, base defect 25)

| | |
|---|---|
| **Status** | WP36's trade page for E4-G3 (unit T6; `work-packages/WP36-decisions.md`, Fri 01 Jan 2027, 19:52 (1), the ACE's call making E4-G3 base defect 25 and approving T6; `notes/mission-3/design/candidate.md`, section 4, item 25). Traded under the standing rule (`work-packages/MISSION-3-decisions.md`, Fri 01 Jan 2027, 02:22 (1)). A recommendation. The pick moves no clause's meaning, so it is the ACE's call and does not go to the chief engineer. Written on Fri 01 Jan 2027 from 19:59 (`TZ=America/New_York date`); the trace is `work-packages/WP36-T6-trace.md`. No contract, `spec/` or `tests/` file is edited |
| **Findings** | E4's fresh review (`WP36-decisions.md`, 19:22) and its rounds (19:44); E4's round 3 (`1d2c63018`), which restates E4-G3 in the closure README's C-K6 row and its gap 22 |
| **Read at** | `dev` at `ca2b3e248`: C-B1 (Version 0.8) and C-B3 (0.11) in `bindings.md`, C-B5 (0.23) in `adapter.md`, C-K6 (0.3) in `couplings.md` and C-P4 (0.10) in `parts.md`, all under `notes/mission-2/architecture/contracts/`; `spec/logical/binding.py` and `spec/functional/base.py`; the worker (`notes/mission-3/research/reuse/roundtrip/app/worker.py`) and `coverage/c8.py` beside it; `notes/mission-3/research/mitigations/worker.md`, section 6. Branches, by `git show`: `WP36-E3b` at `5e99fc4ab` (`fishery/reporting.py`), `WP36-E3c` at `1ea2a3ef7` (`fishery/hookups.py`) and `WP36-E4` at `1d2c63018` (`fishery/ledger.py`) |
| **Probed** | In the session's scratch folder, not in the repository: E4's ledger sequence on the base, in process (`actors.on_base` over E4's `Ledgered`), as it stands, with (a) sketched, with (b) sketched, and with (a) where the stock regrows between byoo's restock and the next read. No node |

## 1. The gap

byoo's write moves the record's token, so the sensor returns the record as changed at the next move. `spec/` turns every changed record into a report with its value alone (`spec/logical/binding.py`, lines 103 and 110 to 111; the reading's token, `reads[c, v].token`, is in hand and dropped). `reported` marks the event reported (`base.py`, line 673), and `entry` gives a reported event the provenance observed (line 844). The engine has nothing to match the report against: `MoveResult.written` names variables, not tokens (lines 454 to 459), and `Receipt` holds its case, key, kind and declared status, with no token (lines 270 to 281).

So the actuated entry holds the value the move read, and the value byoo wrote reaches the log only as observed, against C-B3.2 and C-K6.6's test form ("A write byoo actuated is logged with the actuated kind"). Through the node, E4's stock entries are n1 actuated 40 (the stock the harvest read), n2 observed 36 (byoo's harvest of 4), n5 actuated 12 (the stock the restock read), n5 observed 12 (the outside change) and n6 observed 17 (byoo's restock of 5). The probe gives the same on the base, with n6 and n7 for the node's n5 and n6, since on the node a refusal at entry takes no index (F-4).

`worker.md`'s option (c) (line 155) reads back a record after a restart, with no receipt, and "cannot tell byoo's write from an outside change with the same value". That holds only without the receipt's token. E4's round 3 writes in the C-K6 row and gap 22 that "no contract lets the sensor or the base tell byoo's write from an outside change". Section 2 shows that C-B1's receipt does, so the row's wording follows this page's pick.

## 2. Does the receipt carry the token?

The brief asks about C-B3's receipt. C-B3, the ledger, has none. The receipt is C-B1's, in its Interface, and C-B5.27 settles it.

| Where | The new token? | Evidence |
|---|---|---|
| C-B1, the conditional write | yes: "the receipt is done (with the new token), mismatch (with the current token) or declined (with the status left)" | `bindings.md`, line 19 |
| C-B1, resumable observation | yes: "the records changed since it, each with its new token"; on "cannot say", "the base re-reads the records it holds a token for" | line 18 |
| C-B1, the version token | opaque, per record, compared for equality only; where a system of record offers none, a content digest | line 22 |
| C-B5.27 | a late receipt settles its move "before the next move on the case is checked" | `adapter.md`, line 69 |
| `spec/`'s `Receipt`; `MoveResult`; `Report` | no; no (variables only); no (the value only) | `base.py`, lines 270, 459 and 665; `binding.py`, line 111 |
| The worker's receipt, on the node | no: a key and what it says | `worker.py`, line 103 |
| Slack (E3b) | no. The token is the count of byoo's keyed posts for the case (`reporting.py`, line 143); `write` returns nothing, and the reply's `ts` is kept in `replies` (line 159) | `WP36-E3b` |
| GitHub (E3c) | no. The token is the count of commits to the file (`hookups.py`, lines 128 to 141); the commit's `sha` and the blob's are kept in `replies` (line 170) | `WP36-E3c` |
| Drive (E3c) | no. The token is the count of returns for the case (line 283); the new file's id is kept in `replies` (line 308) | `WP36-E3c` |

**Finding.** The contracts carry the token; `spec/`, the worker and all three hookups as built drop it. Carrying it is conformance to C-B1's Interface, not a change of meaning. Each platform's reply already holds an identifier that would serve as the token and match a later reading exactly (Slack's `ts`, the commit's `sha`, the file's id). A count would need a read after the write, and a change between the two would break it. Which one each hookup uses is that hookup unit's default.

## 3. The alternatives

- **(a) The engine sorts by the receipt's token.** A reported change whose token equals the new token byoo's own done receipt carries for that record is the actuation's, logged actuated with the value read, which is the value written. A mismatch or a declined receipt carries the record's current token, not byoo's write, so it is never held and nothing matches it. Any other reported change is observed.
- **(b) The sensor leaves out byoo's writes.** The adapter drops from its changed records those whose token its own receipt carries.
- **(c) Both entries are kept and a reader dedupes.** The engine logs as today, and a reader of the log drops the observed entry that repeats an actuated write.

## 4. The trade

| Criterion | (a) the engine sorts | (b) the sensor filters | (c) a reader dedupes |
|---|---|---|---|
| C-B1.4: every record changed since the cursor | yes: the sensor is unchanged | **no**: a partial list returned as complete, so his (R-15) | yes |
| C-B1's receipt, with the new token | used as written | needed too, in each adapter, to know what to drop | not used by the base; the reader needs the token in the log |
| C-B3.2: the provenance tells the kinds apart | yes, at the entry | yes for what is logged, but the value written is not logged | no: the chain keeps byoo's write as observed, and a reader cannot change a hashed entry (C-B3.8) |
| C-K6.6 | yes: its first sentence speaks of an outside change (its test form's words), which byoo's own write is not; the outside change observed (12), byoo's writes actuated (36, 17) | in part: no false entry, and no entry of the value written | no: its test form fails in the record itself |
| C-B5.14: the stale test | unchanged: decisions and move states are the same as today (probe) | unchanged in `spec/`, where the next check reads its records again; on the node the cursor read holds a record no change names from the state of play (`c8.py`, lines 11 to 13), so a hidden write leaves the reading from before it (read, not probed) | unchanged |
| C-B5.16: the working state | holds each written record's receipt token until the record is next read: read here as the token C-B1's Interface already has the base hold for resumable observation (the ACE's reading) | the same token, held in the adapter | unchanged |
| C-P4's log rules (C-P4.1, C-P4.4, C-P4.6) | the base sets the provenance, which the ledger slot cannot (C-P4.4); exactly the triggers logged (C-P4.1); nothing read back (C-P4.6) | as (a) | to dedupe, the reader needs the token in the entry: in the payload C-K6.4 refuses it as no declared kind of fact, and as a bundle field it is a declared covered extension (C-B3, item (b)) or a new schema version (C-B3.14) |
| Replay from the block's attachments | yes, once the receipt's transaction carries the token: the readings are attached with their tokens and the receipt is in its block, so a replay sorts the same with no read | yes | yes |
| The three hookups | each returns its token with the receipt | each filters by its own receipts | unchanged, but the log needs the bundle change |
| The value written, logged actuated (probe) | yes: 36 and 17 | no: 36 and 17 are logged nowhere | no: 36 and 17 observed, as today |
| Whose | **the ACE's**: no clause's meaning moves | his (C-B1.4) | the ACE's as a declared covered extension, else his (C-K6.4 or a new bundle version); it loses on C-B3.2 and C-K6.6 either way |

## 5. The measured runs

E4's ledger sequence on the base, in process, the stock entries of each run (the probe, 19:59:34; the full output is pasted in the trace):

```text
today        n1 actuated 40.0; n2 observed 36.0; n6 actuated 12.0; n6 observed 12.0; n7 observed 17.0
option (a)   n1 actuated 40.0; n2 actuated 36.0; n6 actuated 12.0; n6 observed 12.0; n7 actuated 17.0
option (b)   n1 actuated 40.0; n6 actuated 12.0; n6 observed 12.0
(a), the stock regrows after the restock: ...; n6 observed 12.0; n7 observed 24.055 (and the other two cases' regrowth, observed)
```

Under (a) every chain holds and the export's reader agrees. The decisions, the move states and the entries (kind, case and index) are the same as today, with only the provenance differing. Where the stock regrows between byoo's restock and the next read, the token has moved again, so the regrown stock is logged observed: (a) never claims a change byoo did not make. (b) loses two entries, and the stock byoo wrote is logged nowhere. For (c), no exported stock entry's text names a token, so a reader has nothing to dedupe on. It could match only by value and time, and the n2 entry (observed 36) shares neither with n1's actuated 40.

## 6. A platform with no token

Under C-B1's Interface every record has a token: the platform's, or a digest the adapter computes from the value. There are three cases.

- **The token does not move on a change.** Slack's count does not move when byoo's post is edited, in a chat that keeps no edit history. Drive's count does not move when a return is edited in place (E3c's review, `WP36-decisions.md`, 19:45). The sensor never reports such a change, so (a) has nothing to sort. That is the hookup's C-B1.1 failure, and so C-B1.4's, fixed by its token (C-B1's digest of the content, or the platform's revision), not by (a), and with no fallback in the base.
- **A digest token.** byoo's receipt carries the digest of what it wrote. A later reading with another digest is observed. A reading with the same digest holds byoo's value, and (a) logs it actuated. An outside rewrite of the same value moves no digest, so under C-B1's Interface it is no change noticed, and no outside change is logged actuated (C-K6.6). This is the digest's own limit, which `worker.md`'s option (c) names and the stale test meets too, and the entry's value is still true.
- **A token reused, or two writes before a read.** A token that returns to an earlier value after a change (a count that wraps, or a post deleted and another made) fails C-B1.1, and the stale test with it; the hookup's token is fixed, as above. Of two done writes before a read only the later token is held, so a report of the earlier one is observed, as today.
- **No token yet.** A change reported before its receipt arrives (C-B1.14's late receipt; on the node, a later item) has nothing to match, so (a) logs it observed, as today. The actuation's own entry still records the write as actuated.

(a) needs no *cannot be determined* here. C-B3.2's provenance has four values, and a fifth would move its meaning (his). Observed is the safe default: C-K6.6 names it for a change that is noticed, and it never claims a write byoo did not make.

## 7. The pick

**(a): the engine sorts a reported change by the receipt's token.** It is the only option that keeps C-B1.4, logs the value written as actuated, and keeps an outside change observed. It uses the token C-B1's Interface already puts in the receipt and in each changed record, and it replays from the blocks once the receipt's transaction carries that token.

**Whose call: the ACE's.** C-B1.4, C-B1's Interface, C-B3.2, C-K6.6, C-B5.14, C-B5.27 and C-P4.1, C-P4.4 and C-P4.6 read as they stand. The one reading the ACE rules on is C-B5.16's working state: the receipt's token held per written record until that record is next read. This page reads it as the token C-B1's Interface has the base hold for resumable observation, so no clause moves. If the ACE reads it as new working state, the change is to C-B5.16's list and his, and the page then goes to him with that one sentence. Under the ACE's reading, no option needs a meaning change, so the page does not go to him.

The actuated entry at the move stays. The fishery's domain rule logs the stock the move read, so under (a) each write gives two actuated stock entries: the value read at the move, and the value written at the next reading.

## 8. What base defect 25's fix builds (phase 4)

1. `spec/`'s `Report` carries the reading's token (`binding.py`, line 111).
2. A done result of a write settled in its call, and a done late `Receipt`, carry each written record's new token (C-B1's Interface); a mismatch's current token and a declined receipt are never held as byoo's.
3. The base holds one token per written record, the latest done receipt's by sequence index, replaced by a later one and cleared at the record's next reading, and established after a restart from the receipts the rig holds (on the node, their blocks). A report whose token equals it is raised as the actuation's, and `entry` gives it actuated with the value read. Every other report stays observed.
4. The worker's receipt transaction carries the token (`worker.py`, line 103), so a replay sorts from the blocks.
5. Each hookup returns its token with the receipt. A token that catches an edit in place is not phase 4's: Drive's is E3c's recorded defect, and Slack's (the count misses an edit of byoo's post; E3b) is a new defect, reported to the PM for a fix unit now.

The candidate's item 25 reading stands confirmed. The closure README's C-K6 row and gap 22, which say that no contract lets byoo tell its write from an outside change, are reworded by the PM to name C-B1's receipt and this page.

## 9. Losing options and what would reopen them

- **(b), the sensor filters:** reopened only if he wants an adapter to know byoo's writes. Even then it loses the value written, and on the node it leaves the state of play holding the reading from before the write.
- **(c), a reader dedupes:** reopened if a later bundle version (C-B3.14) carries the token for another reason. (a) would still need no reader.
