# WP5e: review package

| | |
|---|---|
| **Scope of work** | `work-packages/WP5e-scope-of-work.md` (R-1 to R-18, as re-scoped at 18:15; G1 to G6; D-1 to D-8) |
| **Scope approval** | Recorded in `work-packages/WP5e-decisions.md`: "Scope approval (ACE, under the mandate)", Sun 20 Dec 2026, 16:15; the re-scoped text approved at 18:18. |
| **Work reviewed** | `dev` at `709f51db` (the merge of WP5e-F1, the last unit before this one), against the pre-package commit `4a632f5b` (the scopes of WP5c, WP5d and WP5e approved, 16:15). This branch (`WP5e-U8`) differs from `dev` at `709f51db` by this file, one appended block in `glossary.yaml` (11 terms) and one line of `docs/domain-rules.md` (line 105), in two commits: the first, `8c579ec6`, was read by the fresh reviewer and is not rewritten; the second carries the ACE's rulings of 03:05 (process note g). `dev` has moved on since (`5185f6a8`: the ACE's corrections of the scope and of a decisions row), which this branch does not merge. |
| **Written by** | The technical writer of unit WP5e-U8. Every command below was run by the writer in the worktree `byoo-wt/WP5e-U8` on Mon 21 Dec 2026, from about 02:20 to 03:10 New York (the machine clock), with `BYOO_FULL` unset except where a line says so. The machine was under heavy load from other sessions (load average 14 to 35), so every time below is slower than a quiet run. Dot-progress rows of pytest are omitted; everything else is as printed. Nothing was repaired while writing. |
| **Not done by the writer** | `scripts/check.sh --full` (the PM's merge gate runs it, "run by the PM at merge"; see R-1). The fresh reviewer of U8 and the ACE's independent verification come after this file. |
| **Acceptance record** | Verbal, quoted verbatim with the time in `work-packages/WP5e-decisions.md`. This file does not accept the work. |
| **Placeholders for the PM** | None left. The one there was, marked `<!-- PM: ... -->`, is filled by the PM's paste of the final `--full` on the `dev` tip `9508d764` (R-1). |
| **Count as of** | The 31 rule ids that `dev` holds at `709f51db`. WP5d-U8 (in flight, not merged) adds a 32nd, the records reconciliation check; it is WP5d's to classify. Nothing here counts it. |

## Summary

Of the 10 live requirements (R-1, R-2, R-7, R-8, R-9, R-14 to R-18): **6 met, 4 met with a note, 0 not met.** (At the first version of this file R-1 was pending: 5 met, 4 with a note, 1 pending.) **R-1** is met: the fast tier is met, and the final `--full` on the `dev` tip `9508d764`, run by the PM and pasted at R-1, shows rc 0, root tests 1963 passed, and SCAT 5757 passed, 26 skipped, total 5783 equal to the baseline. The four with a note are **R-7** (the eight are equal with multiplicity; the other 23 are equal as sets, and one of them, SCAT-ATTR-LINK, has a known count difference: see the next section), **R-14** (the oracle and the adapter share SCAT's readers by the ACE's accepted reading; one relay is not independently shown), **R-15** (the clause "no file under `src/byoo/` changed" is literally violated: WP5e-F1 edited one file there; the ACE accepted the edit at 03:05, `WP5e-decisions.md`, row "Mon 21 Dec 2026, 03:05", "WP5e-U8 review items (ACE)") and **R-16** (every out-of-table edit is listed with its authority; the ACE accepted them all at 03:05). Eight requirements are withdrawn or moved and are stated as such (R-3 to R-6, R-13: withdrawn at 18:15; R-10 to R-12: moved to WP5c as R-28 to R-30).

The counts for TS-1: **31 rule ids = 23 judging + 4 judging over loader facts + 4 relays**; every one is a pySHACL shape; 11 are declared as exceptions to the base's constraint kinds, WP5e-F1 mapped 0 of 11, DC-10 is unchanged. Nothing in this table was softened to read better.

| Item | Verdict | One line |
|---|---|---|
| R-1 | met | `check.sh` (fast) exit 0, pasted; the final `--full` on the `dev` tip `9508d764` is pasted (PM's run: rc 0, root 1963 passed, SCAT 5757/26/5783 = baseline); SCAT's tests untouched, collected 5775 = baseline total; the per-unit merged-tree `--full` gates were "run by the PM at merge", logs not in the repository |
| R-2 | met | `classify.py --check` rc 0; `domain-rules.py` rc 0; docs test 9 passed |
| R-3 to R-6 | withdrawn (18:15) | no rule form of byoo's own is built; no command |
| R-7 | **met with note** | the eight: equal as sets and as counts, 8 of 8 rules, whole corpus and probe corpus; the other 23: equal as sets, **one count difference, SCAT-ATTR-LINK (3 against 1 on a probe, 2 against 1 once in the corpus), listed and not a failure by the scope's own sentence** |
| R-8 | met | 19 seeded-defect tests, 16 in the fast tier, all 19 passed with `BYOO_FULL=1` |
| R-9 | met | `test_loader_facts.py` 111 passed (both loaders, L1 to L13) |
| R-10 to R-12 | moved to WP5c (R-28 to R-30) | no command |
| R-13 | withdrawn (18:15) | `check_vocabulary.py` is in `check.sh` and passed there |
| R-14 | met with note | circularity inventory, adapter scan, replay over all 31; the shared readers are accepted by the ACE (19:16), and the OLD-SHAPE relay is not independent evidence |
| R-15 | met with note | **the clause "no file under `src/byoo/` changed" is literally violated by the accepted F1 edit**; otherwise SCAT's runtime and storage: no line changed by any WP5e merge; WP5e-F1 edited `src/byoo/assembly/domain.py` (16 lines, no logic); **accepted by the ACE, 03:05** |
| R-16 | met with note | tables read against the diffs; out-of-table edits listed below with their authority |
| R-17 | met | one command; these five test files take 47 s in the fast tier (189 passed, 76 skipped), none over 9 s; WP5e's increment alone is not measured |
| R-18 | met | `-k no_oracle_input` 7 passed fast; the whole-corpus stub test with `BYOO_FULL=1`: see R-18 |

| Goal | Verdict | Rests on |
|---|---|---|
| G1 the eight classified by run | met | R-2 |
| G2 | withdrawn | |
| G3 the eight stated and proven | met with note | R-7, R-8 (the note is the ATTR-LINK difference among the other 23, which G3 does not name) |
| G4 the differential checked against a loader that is not its oracle | met with note | R-9, R-14, R-18 |
| G5 | moved to WP5c (G9) | |
| G6 behaviour preserved | met | R-1 (fast tier, and the final `--full` pasted there) |

## A known difference: SCAT-ATTR-LINK gives 3 findings where the shape gives 1

This is stated first because the "proven equal" wording of this package, of WP5b and of `docs/domain-rules.md` ("engine route: shape 31 (proven equal by the differential test)") is **as wide as the comparison that proves it, and no wider**. The differential compares a finding as the tuple (rule id, file, location, severity), and for 23 of the 31 rules it compares the **set** of those tuples in each call (these are "the other 23" of R-7: the 31 less the eight; they are not the "23 judging shapes" of the TS-1 count, which includes SCAT-FM-SHAPE, one of the eight, and leaves out the relay SCAT-MODE-CONFIG, one of the other 23). Two findings with the same tuple are one finding in a set. For SCAT-ATTR-LINK the check function makes one problem for each bad entry of the field `attributed_to` (`checks/attribution.py:135`, `for entry in found:`, and `:185`, `ctx.problem("SCAT-ATTR-LINK", ..., target=entry, ...)`; the function's docstring says "three variants, one id"), all at the same tuple, and the shape makes one finding for the field.

**Evidence, run by the writer.** A probe: call 2059 of the recorded corpus (`tests/domain/data/scat_corpus.json.gz`, the vault of 23 files, `narrative/funders-meeting.md`) with `attributed_to` set to three entries that fail three ways (a text that is not a link, a link to no page, a link to a page of the wrong type). The generator is a scratch script, `attr_link_probe.py`, kept in the writer's scratch directory (not committed), and is this:

```python
import gzip, hashlib, json, sys

src, out = sys.argv[1], sys.argv[2]
c = json.load(gzip.open(src, "rt"))
call = c["calls"][2059]
path = "narrative/funders-meeting.md"
old = c["blobs"][call["files"][path]]
line = '["[[ada-quill]]", "[[bo-marsh]]", "[[nobody]]", "Plain Text"]'
assert line in old
new = old.replace(
    line, '["Plain Text", "[[nobody]]", "[[funders]]"]'
)  # not a link, no page, wrong type
h = hashlib.sha1(new.encode()).hexdigest()
call = dict(call, files={**call["files"], path: h})
json.dump({**c, "blobs": {**c["blobs"], h: new}, "calls": [call]}, gzip.open(out, "wt"))
```

```
$ python3 attr_link_probe.py tests/domain/data/scat_corpus.json.gz attr-link-3.json.gz
$ uv run --frozen --package scat-tools python tests/domain/scat_differential.py attr-link-3.json.gz packages/scat-tools/ontology/rules.shacl attr-link-3.out.json --only SCAT-ATTR-LINK
$ (read attr-link-3.out.json, rule SCAT-ATTR-LINK)
{"calls": 1, "oracle": 1, "shape": 1, "oracle_n": 3, "shape_n": 1, "mult_mismatch_calls": 1}
```

`oracle` and `shape` are the distinct tuples (1 and 1: the set comparison passes); `oracle_n` and `shape_n` are the counts the multiplicity mode adds (3 and 1). `mismatch_calls` is absent (0: the sets are equal) and `mult_mismatch_calls` is 1. The difference as the JSON records it (`mult_mismatches`; each entry is the tuple, then the count):

```
oracle: ["SCAT-ATTR-LINK", "narrative/funders-meeting.md", "field `attributed_to`", "error", null, null, 3]
shape:  ["SCAT-ATTR-LINK", "narrative/funders-meeting.md", "field `attributed_to`", "error", null, null, 1]
```

**In the recorded corpus** the same rule differs once (the whole corpus, run below under "Every rule whose count differs"): call 2059, the same file as it stands in SCAT's suite, `attributed_to: ["[[ada-quill]]", "[[bo-marsh]]", "[[nobody]]", "Plain Text"]`: two bad entries, SCAT 2 and the shape 1, over the 2677 calls. So the corpus shows 2 against 1, once; the 3 against 1 is the writer's probe above. WP5b's review reports the same 3 against 1 from its own probe; the writer did not have that input and made this one of the same kind.

**Where the set measure was agreed, with dates.**

- WP5b's scope, R-7, approved Sun 20 Dec 10:41 (`WP5b-decisions.md`, "Scope approval"), defines the comparison: a rule "returns the same findings (rule id, file, location, severity) as the code it replaces".
- WP5b's review, accepted Sun 20 Dec 15:49 (`WP5b-decisions.md`, "Acceptance (ACE, under the mandate)": "Accepted at 6aa27be6 on the review"), lists as a limit: "The comparison is by set of distinct findings, not counts: a probe found SCAT-ATTR-LINK giving three findings where the shape gives one at the same key." Its observations add: "Because the comparison is by set, a shape that returned fewer duplicates than the function would still pass." The acceptance row does not name the limit; it accepts the review that states it.
- WP5e's scope, approved Sun 20 Dec 18:18 (`WP5e-decisions.md`, "Re-scoped WP5e scope approved (ACE)"), in R-7: "The same report lists, for the other 23, the counts on both sides and the calls where they differ; a difference found there is listed, not a failure", and in default 7: "Multiplicity is compared for the eight, and reported for the 23 without failing on a difference found there (WP5b found one, SCAT-ATTR-LINK)". This is the explicit agreement: the measure for the 23 is the set, with the counts reported beside it.

**How this relates to R-7's wording.** R-7's title and first sentence say "equal ... with multiplicity" **for the eight**, and that is met (8 of 8, below). For "the other 23" R-7 asks for the counts to be listed and says a difference there "is listed, not a failure". So R-7 as written is met for SCAT-ATTR-LINK by listing it. But the words "equal with multiplicity" do not hold for SCAT-ATTR-LINK, and the "0 mismatches" of the 23 are 0 set mismatches. R-7 is therefore marked **met with note**, and the note is this section. The shape of SCAT-ATTR-LINK is not wrong at the tuple level (it fires where SCAT fires, on every call of the corpus), but it does not reproduce SCAT's one-finding-per-bad-entry count, and nothing in WP5e changes that: SCAT's runtime was not switched to the shapes (OD3), so no user sees the one finding. If the runtime is ever switched (WP5f or the tidiness pass), this count difference is a behaviour change to decide first.

### Every rule whose count differs (not only ATTR-LINK)

The differential has a multiplicity mode (WP5e-U5: `oracle_n`, `shape_n`, `mult_mismatch_calls`, in `scat_differential.py`), which is what the `--full` tier's `result` fixture runs over the whole recorded corpus. The writer ran that script directly over the whole recorded corpus, for all 31 rules (this is the computation of the `--full` tier's fixture, run on its own; it is not `check.sh --full`; 291.5 s under load):

```
$ uv run --frozen --package scat-tools python tests/domain/scat_differential.py tests/domain/data/scat_corpus.json.gz packages/scat-tools/ontology/rules.shacl full-differential.json
uv run --frozen --package scat-tools python tests/domain/scat_differential.py  361.33s user 49.16s system 139% cpu 4:54.44 total
{'calls': 2677, 'vaults': 1667, 'graphs': 1690, 'seconds': 291.5}  rules: 31
```

Reading the JSON, for each rule: calls where the sets differ, distinct findings (SCAT, shapes), counted findings (SCAT, shapes), calls where the counts differ. All 31 rules fire (distinct findings above 0). Set mismatches: **0 for every rule**. Count mismatches:

| Rule | Distinct findings, SCAT / shapes | Counted, SCAT / shapes | Calls where the counts differ |
|---|---|---|---|
| **SCAT-ATTR-LINK** | 53 / 53 | **54 / 53** | **1** (call 2059: SCAT 2, shape 1) |
| the other 30 rules | equal | equal | 0 |

Two rules show a counted total above their distinct total, and only one of them differs: SCAT-ATTR-LINK (above) and SCAT-LINK-DANGLING-BODY (117 distinct, 118 counted on **both** sides: SCAT merges two identical messages with `repeat` 2 and the shape makes two findings at the one key; the counts agree). The eight are among the 30 that agree: SCAT-CAP-CONFIG 29, SCAT-FM-PARSE 21, SCAT-FM-SHAPE 31, SCAT-NARRATIVE-PARTS 13, SCAT-OLD-SHAPE 6, SCAT-STATEMENT 44, SCAT-TABLE-HEADER 91, SCAT-TABLE-ROW 67 (counted findings, equal on both sides, with 0 count-mismatch calls).

**The limit of this scan.** It finds count differences only where the corpus has a call that makes one. The corpus is what SCAT's suite checks, and it has one such call for SCAT-ATTR-LINK. A rule whose function makes several problems at one key only on an input the corpus lacks would pass both the set and the count comparison. The writer cannot show that none exists; the 3-against-1 case above was found by a probe, not by the corpus.

## Units, merges and the verdicts the record holds

Merge commits are those of `git log --merges --grep=WP5e` (output below). The repository records a unit's review verdict only in `WP5e-decisions.md`, in `board.md` and in the PM's notes (`pm4-contract-notes.md`); the reviewers' own reports are not in the repository. The last column says what those records say and nothing more.

```
$ git log --merges --grep=WP5e --format='%h %ad %s' --date=iso
709f51db 2026-12-21 02:17:24 -0500 Merge WP5e-F1: the 11 bridged rules judged against DC-10 (0 map), the declared exceptions stand; mapping table and its test
b6cfd8eb 2026-12-21 00:04:32 -0500 Merge WP5e-U6b: the real adapter states L7 to L13; the replay covers all 31 rules; a probe per loader fact
516cb0c4 2026-12-20 22:47:25 -0500 Merge dev (WP5e-U5) into WP5c-U6; domain-rules.md regenerated, review follow-ups
fa928829 2026-12-20 22:24:55 -0500 Merge WP5e-U5: loader facts L7 to L13 and the eight shapes, proven equal to SCAT; 23/4/4
872ff5ec 2026-12-20 19:25:52 -0500 Merge WP5e-U6a: real-loader adapter and the differential replayed over it
a847bb33 2026-12-20 19:20:41 -0500 Merge WP5e-U2: the eight rules classified by run
c850159d 2026-12-20 18:18:22 -0500 WP5e scope: re-scoped to loader facts and plain shapes; U3 and U4 withdrawn (ACE 18:15)
d02f2389 2026-12-20 16:14:10 -0500 WP5e-scope: draft scope of work (awaiting ACE approval)
```

(`516cb0c4` is a merge of `dev` into WP5c-U6, not a unit of this package; `c850159d` and `d02f2389` are merges of scope documents.)

| Unit | Role | Merge | What the record says |
|---|---|---|---|
| U2 | ontology engineer | `a847bb33` (Sun 20 Dec 19:20) | board: "merged; the eight rules classified by run; 23/5/3, no form". Decisions: 18:02 early finding (3 or 4 of 31 beyond plain shapes, not 8; U3 and U4 paused); 18:15 re-scope on "U2 and its reviewer, independently"; 19:20 the `iterate_rules` cost basis, "from WP5e-U2". No verdict word in the repository |
| U6a | Python developer | `872ff5ec` (19:25) | board: "merged ... real-loader adapter and differential (gated with BYOO_FULL)". Decisions 19:16, "on WP5e-U6a's review": the "only through `read_vault`" reading; circularity accepted |
| U5 | Python developer | `fa928829` (22:24) | board: "review PASS, --full green". Decisions: 20:56 review items (CONCAT refused, slow cases behind `BYOO_FULL`, the real-loader replay narrowed to 23 as temporary); 21:20 review calls (L13; the 23-shape replay to `--full`; U6b's contract); 21:47 count corrected to 23/4/4; the scope's split corrected at `402fc444` (22:03) |
| U6b | test engineer | `b6cfd8eb` (Mon 21 Dec 00:04) | board (re-read on `dev` at `5185f6a8`): "merged ... fresh review PASS" (it read "active" when first reviewed). Decisions: the file-read allowance accepted with four conditions (see R-14). No verdict word in the repository |
| F1 | ontology engineer (board, re-read on `dev`; it had no row when first reviewed) | `709f51db` (02:17) | board: "11 bridged rules judged against DC-10: 0 map; declared exceptions stand (ACE); --full green". Decisions 01:39: "F1 and its reviewer find none of the 11 bridged rules fits a DC-10/DC-11 kind exactly"; the ACE's call is the last row. No verdict word in the repository |
| U8 | technical writer | this file | pending the fresh reviewer |

Units merged by WP5e on `dev`: U2, U6a, U5, U6b, F1 (U3 and U4 withdrawn; U1 and U7 moved to WP5c). F1 is not in the scope's unit table; it was added after approval by the ACE's order to map the 11 bridged rules (`WP5c-decisions.md`, 00:17, 00:30 and 00:50 rows), see R-16.

## Requirements

### R-1: regression oracle

**`scripts/check.sh` (fast), run by the writer on this branch** (the tree is `dev` at `709f51db`; `BYOO_FULL` unset; Mon 21 Dec about 02:30; the writer ran it three times; this is the first run, before the glossary block and this file were added; "Final check" below has the last):

```
$ ./scripts/check.sh
==> tests
collected 1605 items
================= 1525 passed, 80 skipped in 215.31s (0:03:35) =================
==> lint
All checks passed!
==> format
307 files already formatted
==> lock
Resolved 76 packages in 8ms
==> attribution
==> contracts (docs/contracts/check.py)
ok   parse tables well formed ... (13 lines, all ok, as under WP5c R-19)
==> vocabulary (scripts/check_vocabulary.py)
vocabulary: no SCAT or ANT word in .../src/byoo (77 terms)
imports: none forbidden in .../src/byoo
check passed
real	3m46.219s
EXIT 0
```

The 80 skips are the slow tests that skip unless `BYOO_FULL=1`. WP5e's share: `tests/domain/test_differential.py` 71 and `tests/domain/test_real_loader.py` 5 (R-7 and R-18 below); each skip reason names `--full`.

**`scripts/check.sh --full`: not run by the writer** (the PM's merge gate runs it, "run by the PM at merge"). What the repository records, by merge hash (the gate logs themselves are not in the repository):

| Merge | What the board and decisions record |
|---|---|
| `a847bb33` U2 | board row "merged"; no gate text |
| `872ff5ec` U6a | board row "merged ... (gated with BYOO_FULL)" |
| `fa928829` U5 | board row: "review PASS, --full green" |
| `b6cfd8eb` U6b | board (on `dev` at `5185f6a8`): "merged ... fresh review PASS"; no gate text in the repository |
| `709f51db` F1 | board (on `dev` at `5185f6a8`): "... --full green" (run by the PM; the log is not in the repository) |

The PM's session also left gate logs outside the repository (in its scratch directory: `gate-E5.log`, `gate-E6b.log`, `gate-F1b.log`). The writer read their last lines and did not rerun them: each ends with the root suite passing (1030, 1191 and 1513 passed), then `scat-tools: 5747 passed, 26 skipped, total 5773 equals the baseline` (E5, E6b), `5748 passed, 26 skipped, total 5774 equals the baseline` (F1b), and `check passed`. The logs carry no commit hash and their times (22:09, 00:04, 02:16) sit just before the merge times, so the writer does not claim they are the merged trees; they are context, and the PM's own line is the record.

**The final `scripts/check.sh --full`, run by the PM on the tip of `dev`** (merge `9508d764`, the merge of WP5d-U8; a scratch worktree of that commit, run on Mon 21 Dec 2026 from 06:48 to 07:13 (the log file's own times); the log is in the PM's scratch directory, not in the repository). The last lines of the log, pasted:

```
$ scripts/check.sh --full        (BYOO_FULL=1, run from the tip 9508d764)
==> tests
================ 1963 passed, 3 warnings in 1013.21s (0:16:53) =================
==> lint
All checks passed!
==> format
319 files already formatted
==> lock
==> attribution
==> contracts (docs/contracts/check.py)        (every line "ok")
==> vocabulary (scripts/check_vocabulary.py)
vocabulary: no SCAT or ANT word in .../src/byoo (77 terms)
imports: none forbidden in .../src/byoo
==> scat-tools tests (packages/scat-tools, full suite)
5757 passed, 26 skipped, 304 warnings in 439.87s (0:07:19)
scat-tools: 5757 passed, 26 skipped, total 5783 equals the baseline
==> scat-tools lint (member configuration)
All checks passed!
==> scat-tools format (member configuration)
270 files already formatted
check passed
rc=0
```

The PM's gate script (`pm4-gate-ok.sh`, outside the repository) printed `OK: rc=0 and SCAT 5757 passed/26 skipped/5783 total equals the baseline` on this log against `baselines/scat-tools.md` of the same tree. This block is what R-1, G6 and the definition-of-good-enough table now rest on for the end-of-package `--full`: the PM filled the placeholder with it; the writer did not run it. It is the ACE's acceptance (`WP5e-decisions.md`, Mon 21 Dec 07:20) that closes R-1 by it.

What the writer verified without `--full`:

```
$ (cd packages/scat-tools && uv run --frozen --package scat-tools pytest --collect-only -q -p no:cacheprovider | tail -1)
5775 tests collected in 3.25s
```

5775 equals `Total:` of `baselines/scat-tools.md` today (`Passed: 5749`, `Skipped: 26`, `Total: 5775`). No SCAT test is deleted, changed or turned into a skip by WP5e: the output of the loop under R-15 is empty for `packages/scat-tools/tests` at each of the five merges. No file under `packages/scat-tools/src/scat_tools/` is added (R-1's baseline clause is not triggered; see "Baseline"). Every changed SCAT test: **none**.

**Status: met.** The fast tier is green and the SCAT side is untouched, shown by command; the final `--full` on the `dev` tip `9508d764` is pasted above (rc 0; root 1963 passed; SCAT 5757 passed, 26 skipped, total 5783 equal to the baseline). The requirement's wording, `check.sh --full` exiting 0 after every unit, is shown for the end only: the per-unit merged-tree gates were "run by the PM at merge", and their logs are not in the repository.

### R-2: classification by run (mission R-12)

```
$ uv run --frozen --all-packages python docs/rule-form/classify.py --check      (rc 0; the last lines)
variants: 28 of 8 rule ids
variant class: S 3, Q 0, S+F 6, Q+F 13, V 6, N 0
plain over today's graph: 3
plain only with new loader facts: 19
relay (a plain shape over a loader-verdict fact the loader states): 6
no shape equals SCAT: 0
conditions a shape judges: 31 of 37
rule ids plain: 1
rule ids plain only with new facts: 4
rule ids with a relay variant: 3
ids with a relay variant: SCAT-CAP-CONFIG, SCAT-FM-PARSE, SCAT-OLD-SHAPE
SHACL-AF rules with iterate_rules (not the adapter's call), SCAT-NARRATIVE-PARTS: equal on 9 of 9 probes; without iteration: 7 of 9
ok
(32.1 s)
$ uv run --frozen docs/domain-rules.py      (rc 0)
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/domain/test_domain_rules_docs.py
9 passed in 0.72s
```

All 28 variants of the eight have a code site and an outcome (the script fails if one has none, if a cited line does not hold the rule id, or if the counts differ from the text). The per-rule verdicts the script prints: SCAT-FM-SHAPE plain; SCAT-TABLE-HEADER, SCAT-TABLE-ROW, SCAT-STATEMENT, SCAT-NARRATIVE-PARTS plain with new facts; SCAT-FM-PARSE, SCAT-CAP-CONFIG (one variant of four), SCAT-OLD-SHAPE (variants 2 to 5) relays. NARRATIVE-PARTS is plain with facts (L12, the occurrence node); a relay is a class of its own. The TS-1 restatement is under "The counts" below.

One stale passage, found by the writer and corrected in the second commit of this branch: `docs/domain-rules.md` line 105, the section "The eight, classified by run (WP5e-U2)", said SCAT-OLD-SHAPE was "plain once the loader states the facts L8 to L12 (F)" and that two of the eight had a relay variant (U2's split, 23/5/3). The ACE ruled that any stale 23/5/3 there be corrected in this branch (`WP5e-decisions.md`, row "Mon 21 Dec 2026, 03:05", "WP5e-U8 review items (ACE)"). The paragraph now names the four plain-with-facts rules over L10 to L12 and the three relay rules (L7, `configParse` of L9, `oldShapeRemnant` of L13) and states 23, 4 and 4. The text sits in the document and not in the generator (the script rewrites only the counts blocks), so `docs/domain-rules.py` is unchanged; the one line changed is line 105 of `docs/domain-rules.md`, so a conflict with WP5d-U8's edits to the counts and the rule table is unlikely. The scope's "Definition of good enough" ("23, 5 and 3") and the date of the U6b allowance row were corrected by the ACE on `dev` (commit `5185f6a8`, Mon 21 Dec 03:05); the writer re-read `dev` and confirmed: the scope line 134 reads "23, 4 and 4 of the 31 ... corrected from '23, 5 and 3'", and `WP5e-decisions.md` has no row dated "Mon 21 Dec 2026, 23:33" (it is "Sun 20 Dec 2026, 23:33").

**Status: met.**

### R-3 to R-6, R-13: withdrawn; R-10 to R-12: moved

R-3, R-4, R-5, R-6 and R-13 are withdrawn by the 18:15 re-scope (`WP5e-decisions.md`, 18:15; no rule form of byoo's own is built). R-10 to R-12 moved to WP5c as R-28 to R-30. No command is run for any of them. `scripts/check_vocabulary.py`, which R-13 would have extended, runs in `check.sh` and passed there (R-1).

### R-7: the eight equal SCAT's checks, with multiplicity

**Status: met with note** (the note is the section above: for the other 23 the proof is as sets, and SCAT-ATTR-LINK has a known count difference).

The tests (`tests/domain/test_differential.py`), in the fast tier and with `BYOO_FULL=1`:

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/domain/test_differential.py        (BYOO_FULL unset: the fast tier)
SKIPPED [1] tests/domain/test_differential.py:175: slow (the whole recorded corpus or the whole probe corpus, 20 s and more): runs under scripts/check.sh --full, BYOO_FULL=1
SKIPPED [31] tests/domain/test_differential.py:180: ...
SKIPPED [8] tests/domain/test_differential.py:228: ...
SKIPPED [1] tests/domain/test_differential.py:242: ...
SKIPPED [1] tests/domain/test_differential.py:288: ...
SKIPPED [26] tests/domain/test_differential.py:335: ...
SKIPPED [2] tests/domain/test_differential.py:526: ...
SKIPPED [1] tests/domain/test_differential.py:540: ...
35 passed, 71 skipped in 25.80s

$ BYOO_FULL=1 uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/domain/test_differential.py
106 passed in 394.73s (0:06:34)
```

Which run where. **Fast tier (no `BYOO_FULL`): 35 tests**, among them the eight over the generated probe corpus (`scat_corpus_probes.json.gz`, every variant of the eight broken one at a time, narratives of 5, 8 and 20 hops, a branching tree, a gap, a cycle, hops another narrative tells; the quick subset of 23 vaults), for 7 of the 8 rules (the statement shape's probe test is `--full` only), the generator-is-current test, the statement-shape-is-generated test, and 16 of the seeded-defect tests. **`--full` tier only: 71 tests**: the whole recorded corpus (the `result` fixture, 2677 calls over 1667 vaults, about 5 minutes), the one test per rule of the 31 (`test_the_shape_returns_what_the_check_returns`, 31 cases), the eight with multiplicity over the whole corpus (8 cases), the occurrence-node probes outside the quick subset (26), the statement shape over the probe corpus, the report of the other 23, the corpus-size test, and the 3 statement seeds. **The writer ran all 106 with `BYOO_FULL=1` on this one file on its own (above): that is not `scripts/check.sh --full`**; it covers this file only, and the PM's merged-tree run is still the record.

Over the whole recorded corpus (the table of the scan above): the eight fire (each above 0) and equal SCAT as sets and as counts:

| Rule | Findings (SCAT = shapes), as sets and as counts | Calls where sets or counts differ |
|---|---|---|
| SCAT-CAP-CONFIG | 29 | 0 |
| SCAT-FM-PARSE | 21 | 0 |
| SCAT-FM-SHAPE | 31 | 0 |
| SCAT-NARRATIVE-PARTS | 13 | 0 |
| SCAT-OLD-SHAPE | 6 | 0 |
| SCAT-STATEMENT | 44 | 0 |
| SCAT-TABLE-HEADER | 91 | 0 |
| SCAT-TABLE-ROW | 67 | 0 |

The corpus coverage caveat the ACE recorded (19:20): the recorded corpus has 59 vaults with a narrative with accepted statements and a longest chain of 3 hops, so U5 added synthetic narratives of 5, 8 and 20 hops, a branching tree and other shapes to the probe corpus (`PARTS` in the test; the chains equal SCAT on each).

### R-8: each class of shape is held by a seeded defect

```
$ uv run --frozen --all-packages pytest -p no:cacheprovider -rs tests/domain/test_differential.py -k seeded -v      (BYOO_FULL unset)
... test_seeded_defect_in_a_shape_is_caught_a[facts-CAP-CONFIG-wrong-threshold] PASSED
... [facts-NARRATIVE-PARTS-path-bounded] PASSED   [facts-TABLE-ROW-wrong-threshold] PASSED
... [judging-FM-SHAPE-wrong-code] PASSED   [relay-FM-PARSE-wrong-fact] PASSED
... [relay-MODE-CONFIG-wrong-threshold] PASSED   [relay-OLD-SHAPE-accepts-one-remnant] PASSED
... test_seeded_defect_in_a_shape_is_caught_b[facts-TABLE-HEADER-wrong-threshold] PASSED
... [judging-FM-SHAPE-dropped-variant] PASSED   [relay-CAP-CONFIG-accepts-the-verdict] PASSED
... test_seeded_defect_in_a_loader_fact_is_caught[fact-cell-count-off] PASSED   [fact-occurrences-unscoped] PASSED
... [fact-old-folder-remnant-dropped] PASSED   [relay-attribution-problem-dropped] PASSED
... [relay-config-parse-dropped] PASSED   [relay-front-matter-line-off] PASSED
... test_seeded_defect_in_the_statement_text_test_is_caught[statement-lead-test-dropped] SKIPPED
... [statement-trail-test-dropped] SKIPPED
... test_seeded_defects_in_the_statement_shape_and_its_facts_are_caught SKIPPED
================ 16 passed, 3 skipped, 87 deselected in 19.63s =================
```

19 seeded-defect tests: 16 in the fast tier; the 3 statement ones are `--full` only. The names carry the class: judging (a wrong code, a dropped variant of SCAT-FM-SHAPE), facts (a wrong threshold over the fact a judging shape reads: CAP-CONFIG, TABLE-ROW, TABLE-HEADER, NARRATIVE-PARTS's bounded path, the statement tests), relay (FM-PARSE, MODE-CONFIG, OLD-SHAPE, CAP-CONFIG) and loader facts (a dropped or wrong fact the shapes read). All 19 passed in the writer's `BYOO_FULL=1` run of the file (106 passed, 0 skipped, 0 failed, the same run as R-7). Each fails R-7's comparison, which is what "caught" asserts.

**Status: met.**

### R-9: loader facts are a contract

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/domain/test_loader_facts.py
111 passed in 0.77s
```

The 111: `test_seeded_defect_in_a_loader_is_caught_for_each_fact` 52, `test_both_loaders_state_the_fact_equal_and_as_the_document_says` 29, `test_every_name_the_document_gives_the_fact_is_stated_by_the_loader` 26, and four single tests (the document lists L1 to L13; every fact has a probe and every probe is of a fact; the recorded probes are what the generator writes now; the seeded defects name one of each fact). Both loaders are run: the stand-in (`scat_records.py`, `records_with_facts`) and the adapter (`scat_vault_adapter.py`). `docs/rule-form/loader-facts.md` lists L1 to L13 each with the rules that need it (the table and "By rule"; read against `docs/domain-rules.md`'s rule table by the test that every fact has a probe). Note the scope says "L1 to L12"; L13 (`rec:oldShapeRemnant`) was added at U5's review (`WP5e-decisions.md`, 21:20) and is in the contract and the tests. **Status: met.**

### R-14: the oracle is not the loader

The circularity inventory, the adapter's imports and the file-read allowance:

```
$ grep -n "scat_tools.checks\|ctx\." tests/domain/scat_records.py | wc -l
23
$ grep -n "scat_tools.checks\|ctx\.\|Ctx" tests/domain/scat_vault_adapter.py
18:What this module does not do (R-14, R-18): it imports nothing from `scat_tools.checks` and from the stand-in,
$ grep -n "^from\|^import" tests/domain/scat_vault_adapter.py
28:import itertools
29:import json
30:import tomllib
31:import urllib.parse
32:from pathlib import Path
34:from rdflib import RDF, Graph, Literal, Namespace, URIRef
35:from rdflib.namespace import OWL, SKOS
36:from scat_tools import statements
37:from scat_tools.graph import _cells, account_links, read_table
38:from scat_tools.ops.migrate import INDEX, OLD, OLD_CAP_KEY
39:from scat_tools.tbox import INDEX_TYPE, SCAT, TBOX, ttl_text
40:from scat_tools.vault import blank_code, entry_target, link_entries, read_vault
```

The stand-in's 23 lines are 2 imports of the check layer (`:32`, `:33`) and 21 lines that call `ctx.` (`:132` to `:303` for L1 to L6, 12 lines; `:394` to `:485` for L10 to L12, 9 lines). `docs/rule-form/circularity.md` lists them all (its line numbers are those of branch WP5e-U6a at `3ba27274`, as the file says, and have since shifted by one or two; its table for L7 to L13 accounts for the 9). The one line the adapter's grep finds is a docstring that says the adapter does none of it.

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/domain/test_real_loader.py -k no_oracle_input
7 passed, 1 skipped, 8 deselected in 0.50s
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/domain/test_real_loader.py
11 passed, 5 skipped in 10.58s
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/domain/test_adapter_isolated.py tests/domain/test_no_storage.py
8 passed in 0.23s
```

```
$ BYOO_FULL=1 uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/domain/test_real_loader.py
16 passed in 624.13s (0:10:24)
```

The fast tier runs 11 of the 16 (the static scans, the stub tests over the quick probes, and the quick replay over a subset of the probe corpus with all 31 rules in it: `test_quick_the_replay_covers_all_31_rules_and_the_tables_are_empty`, `test_quick_the_three_sides_are_equal_for_every_rule_and_the_eight_fire`, `test_quick_a_fact_l7_to_l13_missing_from_the_real_loader_is_classified_and_not_passed`); the 5 `--full`-only tests are the replay of the whole corpus (2787 calls: the 2677 of SCAT's suite and the 110 of the probe corpus), that every mismatch is classified and listed, that the replay proves something (every one of the 31 rules fires), that the adapter answers the oracle where the stand-in does, a missing loader fact classified and not passed, and the whole-corpus stub test (R-18). **The writer ran all 16 with `BYOO_FULL=1` on this one file on its own (above): that is not `scripts/check.sh --full`.** `circularity.md` section 4 states the replay's result: for each of the 31 rules the oracle, the shapes over the stand-in's graph and the shapes over the adapter's graph find the same, the adapter's graph is triple for triple the stand-in's (0 graphs differ), the two expected tables are empty. The writer read that text and ran the test that asserts it; the numbers in that section (2787 calls, 1753 vaults, 3125, 285 and 94 findings) are the file's, not re-derived here.

**The U6b file-read allowance (`WP5e-decisions.md`, Sun 20 Dec 23:30 and the row dated "Mon 21 Dec 23:33", both accepted "with conditions"), the four conditions, quoted from the Sun 20 Dec 23:30 row ("Accepted, with conditions"), each with the evidence that it holds, and then the acceptance that is not a condition:**

1. *"Everything stays in `vault_files(root)`: no check logic, no finding; the scan pins that."* `tests/domain/scat_vault_adapter.py:261`, `def vault_files(root)`: it takes only the root, lists the folder (two levels, hidden names left out) and reads the bytes of `scat.toml`. No other function of the adapter names a file-reading call: `test_no_oracle_input_static_scan_of_the_adapter_and_the_input_builders` (asserts `not file_reads(adapter)` outside `vault_files`), `test_no_oracle_input_the_adapter_reads_files_in_one_function_of_the_root_only` (the parameters are `["root"]`, and no oracle use inside the reader) and `test_no_oracle_input_the_scan_of_file_reads_finds_what_it_is_to_find` (planted reads outside the function are found). All three are in the 7 passed above.
2. *"Where a SCAT loading-layer function already exposes a fact, use it instead of reading the file: check SCAT's config loader for top-level keys and cap entries before reading `scat.toml`, and name what was checked."* `circularity.md` section 3, "What was looked at in SCAT's loading layer before any file was read (ACE condition)", names for each of L8, L9 and L13 what `read_vault` (`Vault.pages`, `Vault.non_pages`, `VaultConfig` with `problem`, `detail`, `caps`, `caps_bad`, `attribution`, `templates_folder`, `statements_only`), `read_mode`, `read_statements_only` and `ops.migrate._inspect` expose, and what each lacks. L9's verdict (does the file parse) is taken from `config.problem` and not read again.
3. *"TOML is parsed with the library SCAT uses (`tomllib`), so types cannot drift."* `scat_vault_adapter.py:30` `import tomllib`, and the two parses at `:309` and `:335` are `tomllib.loads`. No other TOML library is imported (the import list above).
4. *"`circularity.md` states the boundary: SCAT's loading layer plus `vault_files` for the listed facts L8, L9 and L13, never the check layer."* `circularity.md` section 3, "**The boundary.** The adapter's boundary is SCAT's loading layer plus `vault_files` for the listed facts L8, L9 and L13, never the check layer."

**Accepted in the same row (an acceptance, not a condition):** *"L13's words from `scat_tools.ops.migrate` are accepted."* `scat_vault_adapter.py:38`: `from scat_tools.ops.migrate import INDEX, OLD, OLD_CAP_KEY`; the adapter writes no old word (the sentence in its docstring and `circularity.md` "Where L13's words come from"). The probe vaults that need the old words on disk are in the gzipped `loader_fact_probes.json.gz`, which the guards cannot read, and their words come from the SCAT constants.

The facts L8, L9 and L13 are not shared with the oracle, so the differential checks them independently (the ACE's reason): the replay compares the adapter's graph with the stand-in's triple for triple (0 graphs differ), and the stand-in reads them from `vault.root` and the pages by its own code.

**Where the circularity remains (stated, accepted).** The adapter and the check functions share SCAT's readers (`read_table`, `section_links`, `account_links`, `_cells`, `entry_target`, `link_entries`), so a defect inside one is common to the oracle and the input of the shapes and the differential cannot see it; the ACE accepted that on Sun 20 Dec 19:16 ("covered by SCAT's own reader tests in the `--full` tier") and said to revisit it "if a later unit replaces a shared reader with byoo's own". And `circularity.md` itself says that for SCAT-OLD-SHAPE variants 2 to 5 the differential compares "two separately written copies of the same detection: it is not independent evidence for that relay"; what adds is the probe of each of the four kinds in `test_loader_facts.py`.

**Status: met with note** (the shared readers; the OLD-SHAPE relay).

### R-15: storage and SCAT's runtime are untouched

**Note, first: R-15's clause "no file under `src/byoo/` is changed by WP5e" is literally violated by the F1 edit of `src/byoo/assembly/domain.py`, which the ACE accepted (03:05).** The rest of the requirement holds, as the commands below show.

```
$ for m in a847bb33 872ff5ec fa928829 b6cfd8eb 709f51db; do git diff --stat $m^1 $m -- packages/scat-tools/src packages/scat-tools/tests packages/scat-tools/ontology/scat.ttl src/byoo/domain src/byoo/process pyproject.toml uv.lock scripts .github baselines glossary.yaml work-packages/board.md work-packages/INDEX.md work-packages/driver-log.md; done
(no output for any of the five merges)
$ for m in ...; do git diff --name-status $m^1 $m -- packages/scat-tools; done
M	packages/scat-tools/ontology/rules.shacl           (U5 only)
$ for m in ...; do git diff --name-only $m^1 $m -- src; done | sort -u
src/byoo/assembly/domain.py                            (F1 only)
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/domain/test_no_storage.py      (in the 8 passed above)
```

Across the five merges, no line of SCAT's `vault.py`, `rdf.py`, `export.py`, `tbox.py`, `ops/`, `checks/**` (`rules.ini` included) or `packages/scat-tools/tests` changed; the one SCAT-side file is `ontology/rules.shacl` (U5: 235 lines added, one removed and re-added: the last line of the prefix declarations, to add the `xsd` prefix; the added `conform:rule` lines are of the eight only). `src/byoo/domain/` and `src/byoo/process/` are unchanged, and `test_no_storage.py` passes. **The clause "no file under `src/byoo/` is changed by WP5e" is literally violated by the accepted F1 edit: WP5e-F1 edited `src/byoo/assembly/domain.py`** (9 lines added, 7 removed: a module docstring, the comment above `BRIDGE_EXCEPTIONS`, and the text of two reasons check 2 prints, "exceptions only for the kinds of the declared exceptions (...)" and "a kind of the declared exceptions (...)"; no logic and no name changed; `BRIDGE_EXCEPTIONS` keeps its name). Authority: the ACE's call of 01:39 says "the contract's open point 1 and the RR-41 row say so", which covers the two contract files; it does not name this source file, and the scope's list of files never edited names `src/byoo/**`. **The ACE accepted the edit** (`WP5e-decisions.md`, row "Mon 21 Dec 2026, 03:05", "WP5e-U8 review items (ACE)": "it carries the ACE's rename to 'declared exceptions'. R-15 is met with that note"). `tests/assembly/test_bridge_mapping.py` (27 passed) is the test of the mapping table. **Status: met with note.**

### R-16: the blast radius

`git diff --name-only <first parent> <merge>` for each merge, unioned (36 paths), against the table of the scope. In the table:

| Path of the scope's table | Edited by | Region held? |
|---|---|---|
| `docs/rule-form/**` | U2 (classification, classify, scat_side, variants, shapes), U5, U6a, U6b (circularity), U6b (loader-facts), F1 (`bridge-mapping.md`, now `declared-exceptions-mapping.md`) | yes |
| `docs/domain-rules.md`, `docs/domain-rules.py` | U2, U5 | the eight rows, the counts block, the loader-facts list, the engine-route section: yes. **Four hunks outside the regions the table names**: the section "TS-1 trigger" (restated with the counts), the definition line of **Plain shape**, the L2 row, and the heading "The rules that are not plain shapes" (renamed "The eight, classified by run"). Authority: D-1 ("the eight rows and the counts block ... updated to match") and G1 ("The TS-1 position is restated with these counts"); no row names these hunks |
| `packages/scat-tools/ontology/rules.shacl` | U5 | the eight shapes only, plus the prefix line (above) |
| `packages/scat-tools/src/scat_tools/checks/rules.ini` | none | not edited (empty diff above) |
| `tests/domain/test_differential.py`, `scat_differential.py` | U5; `scat_differential.py` once more by U6b (one line) | yes |
| `tests/domain/scat_records.py` | U5 | append-only for the facts (242 lines added); **3 import lines rewritten to import more names** (`NODE_TYPES` from the check layer, `_cells`, `blank_code`) and two stdlib imports added, so not a pure append; the stand-in is the oracle-side loader and `circularity.md` lists it |
| `tests/domain/scat_vault_adapter.py`, `test_real_loader.py`, `test_loader_facts.py`, the probe vaults in `tests/domain/data/` | U6a, U6b (U5 touched `test_real_loader.py` to narrow it, U6b restored it) | yes |
| `baselines/scat-tools.md` | none | no file added under `packages/scat-tools/src/scat_tools/` |
| `glossary.yaml` | this unit (U8), one appended block | yes |
| `work-packages/WP5e-*` | the PM and ACE rows; this file | yes (WP5e's own decisions and scope are the PM's) |

**Every out-of-table edit, with its authority:**

| Path | Edited by | What | Authority |
|---|---|---|---|
| `tests/domain/scat_probe_corpus.py`, `tests/domain/data/scat_corpus_probes.json.gz` | U5 | the generated probe corpus (every variant of the eight broken one at a time; the hop chains) and its generator | scope default 8: "generated broken variants are added to a separate recorded file and not to the recorded corpus"; the file names are not in the table; `WP5e-decisions.md` 19:20 (synthetic narratives of 5, 8 and 20 hops) |
| `tests/domain/data/loader_fact_probes.py`, `loader_fact_probes.json.gz` | U6b | the probe vaults of `test_loader_facts.py` | the table's "probe vaults in `tests/domain/data/`" (U6b row); named there by directory |
| `docs/contracts/domain-contract.md` (open point 1) and `docs/contracts/assembly-checks.md` (the RR-41 row) | F1 | the wording "bridge" to "declared exceptions", with the 0-of-11 result | `WP5e-decisions.md` 01:39: "The contract's open point 1 and the RR-41 row say so"; the contracts are WP3's and `docs/contracts/check.py` passed in `check.sh` |
| `src/byoo/assembly/domain.py` | F1 | docstring, comment, two reason strings | **none recorded for the file** (R-15) |
| `tests/assembly/test_bridge_mapping.py` (now `test_declared_exceptions_mapping.py`) | F1 | new, 183 lines, 27 tests | `WP5c-decisions.md` 00:17 and 00:50 (the ACE orders the mapping); no row names the file |

**The ACE accepted all the out-of-table edits listed in this table** (`WP5e-decisions.md`, row "Mon 21 Dec 2026, 03:05", "WP5e-U8 review items (ACE)": F1's two contracts, `domain.py` and `test_bridge_mapping.py`; U5's probe corpus; the four `domain-rules.md` hunks). F1 as a whole is outside the scope's unit table (U2, U5, U6, U8). Its authority is the ACE's orders (`WP5c-decisions.md`, 00:17 row: "WP5e-F1 maps each of the 14 bridged rules to a DC-10/DC-11 kind where one fits"; 00:30 row: "WP5e-F1 maps these 11 (not 14)"; 00:50 row: "WP5e-F1 widens to all three bridge kinds: it maps each of the 14 bridged rules to a DC-10 or DC-11 kind where one fits") and its decision in `WP5e-decisions.md` (01:39). **Status: met with note.**

### R-17: the package's checks run from the one command

```
$ ./scripts/check.sh     exit 0   (R-1; 1525 passed, 80 skipped, 3:46 under load)
$ git diff --name-only 709f51db~1..709f51db -- scripts; (and for each WP5e merge)     (empty: check.sh is unchanged by every WP5e merge)
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider tests/domain/test_differential.py tests/domain/test_real_loader.py tests/domain/test_loader_facts.py tests/domain/test_adapter_isolated.py tests/assembly/test_bridge_mapping.py --durations=5
8.47s call  tests/domain/test_real_loader.py::test_quick_a_fact_l7_to_l13_missing_from_the_real_loader_is_classified_and_not_passed
8.27s setup tests/domain/test_differential.py::test_seeded_defect_in_a_loader_fact_is_caught[fact-cell-count-off]
7.77s setup tests/domain/test_differential.py::test_the_eight_return_what_the_checks_return_on_the_probes[SCAT-CAP-CONFIG]
7.34s setup tests/domain/test_real_loader.py::test_quick_the_replay_covers_all_31_rules_and_the_tables_are_empty
5.55s call  tests/domain/test_differential.py::test_a_defect_in_a_shape_is_caught
189 passed, 76 skipped in 47.42s
```

These five test files (the three WP5e files, `test_adapter_isolated.py` and F1's `test_bridge_mapping.py`, now `test_declared_exceptions_mapping.py`) take **47 s in the fast tier** on this loaded machine (the run pasted above; a rerun after the edits of this commit gave `189 passed, 76 skipped in 36.97s`); this is their run time and not WP5e's increment over `dev` at the start of the package, which the writer did not measure (189 passed, 76 skipped; the 76 are the 71 + 5 of the `--full` tier); the slowest single test is 8.5 s, under the 20 s rule. The `--full` tier adds the whole-corpus replays: `test_differential.py` 394.7 s and `test_real_loader.py` (R-14) on this machine. No new step in `check.sh`. Needs found outside these goals (R-17's amendments): none raised as amendments; the items in "What was left" are listed, not built. **Status: met.**

### R-18: the differential does not call SCAT's check context to build its input

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/domain/test_real_loader.py -k no_oracle_input        (fast tier)
7 passed, 1 skipped, 8 deselected in 0.50s
```

The one skipped is the whole-corpus stub test (`test_no_oracle_input_the_graph_is_built_without_the_check_context`, "slow (about 300 s in all)": `--full` only); the fast tier runs the same stub over the quick probes (`test_quick_no_oracle_input_...`, in the 7 passed) and the static scan of the adapter and the input builders. The whole-corpus stub test runs in the writer's `BYOO_FULL=1` run of the file:

```
$ BYOO_FULL=1 uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/domain/test_real_loader.py
16 passed in 624.13s (0:10:24)        (no skips: the whole-corpus stub test ran)
```

**Status: met.**

## The counts: 31 rule ids, and TS-1

This is WP5e's contribution to TS-1 (closed as A: pySHACL as is, no rule form; `WP2-decisions.md`, 18:15). As of the 31 ids on `dev`; WP5d-U8's 32nd rule is WP5d's to classify.

```
$ uv run --frozen docs/domain-rules.py     (the counts block, rc 0)
rule ids: 31 (registered functions: 27)
plain shape: 24 (SHACL Core 19, SHACL-SPARQL 5)
plain shape with no loader dependency: 5
of the plain shapes, a relay of a loader verdict: 1 (SCAT-MODE-CONFIG)
judging shapes over today's graph: 23 (plain shapes 24, less the shipped relay)
judging shapes once the loader states facts: 4
relays (each a plain shape over a loader-verdict fact the loader states): 4 (shipped: SCAT-MODE-CONFIG; of the eight: 3)
the 31 ids: judging over today's graph 23 + judging once the loader states facts 4 + relays 4 = 31
no shape equals the check: 0
engine route: shape 31 (proven equal by the differential test), function 0
not on the engine: none
severity: error 16, warning 4, by status 11
status behaviour: none 19, threshold 10, ladder 1, done-only 1
TS-1: closed as A (WP5e-decisions): every rule is a pySHACL shape over the graph and the loader's facts; no rule form of byoo's own is built
$ grep -o 'conform:rule "[^"]*"' packages/scat-tools/ontology/rules.shacl | sort -u | wc -l
31
$ grep -c "^\[SCAT-" packages/scat-tools/src/scat_tools/checks/rules.ini
31
```

| Class of the 31 | Rules | Count |
|---|---|---|
| judging shapes over today's graph | the 22 of WP5b's 23 that are not the shipped relay, and SCAT-FM-SHAPE | 23 |
| judging shapes once the loader states facts (L10 to L12) | SCAT-TABLE-HEADER, SCAT-TABLE-ROW, SCAT-STATEMENT, SCAT-NARRATIVE-PARTS | 4 |
| relays (a plain shape over a loader-verdict fact) | SCAT-MODE-CONFIG (L1, shipped), SCAT-FM-PARSE (L7), SCAT-CAP-CONFIG's invalid-TOML variant (L9; its other three variants judge), SCAT-OLD-SHAPE's variants 2 to 5 (L13; its first variant judges) | 4 |

The corrections on the way, as the record has them: the first split (WP5b) was 23 plain and 8 not; the run (U2) found 23, 5 and 3 (`WP5e-decisions.md`, 18:15); with OLD-SHAPE read through L13 it became 23, 4 and 4 (21:47, "TS-1 stands as A"). "Proven equal" for all 31 is the differential's: as sets for 23 and as sets and counts for 8 (see the known difference above, SCAT-ATTR-LINK).

### The declared exceptions (11 of the 31)

SCAT's pairing declares 11 rules to assembly as exceptions to DC-10's constraint kinds, each with its reason from `rules.ini`. The mechanism (the "bridge" of WP5c-U10) is now a standing one.

```
$ awk '/^\[SCAT-/{id=$0} /^kind = (written-form|configuration|exception)$/{print $3, id}' packages/scat-tools/src/scat_tools/checks/rules.ini | sort
configuration [SCAT-CAP-CONFIG]
configuration [SCAT-MODE-CONFIG]
configuration [SCAT-OLD-SHAPE]
exception [SCAT-BROADER]
exception [SCAT-CAP]
exception [SCAT-NARRATIVE-PARTS]
written-form [SCAT-FM-PARSE]
written-form [SCAT-FM-SHAPE]
written-form [SCAT-STATEMENT]
written-form [SCAT-TABLE-HEADER]
written-form [SCAT-TABLE-ROW]
$ git show 709f51db:docs/rule-form/bridge-mapping.md | grep -c "| does not map |"
11
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/assembly/test_bridge_mapping.py
27 passed in 0.26s
```

(The paths in the commands of this block and of R-17 are as run. Two were renamed in the M2 tidiness pass (T-2): `docs/rule-form/bridge-mapping.md` to `docs/rule-form/declared-exceptions-mapping.md`, and `tests/assembly/test_bridge_mapping.py` to `tests/assembly/test_declared_exceptions_mapping.py`.)

| Declared kind | Rules | Count |
|---|---|---|
| `written-form` | SCAT-FM-PARSE, SCAT-FM-SHAPE, SCAT-TABLE-HEADER, SCAT-TABLE-ROW, SCAT-STATEMENT | 5 |
| `configuration` | SCAT-MODE-CONFIG, SCAT-CAP-CONFIG, SCAT-OLD-SHAPE | 3 |
| `exception` | SCAT-BROADER, SCAT-CAP, SCAT-NARRATIVE-PARTS | 3 |

**WP5e-F1 mapped 0 of 11** (`docs/rule-form/bridge-mapping.md` at `709f51db`, renamed in the M2 tidiness pass (T-2) to `docs/rule-form/declared-exceptions-mapping.md`): none fits a DC-10 or DC-11 kind exactly. Near misses, as the file counts them: SCAT-BROADER 3 of 4 conditions (the loop is acyclicity), SCAT-MODE-CONFIG 2 of 2 across two kinds, SCAT-OLD-SHAPE 1 of 5, SCAT-STATEMENT 1 of 7. **The ACE's decision** (`WP5e-decisions.md`, Mon 21 Dec 01:39, "Declared exceptions kept; no new DC-10 kinds now"): DC-10 stays unchanged; none of the four proposed kinds (`value-kind`, `acyclic-reference`, `count-bound`, `completeness-single-part`) is added, because each serves one rule of one pairing; the exceptions are a standing mechanism (a pairing may declare a constraint of one of the three kinds with its reason; check 2 accepts it, every other check applies, the outcome lists it). **The trigger to add a kind:** "a second pairing (first candidate ANT, WP6) declares a rule the same proposed kind would cover; then the kind is added and both rules move to it." Two questions stay open for the ACE, not changed by F1: whether SCAT-FM-SHAPE is a constraint at all (the alternative is that it is DC-2 conformance, a loader precondition), and whether the vault's configuration is declared as a record type.

## What was left

None of the following was built silently. Each is listed so the ACE can disposition it.

| Item | What it is | Status |
|---|---|---|
| FM-SHAPE's declared `types` | `rules.ini` declares SCAT-FM-SHAPE with `types = narrative` and `fields = type, status, title, description, claim_type, kind, attributed_to`; the rule (and its shapes, `rules.shacl` `:FmShapeType`, `:FmShapeStatusTitleDescription`, `:FmShapeContributor`, `:FmShapeNarrative`) fires on every typed page, not on narratives alone. The F1 decision said to correct it "if that changes no finding; otherwise noted for the tidiness pass". Widening needs a per-type fields list (the declaration is one list of fields for every type it names, and the fields differ by type: a correct `types` would have to drop `claim_type`, `kind`, `attributed_to` and `description` from `fields`) | **not changed; listed for the tidiness pass** (`bridge-mapping.md`, "Noted, not F1's"); `rules.ini` is unchanged |
| The 11 declared exceptions | each stands with its reason; DC-10 unchanged | standing mechanism; the trigger above |
| SCAT-ATTR-LINK count difference | 3 against 1 on a probe, 2 against 1 once in the corpus | listed above; a decision before SCAT's runtime is switched to the shapes |
| Count differences the corpus does not exhibit | the multiplicity scan sees only what the corpus calls make | listed above; cannot be bounded by the writer |
| Shared readers | the differential cannot see a defect inside `read_table`, `section_links`, `account_links` and the other readers the adapter shares with the check functions | accepted by the ACE (19:16); revisit if a later unit replaces one |
| OLD-SHAPE relay, variants 2 to 5 | the adapter restates the check's four tests, so the differential compares two copies of one detection | `circularity.md`; the probes of `test_loader_facts.py` are the added evidence |
| SCAT's runtime | not switched to the shapes (OD3) | WP5f or the M2 tidiness pass, on evidence (speed, identical messages) |
| Stale text of the records | `docs/domain-rules.md` section "The eight, classified by run (WP5e-U2)" (U2's split of 23/5/3), corrected in this branch (line 105; process note g); the scope's "Definition of good enough" ("23, 5 and 3") and the "Mon 21 Dec 23:33" date of the U6b allowance row, corrected by the ACE on `dev` (`5185f6a8`); `board.md`, which is the PM's: on `dev` the WP5e row still says "declared rule form, real-loader differential" and "U3 to U8" and the WP5e-U2 row still says "23/5/3, no form" (U6b and F1 rows exist now); the scope and `loader-facts.md` say L1 to L12 and L13 in different places | domain-rules line and the two ACE corrections: done; the board rows: for the PM |
| The statement shape | about 3 s a vault; its tests and the whole-corpus replays run only under `--full` | by design (`WP5e-decisions.md`, 20:56 and 21:20) |
| Corpus coverage of NARRATIVE-PARTS | the recorded corpus has chains of at most 3 hops | covered by the generated probe corpus (5, 8, 20 hops, a branching tree) |
| WP5d-U8's 32nd rule | the records reconciliation check | WP5d's to classify; not counted here |

## Process notes

These are facts, not judgements.

**(a) The 18:15 re-scope.** WP5e's first scope built a declared rule form for eight rules (the TS-1 option C of WP5b's reading). WP5e-U2 tried the eight by run and found 3 of 31 ids beyond plain shapes (not 8). The ACE paused U3 and U4 at 18:02 and at 18:15 withdrew them: a relay is a plain shape over a loader-stated fact, no rule form of byoo's own is built, TS-1 is closed as A. The scope was edited and approved at 18:18 (R-3 to R-6 and R-13 withdrawn, R-8 re-aimed, U5 redefined).

**(b) `iterate_rules` stays off.** Measured by the U2 author over 1690 vault graphs: inert on the 23 judging shapes (identical findings); the plain scoped shape for NARRATIVE-PARTS costs 67.5 s CPU against 728.7 s for the rule-engine route (`WP5e-decisions.md`, 19:20).

**(c) The U6a reading.** "Only through `read_vault`" means the adapter takes its facts from SCAT's loading layer and never from its check layer (19:16). It was refined by the U6b allowance: file reads in one function, with four conditions (R-14).

**(d) U5's review items.** OLD-SHAPE built with `CONCAT` to pass the stakeholder guard was not accepted ("hiding words from a check weakens it", 20:56 and 21:20): the loader states L13 in plain words, the shape is a relay and `rules.shacl` holds no old word. The adapter takes L13's words from SCAT's migration module. The slow cases and the 23-shape whole-corpus replay moved behind `BYOO_FULL`. The real-loader replay was narrowed to the 23 by U5 as temporary and restored to all 31 by U6b with no assertion weakened: the writer checked that `THE_23` and the `- differential.EIGHT` restriction are gone from `test_real_loader.py` (`grep -n "THE_23\|differential.EIGHT" tests/domain/test_real_loader.py` prints one line, a use in the fire-check of the eight at `:697`).

**(e) F1.** F1 and its reviewer found none of the 11 fits a DC-10 or DC-11 kind exactly; the ACE kept the declared exceptions as a standing mechanism and added no kind (01:39). No push-back from a reviewer to an author is recorded in `WP5e-decisions.md` beyond the review items of (d).

**(f) The rule from WP5c-U10, applied here.** "A failing check means fix the declaration or ask the ACE, never narrow the input or loosen the assertion" (`WP5c-decisions.md`, 00:50). In this package the CONCAT refusal (d) and the restored replay are the instances; the writer found no narrowed input or loosened assertion in WP5e's tests.

**(g) The ACE's rulings on this review, Mon 21 Dec 03:05** (`WP5e-decisions.md`, row "Mon 21 Dec 2026, 03:05", "WP5e-U8 review items (ACE)"): the F1 edit of `domain.py` is accepted (R-15 stays met with a note); the out-of-table edits of R-16 are accepted; stale 23/5/3 and the misdated row are corrected (the ACE on `dev`; the writer in `docs/domain-rules.md` line 105); "declared exceptions" is added to the glossary block. The writer's first commit (`8c579ec6`) is not rewritten; these changes are the second commit.

## Baseline note

`baselines/scat-tools.md` on `dev`: `Passed: 5749`, `Skipped: 26`, `Total: 5775`, `Environment-skips: 7`, `Failed: 0`. The collected count at this tree is 5775 (R-1). **No WP5e file changed a baseline:** the five merges' diff of `baselines` is empty (R-15's command), and no WP5e merge adds a file under `packages/scat-tools/src/scat_tools/` (`rules.shacl` is under `ontology/`, which the guard does not scan). The commits that raised the baseline are others' (the log of the file: WP5a-U2, WP5a-U3, WP5c-U4, WP5c-U10, WP5d-U7). This review edits no baseline file.

## Glossary

One block is appended to `glossary.yaml` (the header comment "WP5e: terms the domain side's rules, loaders and differential tests use"), which the scope's D-8 and default 10 call for: **plain shape, rule registry, written form, status reader, role voice, conformance adapter, differential test** (the seven that WP5b proposed and did not append: `WP5b-review.md`, "Glossary additions proposed") and **records loader, loader fact, relay** (WP5e's). "Declared rule form" is not added (the form is not built; default 10). **"Declared exceptions" is added in the second commit** at the ACE's ruling (`WP5e-decisions.md`, row "Mon 21 Dec 2026, 03:05", "WP5e-U8 review items (ACE)", item 4): one sentence, a constraint a pairing declares under one of three named kinds, with a reason, which check 2 accepts while every other check applies. The block is now 11 terms. The file parses as YAML (54 keys); the eleven terms are top-level keys, once each; `tests/records/test_glossary.py` 3 passed and `docs/contracts/check.py` rule R-11 ok.

## Definition of good enough

| Item | Verdict | Evidence |
|---|---|---|
| R-1, R-2, R-7 to R-9 and R-14 to R-18 met, each with its check run and the output kept | met: six met, four met with a note, none not met | R-1 closed by the final `--full` pasted at R-1 |
| All of the eight shapes proved equal (R-7, R-8) or listed; the TS-1 position stated with the real counts | met | 8 of 8 equal as sets and counts; 23, 4 and 4 (the scope's own "23, 5 and 3" is the superseded U2 split) |
| The loader-facts contract (L1 to L12; L13 added) is stated in `loader-facts.md` and tested against the stand-in and the adapter (R-9) | met | 111 passed |
| Every changed SCAT test listed; none expected | met | none changed |
| The ACE has recorded its own run of `scripts/check.sh --full` at the merge commit | closed by the PM's pasted run | the final `--full` on the `dev` tip `9508d764` is pasted at R-1; the ACE's acceptance row (`WP5e-decisions.md`, Mon 21 Dec 07:20) closes R-1 by it and records the ACE's own runs, which are `classify.py --check` and 244 tests with `BYOO_FULL=1`, not `check.sh --full` |

## What the writer could not verify

- The unit-level gate logs (not run by the writer; the PM's logs are outside the repository and carry no commit hash). CI on `dev`. The final `check.sh --full` is pasted at R-1 from the PM's run; the writer did not run it.
- The reviewers' own reports (not in the repository); what is cited is the decisions, the board and the PM's notes.
- That no other rule has a count difference on an input the corpus lacks (the scan covers the corpus only).
- Whether the PM's gate logs are of the merged trees.
- `check.sh --full`'s SCAT half at the current tree (5775 collected was verified; passed and skipped were not rerun).

## Final check

`./scripts/check.sh` (fast, `BYOO_FULL` unset) was run three times on this branch. The first ran on the tree before the glossary block and this file existed (R-1 above). The second, with both, **failed the `format` step on this file**: `ruff format --check .` formats the Python code block of the ATTR-LINK probe inside this Markdown (a blank line after the import, a wrapped call). The block was reformatted, `ruff format --check` on the file passed, and the third run is the one pasted here (Mon 21 Dec about 03:05; 1525 passed and 80 skipped in the root suite, the same counts as the first run, since this unit adds no test):

```
$ ./scripts/check.sh
==> tests
collected 1605 items
================= 1525 passed, 80 skipped in 225.59s (0:03:45) =================
==> lint
All checks passed!
==> format
308 files already formatted
==> lock
Resolved 76 packages in 5ms
==> attribution
==> contracts (docs/contracts/check.py)
ok   ... (13 lines, all ok; R-11 "proposed glossary additions; flagged section last" among them)
==> vocabulary (scripts/check_vocabulary.py)
vocabulary: no SCAT or ANT word in .../src/byoo (77 terms)
imports: none forbidden in .../src/byoo
check passed
real	3m51.121s
EXIT 0
```

**After the ACE's rulings (second commit; Mon 21 Dec about 03:25).** The glossary block gained "declared exceptions" and `docs/domain-rules.md` line 105 was corrected, so the check was run again on the tree of the second commit (the prose edits that follow in this section only describe it):

```
$ ./scripts/check.sh
================= 1525 passed, 80 skipped in 218.69s (0:03:38) =================
==> lint        All checks passed!
==> format      308 files already formatted
==> lock        Resolved 76 packages in 13ms
==> contracts   ... ok   R-11  proposed glossary additions; flagged section last   (13 lines, all ok)
==> vocabulary  vocabulary: no SCAT or ANT word in .../src/byoo (77 terms); imports: none forbidden; check passed
real	3m51.086s
EXIT 0
$ uv run --frozen docs/domain-rules.py                      rc 0  (counts block unchanged: 23 + 4 + 4 = 31)
$ uv run --frozen --all-packages python docs/rule-form/classify.py --check      rc 0
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/domain/test_domain_rules_docs.py
9 passed in 3.96s
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/records/test_glossary.py
3 passed in 0.01s
```

## Recommendation

The writer's reading: R-1, R-2, R-8, R-9, R-17 and R-18 are met with run evidence; **R-7, R-14, R-15 and R-16 are met with a note stated at each row**, **R-1 is met: its fast tier by the writer's run and its end-of-package `--full` by the PM's final run on the `dev` tip `9508d764`, pasted at R-1**, and none is not met. The ACE's calls this package leaves open: (1) SCAT-ATTR-LINK's count difference (accept as listed, or decide before any switch of SCAT's runtime); (2) the `src/byoo/assembly/domain.py` edit by F1 against R-15's last clause; (3) the stale records listed under "What was left"; (4) FM-SHAPE's declared `types` for the tidiness pass; (5) the two open questions of the declared exceptions. Acceptance is the ACE's act on its own independent verification, then the supervisor's by merging the milestone PR. This file does not accept the work.
