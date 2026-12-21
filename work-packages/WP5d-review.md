# WP5d: review package

| | |
|---|---|
| **Scope of work** | `work-packages/WP5d-scope-of-work.md` (R-1 to R-22; G1 to G8; D-1 to D-8; as amended at 17:59 and 18:06 for L3, a directory of one file per record) |
| **Scope approval** | Recorded in `work-packages/WP5d-decisions.md`: "Scope approval (ACE, under the mandate)", Sun 20 Dec 2026, 16:15. |
| **Work reviewed** | `dev` at `9508d764` (the merge of WP5d-U8; WP5c-F5, WP5c-U16 and WP5d-U10 are on it), against the pre-package commit `4a632f5b` (the scopes of WP5c, WP5d and WP5e approved, 16:15). The units of this package on `dev`: U0, U1, U2, U3, U4, U5, F1, F2, U6, U7, U10 and U8, and WP5c-F5, which WP5d's rulings asked for. This branch (`WP5d-U9`) differs from `dev` at `9508d764` by this file and the two paragraphs of `docs/records-store.md` that the ACE's rulings of Mon 21 Dec 03:51 and 04:08 concern ("Names of tellings", "Page-status conflicts"). Its history: the first commit `d79366e7`; the second (`446c146c`, the 03:51 rulings, after a merge of `dev` at `2eb8e9df`); the third (`5604c075`, the fresh review's items, after a merge of `dev` at `bfa889ae`); the fourth (this one, after the merge `6a24f26e` of `dev` at `9508d764`) fills the placeholders of U8, U10 and F5. |
| **Written by** | The technical writer of unit WP5d-U9. Every command below was run by the writer in the worktree `byoo-wt/WP5d-U9` on Mon 21 Dec 2026, from about 03:10 to 04:15 and, for the fourth commit, from about 06:50 to 07:40 New York (the machine clock), with `BYOO_FULL` unset except where a line says so. The machine was under load from other sessions (load average 7 to 17 in the first runs, 3 to 5 in the fourth commit's), so times are not those of a quiet machine. Dot-progress rows of pytest are omitted; everything else is as printed. Nothing was repaired while writing. The one tracked file that a command rewrote (`spikes/wp5d/results.md`, by R-1's command) was restored with `git checkout` afterwards. |
| **Not done by the writer** | `scripts/check.sh --full` (the PM's merge gate runs it, "run by the PM at merge", logs not in the repository; see R-19). The reviews of WP5d-U8, U10 and WP5c-F5 (the reviewers' reports are not in the repository). The ACE's independent verification, which comes after this file. |
| **Acceptance record** | Verbal, quoted verbatim with the time in `work-packages/WP5d-decisions.md`. This file does not accept the work. |
| **Placeholders for the PM** | None left. The one there was, marked `<!-- PM: paste final --full result -->` (at R-19), is filled by the PM's paste of the final `scripts/check.sh --full` on the `dev` tip `9508d764`. The placeholders of WP5d-U8, WP5d-U10 and WP5c-F5 were filled by the fourth commit. |
| **Count as of** | The tree of `dev` at `9508d764`: 32 rule ids in SCAT's registry (31, and `SCAT-RECORDS`); SCAT collects 5783 tests (`Total:` of the baseline file). |

## Summary

Of the 22 requirements: **19 met, 3 met with a note (R-1, R-13, R-18), 0 not met.** (First commit `d79366e7`: 15 met, 3 with a note, 4 pending. Second: 15, 2, 5. Fourth, on the merged tree: R-7, R-11 and R-15 were met; R-18 was met with a note; R-19 waited for the final `--full`: 18, 3, 1 pending. Now R-19 is met: the PM's final `--full` on the dev tip `9508d764` is pasted at R-19.)

- **Met with a note (3).** **R-1**: the prototype's command exits 0 and writes its results, but the file embeds the commit it was run on and is rewritten by the run, U1's claim that its asserts were written first cannot be shown, and its README's timings differ from the results (see the row). **R-13**: the export is deterministic with stable names; among identical tellings the note is not in the name's key, so a reorder swaps which note carries which name (pinned by a test). **The ACE accepted this** (`WP5d-decisions.md`, the row of Mon 21 Dec 03:51 ("WP5d-U8 and U9 review items (ACE)"), item (c)), and the behaviour is stated in `docs/records-store.md` (the paragraph "Names of tellings"). **R-18**: the blast radius held for the first eleven merges; the U8 merge edits files of WP5a, WP5c and WP5e's lists and shared files beyond the scope's tables. Most have an ACE row that names them (class `U`, the counts, the catalogue entry, the mapping row), and **six small edits are outside the tables** (one row of `research/fixes/review.md`, one docstring line of `pairing.py`, one line of `checks/run.py`, the line numbers it moved in two generated documents, a sentence and a path lookup of `docs/domain-rules.py`): three had partial authority and three no row of their own, and **all six are accepted by the ACE** (`WP5d-decisions.md`, Mon 21 Dec 07:42).
- **Closed by the final `--full` (1, was pending).** **R-19** (SCAT's behaviour preserved at every merge and at the end): the fast tier, the collected count against the baseline (5783 = `Total:`), the two raises of the baseline by the rule (U7 +1, U8 +8) and the repair of the history error are met by command; the **final `scripts/check.sh --full` on the dev tip `9508d764`**, run by the PM and pasted at R-19, shows rc 0, root tests 1963 passed, and SCAT 5757 passed, 26 skipped, total 5783 equal to the baseline.
- **Not met: none.** The three items that the first commit marked as not shown by a test are now: R-11's SCAT-side file `tests/scat_records/test_read_together.py` (written, 62 tests, five real vaults), two real git clones of a real vault with the built store (`tests/scat_records/test_two_clones_real_vault.py`, 5 tests) and a raw conflict-marker string offered as a status to the base (`tests/records/test_raw_marker_status.py`, 51 tests), all WP5d-U10's, merged at `b9570728`.

| Item | Verdict | One line |
|---|---|---|
| R-1 | **met with note** | `bash spikes/wp5d/run_all.sh` exit 0 (3:06 on the first run; the time varies with load), "asserts: all passed", 35 answers; the section on layouts is byte-identical to the committed file; the file is rewritten by the run (13 lines) |
| R-2 | met | `ts5_scoring.py --check` rc 0; `check_studies.py --require-joint` rc 0; the ACE's decision is in `WP5d-decisions.md` (17:55 rows) |
| R-3 | met | 31 passed (append-only, attribution) |
| R-4 | met | 28 passed (determinism, five processes with hash seeds, round trip) |
| R-5 | met | 5 passed; real git clones; and now `tests/scat_records/test_two_clones_real_vault.py`, 5 passed (real git merge of two clones of the 71-page vault; one fork per page reported and cleared) |
| R-6 | met | 9 passed |
| R-7 | met | base: 29 passed (`test_reconcile.py`); SCAT's check on the merged tree: `tests/scat_records` 204 passed; `scat check` on a hand-edited status prints one `SCAT-RECORDS` warning with two fixes; the raw-marker file 51 passed |
| R-8 | met | 22 passed, the 13, 36 and 210 page vaults |
| R-9 | met | 21 passed (`test_set_status.py`) and SCAT's own 50 passed unchanged (status, done, set-status check, MCP tools) |
| R-10 | met | 71 passed in four files; the ledger adapter passes WP5c's contract (37 passed, none skipped) |
| R-11 | met | base: 21 passed; SCAT-side `tests/scat_records/test_read_together.py` 62 passed, 12 per real vault on all five, (c)'s hash seeds on `examples` only; pending U10 in the earlier commits |
| R-12 | met | 8 passed (`test_location.py`) |
| R-13 | **met with note** | 12 passed; SCAT's export tests 34 passed unchanged; the note-not-in-key reorder swap, accepted by the ACE (03:51 (c)) and stated in `docs/records-store.md` |
| R-14 | met | 10 passed (blocked `sys.modules`; seeded word and import fail); `check_vocabulary.py` rc 0 |
| R-15 | met | `test_nothing_else.py` and `test_check_silent_without_store.py` 17 passed; SCAT's schema and golden tests 77 passed unchanged; the outcome of SCAT's pairing prints SCAT-RECORDS' own reason (WP5c-F5) |
| R-16 | met | 17 passed; SCAT's rename and merge tests 98 passed unchanged |
| R-17 | met | 79 passed (`test_command.py`); `python -m byoo.records --help` lists every subcommand and exit status |
| R-18 | **met with note** | twelve merges, 99 paths, 68 WP5d's own; the first eleven hold; U8's edits outside the tables are listed with their authority; six small ones, three with partial authority and three with none of their own, are accepted by the ACE (07:42) |
| R-19 | met | the final `--full` on the dev tip `9508d764` is pasted below (PM's run: rc 0, root 1963 passed, SCAT 5757/26/5783 = baseline); fast tier met on the tree (below); SCAT collects 5783 = `Total:`; the baseline raised by U7 (+1) and U8 (+8), each by the rule; the history error repaired by `e9ca019d` |
| R-20 | met | 651 passed, 1 skipped in the three paths; `check.sh` runs them; the skip is a `--full` test |
| R-21 | met | the five terms are keys of `glossary.yaml`; 17 passed (glossary, reference doc) |
| R-22 | met | what was left is listed below, each with its status as found |

| Goal | Verdict | Rests on |
|---|---|---|
| G1 the prototype first | met with note | R-1 (the note is the same) |
| G2 a recorded trade study | met | R-2 |
| G3 a records mechanism in the base | met | R-3, R-4, R-5, R-6, R-10, R-14, R-17 |
| G4 reconciliation | met | R-7 (the base's reconciliation and SCAT's one new check, both shown by test and by `scat check`) |
| G5 the engine reads X_P and X_D together | met | R-11 (on the five real vaults, by test) |
| G6 stable names for tellings | met with note | R-13 |
| G7 SCAT's users notice nothing beyond the records and one new check | met | R-8, R-9, R-12, R-15, R-16 and R-19 are met; R-18 is met with a note. The reservation of the earlier commits ("nothing else changes for SCAT's users" shown by the fast tier, SCAT's unchanged read tests and `test_nothing_else.py`, not by the whole SCAT suite) is closed by R-19's final `--full`, pasted below: SCAT's whole suite, 5757 passed and 26 skipped, equal to the baseline |
| G8 part (c) can consume the waivers | met | R-10 |

## Units, merges and the verdicts the record holds

Merge commits are those of `git log --merges --grep=WP5d` (output below). The repository records a unit's review verdict only in `board.md`, in the merge commit's message and in `WP5d-decisions.md`; the reviewers' own reports are not in the repository. The last column says what those records say and nothing more.

```
$ git log dev --merges --grep=WP5d --format='%h %ad %s' --date=iso
9508d764 2026-12-21 06:39:39 -0500 Merge WP5d-U8: SCAT's one new check SCAT-RECORDS (agreement between the pages and the record store); baseline 5757/26/5783
b9570728 2026-12-21 05:43:44 -0500 Merge WP5d-U10: R-11 on SCAT's real vaults, two real-vault clones adopting (fork reported, then cleared), a raw conflict-marker string as status
1a7032a4 2026-12-21 04:41:40 -0500 Merge dev into WP5d-U8
e0adb37c 2026-12-21 02:04:18 -0500 Merge WP5d-U7: SCAT's adoption of the records store (adapter, adoption, write path for status, rename and merge, conflict-marker finding)
89ec1df4 2026-12-21 01:18:23 -0500 Merge dev into WP5d-U7: baseline 5749/5775 with both dated sections
76c878f5 2026-12-21 00:24:51 -0500 Merge WP5d-U6: the records command (init, one append per kind, check, check --since), the empty-store marker, the reference checked against the registry
9484c0d6 2026-12-20 23:47:58 -0500 Merge branch 'dev' into WP5d-U6
13fbb352 2026-12-20 23:44:53 -0500 Merge WP5d-F2: status change checks from against the head(s) (from-not-head, from-missing); every append verifies the store; glossary store entry
076116fd 2026-12-20 22:04:51 -0500 Merge WP5d-F1: the store follows carries renamings; a carried-away name is refused (NOT_ADMISSIBLE)
591e7874 2026-12-20 21:29:46 -0500 Merge WP5d-U5: reconciliation, the port and the combined read; L3 trigger measured
9fac4da9 2026-12-20 20:07:43 -0500 Merge WP5d-U4: records core (L3 one file per record, W1, ledger order (at, id))
5d290aca 2026-12-20 18:25:28 -0500 WP5d-U3: trade study TS-5, layout, serialisation and command interface (ACE decided)
ec565078 2026-12-20 17:54:43 -0500 WP5d-U2: stable names for tellings and a deterministic export; ordinal tested
58acac51 2026-12-20 17:17:28 -0500 WP5d-U0: the five records terms in glossary.yaml
d08fe1f2 2026-12-20 17:13:55 -0500 WP5d-U1: end-to-end prototype of the record command and reconciliation (spike readout); reviewed PASS
dc0f21a2 2026-12-20 16:14:10 -0500 WP5d-scope: draft scope of work (awaiting ACE approval)
$ git log dev --merges -E --grep='WP5c-(F5|U16)' --format='%h %ad %s' --date=iso
c36b10b8 2026-12-21 05:39:41 -0500 Merge WP5c-U16: the two-status-type fixture and the tests that the guard on a status of another type refuses (CC-5, PC-19)
0fe5f361 2026-12-21 05:36:20 -0500 Merge WP5c-F5: each declared exception shows its own reason per rule in the assembly outcome; a rule of an exception kind with no reason of its own is refused (RR-41)
```

(`89ec1df4`, `9484c0d6` and `1a7032a4` are merges of `dev` into a unit branch, not units; `dc0f21a2` is the merge of the scope document. Twelve of the sixteen are units of this package; the two WP5c merges below them are units WP5d's rulings asked for (F5) and an unrelated test unit (U16).)

| Unit | Role (board) | Merge | What the record says |
|---|---|---|---|
| U0 | technical writer | `58acac51` (Sun 20 Dec 17:17) | board: "merged; five glossary terms". Gated by the ACE (`driver-log.md`, 16:54). No verdict word in the repository |
| U1 | prototype engineer | `d08fe1f2` (17:13) | merge message: "reviewed PASS". Board: "merged; end-to-end prototype, readout". Its review items are carried below |
| U2 | Python developer | `ec565078` (17:54) | board: "merged; deterministic export; ordinal tests added". No verdict word and no gate text in the repository |
| U3 | trade analyst | `5d290aca` (18:25) | board: "merged; TS-5 decided (L3, W1, I4)". The ACE decided at 17:55 and reviewed at 18:06 (`WP5d-decisions.md`) |
| U4 | Python developer | `9fac4da9` (20:07) | board: "two reviews, --full green". Decisions 18:19 (merge conditions) and 18:41 (ledger order is a function of content) |
| U5 | Python developer | `591e7874` (21:29) | board: "two reviews, --full green". Decisions 20:50 (narrow check accepted; remainders of U1's findings) |
| F1 | Python developer | `076116fd` (22:04) | board: "review PASS, --full green". Added after approval by the ACE (decisions 20:44, "Rename gap in the store") |
| F2 | Python developer | `13fbb352` (23:44) | board: "review PASS, --full green". Added at 22:15, 22:30 and 23:00 (decisions) |
| U6 | Python developer | `76c878f5` (Mon 21 Dec 00:24) | board: "fresh review plus two narrow checks PASS, --full green". Decisions 22:15 (review calls) |
| U7 | Python developer | `e0adb37c` (02:04) | board: "review PASS, --full green 5749/26/5775". Decisions 00:54 (author choices accepted) |
| U8 | Python developer | `9508d764` (Mon 21 Dec 06:39) | merge message: "SCAT's one new check SCAT-RECORDS ...; baseline 5757/26/5783". Decisions 02:16 (declared exception), 02:56 (the 32nd rule approved), 04:42 (mapping row) and 06:07 (baseline 5757/26/5783, "The gate's SCAT counts must equal these before merging"). The PM reported the gate script OK and the merged-tree `--full` as run at merge, logs not in the repository. The board's U8 row reads "active" on this tree. Its reviews' reports are not in the repository |
| U10 | test engineer (tests only) | `b9570728` (Mon 21 Dec 05:43) | board: "merged; R-11 on SCAT real vaults, two real-vault clones, a raw marker as status". Decisions 03:51 (b) and 04:08. Three files: `tests/scat_records/test_read_together.py` (62), `tests/scat_records/test_two_clones_real_vault.py` (5), `tests/records/test_raw_marker_status.py` (51); R-11, R-5 and R-7 cite them. The U10 reviewer's wording of the raw-marker paragraph is adopted in `docs/records-store.md` (the PM relayed it) |
| F5 (WP5c-F5) | Python developer | `0fe5f361` (Mon 21 Dec 05:36) | board: "merged; each declared exception shows its own reason per rule in the assembly outcome (RR-41 per rule)". Decisions 03:51 (a) (WP5d) and 04:06 (WP5c: the test fixture supplies the new required reason). Affects the SCAT-RECORDS declaration of R-7 and R-15 (the outcome print, R-15) |
| U9 | technical writer | this file: `d79366e7`, `446c146c`, `5604c075` and the fourth commit | the fresh review of `d79366e7` passed on numbers and statuses (as the PM relayed); this commit is not yet reviewed |

Units merged by WP5d on `dev`: U0, U1, U2, U3, U4, U5, F1, F2, U6, U7, U10, U8 (and WP5c-F5, asked for by the ACE's 03:51 row; WP5c-U16, merged at `c36b10b8`, is a WP5c test unit and not part of this package). F1 and F2 are not in the scope's unit table; each was added after approval by the ACE's order (decisions 20:44; 22:15 to 23:00); U10 was added by the 03:51 row. The `--full` gate results for U4 to U8, F1 and F2 are the PM's board lines or the PM's report; the logs are not in the repository (R-19).

## Requirements

### R-1: the prototype answers the open questions, end to end

```
$ time bash spikes/wp5d/run_all.sh
Using CPython 3.12.12
Creating virtual environment at: .venv
   Building scat-tools @ file:///Users/z/Documents/GitHub/byoo-wt/WP5d-U9/packages/scat-tools
   Building byoo @ file:///Users/z/Documents/GitHub/byoo-wt/WP5d-U9
      Built byoo @ file:///Users/z/Documents/GitHub/byoo-wt/WP5d-U9
(... the run prints the text it writes to results.md ...)
asserts: all passed
bash spikes/wp5d/run_all.sh  100.77s user 592.53s system 372% cpu 3:06.16 total
EXIT 0
```

`results.md` was rewritten (134 lines, 35 `ANSWER` lines, the last line `asserts: all passed`). The run changes 13 lines against the committed file, all of them by design: the header line (`at 2026-12-21 on commit 424a163c`, was `2026-12-20 on commit 770df442`), the time of `init` (1.5 s, was 4.4 s), one timestamp in Q2d, and the table of sizes and times in section 7. **Section 6, the eight layouts by three scenarios by ten trials, is byte-identical to the committed file**: the writer's `diff` of the two files shows no line of it. The writer restored the committed `results.md` with `git checkout` (`git status --short` is empty).

The questions R-1 names, each answered in `results.md` from the script's own output (the answers are quoted from the regenerated file):

| R-1 asks | `results.md` |
|---|---|
| how a subject's name joins to the export's page names | Q1a: "the store holds the page name (file stem, vault-local) ... 204 of 210 pages join; the rest are of types the export does not write as nodes: {'contributor': 6}" |
| what the actor and the time come from | Q2d: flag, else `BYOO_ACTOR`, else `git config user.name <user.email>`, else the OS user; the source is stored as `via` and is part of the id; time is the machine clock in UTC to the second, injectable |
| written before or after the page | Q4a: "AFTER the page (page first, then the record)", with the reason (a record-first failure leaves a false claim in an append-only store) |
| what a rename does to records | Q4d: one Rename record clears `orphan-record` and `unrecorded-status`; records of the old name resolve to the new, and are not rewritten |
| the record command, three kinds, on the 210-page vault | Q2a to Q2c: `git diff` on `*.md` empty after `init`; three stores, one per `scat.toml`; a status change, a sign-off with two participations and a waiver each rc 0 |
| the check on a clean state, a hand edit, a missing page, a fork | Q3a to Q3k: clean after adopt; a no-store vault silent; `unrecorded-status`, `orphan-record`, `fork` each named with fix options as data |
| two clones, different subjects and the same subject, for each layout | section 6: eight layouts, 10 trials per cell; `file-per-record`: 0 of 10 conflicts in all three scenarios, every record kept, the fork reported 10 of 10 in S2 |
| X_P and X_D read together | Q1c to Q1e: SPARQL over export plus store returns the 3 expected pages in both load orders; `read_status` answers with a marked fallback |

What the run does not measure is listed in `results.md` ("Not measured": page conflicts on the `status:` line, a real concurrent session, more than two clones, records on pages the export has no node for, Windows line endings and non-ASCII names, stores above 1000 records, a sorting merge driver).

**Notes (why this is not a plain "met").** (1) The claim in `spikes/wp5d/run.py` line 4 that "asserts were written before the demos" cannot be shown: `git log` of the file gives one commit (`c3d5391e`) that adds `proto.py` and `run.py` together. (2) The file embeds the commit it was run on and is rewritten by the run, so the committed text and a rerun never match exactly. (3) `spikes/wp5d/README.md` says loading 1000 records takes "0.11 to 0.35 s"; the committed `results.md` says 0.12 to 0.57 s (the per-file layouts), and the rerun 0.11 to 0.37 s (the reviewer's 0.11 to 0.40 s): the figure varies with load. These three were U1's minor review items (the PM's notes); none was changed (throwaway spike code, scope default). **Status: met with note.**

### R-2: choices that are hard to undo come from a recorded trade study

```
$ uv run --frozen python docs/trade-studies/ts5_scoring.py --check
ts5-records-store-layout-serialisation-and-command.md: tables equal the script output
rc 0 (11 s wall)
$ uv run --frozen python docs/trade-studies/check_studies.py --require-joint
ok   R-14 scripts import the standard library only
0 failure(s), 0 warning(s) in 4 study file(s)
rc 0 (18 s wall)
```

Note: `check_studies.py --require-joint` needs the reference checkouts, from `$BYOO_REFS` or a `byoo-refs` folder beside the repository (`docs/trade-studies/check_studies.py` lines 634 to 636: the repository's parent, then its grandparent); without them it exits 1 with 35 failures (the reviewer's run). It exits 0 here because `byoo-refs` sits beside `byoo-wt`'s parent.

The checker's lines for the new study are all `ok` (R-1 to R-9 and R-12 of `check_studies.py` over `ts5-records-store-layout-serialisation-and-command.md`; R-11 over `joint-consistency.md`, which has the TS-5 section the 17:55 row asked U3 to add). The ACE's decision is three rows of `WP5d-decisions.md`, Sun 20 Dec 17:55: **(a) L3, one file per record**; **(b) W1, rdflib's serializer as it is**, with typed `xsd:dateTime` instants in the `+00:00` form (this departs from the study's lead, W3, and the row says why); **(c) I4, a Python API with `python -m byoo.records` as a thin command**. The losing options and their triggers are in the study and in the index line of `docs/trade-studies/README.md` (losing: L1, L2, L4, L5, L6; W2, W3, W4; I1, I2, I3; each with its trigger). The study's own header still reads `Decision: pending`, in the sense of the checker (a study records none); the README line says so. The 18:06 row rescaled the L3 trigger to "over 1 s at ten times the largest real vault's record count"; U5 measured it (below, "Sizes and performance"). **Status: met.**

### R-3: records are append-only and attributed

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/records/test_append_only.py tests/records/test_attribution.py
31 passed in 1.59s
```

`test_append_only.py` has the property test (`test_earlier_records_are_a_subset_of_later_records_and_unchanged`, twelve seeded random runs), `test_the_public_interface_has_no_edit_or_remove`, `test_a_seeded_removal_in_a_scratch_copy_fails_the_since_check` and `test_a_changed_record_fails_the_since_check_and_verify`. `test_attribution.py` has the refusal when a required actor has no source (`test_an_append_with_no_resolvable_actor_is_refused_when_required`), the per-kind requirement and the injectable clock. **Status: met.**

### R-4: the store is deterministic

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/records/test_determinism.py tests/records/test_roundtrip.py
28 passed in 2.16s
```

`test_five_processes_with_different_hash_seeds_and_input_orders_give_one_byte_sequence` (five fresh processes), `test_no_blank_node_is_written`, `test_loading_a_store_and_writing_it_again_gives_the_same_bytes`, `test_one_record_appended_in_two_stores_is_one_id_and_one_byte_sequence` and `test_the_same_content_at_two_instants_is_two_records`. `test_roundtrip.py` is the byte-identical write, read and re-write test that the ACE's W1 decision made the trigger for W3. **Status: met.**

### R-5: two clones appending merge without manual editing

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/records/test_two_clones.py tests/scat_records/test_two_clones.py
5 passed in 1.85s
```

`tests/records/test_two_clones.py` builds real git clones (it skips with the reason "git is not installed" where git is missing): different records merge with no conflict and both are held; a byte-identical record in both is one record; a second merge is a no-op; the same subject from the same status in both is a fork until a change follows both heads. L3 needs no repository setting: the grep for `gitattributes` over `src/byoo/records`, the SCAT adapter and `docs/records-store.md` is empty. `tests/scat_records/test_two_clones.py` copies files (no git) for two clones that adopt one vault: a fork per page, cleared by one status change per page.

**The writer's scratch run on a copy of a real vault** (run at the first commit, before the test below existed; the script is pasted in the appendix, "A. Two clones of a real vault"): the `required` sub-vault of node-pages (71 pages, 67 baseline records), two git clones, each sets two stub pages to `draft` through `set_status` (one page each, and one page both), commit, merge with plain `git merge`:

```
$ uv run --frozen --all-packages python twoclone.py        (from the repository root; the script is the appendix's)
origin: pages 71 records 67 stub pages 4
alice appended 2 records, bob 2
alice merged bob's (git exit 0): records 71 | origin plus 4 appended: 71
findings: [('fork', 'mail-relay')] | subjects: 3 stub pages touched: field-notes-template renewal-cost-visibility mail-relay
bob merged alice's: records 71 | store files equal: True
a second merge: no change, records 71
appended StatusChange ac58df1d52bcbbc75d73ee1289286e2e by alice via flag at 2026-12-21T08:39:52+00:00
the status change that follows both heads: exit 0 | findings after: ()
```

Every record of both clones is held (71 = 67 + 4), no merge conflict (the page edit of `mail-relay` is identical in both clones, so the pages merge too), the two clones end with the same files, a second merge changes nothing, and the one fork (the page both clones changed) is reported and cleared by the status change that follows both heads. The prototype's section 6 (R-1) shows the same on the candidate layout `file-per-record`.

**Now a test in the repository** (WP5d-U10, merged at `b9570728`): `tests/scat_records/test_two_clones_real_vault.py` does the same with the built store on the 71-page `required` vault, with real `git clone` and `git merge` and the clones adopting at different times as different actors:

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/scat_records/test_two_clones_real_vault.py
5 passed in 21.75s
rc 0 (22 s wall)
```

Its five tests: the merge gives one fork per page above the initial status (the count is derived from the vault), and one status change per page whose `from` names a head's `to` clears every fork (`reconcile` is clean), every record of both clones is kept and the pages are untouched; the merge the other way round holds the same records and the same forks; a status change whose `from` is no head's `to` is refused and the fork stays; a change that clears one fork leaves the others and the pages as they were; a fork cleared by a change to another status reads as that status. This backs the claim "two clones, a real vault, a merge, the fork reported and cleared" by a test (the scratch run above is the earlier evidence). **Status: met.**

### R-6: the kinds are as the table says

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/records/test_kinds.py
9 passed in 0.35s
```

`test_each_broken_record_is_refused_with_found_where_required` (one broken record per refusal), `test_a_valid_record_of_each_kind_appends_and_round_trips`, `test_a_one_element_list_stays_a_list`, `test_author_and_reviewer_in_either_order_are_different_records`. **Status: met.**

### R-7: reconciliation

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/records/test_reconcile.py
29 passed in 0.44s
```

The base side: a hand edit of `status` is found (`test_a_hand_edit_of_a_page_status_is_found`) and not reported after the command (`test_the_same_edit_followed_by_the_record_is_not_reported`); a page with no record and not at the initial status is found (a); a record whose page is gone is found (b); a fork is found naming both heads even if the page agrees with one (c) and is cleared by a change that follows both; a vault with no store reports nothing and says nothing; a page at its head's `to` is not reported. Reconciliation runs with `scat_tools` and `byoo.domain` blocked. The decisions also have the SCAT adapter name a page with git conflict markers (`conflict-markers`, U7; see R-12 and "What was left").

SCAT's check, the one new rule `SCAT-RECORDS` (`checks/records.py`, with its section in `rules.ini`), is on `dev` since the merge of WP5d-U8 (`9508d764`); `scat_tools.records.reconcile` is the adapter's call (U7) that it runs. Run by the writer on the merged tree:

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/scat_records
204 passed, 3 warnings in 183.20s (0:03:03)
rc 0 (183 s wall)
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/scat_records/test_check_findings.py tests/scat_records/test_check_silent_without_store.py tests/scat_records/test_nothing_else.py
46 passed, 3 warnings in 178.59s (0:02:58)
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/records/test_raw_marker_status.py
51 passed in 0.21s
```

(`tests/scat_records` as a whole is 204 passed; the 46 are U8's three files: 29 in `test_check_findings.py`, 6 in `test_check_silent_without_store.py` and 11 in `test_nothing_else.py`; the 51 are U10's.) What `test_check_findings.py` pins, finding by finding: a hand edit of `status` is an `unrecorded-status` naming the page, at the page scope for that page only, with the edit offered as data and the store's command as text, cleared by either fix; a page above the initial status with no record is named with the initial status; a page file renamed by hand is an `orphan-record` and an `unrecorded-status`, cleared by a Renaming or by restoring the page; two heads are a `fork` naming the page even when the page agrees, cleared by one status change after the heads; conflict markers are named beside the parser error; an altered record is a `store-error` finding and the check still runs; a clean adopted vault has no finding at any scope; each vault of node-pages is judged by its own store; each finding is given once; the vault path with a space or a quote is one word of the printed command.

**`scat check` on a vault with a hand-edited status**, run by the writer on a scratch copy of the 13-page `examples` vault (`hand_edit.sh`, in the scratch folder; the vault is adopted with `python -m scat_tools.records init`, the stage set to `code` because `scat check` refuses a project with no recorded stage, then the `status` of `funders-meeting` changed by hand from `draft` to `done`):

```
$ /private/tmp/claude-501/s/028331487638/scratchpad/u9/hand_edit.sh
Moved from unknown to code (L1, coder decides), set by tester.
--- before adoption: scat check, rule SCAT-RECORDS lines:
0
--- adopt:
initialised the store at /private/tmp/claude-501/s/028331487638/scratchpad/u9/hv/.byoo/records: 12 baseline status change(s) recorded, 0 page(s) already had a record
--- after adoption, no edit: SCAT-RECORDS lines:
0
--- hand edit: funders-meeting.md: status draft -> done
--- scat check after the hand edit:
error [SCAT-FIELD] narrative/funders-meeting.md field `description`: missing on a page with status: done
  Fix (the coder chooses one):
    1. add the line `description: "<one sentence you write>"` (author)
    2. run `scat set-status funders-meeting draft` (REPL: `scat_tools.set_status("funders-meeting", "draft")`) if the page is not finished
warning [SCAT-RECORDS] narrative/funders-meeting.md:3 field `status`: unrecorded-status: page status done, which matches no record; required: the `to` of the head status change, draft, or a status change to done
  Fix (the coder chooses one):
    1. record the status the page holds: run `python -m scat_tools.records status-change --vault '/private/tmp/claude-501/s/028331487638/scratchpad/u9/hv' --subject 'funders-meeting' --from 'draft' --to 'done'` (the actor is the one the command finds)
    2. or put the page back to the recorded status: replace the line `status: done` with `status: draft`
1 error, 1 warning
--- the base's check (python -m scat_tools.records check):
unrecorded-status: funders-meeting: found: page status done, which matches no record; where: page funders-meeting, field `status`; required: the `to` of the head status change, draft, or a status change to done
  fix: record-status funders-meeting (to done)
  fix: restore-page-status funders-meeting (to draft)
rc 0 (2 s wall)
```

The check is silent before and after adoption (0 lines of `SCAT-RECORDS`), and after the hand edit it prints one warning under the rule id `SCAT-RECORDS`, naming the page, the line, what was found and what is required, with two fix options (a command of the store as text, and the page edit); the base's own `check` (the last block) names the same finding with its two fixes as data. The error `SCAT-FIELD` printed beside it is a different rule: a page at `done` must have a `description`, which this page lacks. `scat check` exited 1 with that error present; with a `description` line added to the scratch page (a second run by the writer) it printed `0 errors, 1 warning` and exited 0, the warning alone. SCAT-RECORDS is a warning by design (its tier is pinned by `test_the_rule_is_declared_a_warning_with_no_status_behaviour`).

The base side (the first block of this row) is the base's reconciliation on a synthetic vault; the raw conflict-marker string offered as a status is pinned by U10's file (R-7's reconciliation as the doc states it: as a page's `status`, one `unrecorded-status` finding that is not named as a conflict and a `None` that is not judged; as a record's `to` or `from`, refused wherever the pairing declares a status set). The reason SCAT-RECORDS declares to assembly is shown under R-15.

**Status: met.**

### R-8: adoption leaves pages alone

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/scat_records/test_adoption.py
22 passed in 8.50s
```

Parametrized over the three sample vaults (`examples`, 13 pages; `koi`, 36; `node-pages`, 210): one baseline per page not at the initial status (`test_each_page_not_at_the_initial_status_gets_one_baseline_record`), actor and time given, `test_adoption_rewrites_no_page` and `test_adoption_changes_no_byte_outside_the_store` (a `git diff` over a copy under git, via `tests/scat_records/adoptkit.py`), a second run adds nothing, the vault check and the reconciliation are clean afterwards, and `init` makes the store (directory and marker) even where no page needs a baseline. The scratch measurement under "Sizes and performance" adopts the 210 pages: 64, 67 and 67 baselines. A page with a status outside the set is listed as skipped and stays a finding (`test_a_page_with_a_status_outside_the_set_is_listed_and_still_flagged`). **Status: met.**

### R-9: the status write path

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/scat_records/test_set_status.py
21 passed in 1.19s
$ (cd packages/scat-tools && uv run --frozen --package scat-tools pytest -q -p no:cacheprovider -rs tests/ops/test_ops_status.py tests/ops/test_ops_done.py tests/ops/test_wp8_u1_set_status_check.py tests/mcp_server/test_mcp_tools.py)
50 passed, 84 warnings in 18.40s
$ (cd packages/scat-tools && uv run --frozen --package scat-tools pytest -q -p no:cacheprovider -rs tests/test_machine_schema.py tests/test_wp42_golden.py tests/test_u8_schema_data.py)
77 passed in 30.52s
```

(The 84 warnings are the MCP client's `DeprecationWarning` about `streamable_http_client`, as in SCAT's own baseline.) `test_set_status.py`: one record with `from`, `to`, actor and time; the next change follows the head and names its `from`; `test_the_result_is_the_one_a_vault_with_no_store_gives` (six cases: the result document is the one without a store); a refused change appends nothing (unknown status, missing page, done refusal, no-status page); `test_a_failed_page_write_appends_nothing`; `test_a_failed_append_is_reported_and_the_reconciliation_flags_the_page`; `test_the_fix_command_of_a_refused_append_makes_the_vault_clean`; `test_a_vault_with_no_store_is_untouched`. The SCAT tests the requirement names pass unchanged (none of these test files is edited by any WP5d merge: the list under R-18 names the SCAT test files that U8 edited, and these are not among them). **Status: met.**

### R-10: waivers and sign-offs for part (c)

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/records/test_waivers.py tests/records/test_signoffs.py tests/records/test_reference_doc.py tests/records/test_ledger_contract.py
71 passed in 0.49s
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/records/test_ledger_contract.py
37 passed in 0.39s
```

No `SKIPPED` line: `test_ledger_contract.py` imports WP5c's `tests/tiers/ledger_contract.py` (on `dev` since WP5c-U1) and runs it against `RecordLedger` in `src/byoo/records/ledger.py`; the adapter imports nothing from `byoo.tiers` (`grep -n "byoo.tiers" src/byoo/records/*.py` finds only the docstring that says so); the test imports `Waiver` and `WaiverLedger` from `byoo.tiers`. `test_waivers.py`: a waiver by a named person with constraint, subject, justification and expiry; those that apply at a time; an expired one marked expired and not dropped; an empty justification refused; a hook that refuses stops the append and is not interpreted; a hook that admits sees the record and the store; hooks run in order; a test pairing's waiver of a made-up constraint. `test_signoffs.py`: a sign-off opens with no participant; several participations read back each with a role; swapped roles read back different. `test_reference_doc.py` checks `docs/records-store.md` against the kind registry (a kind added to the registry fails until the doc names it). The scope's last clause, "No refusal or filter semantics of PC-28 or PC-29 is in `src/byoo/records/`": the hook is the only seam (`hooks.py`); the writer read no refusal rule of a tier there. **Status: met.**

### R-11: the engine reads X_P and X_D together

The scope's check names two files; both are on `dev` now (the second came with WP5d-U10, merged at `b9570728`). Run by the writer on the merged tree:

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/records/test_read_together.py tests/records/test_port.py
21 passed in 0.83s
rc 0 (1 s wall)
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/scat_records/test_read_together.py
62 passed in 6.83s
rc 0 (8 s wall)
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/scat_records/test_two_clones_real_vault.py
5 passed in 21.75s
rc 0 (22 s wall)
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/records/test_raw_marker_status.py
51 passed in 0.21s
rc 0 (0 s wall)
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/scat_records/test_read_together.py tests/scat_records/test_two_clones_real_vault.py tests/records/test_raw_marker_status.py
118 passed in 20.50s
rc 0 (21 s wall)
```

(the last command runs U10's three files together: 62 + 5 + 51 = 118.)

**U10's three files, and what each pins** (counts by `--collect-only`; the last three lines are files of WP5d-U8, used under R-7 and R-15):

```
$ for f in <the six files>; do echo "$f: $(uv run --frozen --all-packages pytest --collect-only -q -p no:cacheprovider $f | tail -1)"; done
tests/records/test_raw_marker_status.py: 51 tests collected in 0.02s
tests/scat_records/test_read_together.py: 62 tests collected in 0.03s
tests/scat_records/test_two_clones_real_vault.py: 5 tests collected in 0.02s
tests/scat_records/test_nothing_else.py: 11 tests collected in 0.01s
tests/scat_records/test_check_silent_without_store.py: 6 tests collected in 0.01s
tests/scat_records/test_check_findings.py: 29 tests collected in 0.03s
```

| File | Tests | What it pins |
|---|---|---|
| `tests/scat_records/test_read_together.py` | 62 | R-11 on SCAT's real sample vaults: 12 tests for each of the five vaults (`examples` 13 pages, `koi` 36, and the three sub-vaults of node-pages, 68, 71 and 71), plus two that run on one vault: the hash-seed test and the examples-only page with no status change. Each vault is copied to a scratch folder and adopted with an injected actor and clock; no sample is written |
| `tests/scat_records/test_two_clones_real_vault.py` | 5 | two real `git clone`s of the 71-page `required` vault adopt at different times as different actors and `git merge`: one fork per page above the initial status, cleared by one status change per page whose `from` names a head's `to`, every record of both clones kept, the pages untouched, the merge the other way round the same, a `from` that is no head's `to` refused and the fork stays, a change that clears one fork leaves the others |
| `tests/records/test_raw_marker_status.py` | 51 | a raw conflict-marker string as a status: see R-7 and `docs/records-store.md`, "Page-status conflicts" |

**R-11 (a), (b), (c) on each of the five real vaults** (the ids of `test_read_together.py` are `examples`, `koi` and `node-pages:disallowed`, `:optional`, `:required`; each ran 12 times):

```
$ uv run --frozen --all-packages pytest --collect-only -q -p no:cacheprovider tests/scat_records/test_read_together.py | grep -o "\[.*\]" | sort | uniq -c
  12 [examples:.]
  12 [koi:.]
  12 [node-pages:disallowed]
  12 [node-pages:optional]
  12 [node-pages:required]
```

(a) through the status port: `test_read_status_of_each_page_is_the_head_to_and_the_initial_pages_are_marked_fallbacks`, `test_a_name_that_is_no_page_reads_as_the_declared_fallback_marked_and_none_without_one`, `test_an_ordinary_second_status_change_is_read_as_its_to_not_the_from_and_not_a_fallback`, the three `test_through_the_state_port_...`, and the fork: `test_a_fork_is_not_answered_silently_read_status_raises_the_forks_finding` (and, through the port, `test_through_the_state_port_a_fork_raises_the_finding_and_is_not_answered`): each page of each vault reads as its head's `to`; a page at the initial status with no record reads as the declared fallback, marked; a fork raises the finding with both heads and is not answered silently, and does not change the answers of the other pages. (b) as one graph: `test_pages_at_a_status_that_have_a_waiver_are_exactly_the_pages_waived_at_that_status` and `test_a_page_waived_twice_is_one_answer_and_a_waiver_of_another_page_does_not_leak`, with the expected set computed from the pages (`read_vault`), not from the join, plus `test_every_record_of_a_page_joins_to_that_pages_node` and `test_a_contributor_page_is_in_no_status_answer_and_is_listed_unjoined`. (c) `test_the_answers_do_not_depend_on_what_is_loaded_first_or_the_order_of_the_records` (export first, store first, the records shuffled and in pieces) on every vault, and `test_the_answers_are_the_same_under_different_hash_seeds` (one process per `PYTHONHASHSEED` 0, 1 and 2, **on the `examples` vault only**; the writer notes that the larger vaults rely on the in-process order tests).

**How this came about, stated plainly.** In the first commit of this file R-11 was "met with note", and the accurate reading was that it was **not met in the repository, shown by an uncommitted probe**: the scope's SCAT-side file did not exist, and the writer's scratch script on the real node-pages vault (appendix B) was not a test. The ACE ruled (03:51 (b)) that WP5d-U10 write the test, and the row was "pending U10" until it merged. It is now shown by tests in the repository on all five real vaults; the writer's probe and its output (below) remain in the appendix as the earlier evidence only:

```
$ uv run --frozen --all-packages python r11_probe.py        (from the repository root; the script is the appendix's B; run at the first commit)
disallowed pages 68 | waiver at done: True | at draft: True | load order independent: True | unjoined: 0
optional pages 71 | waiver at done: True | at draft: True | load order independent: True | unjoined: 3
required pages 71 | waiver at done: True | at draft: True | load order independent: True | unjoined: 3
pages 210 | read_status equals the page's status: 210 | marked fallback: 12
```

**Status: met.** (a) to (c) hold on the five real vaults by test, and the base's own tests on a synthetic vault are the first block. The note on the hash-seed test (one vault) is stated above.

### R-12: the layout is the one the study chose, and the vault reader ignores it

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/scat_records/test_location.py
8 passed in 3.54s
```

`test_read_vault_gives_the_same_vault_with_and_without_the_store` (three sample vaults), `test_each_sub_vault_of_node_pages_gets_a_store_of_its_own`, `test_every_record_file_is_turtle_that_rdflib_parses_and_a_person_can_read` (three sample vaults) and `test_the_store_lives_inside_the_vault_and_nowhere_else`. The store is `<vault>/.byoo/records/`, one `.ttl` file per record and the marker `.byoo-store`. **Status: met.**

### R-13: the structure export is deterministic, with stable names for tellings

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/test_export_deterministic.py
12 passed in 4.19s
$ (cd packages/scat-tools && uv run --frozen --package scat-tools pytest -q -p no:cacheprovider -rs tests/test_rdf_export.py tests/test_statements.py tests/test_scope.py)
34 passed in 5.47s
```

`test__export__is_one_byte_sequence_across_hash_seeds_and_read_orders`, `test__export__writes_no_blank_node`, `test__export__names_every_telling_by_content`, `test__export__telling_names_survive_a_line_inserted_and_a_telling_added`, `test__export__is_the_old_graph_with_blank_nodes_named` (isomorphism after the new names are turned back to blank nodes), and the ordinal tests of U2's second commit. Only `rdf.py` was edited (`export.py` was not; R-18).

**Note.** `test__export__reordering_the_two_statements_keeps_the_names_and_swaps_the_notes` pins that the note is not in the name's key: among identical tellings the name follows the order, not the note, so a reorder swaps which note carries which name, and neither renames nor adds a telling. R-13 says a name is "a function of its own content (narrative, the edge's ends and type, and the ordinal among identical tellings)", and the note is not in that list, so the behaviour matches the wording; the U2 reviewer asked for the wording to be decided (the PM's notes). **The ACE accepted it** (`WP5d-decisions.md`, the row (Mon 21 Dec 03:51, "WP5d-U8 and U9 review items (ACE)"), item (c): "identical tellings reordered swap which note carries which name; pinned by a test, stated in the docs"). The behaviour is stated in `docs/records-store.md`, in a paragraph "Names of tellings" added in this branch's second commit (the ACE authorised that one paragraph); the tests that check the reference doc and the export were run after the edit:

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/records/test_reference_doc.py tests/records/test_glossary.py tests/test_export_deterministic.py
29 passed in 5.97s
```

**Status: met with note** (the note is the accepted behaviour).

### R-14: the base holds no vocabulary and no policy, and is independent of both pairings

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/records/test_independence.py tests/records/test_second_pairing.py
10 passed in 1.82s
$ uv run --frozen python scripts/check_vocabulary.py
vocabulary: no SCAT or ANT word in /Users/z/Documents/GitHub/byoo-wt/WP5d-U9/src/byoo (77 terms)
imports: none forbidden in /Users/z/Documents/GitHub/byoo-wt/WP5d-U9/src/byoo
rc 0 (1 s wall)
```

`test_records_and_the_command_import_and_run_with_the_pairing_and_the_domain_half_blocked` (the module imports and runs with `scat_tools` and `byoo.domain` blocked in `sys.modules`), `test_the_source_imports_nothing_of_a_pairing_or_the_domain_half`, `test_a_seeded_pairing_status_word_in_a_scratch_copy_fails` and `test_a_seeded_import_of_the_pairing_fails_the_import_rule` (the seeded defects fail the checks). `test_second_pairing.py`: another pairing's status set governs and optional attribution lets the actor be absent; a subject with no declared status set takes any status; the pairing adds a kind and the store holds it. `test_reconcile.py::test_reconciliation_runs_with_the_pairing_and_the_domain_half_blocked` does the same for the reconciliation. **Status: met.**

### R-15: the one new check, and nothing else, is new to SCAT's users

The scope's checks, run on the merged tree (dev `9508d764`): `tests/scat_records/test_nothing_else.py` and `test_check_silent_without_store.py`, and SCAT's three schema and golden files, which U8 does not edit (they are not in the merge's file list under R-18):

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/scat_records/test_nothing_else.py tests/scat_records/test_check_silent_without_store.py
17 passed, 3 warnings in 140.22s (0:02:20)
rc 0 (141 s wall)
$ (cd packages/scat-tools && uv run --frozen --package scat-tools pytest -q -p no:cacheprovider -rs tests/test_machine_schema.py tests/test_wp42_golden.py tests/test_u8_schema_data.py)
77 passed in 30.87s
```

What the two root test files pin (11 and 6 tests): `test_nothing_else.py` runs every read `scat` has (the three scopes of `check`, `status`, `edge_table`, `layered`, `fingerprint`, `trace`, `evidence`, `review`, `attribution`, the list of SCAT's own golden test) on a copy of each of the five sample vaults with a store and on another without one: the documents are the same, as printed and as JSON; the only difference between the folders is the store; and where a hand edit leaves a page and the store disagreeing, the only difference in `check` is the findings of `SCAT-RECORDS`. `test_check_silent_without_store.py`: for a vault with no store the output of `check` is, byte for byte, what it is with the rule not registered, for the five sample vaults (13, 36 and the three sub-vaults of node-pages, 210 pages), at the vault scope, every page and every neighbourhood, and the check creates nothing. The earlier merged tests that show the same for the operations (`tests/scat_records/test_set_status.py::test_the_result_is_the_one_a_vault_with_no_store_gives`, `::test_a_vault_with_no_store_is_untouched`, `test_location.py::test_read_vault_gives_the_same_vault_with_and_without_the_store`, `test_entry.py::test_check_on_a_vault_with_no_store_says_so_and_creates_nothing`) are in R-8, R-9 and R-12.

**The new check "listed with its tier, its sense and its status behaviour (none)".** `rules.ini` gives it `tier = warning`, `sense = soft` and no status behaviour; `tests/scat_records/test_check_findings.py::test_the_rule_is_declared_a_warning_with_no_status_behaviour` pins that it is a fixed warning and not in the graded set (`coupling.LADDERED`); the seeded cases `RECORDS-a-status-edited-by-hand@draft` (five cases) run at `draft` only, since the rule does not follow status. `scat check` on a vault with a store and a hand-edited status shows it (the writer's run on a scratch copy of the 13-page `examples` vault, adopted, one page's `status` changed by hand; the same commands are the first block of R-7); the pairing's declaration shows it with its own reason (next block).

**The reason it declares (WP5c-F5, merged `0fe5f361`).** F5 carries each declaration's own reason into `Outcome.exceptions` and prints it against the rule, and a rule of an exception kind with no reason of its own is refused. The assembly outcome of SCAT's pairing, printed by the writer's script (`outcome.py`, three lines of Python: `check(scat_tools.pairing.PAIRING)` and the lines of `str(outcome)` that begin "exception recorded" or name `SCAT-RECORDS`):

```
$ uv run --frozen --all-packages python /private/tmp/claude-501/s/028331487638/scratchpad/u9/probe/outcome.py
accepted: True
exception recorded: written-form (the rule checks how a record is written, not what it means; it moves with the written form that storage chooses (domain contract, open point 1)); used by SCAT-FM-PARSE, SCAT-FM-SHAPE, SCAT-TABLE-HEADER, SCAT-TABLE-ROW, SCAT-STATEMENT
exception recorded: configuration (the rule is about the vault's configuration file or the state of a folder on disk, not about a record); used by SCAT-MODE-CONFIG, SCAT-CAP-CONFIG, SCAT-OLD-SHAPE
exception recorded: exception (no kind of DC-10 or DC-11 states the rule; the note of the rule gives the reason); used by SCAT-BROADER, SCAT-CAP, SCAT-NARRATIVE-PARTS, SCAT-RECORDS
  SCAT-RECORDS: no kind states agreement between the pages and the record store (a page's status against the records of its name, records of a page that is gone, a fork in a page's history); it judges the same at every status and fires only in a vault that holds a store
rc 0 (0 s wall)
```

SCAT-RECORDS is the fourth rule of the kind `exception`; the line printed under the kind is the rule's own reason, the `note` of its `rules.ini` section ("no kind states agreement between the pages and the record store ..."), and not the kind's text. `tests/assembly/test_exception_reasons.py::test_every_exception_rule_of_scat_shows_the_reason_of_its_rules_ini_note` pins it for every exception rule of the registry, whatever their number; its run is the block below.

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/assembly/test_exception_reasons.py
26 passed in 0.25s
rc 0 (1 s wall)
```

**What the writer did not do.** The reviewer's differential of 3056 invocations of SCAT's reads on this rule's branch at `104c31a6` is the reviewer's (the PM's note), not repeated; `test_nothing_else.py` is the repository's form of the same question, on the five sample vaults.

**Status: met.**

### R-16: renames and merges follow

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/scat_records/test_rename_merge.py
17 passed in 1.64s
$ (cd packages/scat-tools && uv run --frozen --package scat-tools pytest -q -p no:cacheprovider -rs tests/ops/test_ops_rename.py tests/ops/test_ops_merge.py)
98 passed in 27.17s
```

After `rename` a Renaming that `carries` the history is appended, the earlier record of the old name resolves to the new, `reconcile` is clean and the status of the page is read from the history (`RecordStatusReader(store).read_status(NEW) == "done"`); after `merge` a Renaming that `retires` the folded name is appended and the surviving page's status is read from its own history. The base side is `tests/records/test_store_renames.py` and the reconcile tests (F1: a name a `carries` renaming left takes no further status change; it is refused with a typed reason). Without a store the operations are unchanged (SCAT's own tests pass unchanged). **Status: met.**

### R-17: the command

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/records/test_command.py
79 passed in 1.77s
$ uv run --frozen --all-packages python -m byoo.records --help
usage: python -m byoo.records [-h]
                              {init,check,status-change,sign-off,participation,waiver,renaming}
                              ...

Append process records to a vault's store and check the store.
(... the positional list and the exit statuses 0 to 6, printed by the command; `test_the_usage_text_lists_every_exit_status` pins it)
```

The usage names `init`, `check` and one subcommand per kind (`test_the_usage_text_names_init_check_and_every_kind_of_the_registry`); the exit codes are pinned (`test_the_exit_codes_are_pinned`: 0 ok; 1 a finding or a record removed or changed since; 2 usage; 3 a typed refusal, nothing written; 4 a store error; 5 `check` with no store; 6 `check --since` with no usable earlier copy); the actor sources are tested in order (`test_the_actor_sources_are_named_in_the_order_the_doc_and_the_command_use`); a command and `append_kind` write the same bytes. There is no `scat records` command (decision I4), and `tests/scat_records/test_entry.py::test_there_is_no_scat_records_command` pins it. The pairing's wrapper is `python -m scat_tools.records`. The ACE accepted the exit codes 0 to 4, the kebab-case flags, the `--since` behaviour and the no-store line with exit 5 at 22:15 (decisions). **Status: met.**

### R-18: the blast radius holds

The union of `git diff --name-only <first parent> <merge>` over the twelve WP5d merges on `dev` (the ten of the first commit, WP5d-U10 `b9570728` and WP5d-U8 `9508d764`) is **99 distinct paths**. Read against the scope's tables, 68 are WP5d's own paths (`src/byoo/records/**`, `tests/records/**`, `spikes/wp5d/**`, the TS-5 files, `docs/records-store.md`, `rdf.py`, `records.py`, `tests/scat_records/**`, `tests/test_export_deterministic.py`); the other 31 are listed here, followed by the loops over the paths of the other packages (run by the writer on dev `9508d764` as merged into this branch):

```
$ for m in <the twelve merges>; do git diff --name-only $m^1 $m; done | sort -u | wc -l
      99
$ ... | sort -u | grep -v -E <WP5d own paths>
baselines/scat-tools.md
docs/coupling-build.md
docs/domain-rules.md
docs/domain-rules.py
docs/records-measurements.md
docs/rule-form/bridge-mapping.md
docs/trade-studies/README.md
docs/trade-studies/joint-consistency.md
glossary.yaml
packages/scat-tools/contracts/rule-catalogue.md
packages/scat-tools/research/fixes/review.md
packages/scat-tools/src/scat_tools/checks/records.py
packages/scat-tools/src/scat_tools/checks/rules.ini
packages/scat-tools/src/scat_tools/checks/run.py
packages/scat-tools/src/scat_tools/ops/merge.py
packages/scat-tools/src/scat_tools/ops/rename.py
packages/scat-tools/src/scat_tools/ops/status.py
packages/scat-tools/src/scat_tools/pairing.py
packages/scat-tools/tests/checks/test_coverage.py
packages/scat-tools/tests/checks/test_records_rule.py
packages/scat-tools/tests/checks/test_scopes.py
packages/scat-tools/tests/independent/test_seeded_defects.py
packages/scat-tools/tests/machine/test_closing_guards.py
packages/scat-tools/tests/machine/test_harness_coverage.py
packages/scat-tools/tests/scripts/test_rules_without_tests.py
pyproject.toml
src/byoo/__init__.py
tests/assembly/test_bridge_mapping.py
tests/assembly/test_scat_pairing.py
tests/domain/test_registry.py
uv.lock
$ the loops over the paths WP5a, WP5c and WP5e own, for the eleven merges before U8:
(no output for the eleven)
$ the same over the U8 merge 9508d764:
docs/rule-form/bridge-mapping.md
packages/scat-tools/src/scat_tools/checks/records.py
packages/scat-tools/src/scat_tools/checks/rules.ini
packages/scat-tools/src/scat_tools/checks/run.py
packages/scat-tools/tests/checks/test_coverage.py
packages/scat-tools/tests/checks/test_records_rule.py
packages/scat-tools/tests/checks/test_scopes.py
packages/scat-tools/tests/independent/test_seeded_defects.py
packages/scat-tools/tests/machine/test_closing_guards.py
packages/scat-tools/tests/machine/test_harness_coverage.py
packages/scat-tools/tests/scripts/test_rules_without_tests.py
tests/assembly/test_bridge_mapping.py
tests/assembly/test_scat_pairing.py
tests/domain/test_registry.py
$ U8 files outside the paths above: docs/coupling-build.md docs/domain-rules.* baselines packages/scat-tools/{contracts,research,src/scat_tools/pairing.py}:
baselines/scat-tools.md
docs/coupling-build.md
docs/domain-rules.md
docs/domain-rules.py
docs/records-store.md
packages/scat-tools/contracts/rule-catalogue.md
packages/scat-tools/research/fixes/review.md
packages/scat-tools/src/scat_tools/pairing.py
rc 0 (1 s wall)
```

The paths in this block and the ones below are as the commands printed them. Two were renamed in the M2 tidiness pass (T-2): `docs/rule-form/bridge-mapping.md` to `docs/rule-form/declared-exceptions-mapping.md`, and `tests/assembly/test_bridge_mapping.py` to `tests/assembly/test_declared_exceptions_mapping.py`.

The first eleven merges (the ten of the first commit and U10) edit no path of WP5a, WP5c or WP5e's lists, no `scripts/**`, no `src/byoo/{process,domain,coupling,assembly,tiers}/**`, no SCAT test and no `checks/**`. **The U8 merge does edit such paths**: `checks/records.py` (its new file), `checks/rules.ini` and `checks/run.py`, seven SCAT test files (one new), three root tests (`tests/assembly/test_bridge_mapping.py`, `tests/assembly/test_scat_pairing.py`, `tests/domain/test_registry.py`) and `docs/rule-form/bridge-mapping.md`; and, outside the loop's paths, `docs/coupling-build.md`, `docs/domain-rules.*`, `pairing.py`, `contracts/rule-catalogue.md` and `research/fixes/review.md`. The scope's R-18 first clause ("no file of WP5a, WP5c, WP5e or WP5a-U6's lists is edited") is therefore **not true of U8 as written**; the second table below gives each such edit its authority; the six that had none of their own are accepted by the ACE (Mon 21 Dec 07:42).

**The U8 merge, as the merge commit has it** (`git diff --stat` and the count-line hunks of the existing tests):

```
$ git diff --stat=160 9508d764^1 9508d764
 baselines/scat-tools.md                                       |  25 +++++-
 docs/coupling-build.md                                        |   8 +-
 docs/domain-rules.md                                          |  27 +++---
 docs/domain-rules.py                                          |  15 +++-
 docs/records-store.md                                         |  18 +++-
 docs/rule-form/bridge-mapping.md                              |   1 +
 packages/scat-tools/contracts/rule-catalogue.md               |  17 ++++
 packages/scat-tools/research/fixes/review.md                  |   1 +
 packages/scat-tools/src/scat_tools/checks/records.py          | 247 +++++++++++++++++++++++++++++++++++++++++++++++++++++++
 packages/scat-tools/src/scat_tools/checks/rules.ini           |   8 ++
 packages/scat-tools/src/scat_tools/checks/run.py              |   1 +
 packages/scat-tools/src/scat_tools/pairing.py                 |   2 +-
 packages/scat-tools/tests/checks/test_coverage.py             |   2 +-
 packages/scat-tools/tests/checks/test_records_rule.py         |  24 ++++++
 packages/scat-tools/tests/checks/test_scopes.py               |   2 +-
 packages/scat-tools/tests/independent/test_seeded_defects.py  |  27 ++++++
 packages/scat-tools/tests/machine/test_closing_guards.py      |   2 +-
 packages/scat-tools/tests/machine/test_harness_coverage.py    |   4 +-
 packages/scat-tools/tests/scripts/test_rules_without_tests.py |   2 +-
 tests/assembly/test_bridge_mapping.py                         |   5 +-
 tests/assembly/test_scat_pairing.py                           |   4 +-
 tests/domain/test_registry.py                                 |  11 ++-
 tests/scat_records/test_check_findings.py                     | 405 ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
 tests/scat_records/test_check_silent_without_store.py         |  64 +++++++++++++++
 tests/scat_records/test_nothing_else.py                       | 128 +++++++++++++++++++++++++++++
 25 files changed, 1011 insertions(+), 39 deletions(-)

$ git diff -U0 9508d764^1 9508d764 -- <the existing SCAT and root tests, count lines only>
+++ b/packages/scat-tools/tests/checks/test_coverage.py
-    assert len(ids) == len(set(ids)) == 31
+    assert len(ids) == len(set(ids)) == 32
+++ b/packages/scat-tools/tests/checks/test_scopes.py
-    assert len(stated) == 31
+    assert len(stated) == 32
+++ b/packages/scat-tools/tests/machine/test_closing_guards.py
-    assert len(kinds) == 31
+    assert len(kinds) == 32
+++ b/packages/scat-tools/tests/machine/test_harness_coverage.py
-    assert len(rows) == 31
+    assert len(rows) == 32
-    assert len(kinds) == 31
+    assert len(kinds) == 32
+++ b/packages/scat-tools/tests/scripts/test_rules_without_tests.py
-    assert len(script.catalogue_ids()) == 31
+    assert len(script.catalogue_ids()) == 32
+++ b/tests/assembly/test_scat_pairing.py
-    assert len(in_file) == 31 and in_bundle == in_file
+    assert len(in_file) == 32 and in_bundle == in_file
-    """Each of the 31 reaches check 2: unrepaired (its kind or family unknown) it is refused, naming it."""
+    """Each of the 32 reaches check 2: unrepaired (its kind or family unknown) it is refused, naming it."""
+++ b/tests/domain/test_registry.py
-"""WP5b R-4, R-5, R-6: SCAT's 31 rules are declared as data and the severity table is derived from them.
+"""WP5b R-4, R-5, R-6: SCAT's 32 rules (31, and SCAT-RECORDS of WP5d) are declared as data; the severity table
+is derived from them.
-# recorded here. "by status" is the marker `BY_STATUS`.
+# recorded here. "by status" is the marker `BY_STATUS`. The last entry, SCAT-RECORDS, is the one rule added since
+# (WP5d, OD2): the 32nd id, a warning.
+    "SCAT-RECORDS": "warning",
-def test_the_present_table_is_31_rules():
-    assert len(PRESENT_SEVERITY) == 31
+def test_the_present_table_is_32_rules():
+    assert len(PRESENT_SEVERITY) == 32
```

**Shared files, each hunk (the scope's table):**

| Shared file | Edited by | The hunk | Region held? |
|---|---|---|---|
| `packages/scat-tools/src/scat_tools/ops/status.py` | U7 | in `set_status` only, after the page write: a local import and `if lost := records.status_changed(vault.root, page, status): done = replace(done, refused=(lost,))` (6 lines added, none changed) | yes; the refusals, the guard and the line editor are untouched |
| `ops/rename.py` | U7 | after the pages are written: a local import, `lost = None if plan else records.renamed(vault.root, pa.name, c)`, and `refused=(lost,) if lost else ()` in the result (6 lines and one keyword) | yes; the `refused=` keyword is the reporting of a failed append (R-9), not a change to WP5a's refusal logic |
| `ops/merge.py` | U7 | the same, with `records.merged(vault.root, pa.name, pb.name)` | yes, as for `rename.py` |
| `checks/rules.ini` | U8 | one new section, `[SCAT-RECORDS]`: `kind = exception`, `tier = warning`, `sense = soft`, `types` (six), `fields = status` and the `note` (the rule's own reason), 8 lines added, none changed | yes (one new section) |
| `checks/problem.py` | not edited | the table names it for the wiring; the wiring is one line in `checks/run.py` (`records,` among the modules whose import registers the rules) | the file is untouched; the line in `run.py` is in the second table |
| `tests/domain/test_registry.py` | U8 | `31` to `32` at two assertions, the `SCAT-RECORDS` entry (`"warning"`) of the severity table, the test renamed `test_the_present_table_is_32_rules` and its docstring | yes (the count and the id list) |
| `docs/domain-rules.py`, `docs/domain-rules.md` | U8 | counts 31 to 32, the new class `U` and its line in the counts block, one table row for `SCAT-RECORDS`, the `U` rule of the script, the TS-1 sentence, and the line numbers of three rows and one total that name `checks/run.py` | the counts and the row yes; the rest is in the second table |
| `baselines/scat-tools.md` | U7 (+1), U8 (+8) | U7: `Passed:` 5748 to 5749, `Total:` 5774 to 5775 and one dated section naming `records.py`; **also one hunk in another unit's section, authored in the conflict resolution of the merge `89ec1df4`** (U7-side parent has no such section, its `dev` parent reads "5747 to 5748", the result reads "5748 to 5749"), shown by `e0adb37c`'s net diff. U8: 5749 to 5757 and 5775 to 5783, a dated section that names the eight, and the repair of that hunk (`e9ca019d`: WP5c-U10's section "5747 to 5748" again) | the rule's hunks yes; the U7 hunk in U10's section was outside the region and is repaired (Baseline section) |
| `glossary.yaml` | U0 (the block of five terms, appended), F2 (the `store` entry) | U0: 5 keys appended, no line changed; F2: one line of the `store` entry changed (a directory of per-record files plus a marker, not one file) | U0 yes; F2 is the entry the 22:15 row put in F2's zone |
| `src/byoo/__init__.py` | U4 | `from byoo import process, records` and `"records"` in `__all__` | yes (the export line of `byoo.records`) |
| `docs/trade-studies/README.md` | U3 | one index line (the TS-5 line) | yes |
| `packages/scat-tools/src/scat_tools/rdf.py` | U2 | the telling names (32 lines changed); `export.py` was not edited | yes |

**Every edit outside the scope's tables, with its authority** (the rows of `WP5d-decisions.md` are cited by time, the scope's lines by number; "partial authority" is stated in the row; the six edits that had no row of their own when made are accepted by the ACE's row of Mon 21 Dec 07:42):

| Path | Edited by | What | Authority |
|---|---|---|---|
| `pyproject.toml` (one dependency line) and `uv.lock` (5 lines) | U4 | `rdflib>=7.6,<8` declared as a direct dependency (the lock still resolves rdflib 7.6.0) | the scope's table says "none expected"; `WP5d-decisions.md`, Sun 20 Dec 18:19, "WP5d-U4 calls (ACE)", item (1): "pyproject change authorised for U4 only" |
| `docs/trade-studies/joint-consistency.md` | U3 | a section "TS-5 against the joint reading", one list item and one source line | `WP5d-decisions.md`, Sun 20 Dec 17:55, "TS-5 side findings": `check_studies.py --require-joint` fails without it, "U3 adds a TS-5 section there" |
| `glossary.yaml`, the `store` entry | F2 | one line | `WP5d-decisions.md`, Sun 20 Dec 22:15, "WP5d-U6 review calls", item (4): "F2's zone includes the glossary's `store` entry" |
| `docs/records-measurements.md` (new, 45 lines) | U5 | the load times and the record count of the sample vaults, the L3 trigger | the 18:06 row says "U5 measures the count on SCAT's sample vaults and states the figure" and the 20:44 row records the figure; neither names a file. **Accepted by the ACE** (`WP5d-decisions.md`, the row (Mon 21 Dec 03:51, "WP5d-U8 and U9 review items (ACE)"), item (d): "`docs/records-measurements.md` accepted") |
| `baselines/scat-tools.md`, the section "WP5c-U10: +1 guard case" | U7 (conflict resolution of `89ec1df4`) | the numbers of another unit's dated section changed | none when it was made; **a history error by the ACE's ruling** (03:51, item (d)), **repaired on `dev` by `e9ca019d`** (Baseline section) |
| `packages/scat-tools/contracts/rule-catalogue.md` | U8 | the catalogue entry of `SCAT-RECORDS` (three table rows and one section, 17 lines) | 02:56: "SCAT-RECORDS is added to `contracts/rule-catalogue.md`" |
| `packages/scat-tools/tests/checks/test_coverage.py`, `test_scopes.py`, `tests/machine/test_closing_guards.py`, `test_harness_coverage.py`, `tests/scripts/test_rules_without_tests.py` (SCAT's own tests) | U8 | **count lines and a docstring only**: `31` to `32` (one line each in four files, three lines in `test_harness_coverage.py`, which also names the new id in a comment and the docstring); the hunks are pasted above | 02:56: "SCAT's existing tests change only where they pin the rule count or id list (31 to 32), and the review shows that diff". The last three are the six failures of the first `--full` (board: "six SCAT tests fixed after the first --full"; the baseline note names the files) |
| `packages/scat-tools/tests/independent/test_seeded_defects.py` | U8 | one added seed, `RECORDS-a-status-edited-by-hand` (27 lines), five cases | the catalogue test `test_every_rule_of_the_catalogue_has_a_seed_that_expects_it` requires it; the ACE's baseline row (06:07) names the five cases |
| `tests/assembly/test_scat_pairing.py` (WP5c-U10's) | U8 | two count lines (`31` to `32`, the docstring of the second) | 02:56, the same sentence |
| `tests/assembly/test_bridge_mapping.py` (WP5c-U10's; now `test_declared_exceptions_mapping.py`) | U8 | the one changed line of the expected set (`ALL_BRIDGED | LATER["exception"]`), plus the added constant `LATER` and its comment; the 11 of WP5c-U10 stay pinned at 11 | 04:42 ("the expected set grows by that rule (`LATER`, one changed line)") |
| `docs/rule-form/bridge-mapping.md` (WP5e's; now `declared-exceptions-mapping.md`) | U8 | one row, `SCAT-RECORDS`: does not map; class `U`; the exception is kept | 04:42 |
| `docs/domain-rules.py`, `docs/domain-rules.md` | U8 | beyond the counts and the row: the class `U` (a rule not tried as a shape, route `function`), its check in the script, and the root-test path lookup (`REPO / r["test"]` when the test path begins with `tests/`) | **class `U`, route `function`: 02:56** ("a new class `U` ... route `function`; WP5e's 23/4/4 stands for the 31 rules it judged"). The TS-1 sentence ("each of the 31 rules ported ... SCAT-RECORDS ... is not tried"): **partial authority, not clear-cut**: the scope's table (`WP5d-scope-of-work.md`, line 70) allows `docs/domain-rules.py` and `.md` "the rule count and id list only", and the OD2 row (`WP5d-decisions.md`, Sun 20 Dec 16:15, "OD1 to OD3") says "WP5d edits the rule count and ids in `docs/domain-rules.*`"; the sentence restates the count. The root-test path lookup: no row of its own (02:56 covers class `U` and route `function`, not the lookup). **Both accepted by the ACE**, `WP5d-decisions.md`, Mon 21 Dec 07:42, "WP5d-U9 R-18 out-of-table edits (ACE)", items (5) and (6) |
| `packages/scat-tools/research/fixes/review.md` | U8 | one added row, `SCAT-RECORDS` (the data of the review of the fixes) | no row of its own when it was made; `tests/machine/test_review_table.py` requires a row for every rule id of the catalogue (it passed on the merged tree: 22 passed with its neighbours, below). **Accepted by the ACE**, `WP5d-decisions.md`, Mon 21 Dec 07:42, "WP5d-U9 R-18 out-of-table edits (ACE)", item (1) ("data for the new rule, accepted earlier"; the writer found the earlier ruling nowhere in the repository, and cites this row) |
| `packages/scat-tools/src/scat_tools/pairing.py` (WP5c-U10's) | U8 | one docstring line, "All 31 rules of `rules.ini` are declared" to 32 | no row of its own (02:56 speaks of tests). **Accepted by the ACE**, `WP5d-decisions.md`, Mon 21 Dec 07:42, "WP5d-U9 R-18 out-of-table edits (ACE)", item (2) |
| `packages/scat-tools/src/scat_tools/checks/run.py` (named by WP5c's scope) | U8 | one line, `records,` among the modules imported to register the rules | **partial authority**: the scope authorises "wiring" for the new check (`WP5d-scope-of-work.md`, line 69, "one entry and wiring in `problem.py`", and line 157, U8's row, "its wiring in `checks/problem.py`"), but both name `problem.py`; `problem.py` is untouched and the wiring lives in `run.py`, where the registration is. **Accepted by the ACE**, `WP5d-decisions.md`, Mon 21 Dec 07:42, "WP5d-U9 R-18 out-of-table edits (ACE)", item (3) |
| `docs/coupling-build.md` (WP5c's), and the same rows of `docs/domain-rules.md` | U8 | the line numbers of `run.py` in rows SR-51 to SR-53 and O-28 and the domain-file totals: each moved by one because of the added import line | follows from the `run.py` line, same partial authority. **Accepted by the ACE**, `WP5d-decisions.md`, Mon 21 Dec 07:42, "WP5d-U9 R-18 out-of-table edits (ACE)", item (4) |

`_quote` (the shell-quoting of the vault path in a command the check prints) is a private function of the new file `checks/records.py`, in the scope's own table (the new check); it is not an edit outside a table. It is tested by `tests/scat_records/test_check_findings.py::test_a_vault_path_with_a_space_and_a_quote_is_one_word_of_the_command` and `::test_the_store_error_fix_names_the_directory_and_quotes_it`. `docs/records-store.md` was created by U4 (the scope's unit table gives it to U6) and holds the paragraph on the check that U8 added; it is in WP5d's own table, so these are not out-of-table edits. The writer's own edits on this branch are this file and the two paragraphs of `docs/records-store.md` ("Names of tellings", ruled on by the ACE at 03:51 (c); "Page-status conflicts", the ACE's 04:08 row).

**The tests that pin the counts and rows, run on the merged tree** (SCAT's own tests are run from `packages/scat-tools`; `tests/checks` is run whole because `test__every_rule_has_a_seeded_test` counts the seeded tests of its own session; the first, narrowed run of it failed for that reason alone, process note (k)):

```
$ cd packages/scat-tools && uv run --frozen --package scat-tools pytest -q -p no:cacheprovider -rs tests/checks tests/test_stakeholder_guard.py tests/docs/test_residue_patterns.py
SKIPPED [13] tests/test_stakeholder_guard.py:88: names the old shape on purpose
1220 passed, 13 skipped in 6.63s
rc 0 (8 s wall)
$ cd packages/scat-tools && uv run --frozen --package scat-tools pytest -q -p no:cacheprovider -rs tests/machine/test_review_table.py tests/machine/test_closing_guards.py tests/machine/test_harness_coverage.py tests/scripts/test_rules_without_tests.py
SKIPPED [1] tests/machine/test_harness_coverage.py:51: only part of the check suite is collected in this session (no tests from tests/checks/test_attribution_rules.py, tests/checks/test_broader_rule.py, tests/checks/test_coverage.py, tests/checks/test_done_check.py, tests/checks/test_end_rules.py, tests/checks/test_field_rules.py, tests/checks/test_frontmatter_rules.py, tests/checks/test_link_rules.py, tests/checks/test_linkpage_rule.py, tests/checks/test_mode_config.py, tests/checks/test_noedges_rule.py, tests/checks/test_old_shape.py, tests/checks/test_records_rule.py, tests/checks/test_scopes.py, tests/checks/test_statement_rule.py, tests/checks/test_table_rules.py, tests/checks/test_uncoded_rule.py); run `pytest tests` to cover every rule
22 passed, 1 skipped in 0.79s
rc 0 (2 s wall)
$ cd packages/scat-tools && uv run --frozen --package scat-tools pytest -q -p no:cacheprovider -rs tests/independent -k RECORDS
5 passed, 1405 deselected in 1.31s
rc 0 (2 s wall)
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/domain/test_registry.py tests/assembly/test_scat_pairing.py tests/assembly/test_bridge_mapping.py tests/domain/test_domain_rules_docs.py tests/coupling/test_coupling_build_docs.py
127 passed in 32.58s
rc 0 (33 s wall)
```

The 127 are `tests/domain/test_registry.py`, `tests/assembly/test_scat_pairing.py`, `tests/assembly/test_bridge_mapping.py` (now `test_declared_exceptions_mapping.py`), `tests/domain/test_domain_rules_docs.py` and `tests/coupling/test_coupling_build_docs.py` (the last two run the scripts that check `docs/domain-rules.md` and `docs/coupling-build.md` against the code, each shown to fail on a seeded mismatch). The one skip of the second run is "only part of the check suite is collected in this session", an artefact of the narrowed selection, not a baseline skip.

**The reading.** The radius holds for the first eleven merges except the edits in the first rows of the second table (each with an authority, and the history error repaired). For U8 it holds with the edits above, and all but six of them have a row of the ACE that names them. The six small edits, each with the authority it had, and the ACE's acceptance of all six (`WP5d-decisions.md`, Mon 21 Dec 07:42, "WP5d-U9 R-18 out-of-table edits (ACE)", items (1) to (6)):

| # | Edit | Authority when made |
|---|---|---|
| (1) | one row of `research/fixes/review.md` | no row of its own (`test_review_table.py` requires it) |
| (2) | one docstring line of `pairing.py` | no row of its own |
| (3) | one line of `checks/run.py` | **partial**: the scope authorises "wiring" for the new check (lines 69 and 157) but names `problem.py`; the wiring lives in `run.py` |
| (4) | the line numbers of `run.py` in `docs/coupling-build.md` and `docs/domain-rules.md` | follows from (3), same partial authority |
| (5) | the TS-1 sentence of `docs/domain-rules.py` | **partial, not clear-cut**: scope line 70 and the OD2 row (16:15) authorise "the rule count and id list" in `docs/domain-rules.*`; the sentence restates the count |
| (6) | the root-test path lookup of `docs/domain-rules.py` | no row of its own (02:56 covers class `U` and route `function`, not the lookup) |

All six are small and follow from the one new rule; none changes a behaviour of SCAT. Nothing remains open under R-18 for the ACE.

**Status: met with note** (the note: six small edits outside the tables, three with partial authority and three with none of their own, all six accepted by the ACE at Mon 21 Dec 07:42).

### R-19: SCAT's behaviour is preserved at every unit's merge and at the end

**The fast tier on this tree** (`scripts/check.sh`, `BYOO_FULL` unset): see "Final check" at the end (the run is made with this file in place).

**SCAT's collected count equals the baseline's `Total:`** (run on dev `9508d764`, merged into this branch):

```
$ cd packages/scat-tools && uv run --frozen --package scat-tools pytest --collect-only -q -p no:cacheprovider
5783 tests collected in 2.87s
rc 0 (4 s wall)
$ head -5 baselines/scat-tools.md
Passed: 5757
Skipped: 26
Total: 5783
Environment-skips: 7
Failed: 0
```

5783 equals `Total:`; `Passed:` plus `Skipped:` is 5783 as well (5757 + 26). The writer did not run SCAT's whole suite (that is `scripts/check.sh --full`). The SCAT tests the writer ran on this tree all passed: 50 (R-9), 34 (R-13), 77 (R-9, R-15), 98 (R-16), 1220 in `tests/checks` with the two scans, and the 666 of the two scans alone:

```
$ cd packages/scat-tools && uv run --frozen --package scat-tools pytest -q -p no:cacheprovider -rs tests/test_stakeholder_guard.py tests/docs/test_residue_patterns.py
SKIPPED [13] tests/test_stakeholder_guard.py:88: names the old shape on purpose
666 passed, 13 skipped in 1.33s
rc 0 (2 s wall)
$ cd packages/scat-tools && uv run --frozen --package scat-tools pytest --collect-only -q -p no:cacheprovider tests/test_stakeholder_guard.py | grep 'records.py\|test_records_rule'
tests/test_stakeholder_guard.py::test_the_old_word_does_not_name_the_s_layer[src/scat_tools/checks/records.py]
tests/test_stakeholder_guard.py::test_the_old_word_does_not_name_the_s_layer[src/scat_tools/records.py]
tests/test_stakeholder_guard.py::test_the_old_word_does_not_name_the_s_layer[tests/checks/test_records_rule.py]
rc 0 (0 s wall)
```

The scan passed 664 on the first runs (`424a163c`) and passes 666 here: the two guard cases added by U8 (`checks/records.py` and the new test file) are among the three lines above; the third, `src/scat_tools/records.py`, is U7's. The 13 skips are the baseline's own, "names the old shape on purpose". These are the two SCAT scans the PM's notes name as exposed by a new file under `scat_tools/` (`test_stakeholder_guard.py`, `test_residue_patterns.py`); both pass with the new files on this tree.

**Which WP5d units raised the baseline.** **Two**, each by the rule of `WP5a-decisions.md` (14:12): **U7** (`records.py`, +1 guard case; `Passed:` 5748 to 5749 and `Total:` 5774 to 5775) and **U8** (**+8**, `Passed:` 5749 to 5757 and `Total:` 5775 to 5783, `Skipped:` 26 unchanged; the eight are named by id in the dated section and under "Baseline": the seeded test, two guard cases and the five cases of the added seed). U8's raise goes beyond the guard cases of its new source file (+1) because the new rule requires a seeded test and a seed, the guard also runs over test files, and the ACE approved 5757/26/5783 on 06:07 from a per-file collect-only diff (8 added, 0 removed); the earlier note of the section, "+2" (5751/5777), is corrected in it. No other merged unit adds a file under `packages/scat-tools/src/scat_tools/` (U2 edits `rdf.py` and adds none). U10 adds tests under the root `tests/` only (`tests/records/`, `tests/scat_records/`), which SCAT's collected count (taken from `packages/scat-tools`) does not include.

**Changed SCAT tests, with their reasons (mission R-4).** None before U8. U8 changed seven existing tests and added one: `packages/scat-tools/tests/checks/test_coverage.py`, `test_scopes.py`, `tests/machine/test_closing_guards.py`, `test_harness_coverage.py`, `tests/scripts/test_rules_without_tests.py` (each pins the number of rules in the catalogue, 31 to 32, one line each, three lines in `test_harness_coverage.py`) and `tests/independent/test_seeded_defects.py` (a seed added, because the catalogue test requires every rule to have one); the existing root tests `tests/assembly/test_scat_pairing.py` and `tests/domain/test_registry.py` change the same count, `tests/assembly/test_bridge_mapping.py` one line (04:42). No test was removed or turned into a skip (the baseline's note: 8 added, 0 removed by a per-file diff of node ids). The hunks are pasted under R-18.

**The history repair.** WP5c-U10's section of the baseline file reads "5747 to 5748" again since `e9ca019d`, and `git log -p` shows it (Baseline section above and below).

**`--full` by merge commit, as the repository records it** (the gate logs themselves are not in the repository; the PM ran each at merge):

| Merge | What the board records |
|---|---|
| `58acac51` U0, `d08fe1f2` U1, `ec565078` U2, `5d290aca` U3 | no gate text (U0, U1 and U2 are "merged"; U1's merge message says "reviewed PASS"). U2 is the SCAT-touching one of these (`rdf.py`) and the board has no `--full` line for it |
| `9fac4da9` U4 | "two reviews, --full green" |
| `591e7874` U5 | "two reviews, --full green" |
| `076116fd` F1 | "review PASS, --full green" |
| `13fbb352` F2 | "review PASS, --full green" |
| `76c878f5` U6 | "fresh review plus two narrow checks PASS, --full green" |
| `e0adb37c` U7 | "review PASS, --full green 5749/26/5775" |
| `b9570728` U10 | board: "merged" (tests only; no SCAT file); no gate text |
| `9508d764` U8 | as the PM reported it to the writer: the gate script OK, and the merged-tree `--full` **run by the PM at merge, logs not in the repository**; the merge message: "baseline 5757/26/5783"; the ACE's row of 06:07: "The gate's SCAT counts must equal these before merging". The board's U8 row still reads "active" |
| `0fe5f361` WP5c-F5, `c36b10b8` WP5c-U16 | board: "merged"; no gate text |

**Not run by the writer.** `scripts/check.sh --full`: the merged-tree results are the PM's ("run by the PM at merge", logs not in the repository), so "skips stay exact" (26 on macOS) is not shown by the writer's commands for the whole suite (the final run on the dev tip, pasted next, shows 26 skipped); what is shown by the writer is that the baseline file's `Skipped:` stayed 26 across U8's raise and that SCAT collects 5783.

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

The PM's gate script (`pm4-gate-ok.sh`, outside the repository) printed `OK: rc=0 and SCAT 5757 passed/26 skipped/5783 total equals the baseline` on this log against `baselines/scat-tools.md` of the same tree. This block is what R-19, G7 and the definition-of-good-enough table now rest on for the end-of-package `--full`: the PM filled the placeholder with it; the writer did not run it. It is the ACE's acceptance (`WP5d-decisions.md`, Mon 21 Dec 07:53) that closes R-19 by it.

**Status: met.** The final `--full` on the dev tip `9508d764` is pasted above (rc 0; root 1963 passed; SCAT 5757 passed, 26 skipped, total 5783 equal to the baseline). The rest of the row is met by command: the fast tier (Final check), the collected count against the baseline (5783 = `Total:`), the raises of the baseline by the rule (U7 +1, U8 +8, each named), the changed tests listed with their reason, and the repair of the history error.

### R-20: the package's own checks run from the one command

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/records tests/scat_records tests/test_export_deterministic.py
SKIPPED [1] tests/records/test_load_measurement.py:93: over ~20 s on a busy machine: run with scripts/check.sh --full (sets BYOO_FULL=1)
651 passed, 1 skipped, 3 warnings in 207.34s (0:03:27)
$ grep -n "testpaths" pyproject.toml
27:testpaths = ["tests"]
$ for m in <the twelve merges>; do git diff --name-only $m^1 $m -- scripts; done        (the loop under R-18, `scripts` among its paths; the U10 and U8 merges checked by the writer separately)
(no output)
```

(The first run of this row, on `424a163c`, passed 487 and skipped 1; the count is 651 on the merged tree because of the tests WP5d-U8 and U10 added under `tests/scat_records` and `tests/records`.) `scripts/check.sh` runs `uv run --frozen --all-packages pytest` over `tests`, so the three paths run with the rest; `check.sh` was not edited by any WP5d merge (the loop under R-18, which now also covers the U8 and U10 merges: see there). The one skip is the measurement of 5000 records, which skips unless `BYOO_FULL=1`; the writer ran that file on its own with `BYOO_FULL=1` (under "Sizes and performance"; this is not `check.sh --full`). Tests that need git skip with the stated reason where git is missing (`pytestmark = pytest.mark.skipif(shutil.which("git") is None, reason="git is not installed")` in `tests/records/test_two_clones.py`). **Status: met.**

### R-21: the glossary and the reference

```
$ uv run --frozen python -c "import yaml; g = yaml.safe_load(open('glossary.yaml')); print({k: k in g for k in ('page','vault','store','telling','process record')})"
{'page': True, 'vault': True, 'store': True, 'telling': True, 'process record': True}
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/records/test_glossary.py tests/records/test_reference_doc.py
17 passed in 0.03s
```

`test_glossary.py` checks each term is a top-level key once, has a sense, and that the `store` entry names the directory and the marker and not one file. `test_reference_doc.py` checks `docs/records-store.md` against the registry and the command. **Status: met.** The glossary needs no term this package has not added: the writer found none missing ("store" was corrected by F2 for L3).

### R-22: needs found outside these goals are raised, not built

The list is "What was left" below. No stage-move record kind, no switch of SCAT's status reads to the store, no converter and no prose in the store was built: the merged tree has no `Stage` kind in the registry (`test_the_registry_holds_the_five_kinds_of_the_table`), `status_of` and `by_status` (in `checks/ctx.py`) are unchanged (the U8 merge's file list under R-18 holds no `ctx.py`), `convert.py` is only in the spike. **Status: met.**

## Sizes and performance (recorded, not gated)

The scope's default: "U1 and U9 report the append and check time on the 210-page vault and the size of the store; no threshold is set". U1's are in `spikes/wp5d/results.md` section 7 (above). U9's, for the built store, measured by the writer on a copy of node-pages (the script is the appendix's "C"; the machine's load average was about 10; in-process times, best of 3 for `check`, the first call for the others):

```
$ uv run --frozen --all-packages python measure.py        (from the repository root)
disallowed: 68 pages, adopt 0.20 s (64 baselines), store 65 files 20564 bytes, check 67 ms, set_status with record 88 ms, check after 67 ms
optional: 71 pages, adopt 0.25 s (67 baselines), store 68 files 21491 bytes, check 71 ms, set_status with record 76 ms, check after 70 ms
required: 71 pages, adopt 0.22 s (67 baselines), store 68 files 21491 bytes, check 74 ms, set_status with record 82 ms, check after 71 ms
three stores: 204 files, 64425 bytes; `check` as a command (process start included): 0.29 s
```

For the 210 pages: 198 baseline records, one file each, with a marker file per store; 204 files and 64,425 bytes after the three appended records (file sizes, not disk blocks); one `check` of a store of about 70 records takes 70 ms, one status change through `set_status` (the page write, the append and SCAT's own check call) about 80 ms, and `check` as a command with the interpreter started 0.29 s.

The L3 trigger, with the file `tests/records/test_load_measurement.py` run on its own with `BYOO_FULL=1` (not `check.sh --full`):

```
$ BYOO_FULL=1 uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs -s tests/records/test_load_measurement.py
records an adopted store holds, per sample vault: {'research/node-pages/vault/required': 71, 'research/node-pages/vault/optional': 71, 'research/node-pages/vault/disallowed': 68, 'research/range/koi/vault': 36, 'contracts/examples': 13}
load of 710 records (10 x 71): 0.268 s fastest, 0.278 s slowest of 3
load of 5000 records (10 x 500): 1.957 s fastest, 2.028 s slowest of 3
3 passed in 9.99s
```

The ACE's rescaled trigger (18:06) is "over 1 s at ten times the largest real vault's record count": the largest real vault is the 71-page one, whose pages all have a `status` (71 pages with a status; `docs/records-measurements.md` and `test_load_measurement.py` call this 71 records), while its adopted store holds **67 records** (the four pages at `stub` get none; the writer's scratch run above shows 67); ten times 71 is 710 (ten times 67 would be 670, which loads faster), and 710 load in 0.27 s here (U5 stated 0.25 to 0.56 s in `docs/records-measurements.md`). **The trigger does not fire.** The 5000-record figure (about 2 s) is the synthetic scale the 18:06 row put aside ("SCAT's vaults hold 68 to 71 pages"), and it would exceed 1 s were it a real vault.

## What was left

None of the following was built silently. Each is listed so the ACE can disposition it. "As found" is the status in the repository on this tree (dev `9508d764`).

| Item | What it is | Status as found |
|---|---|---|
| Stage-move records | SCAT keeps the stage and its `set_by` in the lifecycle file; a stage-move kind was a candidate (scope non-goal, default) | **not built**; the registry has the five kinds of the table |
| SCAT's status reads from the store | `status_of`, `by_status` and `as_done` read the page (OD3 (a)); the store guards it through the check | **not switched**; "taken up when part (c)'s evaluator reads status through the port" (scope, OD3) |
| A converter between pages and Turtle | options (i) and (ii) of D-6 were not chosen; the spike's `convert.py` is not in the base | **not built** |
| Prose or structure in the store | X_D stays in pages; the export is one way | **not built** |
| SCAT-side read-together test | the scope names `tests/scat_records/test_read_together.py` (R-11) | **built and merged** by unit WP5d-U10 (`b9570728`): 62 passed on the five real vaults (R-11) |
| Two clones of a real vault, with the built store, as a test | the scope's D-7 and "good enough" item | **built and merged** by WP5d-U10: `tests/scat_records/test_two_clones_real_vault.py`, 5 passed (real `git clone` and `git merge` of the 71-page vault, merged both ways; one fork per page reported, cleared by one change per page, every record kept); the writer's scratch script is the appendix's "A" and is now superseded by it |
| Note not in the telling name's key (U2) | among identical tellings a reorder swaps which note carries which name (R-13) | **accepted by the ACE** (`WP5d-decisions.md`, the row of Mon 21 Dec 03:51, item (c)); pinned by a test; stated in `docs/records-store.md`, "Names of tellings" (added by this branch's second commit) |
| `same_to` (U5 remainder 3, 20:50 row) | U1's flag for a fork whose heads share a `to` is not carried as data in the finding; the `found` text lists the `to` values | **not carried**: `grep -rn same_to src tests packages/scat-tools/src` prints nothing (it is in the spike only); stated in `docs/records-store.md`; recorded here as the ACE's row asks |
| Clock skew between clones (U5 remainder 4) | skew can change which of two concurrent renamings wins (`(at, id)` order); every clone still agrees on the result | **not measured** (stated in `docs/records-store.md`, "Not covered (3)"); recorded here as the ACE's row asks |
| A raw conflict-marker string as the base's `status` | `docs/records-store.md` ("Page-status conflicts", Not covered (1)) says what the base does with a marker string as a status | **built and merged** by WP5d-U10: `tests/records/test_raw_marker_status.py`, 51 passed (R-7). The paragraph is worded as the ACE's row of Mon 21 Dec 04:08 and the U10 reviewer's wording have it: as a page's `status` one `unrecorded-status` finding (its fix refused under a declared set); as a record's `to`, refused with its reason wherever the pairing declares a status set (SCAT does) and accepted where none is declared; as `from`, refused wherever it is the `to` of no current head. SCAT's adapter names a page with markers `conflict-markers` (U7, `tests/scat_records/test_conflict_markers.py`). Not left |
| Contributor pages | the export writes no node for them (6 of 210); their records are in the store; `JoinedGraph.unjoined()` lists them | **decided by U7 and accepted (00:54)**; no status query over contributors; if one is needed the export grows a node (`rdf.py`); tested in `test_adoption.py::test_contributor_pages_are_adopted_like_any_page_but_the_export_has_no_node_for_them` |
| Two clones adopting one vault | make a fork per page; cured by one status change per page that follows both heads | **documented and tested** (U7 choice (d), `tests/scat_records/test_two_clones.py`); not prevented |
| `docs/records-measurements.md`; the hunk in WP5c-U10's section of `baselines/scat-tools.md` | the first accepted by the ACE (03:51 (d)); the second a history error | **both closed**: the second is repaired on `dev` by `e9ca019d` (merged with U8; Baseline section) |
| ant-rdf's `write_turtle` overwrites | a second waiver of one target on one day replaces the first (`write_text`) | **recorded for WP6** (decisions 17:55), ant-rdf is read only; not fixed |
| The L3 trigger at real scale | revisit if a vault's records take over 1 s to load at ten times the largest real vault | **does not fire** (0.27 s at 710, above) |
| A merge driver or a union rule | L2 wins only if GitHub's web merge honours `merge=union`; L5 fails a fresh clone | **not used** (L3 needs no setting) |
| U1's minor review items | the "asserts first" claim; `results.md` rewritten by the run with the commit in it; README timings | **not changed** (R-1) |
| Scope text | the scope's unit table says `docs/records-store.md` is U6's, but U4 created it; the "Definition of done" item "no open item remains unresolved" is the ACE's | for the ACE |
| `board.md` | on this tree the WP5d row reads "U8 (fixes in review, gate to repeat) and U9 (review package, merges after U8) in flight; U10 merged", the WP5d-U8 row reads "active" with the note "gate on the new dev", and there is no row for U9; the unit U8 is merged (`9508d764`) | for the PM |
| WP5d-U8 and the edits it made outside the scope's tables | SCAT's one new check, its seeded test, the registry count, the baseline raise; and the edits that had no decision row of their own, accepted by the ACE at 07:42 (R-18: one row of `research/fixes/review.md`, the `pairing.py` docstring, the line numbers of `docs/coupling-build.md` and `docs/domain-rules.*`, one import line of `checks/run.py`, the TS-1 sentence and the root-test path lookup of `docs/domain-rules.py`) | **merged** at `9508d764`; the six edits are accepted (R-18) |

## Process notes

These are facts, not judgements.

**(a) TS-5.** The study recommended W3 (its own block writer) for the serialisation; the ACE chose W1 (rdflib's serializer as it is) on four reasons stated in the 17:55 row, with W3 as the trigger if the byte-identical re-write test fails or an rdflib upgrade changes a new record's bytes. The ACE rescaled the L3 trigger at 18:06 after a reviewer measured 5000 one-record files loading in 1.4 to 1.9 s.

**(b) U4's calls (18:19) and the ledger order (18:41).** rdflib became a direct dependency; the ledger order is `(at, id)`, and the arrival mtime was dropped because it resets on clone. The 18:41 row dropped `order=` and `listing()`: "ledger order is a function of content". WP5c's `ledger_contract.py` gained two tests (unit WP5c-F3): the same records appended in different orders list identically, and equal `at` orders by id. No assertion was removed.

**(c) F1 (20:44).** `RecordStore.status_change` found a subject's head by exact name, so after a `carries` renaming a new status could not be appended under the new name. F1 resolves the head through the chain of `carries` renamings and refuses an append under a retired name with a typed reason.

**(d) F2 (22:15, 22:30, 23:00).** The status change checks `from` against the subject's current head or heads after the carries chain and refuses a mismatch as NOT_ADMISSIBLE with cause `from-not-head`, writing nothing. **An absent `from` is refused as `from-missing` when the subject already has a head**: absent `from` stays valid only for a subject's first record, the adoption baseline (R-8). **`from` is never filled in**: the ACE's reason is that filling it from the single head would let a caller with a stale view record a move from a status it never saw, which the check exists to catch; the command's `--from` is required except for a first record. **The fork rule**: a change follows every head, and `from` may name any one head's `to`; it is stated in `docs/records-store.md`. Every append verifies the store's integrity first, whatever the kind (one load per append). The 22:30 row adds: if a scope or kind table says otherwise, the unit stops and tells the ACE.

**(e) U6 (22:15).** Accepted, provided `docs/records-store.md` documents each: exit codes 0 to 4 (the command has 0 to 6, the 5 and 6 are the no-store line and the unusable `--since`, both decided at 22:15), registry-derived kebab names with one flag per field, a sign-off with participations as two commands, appends refused before `init`, `check` without pages judging integrity and forks only. `--since <ref>` refuses cleanly with a typed message outside a git repository and for an unknown ref.

**(f) U7's author choices (00:54), accepted:** (a) a page with no record above the initial status gets a first record (no `from`) with a note naming its earlier status; (b) on a hand-edited page `set_status` writes the page and reports the append as a typed refusal with the fix command, reconcile flags it, and running the fix makes reconcile clean (tested); (c) a rename of a page with no records appends a Renaming; (d) two clones adopting one vault make a fork, documented with its cure (one status change per page that follows both heads; tested). **Also accepted in the same row:** the order of writes is **the page first, then the record** (confirmed, not reversed: a record-first failure would leave a false claim in an append-only store); **no export node for contributor pages** (`JoinedGraph.unjoined()` lists them); **conflict markers** are caught by SCAT's `SCAT-FM-PARSE` and named `conflict-markers` by reconcile, with no new SCAT rule; adoption is `python -m scat_tools.records init`. The baseline after U10 then U7 ends at 5749/5775.

**(g) The order of writes in the command.** U1's Q4a and `docs/records-store.md` ("Order of writes: the page first, then the record") agree; `tests/scat_records/test_set_status.py` has the two failure tests.

**(h) U8's rulings (02:16, 02:56, 04:42, 06:07)** (`WP5d-decisions.md`): SCAT's reconcile check is declared to assembly as a declared exception (kind `exception`) under the standing mechanism; the 32nd rule `SCAT-RECORDS` and its seeded test were approved, with a new class `U` ("reads the process state, not tried as a shape"), route `function`, `manual` fix options for the store's commands, the `store-error` finding, SCAT's existing tests changing only where they pin the rule count or id list (31 to 32), and the baseline note (02:56); its row in the mapping table of `docs/rule-form/bridge-mapping.md` (now `declared-exceptions-mapping.md`) and the one changed line of `tests/assembly/test_bridge_mapping.py` (now `test_declared_exceptions_mapping.py`) (04:42); the baseline 5757/26/5783 (06:07). The unit was merged at `9508d764` (Mon 21 Dec 06:39).

**(i) The ACE's rulings of Mon 21 Dec 03:51** (`WP5d-decisions.md`, the row "WP5d-U8 and U9 review items (ACE)"), applied in this branch's second commit: (a) each declared exception's own reason is shown in the assembly outcome, by unit WP5c-F5 (merged, `0fe5f361`); (b) R-11's test, two clones of a real vault with the built store, and a raw conflict-marker string offered as a `status` to the base are written in the tests-only unit WP5d-U10 (merged, `b9570728`); (c) R-13 accepted, stated in `docs/records-store.md`; (d) `docs/records-measurements.md` accepted, and the baseline rewrite by `e0adb37c` is a history error, fixed by `e9ca019d` on the U8 branch (merged with it); (e) the F2 row's date is corrected by the ACE on `dev` (taken in this branch's merge of `dev` at `2eb8e9df`; it is no longer listed under "What was left").

**(j) The ACE's row of Mon 21 Dec 04:08** (`WP5d-decisions.md`, "Conflict markers as status strings (ACE, on WP5d-U10)"): "The base does not refuse marker strings on its own: a status is an opaque string unless the pairing declares a status set (the base holds no policy)"; the doc wording of "Page-status conflicts" follows it (this branch's third commit; reworded to the U10 reviewer's wording in the fourth). The fresh review of the first commit (`d79366e7`) passed on numbers and statuses; its items are applied in the third commit (R-2 note, R-11 finding, baseline attribution, 67 against 71 records, the two-clone wording, the timing wording).

**(k) The fourth commit of this branch** (Mon 21 Dec 2026, from about 06:50; `dev` merged at `9508d764`, as `6a24f26e`) fills the three kinds of placeholder for U8, U10 and F5 by fresh runs on the merged tree and judges R-7, R-11, R-15, R-18 and R-19; its one change to `docs/records-store.md` is the paragraph "Page-status conflicts", Not covered (1), now worded as the U10 reviewer's wording (no forward reference) and pinned by `tests/records/test_raw_marker_status.py`. The machine's load average was 3 to 5 during these runs. One run is a miss worth stating: the first run of SCAT's coverage tests narrowed to a few files (`tests/checks/test_coverage.py` with four other files) failed `test__every_rule_has_a_seeded_test`. **A known limit of SCAT's own test, not a U8 defect, no change:** it reads `request.session.items`, so it passes only in a session that collects the seeded tests (it passes over the directory `tests/checks` and in the full suite, and fails when run alone or in a narrow selection, as it always has); the ACE's row of Mon 21 Dec 07:42 records the same (R-18). Nothing was repaired.

## Baseline

`baselines/scat-tools.md` on `dev` at `9508d764` (the merge of WP5d-U8): `Passed: 5757`, `Skipped: 26`, `Total: 5783`, `Environment-skips: 7`, `Failed: 0`. The collected count on this tree is 5783 (R-19). What this package did to the file, from the log of the file (run by the writer on this tree):

```
$ git log --format="%h %ad %s" --date=iso -- baselines/scat-tools.md | head -8
9b462e29 2026-12-21 06:07:36 -0500 WP5d-U8: SCAT baseline 5757 passed, 26 skipped, 5783 total (ACE, WP5d-decisions)
e9ca019d 2026-12-21 03:56:54 -0500 WP5d-U8: baseline history restored: WP5c-U10's section reads 5747 to 5748 as it was written (the merge of WP5d-U7 had changed it); WP5d-U7's 5748 to 5749 and this un
104c31a6 2026-12-21 02:57:34 -0500 WP5d-U8: the seeded-defect test of SCAT-RECORDS (tests/checks/test_records_rule.py); baseline 5751/5777 with one dated section naming both cases
e8ce9d34 2026-12-21 02:45:38 -0500 WP5d-U8: SCAT-RECORDS, the reconciliation check (one rule id, warning, exception kind, silent without a store); rules.ini section, run.py wiring, rule catalogue entr
89ec1df4 2026-12-21 01:18:23 -0500 Merge dev into WP5d-U7: baseline 5749/5775 with both dated sections
11cd0cfb 2026-12-21 00:43:14 -0500 WP5d-U7: SCAT adoption section of docs/records-store.md; baseline +1 guard case for scat_tools/records.py
726a0da2 2026-12-20 23:38:19 -0500 WP5c-U10: SCAT's pairing bundle, recorded-exception kinds in check 2, baseline +1 (green)
a0e11f3c 2026-12-20 17:21:56 -0500 WP5c-U4: SCAT's coupling declarations (coupling.ini, coupling.py); own tier of the graded rules; baseline +1

$ head -5 baselines/scat-tools.md
Passed: 5757
Skipped: 26
Total: 5783
Environment-skips: 7
Failed: 0

$ grep -n "^## " baselines/scat-tools.md | tail -6
151:## Sun 20 Dec 2026, WP5a-U2: +4 guard cases for new files
155:## Sun 20 Dec 2026, WP5a-U3: +1 guard case for a new file
159:## Sun 20 Dec 2026, WP5c-U4: +1 guard case for a new file
163:## Sun 20 Dec 2026, WP5c-U10: +1 guard case for a new file
167:## Mon 21 Dec 2026, WP5d-U7: +1 guard case for a new file
171:## Mon 21 Dec 2026, WP5d-U8: +8 cases (5749 to 5757 passed, 5775 to 5783 total)

$ for c in 11cd0cfb 89ec1df4 e8ce9d34 104c31a6 e9ca019d 9b462e29: the first three lines at each
11cd0cfb: Passed: 5748 Skipped: 26 Total: 5774
89ec1df4: Passed: 5749 Skipped: 26 Total: 5775
e8ce9d34: Passed: 5750 Skipped: 26 Total: 5776
104c31a6: Passed: 5751 Skipped: 26 Total: 5777
e9ca019d: Passed: 5751 Skipped: 26 Total: 5777
9b462e29: Passed: 5757 Skipped: 26 Total: 5783

$ the sentence "goes from X to Y" of the WP5c-U10 section at 89ec1df4^1, 89ec1df4 and now
89ec1df4^1:
89ec1df4: goes from 5748 to 5749 and `Total:` from 5774 to 5775 (5749 passed, 26 skipped
e9ca019d: goes from 5747 to 5748 and `Total:` from 5773 to 5774 (5748 passed, 26 skipped
HEAD: goes from 5747 to 5748 and `Total:` from 5773 to 5774 (5748 passed, 26 skipped

$ git show e9ca019d --stat
e9ca019d WP5d-U8: baseline history restored: WP5c-U10's section reads 5747 to 5748 as it was written (the merge of WP5d-U7 had changed it); WP5d-U7's 5748 to 5749 and this unit's 5749 to 5751 stand

 baselines/scat-tools.md | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
rc 0 (1 s wall)
```

(The output is that of one script of the writer's, `bl.sh`, a few `git` commands over `baselines/scat-tools.md`. The `89ec1df4^1` line is empty because that commit, the U7-side parent of the merge, has no WP5c-U10 section, as stated under R-18.)

**The steps.** Before WP5d-U8, on `dev` at `424a163c`: 5749/26/5775 (U7 had raised it from 5748 to 5749). WP5d-U7: **+1** (`records.py`, one guard case). WP5d-U8: **+8**, `Passed:` 5749 to 5757 and `Total:` 5775 to 5783, `Skipped:` unchanged; the dated section of the file ("Mon 21 Dec 2026, WP5d-U8: +8 cases (5749 to 5757 passed, 5775 to 5783 total)") names all eight, by test id: (1) the seeded test `tests/checks/test_records_rule.py::test__scat_records__a_hand_edit_of_status_is_one_warning_and_a_vault_with_no_store_none`; (2) the stakeholder-guard case for the new source file `checks/records.py`; (3) the same guard test for the new test file `tests/checks/test_records_rule.py` (the guard runs over test files too); (4) to (8) the five cases of one added seed, `RECORDS-a-status-edited-by-hand` at `draft` (`test_seeded_defects`, `test_all_fixes_apply` twice, `test_who_decides` twice), which the catalogue test requires. The section also corrects its own earlier note, "5749 to 5751 (+2)": the true figure at that head was +3, because the guard also runs over the new test file (5752 passed, 5778 total), and the five seed cases made the eight. The ACE approved 5757/26/5783 (`WP5d-decisions.md`, Mon 21 Dec 06:07, "WP5d-U8 SCAT baseline (ACE)": 8 added, 0 removed by a per-file collect-only diff of node ids).

**The history repair.** The ACE ruled (03:51, item (d)) that the rewrite of WP5c-U10's section by the conflict resolution of `89ec1df4` was a history error. It is repaired on `dev` by `e9ca019d` ("WP5d-U8: baseline history restored", one line of one file): WP5c-U10's section reads "5747 to 5748 ... 5773 to 5774 (5748 passed ...)" again, as the pasted output above shows for `e9ca019d` and the tree; WP5d-U7's section says 5748 to 5749. The merged files in file order read U4 5746 to 5747, U10 5747 to 5748, U7 5748 to 5749, U8 5749 to 5757.

The rule applied is that of `WP5a-decisions.md` (Sun 20 Dec 14:12): a unit that adds a file under `packages/scat-tools/src/scat_tools/` raises `Passed:` and `Total:` by exactly the guard cases those files add, with a dated line naming the files. WP5d-U8's raise is that and, in addition, the seeded test and the five cases of the added seed, which the existing catalogue tests require of any new rule (the ACE's 02:56 row, "adding it follows SCAT's rule; loosening the pins is not done"). "Skips stay exact" (26) for the whole suite is shown only by the PM's `--full` at merge (R-19). This review edits no baseline file.

## Definition of good enough

| Item | Verdict | Evidence |
|---|---|---|
| R-1 to R-22 met, each with its command output kept in this file | met: 19 met, 3 met with a note (R-1, R-13, R-18), none not met (R-19 closed by the final `--full` pasted at R-19) | the summary |
| The prototype's readout exists and answers its listed questions, with what it did not measure stated; the trade study decided with the losing options and their triggers | met | R-1, R-2 |
| Two clones that append on a copy of a real vault merge to a store holding every record, with the fork case reported and cleared | met, by test: `tests/scat_records/test_two_clones_real_vault.py` (5 passed; real `git clone` and `git merge` of the 71-page `required` vault, merged both ways), and `tests/records/test_two_clones.py` (real git on a synthetic store); the writer's scratch run (appendix "A") agrees | R-5 |
| `scripts/check.sh --full` green at each SCAT-touching unit and at the end, under the baseline as raised only by the rule; no existing page changed by `init` | the PM's `--full` lines for U4 to U7, F1 and F2 are on the board; WP5d-U8's merged-tree `--full` is "run by the PM at merge, logs not in the repository" (the board's U8 row still reads "active"); **the final `--full` on the dev tip `9508d764` is pasted at R-19** (rc 0; SCAT 5757/26/5783 equal to the baseline; the per-unit logs remain outside the repository); "`init` changes no page" is met by command | R-8, R-19 |
| WP5c can record and read a waiver from `docs/records-store.md` and `src/byoo/records/` alone | met | R-10 (the ledger contract, 37 passed) |

**Definition of done** needs "no open item remains unresolved": the items marked "for the ACE" and "for the PM" in "What was left" are open as the writer left them; the final `--full` is not: it is pasted at R-19.

## What the writer could not verify

- The `--full` results of every merge, WP5d-U8's among them (not run by the writer; the PM's logs are outside the repository). The final one on the dev tip is pasted at R-19 from the PM's run; the writer did not run it. It shows "skips stay exact" (26) for the whole SCAT suite at the tip; the per-merge ones are not shown here.
- The reviewers' own reports for U1 to U8, U10, F1, F2, F5 and U16 (not in the repository; the board, the merge messages and the decisions are what is cited, and the U10 reviewer's wording of the raw-marker paragraph as the PM relayed it).
- The reviewer's differential of 3056 invocations of SCAT's reads on SCAT-RECORDS' branch at `104c31a6` (the PM's note, relayed; the writer did not repeat it; `tests/scat_records/test_nothing_else.py` is the repository's version of that question, on the five sample vaults).
- Behaviour on a Windows machine or with git absent (the git-dependent tests skip with a reason; that was not exercised).
- Rows not re-pasted in this commit (R-1 to R-6, R-8, R-10, R-12, R-14, R-16, R-17, R-21): they carry the output of the first runs on `424a163c`; the re-run of their commands on the merged tree is in "Final check" (same counts).

## Final check

`./scripts/check.sh` (fast, `BYOO_FULL` unset) was run on the tree that holds this file, in the background, after it was written.

```
$ time ./scripts/check.sh
==> tests
collected 1612 items
================= 1532 passed, 80 skipped in 174.98s (0:02:54) =================
==> lint
All checks passed!
==> format
310 files already formatted
==> lock
Resolved 76 packages in 5ms
==> attribution
==> contracts (docs/contracts/check.py)
(... all ok ...)
==> vocabulary (scripts/check_vocabulary.py)
vocabulary: no SCAT or ANT word in /Users/z/Documents/GitHub/byoo-wt/WP5d-U9/src/byoo (77 terms)
imports: none forbidden in /Users/z/Documents/GitHub/byoo-wt/WP5d-U9/src/byoo
check passed
real	3m3.861s
rc 0
```

The run began on the tree that held this file; two prose edits to the summary followed while it ran (no code block changed; `ruff format --check work-packages/WP5d-review.md` reports the file already formatted after them). The 80 skips are tests that skip unless `BYOO_FULL=1` (each skip reason names `--full`); the writer did not list them. The root suite collects 1612 items on this tree (WP5e's review recorded 1605 on `709f51db`; the difference is other units' tests merged since, which the writer did not itemise).

**After the merge of `dev` at `2eb8e9df` and the ACE's rulings of 03:51 (second commit).** `scripts/check.sh` was run again on the merged tree with the `docs/records-store.md` paragraph and this file as edited (the machine was loaded: 7:43):

```
$ time ./scripts/check.sh
==> tests
collected 1766 items
================= 1686 passed, 80 skipped in 456.56s (0:07:36) =================
==> lint
All checks passed!
==> format
311 files already formatted
==> lock
Resolved 76 packages in 6ms
==> attribution
==> contracts (docs/contracts/check.py)
(... all ok ...)
==> vocabulary (scripts/check_vocabulary.py)
check passed
rc 0 (463 s wall)
```

The root suite grew from 1612 to 1766 items because `dev` moved (WP5c units merged); the 80 skips are unchanged. The sentence about what the writer did not itemise stands.

**After the review's items (third commit; `dev` merged at `bfa889ae`).** `scripts/check.sh` was run again with the reworded `docs/records-store.md` paragraph and this file as edited:

```
$ ./scripts/check.sh
collected 1766 items
================= 1686 passed, 80 skipped in 257.68s (0:04:17) =================
All checks passed!                              (lint)
311 files already formatted                     (format)
Resolved 76 packages in 12ms                    (lock)
check passed                                    (vocabulary)
rc 0 (269 s wall)
```

**Rows re-run on the merged tree for the fourth commit** (dev `9508d764`, merged into this branch; each command as in its row, run in the writer's batch scripts `batch1.sh` and `batch2.sh`; the times of the first pastes are those of the first runs). The counts are the same as the first runs' in every row; R-1 (three minutes) and R-2 were not re-run; `git diff --stat 424a163c HEAD -- spikes docs/trade-studies` prints nothing, so the paths they read are unchanged:

| Row | Files | Result on the merged tree |
|---|---|---|
| R-3 | tests/records/test_append_only.py, test_attribution.py | 31 passed |
| R-4 | tests/records/test_determinism.py, test_roundtrip.py | 28 passed |
| R-5 | tests/records/test_two_clones.py, tests/scat_records/test_two_clones.py | 5 passed |
| R-6 | tests/records/test_kinds.py | 9 passed |
| R-7 (base) | tests/records/test_reconcile.py | 29 passed |
| R-8 | tests/scat_records/test_adoption.py | 22 passed |
| R-9 | tests/scat_records/test_set_status.py | 21 passed |
| R-9 (SCAT) | tests/ops/test_ops_status.py, test_ops_done.py, test_wp8_u1_set_status_check.py, tests/mcp_server/test_mcp_tools.py | 50 passed, 84 warnings |
| R-10 | tests/records/test_waivers.py, test_signoffs.py, test_reference_doc.py, test_ledger_contract.py | 71 passed |
| R-11 (base) | tests/records/test_read_together.py, test_port.py | 21 passed |
| R-12 | tests/scat_records/test_location.py | 8 passed |
| R-13 | tests/test_export_deterministic.py | 12 passed |
| R-13 (SCAT) | tests/test_rdf_export.py, test_statements.py, test_scope.py | 34 passed |
| R-14 | tests/records/test_independence.py, test_second_pairing.py; scripts/check_vocabulary.py | 10 passed; vocabulary rc 0 |
| R-15, R-9 (SCAT) | tests/test_machine_schema.py, test_wp42_golden.py, test_u8_schema_data.py | 77 passed |
| R-16 | tests/scat_records/test_rename_merge.py | 17 passed |
| R-16 (SCAT) | tests/ops/test_ops_rename.py, test_ops_merge.py | 98 passed |
| R-17 | tests/records/test_command.py | 79 passed |
| R-21 | tests/records/test_glossary.py, test_reference_doc.py | 17 passed |
| adapter, markers, entry (R-7, R-12, R-17) | tests/scat_records/test_adapter.py, test_conflict_markers.py, test_entry.py | 22 passed |

R-20's block shows 651 passed and 1 skipped for the three paths, run on the same tree.

**After the fourth commit's edits (dev merged at `9508d764`).** `./scripts/check.sh` (fast, `BYOO_FULL` unset) was run once on the tree that holds this file and the reworded `docs/records-store.md` paragraph; the load average was about 3 to 5 (output lines of the warnings and the contracts check are shortened; the other lines are as printed):

```
$ ./scripts/check.sh
==> tests
=========== 1883 passed, 80 skipped, 3 warnings in 347.07s (0:05:47) ===========
==> lint
All checks passed!
==> format
320 files already formatted
==> lock
Resolved 76 packages in 5ms
==> attribution
==> contracts (docs/contracts/check.py)
(... all ok ...)
==> vocabulary (scripts/check_vocabulary.py)
vocabulary: no SCAT or ANT word in /Users/z/Documents/GitHub/byoo-wt/WP5d-U9/src/byoo (77 terms)
imports: none forbidden in /Users/z/Documents/GitHub/byoo-wt/WP5d-U9/src/byoo
check passed
rc 0 (352 s wall)
```

The root suite is 1963 items (1883 passed and 80 skipped; it was 1766 at the third commit: WP5d-U8, WP5d-U10, WP5c-F5 and WP5c-U16 added tests); the 80 skips are the same number as before. The three warnings are `PytestRemovedIn10Warning`s about a generator passed to `parametrize`, in two test files of WP5d-U8 (`tests/scat_records/test_check_silent_without_store.py`, one; `tests/scat_records/test_nothing_else.py`, two); they are not failures, and the writer did not change them (documents only). This paste was added after the run (no other edit followed it); `ruff format --check work-packages/WP5d-review.md docs/records-store.md` reports both files formatted after it.

## Appendix: the writer's scratch scripts

These are not in the repository. They are the exact text the writer ran, from the repository root, with `uv run --frozen --all-packages python <file>`. They write only into a temporary directory.

**A. Two clones of a real vault (`twoclone.py`, R-5)**

```python
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from scat_tools import records
from scat_tools.ops import set_status
from scat_tools.vault import read_vault

from byoo.records import RecordStore

ENV = {
    **os.environ,
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_CONFIG_SYSTEM": os.devnull,
    "GIT_AUTHOR_NAME": "t",
    "GIT_AUTHOR_EMAIL": "t@example.org",
    "GIT_COMMITTER_NAME": "t",
    "GIT_COMMITTER_EMAIL": "t@example.org",
}


def git(where, *args):
    return subprocess.run(
        ["git", "-C", str(where), *args], env=ENV, check=True, capture_output=True, text=True
    ).stdout


def count(root):
    return len(list(RecordStore(records.store_path(root), records.declaration()).records()))


tmp = Path(tempfile.mkdtemp())
SRC = Path("packages/scat-tools/research/node-pages/vault/required").resolve()
origin = tmp / "origin"
shutil.copytree(SRC, origin)
records.adopt(origin, actor="origin")
git(origin, "init", "-q", "-b", "main")
git(origin, "add", "-A")
git(origin, "commit", "-q", "-m", "adopted")
a, b = tmp / "alice", tmp / "bob"
git(tmp, "clone", "-q", str(origin), str(a))
git(tmp, "clone", "-q", str(origin), str(b))
stubs = [p.name for p in read_vault(origin).pages if p.status == "stub"]
print(
    "origin: pages",
    len(read_vault(origin).pages),
    "records",
    count(origin),
    "stub pages",
    len(stubs),
)
one, two, same = stubs[0], stubs[1], stubs[2]
for clone, who, page in ((a, "alice", one), (b, "bob", two)):
    with records.use(actor=who):
        set_status(page, "draft", root=clone)
        set_status(same, "draft", root=clone)
    git(clone, "add", "-A")
    git(clone, "commit", "-q", "-m", who)
print("alice appended", count(a) - count(origin), "records, bob", count(b) - count(origin))
git(a, "pull", "-q", "--no-rebase", str(b), "main")
print(
    "alice merged bob's (git exit 0): records",
    count(a),
    "| origin plus 4 appended:",
    count(origin) + 4,
)
found = records.reconcile(a)
print(
    "findings:",
    sorted((f.kind, f.subject) for f in found),
    "| subjects: 3 stub pages touched:",
    one,
    two,
    same,
)
git(b, "pull", "-q", "--no-rebase", str(a), "main")
print(
    "bob merged alice's: records",
    count(b),
    "| store files equal:",
    sorted(p.name for p in records.store_path(a).iterdir())
    == sorted(p.name for p in records.store_path(b).iterdir()),
)
git(a, "pull", "-q", "--no-rebase", str(b), "main")
print("a second merge: no change, records", count(a))
code = records.main(
    [
        "status-change",
        "--vault",
        str(a),
        "--subject",
        same,
        "--from",
        "draft",
        "--to",
        "draft",
        "--actor",
        "alice",
    ]
)
print(
    "the status change that follows both heads: exit",
    code,
    "| findings after:",
    records.reconcile(a),
)
shutil.rmtree(tmp)
```

**B. R-11 on the real sample vault (`r11_probe.py`)**

```python
import shutil
import tempfile
from pathlib import Path

from scat_tools import rdf, records
from scat_tools.vault import read_vault

from byoo.records import JoinedGraph, RecordStatusReader, RecordStore

SRC = Path("packages/scat-tools/research/node-pages/vault").resolve()
tmp = Path(tempfile.mkdtemp())
shutil.copytree(SRC, tmp / "vault")
total = same = fallback = 0
for sub in ("disallowed", "optional", "required"):
    root = tmp / "vault" / sub
    records.adopt(root, actor="probe")
    store = RecordStore(records.store_path(root), records.declaration())
    reader = RecordStatusReader(store, fallback=records.initial_status())
    pages = read_vault(root).pages
    for p in pages:
        got = reader.read_status_marked(p.name)
        total += 1
        same += got.status == p.status
        fallback += got.source == "fallback"
    done = [p.name for p in pages if p.status == "done" and p.type != "contributor"][:3]
    draft = [p.name for p in pages if p.status == "draft" and p.type != "contributor"][:1]
    for name in done + draft:
        store.append("Waiver", constraint="c1", subject=name, justification="probe", by="probe")
    export = rdf.build(root)
    kw = {"name_of": records.node_name, "status_predicate": rdf.SCAT.status}
    j1, j2 = JoinedGraph(**kw), JoinedGraph(**kw)
    j1.load_export(export)
    j1.load_records(store.records())
    j2.load_records(store.records())
    j2.load_export(export)
    at_done = j1.pages_at_status("done", with_record="Waiver")
    at_draft = j1.pages_at_status("draft", with_record="Waiver")
    print(
        sub,
        "pages",
        len(pages),
        "| waiver at done:",
        sorted(str(n).rsplit("/", 1)[-1] for n in at_done) == sorted(done),
        "| at draft:",
        sorted(str(n).rsplit("/", 1)[-1] for n in at_draft) == sorted(draft),
        "| load order independent:",
        at_done == j2.pages_at_status("done", with_record="Waiver"),
        "| unjoined:",
        len(j1.unjoined()),
    )
print(
    "pages", total, "| read_status equals the page's status:", same, "| marked fallback:", fallback
)
shutil.rmtree(tmp)
```

**C. Sizes and times (`measure.py`)**

```python
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from scat_tools import records
from scat_tools.ops import set_status
from scat_tools.vault import read_vault

SRC = Path("packages/scat-tools/research/node-pages/vault").resolve()
tmp = Path(tempfile.mkdtemp())
shutil.copytree(SRC, tmp / "vault")


def size(root):
    files = [f for f in records.store_path(root).iterdir() if f.is_file()]
    return len(files), sum(f.stat().st_size for f in files)


def best(fn, n=3):
    out = []
    for _ in range(n):
        t = time.perf_counter()
        fn()
        out.append(time.perf_counter() - t)
    return min(out)


tot_files = tot_bytes = tot_records = 0
for sub in ("disallowed", "optional", "required"):
    root = tmp / "vault" / sub
    t = time.perf_counter()
    done = records.adopt(root, actor="measure")
    adopt_s = time.perf_counter() - t
    files, nbytes = size(root)
    n_records = files - 1  # one file per record and the empty-store marker
    check_s = best(lambda r=root: records.reconcile(r))
    stub = next(p.name for p in read_vault(root).pages if p.status == "stub")
    with records.use(actor="measure"):
        t = time.perf_counter()
        set_status(stub, "draft", root=root)
        append_s = time.perf_counter() - t
    after = best(lambda r=root: records.reconcile(r))
    print(
        f"{sub}: {len(read_vault(root).pages)} pages, adopt {adopt_s:.2f} s "
        f"({len(done.recorded)} baselines), store {files} files {nbytes} bytes, "
        f"check {check_s * 1000:.0f} ms, set_status with record {append_s * 1000:.0f} ms, "
        f"check after {after * 1000:.0f} ms"
    )
    tot_files += size(root)[0]
    tot_bytes += size(root)[1]
    tot_records += n_records + 1
t = time.perf_counter()
subprocess.run(
    [
        sys.executable,
        "-m",
        "scat_tools.records",
        "check",
        "--vault",
        str(tmp / "vault" / "required"),
    ],
    check=False,
    capture_output=True,
)
cli = time.perf_counter() - t
print(
    f"three stores: {tot_files} files, {tot_bytes} bytes; `check` as a command (process start included): {cli:.2f} s"
)
shutil.rmtree(tmp)
```
